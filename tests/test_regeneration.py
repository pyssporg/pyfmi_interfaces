"""Regeneration: the generated surfaces are replaced whole, the seam survives.

The use case is CP-004: start from a generated interface, keep the implementer's
model code, and regenerate after the interface moves. These tests drive both
representation families through that lifecycle and use the real toolchains as
oracles: ``g++`` compiles the regenerated C++ runtime and model seam, and
``omc`` loads and checks the regenerated Modelica package.

Every input is a hand-built ``Reduction``. Nothing here reads a golden or sets
an update flag, so a regeneration that merged stale generated text would fail.
"""

from __future__ import annotations

import shutil
import subprocess
from dataclasses import replace
from pathlib import Path

import pytest

from pyfmi_interfaces import generate_c_runtime, generate_modelica
from pyfmi_interfaces.core.model import (
    Component,
    Experiment,
    ExportIdentity,
    Field,
    PortGroup,
    Reduction,
    Variable,
)

pytestmark = pytest.mark.contract


CPP_MARKER = "/* REGEN-CPP-SEAM-MARKER: the implementer's model body survives. */"
MODELICA_MARKER = "// REGEN-MO-SEAM-MARKER: the implementer's equation survives."
STALE_SENTINEL = "/* STALE-GENERATED-SENTINEL: must be replaced wholesale. */"


def _component(name: str) -> Component:
    """One ``Signal`` component: a gain parameter, an input ``u``, an output ``y``."""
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
                start_text="0",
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


def _changed_component(name: str) -> Component:
    """The same component after an additive interface change.

    A parameter and a new input port are appended, so the existing value
    references are stable while the generated plumbing must grow: the header
    gains two enumerators and the Modelica interface gains a parameter and a
    connector.
    """
    base = _component(name)
    return replace(
        base,
        parameters=base.parameters + (Field("offset", "Real"),),
        ports=base.ports
        + (
            PortGroup(
                name="z",
                definition="Control",
                direction="in",
                causality="input",
                fields=(Field("level", "Integer"),),
                doc=None,
            ),
        ),
        variables=base.variables
        + (
            Variable(
                name="offset",
                type_name="Real",
                causality="parameter",
                variability="fixed",
                value_reference=3,
                index=4,
                description=None,
                member="offset",
                start=0.5,
                start_text="0.5",
            ),
            Variable(
                name="z",
                type_name="Integer",
                causality="input",
                variability=None,
                value_reference=4,
                index=5,
                description=None,
                member="z.level",
                start=0,
                start_text="0",
            ),
        ),
    )


def _reduction(*components: Component) -> Reduction:
    return Reduction(
        components=components,
        identity=ExportIdentity("Root", False),
        package="Demo",
        experiment=Experiment(start_time=0.0, stop_time=1.0, step_size=0.1),
        root="Root",
    )


