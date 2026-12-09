"""C headers: dual C/C++ String storage and C-visible writability metadata."""

from __future__ import annotations

import shutil
import subprocess
from dataclasses import replace
from pathlib import Path

import pytest

from pyfmi_interfaces import generate_c_headers
from pyfmi_interfaces.core import model_guid
from pyfmi_interfaces.core.model import (
    Component,
    Enumeration,
    ExportIdentity,
    Field,
    PortGroup,
    Reduction,
    UnitDefinition,
    Variable,
)
from pyfmi_interfaces.core.spelling import format_start

pytestmark = pytest.mark.component


def _string_reduction() -> Reduction:
    component = Component(
        name="Echo",
        doc=None,
        parameters=(),
        ports=(
            PortGroup(
                name="u",
                definition="Text",
                direction="in",
                causality="input",
                fields=(Field("note", "String"),),
                doc=None,
            ),
        ),
        variables=(
            Variable(
                name="u",
                type_name="String",
                causality="input",
                variability=None,
                value_reference=0,
                index=1,
                description=None,
                member="u.note",
                start="",
                start_text=format_start("String", ""),
            ),
        ),
    )
    return Reduction(
        component=component,
        identity=ExportIdentity("Demo.Echo"),
        package="Demo",
    )


def _mixed_reduction() -> Reduction:
    """Every primitive, scalar and fixed array, plus a keyword-named field."""
    fields = (
        Field("level", "Real"),
        Field("count", "Integer"),
        Field("enabled", "Boolean"),
        Field("auto", "String"),
        Field("samples", "Real", array=2),
        Field("names", "String", array=2),
    )
    variables: list[Variable] = []
    reference = 0
    for field in fields:
        suffixes = (
            [""]
            if field.array is None
            else [f"[{position}]" for position in range(field.array)]
        )
        for suffix in suffixes:
            variables.append(
                Variable(
                    name=f"{field.name}{suffix}",
                    type_name=field.type_name,
                    causality="input",
                    variability=None,
                    value_reference=reference,
                    index=len(variables) + 1,
                    description=None,
                    member=f"u.{field.name}{suffix}",
                )
            )
            reference += 1
    component = Component(
        name="Echo",
        doc=None,
        parameters=(),
        ports=(
            PortGroup(
                name="u",
                definition="Payload",
                direction="in",
                causality="input",
                fields=fields,
                doc=None,
            ),
        ),
        variables=tuple(variables),
    )
    return Reduction(
        component=component,
        identity=ExportIdentity("Demo.Echo"),
        package="Demo",
    )


def _enumeration_reduction() -> Reduction:
    """An enum parameter, a unit-bearing input, and authored definitions."""
    component = Component(
        name="Echo",
        doc=None,
        parameters=(Field("mode", "Enumeration", declared_type="Mode"),),
        ports=(
            PortGroup(
                name="u",
                definition="Command",
                direction="in",
                causality="input",
                fields=(
                    Field("level", "Real", unit="m", display_unit="cm"),
                ),
                doc=None,
            ),
        ),
        variables=(
            Variable(
                name="mode",
                type_name="Enumeration",
                causality="parameter",
                variability="fixed",
                value_reference=0,
                index=1,
                description=None,
                member="mode",
                start=1,
                start_text="1",
                declared_type="Mode",
            ),
            Variable(
                name="u.level",
                type_name="Real",
                causality="input",
                variability=None,
                value_reference=1,
                index=2,
                description=None,
                member="u.level",
                start=0.0,
                start_text=format_start("Real", 0.0),
                unit="m",
                display_unit="cm",
            ),
        ),
        enumerations=(
            Enumeration(
                "Mode",
                (("Off", 0), ("On", 1), ("Auto", 7)),
            ),
        ),
        unit_definitions=(UnitDefinition("m", (("meter", "1"),)),),
    )
    return Reduction(
        component=component,
        identity=ExportIdentity("Demo.Echo"),
        package="Demo",
    )


