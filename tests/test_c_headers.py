"""C headers: dual C/C++ String storage and C-visible writability metadata."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from pyfmi_interfaces import generate_c_headers
from pyfmi_interfaces.core.model import (
    Component,
    ExportIdentity,
    Field,
    PortGroup,
    Reduction,
    Variable,
)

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
                start_text='""',
            ),
        ),
    )
    return Reduction(
        components=(component,),
        identity=ExportIdentity("Root", False),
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
        components=(component,),
        identity=ExportIdentity("Root", False),
        package="Demo",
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

    generate_c_headers(_mixed_reduction(), tmp_path)

    language = "c" if compiler == "gcc" else "c++"
    for name in ("Demo_InterfaceCommon.h", "Demo_Echo.h"):
        result = subprocess.run(
            [
                compiler,
                f"-std={standard}",
                "-x",
                language,
                "-fsyntax-only",
                "-I",
                str(tmp_path),
                str(tmp_path / name),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, f"{name}:\n{result.stderr}"
