"""External tools accept the generated FMI description and Modelica package.

Each case builds the same inline ``Reduction`` the other representation tests
use, generates one artifact, and hands that file to the tool the use case names:
``fmpy`` reads the modelDescription and ``omc`` loads and checks the Modelica
package. A tool that is not installed skips the case with a stated reason; an
installed tool must accept the artifact.
"""

from __future__ import annotations

import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import pytest

from pyfmi_interfaces import generate_model_description, generate_modelica
from pyfmi_interfaces.core.model import (
    Component,
    Experiment,
    ExportIdentity,
    Field,
    PortGroup,
    Reduction,
    Variable,
)
from pyfmi_interfaces.core.spelling import format_start

pytestmark = pytest.mark.component

GENERATION_TIME = datetime(2026, 1, 1, tzinfo=timezone.utc)
DEFAULT_GUID = "{f9f69d93-df75-5021-883a-efac00502b09}"


def _reduction() -> Reduction:
    component = Component(
        name="Scale",
        doc=None,
        parameters=(Field("gain", "Real"),),
        ports=(
            PortGroup(
                name="u",
                definition="Signal",
                direction="in",
                causality="input",
                fields=(Field("value", "Real"),),
                doc=None,
            ),
            PortGroup(
                name="y",
                definition="Signal",
                direction="out",
                causality="output",
                fields=(Field("value", "Real"),),
                doc=None,
            ),
        ),
        variables=(
            Variable(
                name="gain",
                type_name="Real",
                causality="parameter",
                variability="fixed",
                value_reference=0,
                index=1,
                description=None,
                member="gain",
                start=2.0,
                start_text="2.0",
            ),
            Variable(
                name="u",
                type_name="Real",
                causality="input",
                variability=None,
                value_reference=1,
                index=2,
                description=None,
                member="u.value",
                start=0.0,
                start_text=format_start("Real", 0.0),
            ),
            Variable(
                name="y",
                type_name="Real",
                causality="output",
                variability=None,
                value_reference=2,
                index=3,
                description=None,
                member="y.value",
            ),
        ),
    )
    return Reduction(
        component=component,
        identity=ExportIdentity("Scale"),
        package="Demo",
        experiment=Experiment(start_time=0.0, stop_time=1.0, step_size=0.1),
    )


def test_fmpy_validates_the_generated_model_description(tmp_path: Path) -> None:
    """Drift caught: fmpy rejects the XML or reads a different interface."""
    fmpy = pytest.importorskip("fmpy", reason="fmpy is not installed")

    description = generate_model_description(
        _reduction(), tmp_path, generation_time=GENERATION_TIME
    )[0]

    model = fmpy.read_model_description(
        str(description),
        validate=True,
        validate_variable_names=True,
        validate_model_structure=True,
    )

    assert model.fmiVersion == "2.0"
    assert model.modelName == "Scale"
    assert model.guid == DEFAULT_GUID
    assert model.coSimulation is not None
    assert model.coSimulation.modelIdentifier == "Scale"
    assert [
        (variable.name, variable.causality, variable.type)
        for variable in model.modelVariables
    ] == [
        ("gain", "parameter", "Real"),
        ("u", "input", "Real"),
        ("y", "output", "Real"),
    ]


def test_omc_checks_every_generated_modelica_component(
    tmp_path: Path,
) -> None:
    """Drift caught: omc cannot load the package or check a component model."""
    omc = shutil.which("omc")
    if omc is None:
        pytest.skip("omc is not available")

    generate_modelica(_reduction(), tmp_path, package="Demo")
    package_root = tmp_path / "Demo"
    expected = ["Scale_Interface", "Scale"]

    assert (package_root / "package.order").read_text(
        encoding="utf-8"
    ).split() == ["Interfaces", "GeneratedInterfaces", *expected]
    for name in expected:
        assert (package_root / f"{name}.mo").is_file()

    script = tmp_path / "check.mos"
    script.write_text(
        "\n".join(
            [
                f'loadFile("{package_root.as_posix()}/package.mo");',
                "getErrorString();",
                *(
                    f"checkModel(Demo.{name});\ngetErrorString();"
                    for name in expected
                ),
            ]
        ),
        encoding="utf-8",
    )

    result = subprocess.run(
        [omc, str(script)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "Error:" not in result.stdout
    for name in expected:
        assert f"Check of Demo.{name} completed successfully." in result.stdout
