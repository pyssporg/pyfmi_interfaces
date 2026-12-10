"""The checked-in example artifacts stay reproducible by running the examples."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import update_example_artifacts

pytestmark = pytest.mark.system

REPO_ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = REPO_ROOT / "examples"
CASES = [
    (EXAMPLES / "build_reduction_artifacts.py", EXAMPLES / "artifacts"),
    (EXAMPLES / "build_variables_artifacts.py", EXAMPLES / "artifacts_plain"),
]


def _generated(root: Path) -> dict[Path, bytes]:
    """Every generated file under ``root``, keyed by relative path."""
    return {
        path.relative_to(root): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file() and path.relative_to(root) != Path("README.md")
    }


def _run_example(example: Path, output_dir: Path) -> None:
    result = subprocess.run(
        [sys.executable, str(example), "--out", str(output_dir)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def _replace_reference(generated_dir: Path, artifact_root: Path) -> None:
    """Replace the generated files, keeping the provenance README."""
    readme = artifact_root / "README.md"
    for path in sorted(artifact_root.rglob("*"), reverse=True):
        if path.is_file() and path != readme:
            path.unlink()
        elif path.is_dir() and path != artifact_root:
            try:
                path.rmdir()
            except OSError:
                pass
    shutil.copytree(generated_dir, artifact_root, dirs_exist_ok=True)


@pytest.mark.parametrize(
    ("example", "artifact_root"), CASES, ids=("ports", "plain")
)
def test_checked_in_artifacts_match_a_fresh_run(
    tmp_path: Path, example: Path, artifact_root: Path
) -> None:
    _run_example(example, tmp_path)
    generated = _generated(tmp_path)

    if update_example_artifacts():
        _replace_reference(tmp_path, artifact_root)
        assert _generated(artifact_root) == generated
        return

    reference = _generated(artifact_root)
    missing = sorted(str(path) for path in generated.keys() - reference.keys())
    stale = sorted(str(path) for path in reference.keys() - generated.keys())
    assert not missing and not stale, f"missing={missing}, stale={stale}"

    changed = sorted(
        str(path)
        for path, data in generated.items()
        if data != reference[path]
    )
    assert not changed, f"example artifacts differ: {changed}"
