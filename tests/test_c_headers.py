"""C headers: a String payload field is C++ storage, not a C pointer."""

from __future__ import annotations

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


def test_string_port_field_uses_cpp_storage(tmp_path: Path) -> None:
    """Drift caught: a String port field is emitted as ``const char*``."""
    generate_c_headers(_string_reduction(), tmp_path)

    common = (tmp_path / "Demo_InterfaceCommon.h").read_text(encoding="utf-8")
    component = (tmp_path / "Demo_Echo.h").read_text(encoding="utf-8")

    assert "std::string note;" in common
    assert "const char* note" not in common
    assert "const char* note" not in component