def _run_omc(tmp_path: Path, package_root: Path, model: str) -> str:
    """Load the generated package and check ``model``; return omc's stdout."""
    if shutil.which("omc") is None:
        pytest.skip("omc is not available; cannot load and check the package")

    script = tmp_path / "check.mos"
    script.write_text(
        "\n".join(
            [
                f'loadFile("{package_root.as_posix()}");',
                f"checkModel({model});",
                "getErrorString();",
                "",
            ]
        ),
        encoding="utf-8",
    )
    result = subprocess.run(
        ["omc", str(script)], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout


def test_cpp_model_seam_survives_regeneration_to_changed_interface(
    tmp_path: Path,
) -> None:
    """Fault caught: regeneration rewrites or breaks the implementer's C++ model."""
    output = tmp_path / "c"
    generate_c_runtime(_reduction(_component("Scale")), output)

    model_path = output / "Demo_Scale_model.cpp"
    edited = model_path.read_text(encoding="utf-8").replace(
        "  /* TODO: advance the model by communication_step_size. */",
        f"  {CPP_MARKER}\n  (void)DEMO_SCALE_VR_GAIN;",
    )
    model_path.write_text(edited, encoding="utf-8")

    before_header = (output / "Demo_Scale.h").read_text(encoding="utf-8")
    before_common = (output / "Demo_InterfaceCommon.h").read_text(encoding="utf-8")

    written = generate_c_runtime(_reduction(_changed_component("Scale")), output)

    assert model_path not in written
    assert model_path.read_text(encoding="utf-8") == edited

    after_header = (output / "Demo_Scale.h").read_text(encoding="utf-8")
    after_common = (output / "Demo_InterfaceCommon.h").read_text(encoding="utf-8")
    assert after_header != before_header
    assert after_common != before_common
    assert "DEMO_SCALE_VR_OFFSET = 3" in after_header
    assert "DEMO_SCALE_VR_Z_LEVEL = 4" in after_header
    assert "Demo_Scale_VrCount = 5" in after_header
    assert "Demo_Control" in after_common
    assert "DEMO_SCALE_VR_OFFSET" not in before_header

    if shutil.which("g++") is None:
        pytest.skip("g++ is not available; cannot compile the regenerated sources")

    for source in ("Demo_Scale_fmi.cpp", "Demo_Scale_model.cpp"):
        compiled = subprocess.run(
            [
                "g++",
                "-std=c++17",
                "-I",
                str(output),
                "-c",
                str(output / source),
                "-o",
                str(output / f"{source}.o"),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        assert compiled.returncode == 0, f"{source}: {compiled.stderr}"


def test_modelica_model_seam_survives_regeneration_to_changed_interface(
    tmp_path: Path,
) -> None:
    """Fault caught: regeneration rewrites the Modelica model or drops the change."""
    output = tmp_path / "mo"
    generate_modelica(_reduction(_component("Scale")), output)

    package = output / "GeneratedInterfaces"
    model_path = package / "Scale.mo"
    edited = model_path.read_text(encoding="utf-8").replace(
        "// TODO: implement the equations of Scale.",
        f"y.value = 2.0 * u.value;  {MODELICA_MARKER}",
    )
    model_path.write_text(edited, encoding="utf-8")

    before_interface = (package / "Scale_Interface.mo").read_text(encoding="utf-8")
    before_connectors = (package / "GeneratedInterfaces.mo").read_text(encoding="utf-8")

    written = generate_modelica(_reduction(_changed_component("Scale")), output)

    assert model_path not in written
    assert model_path.read_text(encoding="utf-8") == edited

    after_interface = (package / "Scale_Interface.mo").read_text(encoding="utf-8")
    after_connectors = (package / "GeneratedInterfaces.mo").read_text(encoding="utf-8")
    assert after_interface != before_interface
    assert after_connectors != before_connectors
    assert "parameter Real offset = 0.5;" in after_interface
    assert "input GeneratedInterfaces.Control z;" in after_interface
    assert "connector Control" in after_connectors
    assert "Integer level;" in after_connectors
    assert "Control" not in before_connectors

    stdout = _run_omc(tmp_path, package / "package.mo", "GeneratedInterfaces.Scale")
    assert "completed successfully" in stdout
    assert "Error:" not in stdout


def test_regeneration_replaces_generated_files_whole(tmp_path: Path) -> None:
    """Fault caught: regeneration merges or appends to stale generated text."""
    c_output = tmp_path / "c"
    mo_output = tmp_path / "mo"
    base = _reduction(_component("Scale"))
    generate_c_runtime(base, c_output)
    generate_modelica(base, mo_output)

    stale_c = (
        c_output / "Demo_InterfaceCommon.h",
        c_output / "Demo_Scale.h",
        c_output / "Demo_Scale_fmi.cpp",
        c_output / "Demo_Scale_hooks.h",
    )
    stale_mo = (
        mo_output / "GeneratedInterfaces" / "GeneratedInterfaces.mo",
        mo_output / "GeneratedInterfaces" / "Interfaces.mo",
        mo_output / "GeneratedInterfaces" / "Scale_Interface.mo",
        mo_output / "GeneratedInterfaces" / "package.mo",
        mo_output / "GeneratedInterfaces" / "package.order",
    )
    for path in (*stale_c, *stale_mo):
        path.write_text(
            path.read_text(encoding="utf-8") + STALE_SENTINEL + "\n",
            encoding="utf-8",
        )

    changed = _reduction(_changed_component("Scale"))
    generate_c_runtime(changed, c_output)
    generate_modelica(changed, mo_output)

    fresh_c = tmp_path / "fresh-c"
    fresh_mo = tmp_path / "fresh-mo"
    generate_c_runtime(changed, fresh_c)
    generate_modelica(changed, fresh_mo)

    for path in stale_c:
        actual = path.read_text(encoding="utf-8")
        assert STALE_SENTINEL not in actual
        assert actual == (fresh_c / path.name).read_text(encoding="utf-8")

    for path in stale_mo:
        actual = path.read_text(encoding="utf-8")
        assert STALE_SENTINEL not in actual
        assert actual == (fresh_mo / "GeneratedInterfaces" / path.name).read_text(
            encoding="utf-8"
        )


def test_removed_component_leaves_stale_artifacts(tmp_path: Path) -> None:
    """Current behaviour, a known gap: files for a removed component are kept."""
    both = _reduction(_component("Offset"), _component("Scale"))
    only_scale = _reduction(_component("Scale"))

    c_output = tmp_path / "c"
    mo_output = tmp_path / "mo"
    generate_c_runtime(both, c_output)
    generate_modelica(both, mo_output)

    generate_c_runtime(only_scale, c_output)
    generate_modelica(only_scale, mo_output)

    for name in (
        "Demo_Offset.h",
        "Demo_Offset_fmi.cpp",
        "Demo_Offset_hooks.h",
        "Demo_Offset_model.cpp",
    ):
        assert (c_output / name).is_file(), (
            f"{name} should still exist: removal is a known stale-file gap"
        )

    package = mo_output / "GeneratedInterfaces"
    for name in ("Offset.mo", "Offset_Interface.mo"):
        assert (package / name).is_file(), (
            f"{name} should still exist: removal is a known stale-file gap"
        )

    order = (package / "package.order").read_text(encoding="utf-8")
    assert "Offset" not in order
    assert "Scale" in order
