"""The SysML v2 view is deterministic, artifact-checked, and guarded.

The view is generated from the same hand-built ``Reduction`` every other
emitter receives. Assertions run against the written file, so a writer that
ignores :func:`render_sysml` cannot pass.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest

from pyfmi_interfaces import generate_sysml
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
from pyfmi_interfaces.sysml import render_sysml

pytestmark = pytest.mark.component

EXPECTED_DEMO = """\
package Demo {
  port def Signal {
    attribute value : Real;
  }

  part def Scale {
    attribute gain : Real = 2.0;
    in port u : Signal;
    out port y : Signal;
  }

  part def Root {
    part Scale : Scale;
  }
}
"""


def _component() -> Component:
    return Component(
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


def _reduction() -> Reduction:
    return Reduction(
        components=(_component(),),
        identity=ExportIdentity("Root", False),
        package="Demo",
        experiment=Experiment(start_time=0.0, stop_time=1.0, step_size=0.1),
        root="Root",
    )


def test_demo_view_bytes_and_written_file(tmp_path: Path) -> None:
    """Drift caught: the writer and the renderer disagree on artifact bytes."""
    reduction = _reduction()

    assert render_sysml(reduction) == EXPECTED_DEMO

    written = generate_sysml(reduction, tmp_path)

    expected_path = tmp_path / "Demo.sysml"
    assert written == [expected_path]
    assert expected_path.read_text(encoding="utf-8") == EXPECTED_DEMO


def test_one_port_definition_per_distinct_name() -> None:
    """``u`` and ``y`` share ``Signal``; the definition is emitted once."""
    text = render_sysml(_reduction())

    assert text.count("port def Signal {") == 1
    assert "in port u : Signal;" in text
    assert "out port y : Signal;" in text


def test_scalar_parameter_keeps_its_start_text() -> None:
    assert "attribute gain : Real = 2.0;" in render_sysml(_reduction())


def test_array_parameter_has_multiplicity_and_no_start() -> None:
    component = replace(_component(), parameters=(Field("p", "Real", array=3),))
    reduction = replace(_reduction(), components=(component,))

    text = render_sysml(reduction)

    assert "attribute p : Real[3];" in text
    assert "attribute p : Real[3] =" not in text


def test_direct_identity_omits_the_root_wrapper() -> None:
    reduction = replace(
        _reduction(), identity=ExportIdentity("Scale", True), root="Root"
    )

    text = render_sysml(reduction)

    assert "part def Scale {" in text
    assert "part def Root {" not in text


def test_empty_package_is_refused() -> None:
    reduction = replace(_reduction(), package="")

    with pytest.raises(ValueError, match="Reduction.package"):
        render_sysml(reduction)


def test_duplicate_component_name_is_refused() -> None:
    reduction = replace(
        _reduction(), components=(_component(), _component())
    )

    with pytest.raises(ValueError, match="duplicate component name 'Scale'"):
        render_sysml(reduction)


def test_one_definition_with_differing_fields_is_refused() -> None:
    component = replace(
        _component(),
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
                name="z",
                definition="Signal",
                direction="out",
                causality="output",
                fields=(Field("other", "Real"),),
                doc=None,
            ),
        ),
    )
    reduction = replace(_reduction(), components=(component,))

    with pytest.raises(ValueError, match="port definition 'Signal'"):
        render_sysml(reduction)


def test_two_runs_are_byte_identical(tmp_path: Path) -> None:
    reduction = _reduction()
    first = tmp_path / "first"
    second = tmp_path / "second"

    assert render_sysml(reduction) == render_sysml(reduction)
    generate_sysml(reduction, first)
    generate_sysml(reduction, second)

    assert (first / "Demo.sysml").read_bytes() == (
        second / "Demo.sysml"
    ).read_bytes()


def _metadata_component() -> Component:
    return Component(
        name="Scale",
        doc=None,
        parameters=(
            Field("gain", "Real"),
            Field("setting", "Enumeration", declared_type="Mode"),
        ),
        ports=(
            PortGroup(
                name="u",
                definition="Signal",
                direction="in",
                causality="input",
                fields=(Field("value", "Real", unit="m/s"),),
                doc=None,
            ),
            PortGroup(
                name="mode",
                definition="ModePort",
                direction="in",
                causality="input",
                fields=(Field("value", "Enumeration", declared_type="Mode"),),
                doc=None,
            ),
        ),
        variables=(
            Variable(
                name="gain",
                type_name="Real",
                causality="parameter",
                variability="fixed",
                description=None,
                member="gain",
                start=2.0,
                start_text="2.0",
                unit="K",
                display_unit="degC",
            ),
            Variable(
                name="setting",
                type_name="Enumeration",
                causality="parameter",
                variability="discrete",
                description=None,
                member="setting",
                declared_type="Mode",
            ),
            Variable(
                name="u",
                type_name="Real",
                causality="input",
                variability=None,
                description=None,
                member="u.value",
                start=0.0,
                start_text="0",
                unit="m/s",
            ),
            Variable(
                name="mode",
                type_name="Enumeration",
                causality="input",
                variability="discrete",
                description=None,
                member="mode.value",
                start=0,
                start_text="0",
                declared_type="Mode",
            ),
        ),
        enumerations=(
            Enumeration(name="Mode", items=(("Off", 0), ("On", 1))),
        ),
    )


def _metadata_reduction() -> Reduction:
    return Reduction(
        components=(_metadata_component(),),
        identity=ExportIdentity("Scale", True),
        package="Demo",
        experiment=None,
        root=None,
    )


def test_enumeration_definitions_are_emitted() -> None:
    assert (
        "  enum def Mode {\n"
        "    Off = 0;\n"
        "    On = 1;\n"
        "  }"
    ) in render_sysml(_metadata_reduction())


def test_enum_typed_members_use_the_declared_type() -> None:
    text = render_sysml(_metadata_reduction())

    assert "  port def ModePort {\n    attribute value : Mode;\n  }" in text
    assert "    attribute setting : Mode;" in text


def test_units_are_emitted_from_fields_and_variables() -> None:
    text = render_sysml(_metadata_reduction())

    assert (
        '  port def Signal {\n'
        '    attribute value : Real {\n'
        '      attribute unit = "m/s";\n'
        '    }\n'
        '  }'
    ) in text
    assert (
        "    attribute gain : Real = 2.0 {\n"
        '      attribute unit = "K";\n'
        '      attribute displayUnit = "degC";\n'
        "    }"
    ) in text


def test_enumeration_names_and_items_are_escaped() -> None:
    component = replace(
        _component(),
        parameters=(),
        ports=(),
        variables=(),
        enumerations=(
            Enumeration(name="part", items=(("in", 0), ("On", 1))),
        ),
    )
    reduction = replace(_reduction(), components=(component,))

    assert (
        "  enum def 'part' {\n"
        "    'in' = 0;\n"
        "    On = 1;\n"
        "  }"
    ) in render_sysml(reduction)


def test_sysmlpy_accepts_enum_and_unit_metadata(tmp_path: Path) -> None:
    """Drift caught: the enum or unit view is not valid SysML v2."""
    sysmlpy = pytest.importorskip(
        "sysmlpy", reason="sysmlpy parser is not installed"
    )

    path = generate_sysml(_metadata_reduction(), tmp_path)[0]

    sysmlpy.loads(path.read_text(encoding="utf-8"))


def test_pycps_sysml2_accepts_enum_and_unit_metadata(
    tmp_path: Path,
) -> None:
    """Drift caught: the enum or unit view is not valid per the pycps parser."""
    pycps_sysml2 = pytest.importorskip(
        "pycps_sysml2", reason="pycps_sysml2 parser is not installed"
    )

    path = generate_sysml(_metadata_reduction(), tmp_path)[0]

    assert pycps_sysml2.load(path) is not None


def _quoted_component() -> Component:
    return Component(
        name="A B",
        doc=None,
        parameters=(Field("label", "String"),),
        ports=(
            PortGroup(
                name="u x",
                definition="Signal Port",
                direction="in",
                causality="input",
                fields=(Field("u x", "Real"),),
                doc=None,
            ),
        ),
        variables=(
            Variable(
                name="label",
                type_name="String",
                causality="parameter",
                variability="fixed",
                value_reference=0,
                index=1,
                description=None,
                member="label",
                start="hello",
                start_text="hello",
            ),
        ),
    )


def _keyword_component() -> Component:
    return Component(
        name="part",
        doc=None,
        parameters=(),
        ports=(
            PortGroup(
                name="in",
                definition="port",
                direction="in",
                causality="input",
                fields=(Field("value", "Real"),),
                doc=None,
            ),
        ),
        variables=(),
    )


def _quoted_reduction() -> Reduction:
    return Reduction(
        components=(_quoted_component(), _keyword_component()),
        identity=ExportIdentity("A B", True),
        package="Demo-X",
        experiment=None,
        root=None,
    )


EXPECTED_QUOTED = """\
package 'Demo-X' {
  port def 'Signal Port' {
    attribute 'u x' : Real;
  }

  port def 'port' {
    attribute value : Real;
  }

  part def 'A B' {
    attribute label : String = "hello";
    in port 'u x' : 'Signal Port';
  }

  part def 'part' {
    in port 'in' : 'port';
  }
}
"""


def test_non_bare_and_keyword_names_and_string_start() -> None:
    """Names that are not bare ASCII quote with single quotes; strings quote."""
    text = render_sysml(_quoted_reduction())

    assert text == EXPECTED_QUOTED
    assert 'package "Demo-X"' not in text
    assert "part def part {" not in text
    assert "in port in : port;" not in text
    assert 'attribute label : String = "hello";' in text


def test_sysmlpy_accepts_quoted_names_and_string_start(tmp_path: Path) -> None:
    """Drift caught: the view is not valid SysML v2 per the sysmlpy parser."""
    sysmlpy = pytest.importorskip(
        "sysmlpy", reason="sysmlpy parser is not installed"
    )

    path = generate_sysml(_quoted_reduction(), tmp_path)[0]

    sysmlpy.loads(path.read_text(encoding="utf-8"))


def test_pycps_sysml2_accepts_quoted_names_and_string_start(
    tmp_path: Path,
) -> None:
    """Drift caught: the view is not valid SysML v2 per the pycps parser."""
    pycps_sysml2 = pytest.importorskip(
        "pycps_sysml2", reason="pycps_sysml2 parser is not installed"
    )

    path = generate_sysml(_quoted_reduction(), tmp_path)[0]

    assert pycps_sysml2.load(path) is not None