def test_enumeration_items_are_namespaced_c_constants(tmp_path: Path) -> None:
    """Drift caught: enum items or their authored values are dropped."""
    generate_c_headers(_enumeration_reduction(), tmp_path)

    common = (tmp_path / "Demo_InterfaceCommon.h").read_text(encoding="utf-8")
    component = (tmp_path / "Demo_Echo.h").read_text(encoding="utf-8")

    assert "DEMO_DATA_ENUMERATION = 5," in common
    assert "typedef enum Demo_Echo_Mode {" in component
    assert "DEMO_ECHO_MODE_OFF = 0," in component
    assert "DEMO_ECHO_MODE_ON = 1," in component
    assert "DEMO_ECHO_MODE_AUTO = 7," in component
    assert "DEMO_ECHO_VR_MODE = 0," in component
    assert (
        "{DEMO_ECHO_VR_MODE, DEMO_DATA_ENUMERATION, true, \"\", \"\"},"
        in component
    )


@pytest.mark.parametrize("override", [None, "01234567-89ab-cdef-0123-456789abcdef"])
def test_component_header_guid_uses_the_identity_model_name(
    tmp_path: Path, override: str | None
) -> None:
    """Drift caught: the header guid no longer matches the identity key."""
    reduction = _string_reduction()
    if override is not None:
        reduction = replace(
            reduction,
            identity=ExportIdentity("Demo.Echo", override),
        )

    generate_c_headers(reduction, tmp_path)

    component = (tmp_path / "Demo_Echo.h").read_text(encoding="utf-8")
    expected = model_guid("Demo.Echo", guid=override)
    assert f'#define DEMO_ECHO_GUID "{expected}"' in component


def test_unit_and_display_unit_are_emitted_in_vr_info(tmp_path: Path) -> None:
    """Drift caught: a supplied unit never reaches the C table."""
    generate_c_headers(_enumeration_reduction(), tmp_path)

    component = (tmp_path / "Demo_Echo.h").read_text(encoding="utf-8")

    assert "  const char* unit;" in component
    assert "  const char* display_unit;" in component
    assert (
        '{DEMO_ECHO_VR_U_LEVEL, DEMO_DATA_REAL, true, "m", "cm"},'
        in component
    )


def test_string_port_field_uses_dual_c_and_cpp_storage(tmp_path: Path) -> None:
    """Drift caught: a String field is only C++ or only C storage."""
    generate_c_headers(_string_reduction(), tmp_path)

    common = (tmp_path / "Demo_InterfaceCommon.h").read_text(encoding="utf-8")
    component = (tmp_path / "Demo_Echo.h").read_text(encoding="utf-8")

    assert "#ifdef __cplusplus\n#include <string>\n#endif" in common
    assert (
        "#ifdef __cplusplus\n"
        "  std::string note;\n"
        "#else\n"
        "  const char* note;\n"
    ) in common
    assert "Demo_Echo_VrInfo" in component
    assert "static const Demo_Echo_VrInfo Demo_Echo_VR_INFO[]" in component
    assert "{DEMO_ECHO_VR_U_NOTE, DEMO_DATA_STRING, true}," in component


@pytest.mark.parametrize(
    ("compiler", "standard"),
    [("gcc", "c11"), ("g++", "c++17")],
)
def test_c_headers_compile_in_c_and_cpp(
    tmp_path: Path, compiler: str, standard: str
) -> None:
    """Drift caught: a generated header only compiles in one language."""
    if shutil.which(compiler) is None:
        pytest.skip(f"{compiler} is not available")

    language = "c" if compiler == "gcc" else "c++"
    for label, reduction in (
        ("mixed", _mixed_reduction()),
        ("enumeration", _enumeration_reduction()),
    ):
        directory = tmp_path / label
        generate_c_headers(reduction, directory)
        for name in ("Demo_InterfaceCommon.h", "Demo_Echo.h"):
            result = subprocess.run(
                [
                    compiler,
                    f"-std={standard}",
                    "-x",
                    language,
                    "-fsyntax-only",
                    "-I",
                    str(directory),
                    str(directory / name),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            assert result.returncode == 0, f"{label}/{name}:\n{result.stderr}"
