"""The generated static view and its runtime module import without core.

Each check runs in a fresh subprocess because the test process itself imports
``pyfmi_interfaces.core`` for the rest of the suite.
"""

from __future__ import annotations

import os
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

pytestmark = pytest.mark.component

REPO_ROOT = Path(__file__).resolve().parent.parent
ARTIFACT = REPO_ROOT / "examples" / "artifacts" / "python" / "Demo.py"
JSON_ARTIFACT = ARTIFACT.with_suffix(".json")


def _run(script: str) -> None:
    env = {
        **os.environ,
        "PYTHONPATH": str(REPO_ROOT / "src"),
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    result = subprocess.run(
        [sys.executable, "-B", "-c", script],
        cwd=REPO_ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def test_generated_view_imports_without_core() -> None:
    script = textwrap.dedent(
        f"""
        import importlib.util
        import json
        import sys

        path = {str(ARTIFACT)!r}
        spec = importlib.util.spec_from_file_location("demo_static", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        assert "pyfmi_interfaces.core" not in sys.modules, sorted(sys.modules)
        assert type(module.MODEL_INTERFACE).__name__ == "ModelInterface"
        assert type(module.MODEL_INDEX).__name__ == "ModelIndex"
        assert module.model_interface() is module.MODEL_INTERFACE
        assert module.model_index() is module.MODEL_INDEX
        assert module.MODEL_INDEX.variable("Offset", "u") is (
            module.MODEL_INDEX.by_value_reference[("Offset", 1)]
        )
        data = json.loads(
            open({str(JSON_ARTIFACT)!r}, encoding="utf-8").read()
        )
        assert data == module.model_interface().to_dict()
        """
    )

    _run(script)


def test_runtime_module_imports_without_core() -> None:
    script = textwrap.dedent(
        """
        import sys

        import pyfmi_interfaces.model_interface as mi

        assert "pyfmi_interfaces.core" not in sys.modules, sorted(sys.modules)
        assert mi.ModelInterface.__module__ == "pyfmi_interfaces.model_interface"
        """
    )

    _run(script)
