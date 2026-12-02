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
