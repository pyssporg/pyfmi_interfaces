"""The checked-in example artifacts stay reproducible by running the example."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import update_example_artifacts

pytestmark = pytest.mark.system

REPO_ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = REPO_ROOT / "examples" / "build_reduction_artifacts.py"
ARTIFACT_ROOT = REPO_ROOT / "examples" / "artifacts"
ARTIFACT_README = ARTIFACT_ROOT / "README.md"


def _generated(root: Path) -> dict[Path, bytes]:
    """Every generated file under ``root``, keyed by relative path."""
    return {
        path.relative_to(root): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file() and path.relative_to(root) != Path("README.md")
    }


def _run_example(output_dir: Path) -> None:
    result = subprocess.run(
        [sys.executable, str(EXAMPLE), "--out", str(output_dir)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def _replace_reference(generated_dir: Path) -> None:
    """Replace the generated files, keeping the provenance README."""
    for path in sorted(ARTIFACT_ROOT.rglob("*"), reverse=True):
        if path.is_file() and path != ARTIFACT_README:
            path.unlink()
        elif path.is_dir() and path != ARTIFACT_ROOT:
            try:
                path.rmdir()
            except OSError:
                pass
    shutil.copytree(generated_dir, ARTIFACT_ROOT, dirs_exist_ok=True)


def test_checked_in_artifacts_match_a_fresh_run(tmp_path: Path) -> None:
    _run_example(tmp_path)
    generated = _generated(tmp_path)

    if update_example_artifacts():
        _replace_reference(tmp_path)
        assert _generated(ARTIFACT_ROOT) == generated
        return

    reference = _generated(ARTIFACT_ROOT)
    missing = sorted(str(path) for path in generated.keys() - reference.keys())
    stale = sorted(str(path) for path in reference.keys() - generated.keys())
    assert not missing and not stale, f"missing={missing}, stale={stale}"

    changed = sorted(
        str(path)
        for path, data in generated.items()
        if data != reference[path]
    )
    assert not changed, f"example artifacts differ: {changed}"
