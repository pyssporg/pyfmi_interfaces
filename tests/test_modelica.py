"""Modelica generation contract: layout, refusal, and array multiplicity.

Each case builds the same inline ``Reduction`` the other representation tests
use. The load cases hand the generated hierarchy to a real ``omc`` subprocess;
a missing tool skips with a stated reason, an installed one must accept it.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from pyfmi_interfaces import generate_modelica
from pyfmi_interfaces.core.model import (
    Component,
    Enumeration,
    Experiment,
    ExportIdentity,
    Field,
    PortGroup,
    Reduction,
    Variable,
)
from pyfmi_interfaces.core.spelling import format_start

pytestmark = pytest.mark.component


def _component(
    name: str = "Scale",
    *,
    port_fields: tuple[Field, ...] = (Field("value", "Real"),),
) -> Component:
    return Component(
        name=name,
        doc=None,
        parameters=(Field("gain", "Real"),),
        ports=(
            PortGroup(
                name="u",
                definition="Signal",
                direction="in",
                causality="input",
                fields=port_fields,
                doc=None,
            ),
            PortGroup(
                name="y",
                definition="Signal",
                direction="out",
                causality="output",
                fields=port_fields,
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


def _reduction(component: Component) -> Reduction:
    return Reduction(
        component=component,
        identity=ExportIdentity("Root"),
        package="Demo",
        experiment=Experiment(start_time=0.0, stop_time=1.0, step_size=0.1),
    )


def _check_with_omc(
    tmp_path: Path, top: Path, models: list[str]
) -> None:
    """Load ``top`` and check every fully qualified model; assert success."""
    omc = shutil.which("omc")
    if omc is None:
        pytest.skip("omc is not available; cannot load and check the package")

    script = tmp_path / "check.mos"
    script.write_text(
        "\n".join(
            [
                f'loadFile("{top.as_posix()}");',
                "getErrorString();",
                *(
                    f"checkModel({model});\ngetErrorString();"
                    for model in models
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

    assert result.returncode == 0, result.stdout + result.stderr
    assert "Error:" not in result.stdout, result.stdout
    for model in models:
        assert f"Check of {model} completed successfully." in result.stdout


def test_default_package_loads_and_checks_with_omc(tmp_path: Path) -> None:
    """Drift caught: the default layout stops loading or checking in omc."""
    generate_modelica(_reduction(_component()), tmp_path)

    _check_with_omc(
        tmp_path,
        tmp_path / "GeneratedInterfaces" / "package.mo",
        [
            "GeneratedInterfaces.Scale_Interface",
            "GeneratedInterfaces.Scale",
        ],
    )


def test_non_default_within_loads_from_the_top_of_the_hierarchy(
    tmp_path: Path,
) -> None:
    """Drift caught: a ``within`` root is written where its parent cannot resolve it."""
    generate_modelica(_reduction(_component()), tmp_path, within="A.B")

    top = tmp_path / "A" / "package.mo"
    root = tmp_path / "A" / "B" / "GeneratedInterfaces"

    assert top.is_file()
    assert (tmp_path / "A" / "B" / "package.mo").is_file()
    assert (root / "package.mo").read_text(encoding="utf-8").splitlines()[0] == (
        "within A.B;"
    )
    assert (root / "Scale.mo").read_text(encoding="utf-8").splitlines()[0] == (
        "within A.B.GeneratedInterfaces;"
    )

    _check_with_omc(
        tmp_path,
        top,
        [
            "A.B.GeneratedInterfaces.Scale_Interface",
            "A.B.GeneratedInterfaces.Scale",
        ],
    )


def _conflicting_component() -> Component:
    """One component whose two ports reuse a definition with different fields."""
    return Component(
        name="Conflict",
        doc=None,
        parameters=(),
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
                fields=(
                    Field("value", "Real"),
                    Field("extra", "Integer"),
                ),
                doc=None,
            ),
        ),
        variables=(),
    )


def test_conflicting_port_definitions_raise_value_error(
    tmp_path: Path,
) -> None:
    """Drift caught: one definition is emitted with two disagreeing field sets."""
    with pytest.raises(ValueError, match="Signal"):
        generate_modelica(_reduction(_conflicting_component()), tmp_path)

    assert not list(tmp_path.iterdir())


def test_conflicting_port_definitions_raise_even_under_python_o(
    tmp_path: Path,
) -> None:
    """Drift caught: the refusal vanishes when assertions are disabled."""
    script = tmp_path / "conflict_under_o.py"
    script.write_text(
        "\n".join(
            [
                "from pathlib import Path",
                "import sys",
                "from pyfmi_interfaces import generate_modelica",
                "from pyfmi_interfaces.core.model import (",
                "    Component, Experiment, ExportIdentity, Field, PortGroup,",
                "    Reduction,",
                ")",
                "",
                "component = Component(",
                "    name='Conflict', doc=None, parameters=(),",
                "    ports=(",
                "        PortGroup('u', 'Signal', 'in', 'input',",
                "                 (Field('value', 'Real'),), None),",
                "        PortGroup('y', 'Signal', 'out', 'output',",
                "                 (Field('value', 'Real'),",
                "                  Field('extra', 'Integer')), None),",
                "    ),",
                "    variables=(),",
                ")",
                "reduction = Reduction(",
                "    component=component,",
                "    identity=ExportIdentity('Root'),",
                "    package='Demo',",
                "    experiment=Experiment(0.0, 1.0, 0.1),",
                ")",
                "try:",
                "    generate_modelica(reduction, Path(sys.argv[1]))",
                "except ValueError as error:",
                "    print(f'ValueError: {error}')",
                "else:",
                "    raise SystemExit('ValueError was not raised')",
                "",
            ]
        ),
        encoding="utf-8",
    )

    env = os.environ.copy()
    source_root = Path(__file__).resolve().parents[1] / "src"
    env["PYTHONPATH"] = os.pathsep.join(
        filter(None, (str(source_root), env.get("PYTHONPATH")))
    )
    result = subprocess.run(
        [sys.executable, "-O", str(script), str(tmp_path / "out")],
        capture_output=True,
        text=True,
        check=False,
        env=env,
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert "ValueError: port definition 'Signal' disagrees" in result.stdout


def test_array_fields_keep_their_multiplicity(tmp_path: Path) -> None:
    """Drift caught: a fixed array is flattened into scalars in the package."""
    component = Component(
        name="Vector",
        doc=None,
        parameters=(Field("gains", "Real", array=2),),
        ports=(
            PortGroup(
                name="u",
                definition="SignalArray",
                direction="in",
                causality="input",
                fields=(
                    Field("samples", "Real", array=3),
                    Field("names", "String", array=2),
                ),
                doc=None,
            ),
        ),
        variables=(
            Variable(
                name="gains[0]",
                type_name="Real",
                causality="parameter",
                variability="fixed",
                value_reference=0,
                index=1,
                description=None,
                member="gains[0]",
                start=1.0,
                start_text="1.0",
            ),
            Variable(
                name="gains[1]",
                type_name="Real",
                causality="parameter",
                variability="fixed",
                value_reference=1,
                index=2,
                description=None,
                member="gains[1]",
                start=2.0,
                start_text="2.0",
            ),
        ),
    )

    generate_modelica(_reduction(component), tmp_path)
    root = tmp_path / "GeneratedInterfaces"

    connectors = (root / "GeneratedInterfaces.mo").read_text(encoding="utf-8")
    assert "Real samples[3];" in connectors
    assert "String names[2];" in connectors
    assert "samples[0]" not in connectors
    assert "names[0]" not in connectors

    interface = (root / "Vector_Interface.mo").read_text(encoding="utf-8")
    assert "parameter Real gains[2] = {1.0, 2.0};" in interface
    assert "input GeneratedInterfaces.SignalArray u;" in interface


def _enumeration_component() -> Component:
    """One component carrying an FMI enumeration and a start value."""
    return Component(
        name="ModeHost",
        doc=None,
        parameters=(Field("mode", "Enumeration", declared_type="Mode"),),
        ports=(
            PortGroup(
                name="u",
                definition="ModeSignal",
                direction="in",
                causality="input",
                fields=(Field("mode", "Enumeration", declared_type="Mode"),),
                doc=None,
            ),
        ),
        variables=(
            Variable(
                name="mode",
                type_name="Enumeration",
                causality="parameter",
                variability="fixed",
                description=None,
                member="mode",
                start=1,
                start_text=format_start("Enumeration", 1),
                declared_type="Mode",
            ),
            Variable(
                name="u.mode",
                type_name="Enumeration",
                causality="input",
                variability="discrete",
                description=None,
                member="u.mode",
                start=0,
                start_text=format_start("Enumeration", 0),
                declared_type="Mode",
            ),
        ),
        enumerations=(
            Enumeration(name="Mode", items=(("Off", 0), ("On", 1))),
        ),
    )


def test_enumeration_types_and_typed_fields_are_emitted(tmp_path: Path) -> None:
    """Drift caught: an enum variable loses its declared Modelica type."""
    generate_modelica(_reduction(_enumeration_component()), tmp_path)
    root = tmp_path / "GeneratedInterfaces"

    generated = (root / "GeneratedInterfaces.mo").read_text(encoding="utf-8")
    assert "type Mode = enumeration(Off, On);" in generated
    assert "Mode mode;" in generated
    assert "0," not in generated
    assert "1)" not in generated

    interface = (root / "ModeHost_Interface.mo").read_text(encoding="utf-8")
    assert (
        "parameter GeneratedInterfaces.Mode mode = "
        "GeneratedInterfaces.Mode.On;"
    ) in interface

    _check_with_omc(
        tmp_path,
        root / "package.mo",
        [
            "GeneratedInterfaces.ModeHost_Interface",
            "GeneratedInterfaces.ModeHost",
        ],
    )


def test_unit_and_display_unit_modifiers_are_emitted(tmp_path: Path) -> None:
    """Drift caught: authored units vanish from connectors or parameters."""
    component = Component(
        name="Thermal",
        doc=None,
        parameters=(
            Field("temperature", "Real", unit="K", display_unit="degC"),
        ),
        ports=(
            PortGroup(
                name="u",
                definition="HeatSignal",
                direction="in",
                causality="input",
                fields=(
                    Field("temperature", "Real", unit="K", display_unit="degC"),
                ),
                doc=None,
            ),
        ),
        variables=(
            Variable(
                name="temperature",
                type_name="Real",
                causality="parameter",
                variability="fixed",
                description=None,
                member="temperature",
                start=273.15,
                start_text=format_start("Real", 273.15),
                unit="K",
                display_unit="degC",
            ),
            Variable(
                name="u.temperature",
                type_name="Real",
                causality="input",
                variability=None,
                description=None,
                member="u.temperature",
                start=0.0,
                start_text=format_start("Real", 0.0),
                unit="K",
                display_unit="degC",
            ),
        ),
    )

    generate_modelica(_reduction(component), tmp_path)
    root = tmp_path / "GeneratedInterfaces"

    generated = (root / "GeneratedInterfaces.mo").read_text(encoding="utf-8")
    assert (
        'Real temperature(unit="K", displayUnit="degC");' in generated
    )

    interface = (root / "Thermal_Interface.mo").read_text(encoding="utf-8")
    assert (
        'parameter Real temperature(unit="K", displayUnit="degC") = 273.15;'
        in interface
    )


def test_absent_units_and_enumerations_keep_the_previous_output(
    tmp_path: Path,
) -> None:
    """Drift caught: an empty attribute set adds stray modifiers or types."""
    generate_modelica(_reduction(_component()), tmp_path)
    root = tmp_path / "GeneratedInterfaces"

    generated = (root / "GeneratedInterfaces.mo").read_text(encoding="utf-8")
    assert "type " not in generated
    assert "connector " not in generated
    assert "Real value;" not in generated
    interface = (root / "Scale_Interface.mo").read_text(encoding="utf-8")
    assert "parameter Real gain = 2.0;" in interface
    assert "parameter Real gain(" not in interface
    assert "input Real u;" in interface
    assert "output Real y;" in interface
    assert "input Real u(" not in interface


def test_flat_and_structured_ports_coexist(tmp_path: Path) -> None:
    """Drift caught: flattening one port drops or keeps the wrong declarations."""
    component = Component(
        name="Mixed",
        doc=None,
        parameters=(),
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
                definition="Payload",
                direction="out",
                causality="output",
                fields=(
                    Field("level", "Real"),
                    Field("enabled", "Boolean"),
                ),
                doc=None,
            ),
        ),
        variables=(),
    )

    generate_modelica(_reduction(component), tmp_path)
    root = tmp_path / "GeneratedInterfaces"

    interface = (root / "Mixed_Interface.mo").read_text(encoding="utf-8")
    assert "input Real u;" in interface
    assert "output GeneratedInterfaces.Payload y;" in interface

    generated = (root / "GeneratedInterfaces.mo").read_text(encoding="utf-8")
    assert "connector Payload" in generated
    assert "Real level;" in generated
    assert "Boolean enabled;" in generated
    assert "connector Signal" not in generated
