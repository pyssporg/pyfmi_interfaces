"""Unit: the reduction model resolves value references, indices, and definitions.

These are the object-level tests for ``core.model``. They drive the
caller-built model directly, so a fault in the numbering rule, the convenience
builders, or the definition validation is caught before any representation is
written.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from pyfmi_interfaces.core.model import (
    Component,
    Enumeration,
    ExportIdentity,
    Field,
    PortGroup,
    Reduction,
    UnitDefinition,
    Variable,
    check_unique,
    parameter_variables,
    port_variables,
    resolve,
)

pytestmark = pytest.mark.unit


def _component(
    variables: tuple[Variable, ...] = (),
    *,
    parameters: tuple[Field, ...] = (),
    ports: tuple[PortGroup, ...] = (),
    enumerations: tuple[Enumeration, ...] = (),
    unit_definitions: tuple[UnitDefinition, ...] = (),
) -> Component:
    return Component(
        name="Scale",
        doc=None,
        parameters=parameters,
        ports=ports,
        variables=variables,
        enumerations=enumerations,
        unit_definitions=unit_definitions,
    )


def _reduction(component: Component) -> Reduction:
    return Reduction(
        component=component,
        identity=ExportIdentity("Scale"),
        package="Demo",
    )


def _variable(
    name: str,
    *,
    value_reference: int | None = None,
    index: int | None = None,
    type_name: str = "Real",
    causality: str = "parameter",
    variability: str | None = "fixed",
    declared_type: str | None = None,
) -> Variable:
    return Variable(
        name=name,
        type_name=type_name,
        causality=causality,
        variability=variability,
        value_reference=value_reference,
        index=index,
        member=name,
        declared_type=declared_type,
    )


def test_resolve_keeps_explicit_references_and_fills_the_gaps_in_order() -> None:
    """Drift caught: a supplied reference is renumbered or a gap is skipped."""
    reduction = _reduction(
        _component(
            (
                _variable("a", value_reference=5),
                _variable("b"),
                _variable("c", value_reference=0, index=99),
                _variable("d"),
            )
        )
    )

    resolved = resolve(reduction).component

    assert [v.value_reference for v in resolved.variables] == [5, 1, 0, 2]
    assert [v.index for v in resolved.variables] == [1, 2, 3, 4]


def test_resolve_is_idempotent() -> None:
    """Drift caught: a second resolve shifts the numbering."""
    reduction = _reduction(
        _component((_variable("a"), _variable("b", value_reference=7)))
    )

    once = resolve(reduction)

    assert resolve(once) == once


def test_appending_a_variable_keeps_existing_value_references() -> None:
    """Drift caught: an append renumbers the already-exported variables."""
    component = _component((_variable("a"), _variable("b")))
    before = resolve(_reduction(component)).component

    after = resolve(
        replace(_reduction(before), component=before.with_variable(_variable("c")))
    ).component

    assert [v.name for v in after.variables] == ["a", "b", "c"]
    assert [v.value_reference for v in after.variables] == [0, 1, 2]
    assert [v.index for v in after.variables] == [1, 2, 3]


def test_duplicate_explicit_value_reference_is_still_refused() -> None:
    """Drift caught: resolve silently renumbers a caller's duplicate."""
    reduction = _reduction(
        _component(
            (
                _variable("a", value_reference=3),
                _variable("b", value_reference=3),
            )
        )
    )

    with pytest.raises(ValueError, match="duplicate value_reference 3"):
        check_unique(resolve(reduction))


@pytest.mark.parametrize(
    ("component", "message"),
    [
        (
            _component(
                (_variable("mode", type_name="Enumeration"),),
                enumerations=(Enumeration("Mode", (("Off", 0),)),),
            ),
            "needs declared_type",
        ),
        (
            _component(
                (
                    _variable(
                        "mode",
                        type_name="Enumeration",
                        declared_type="Missing",
                    ),
                ),
                enumerations=(Enumeration("Mode", (("Off", 0),)),),
            ),
            "references unknown enumeration 'Missing'",
        ),
        (
            _component(
                enumerations=(Enumeration("Mode", ()),),
            ),
            "needs at least one item",
        ),
        (
            _component(
                enumerations=(
                    Enumeration("Mode", (("Off", 0), ("Off", 1))),
                ),
            ),
            "duplicate item 'Off'",
        ),
        (
            _component(
                enumerations=(
                    Enumeration("Mode", (("Off", 0), ("On", 0))),
                ),
            ),
            "duplicate value 0",
        ),
    ],
    ids=[
        "missing-declared-type",
        "unknown-enumeration",
        "empty-items",
        "duplicate-item-name",
        "duplicate-item-value",
    ],
)
def test_resolve_refuses_invalid_enumeration_definitions(
    component: Component, message: str
) -> None:
    """Drift caught: an enum is emitted without a usable definition."""
    with pytest.raises(ValueError, match=message):
        resolve(_reduction(component))


def test_resolve_refuses_a_duplicate_unit_definition() -> None:
    """Drift caught: two UnitDefinitions with one name reach the XML."""
    component = _component(
        unit_definitions=(
            UnitDefinition("K", (("K", "1"),)),
            UnitDefinition("K", (("K", "1"),)),
        )
    )

    with pytest.raises(ValueError, match="duplicate unit definition 'K'"):
        resolve(_reduction(component))


def test_with_parameter_appends_the_field_and_its_expanded_variables() -> None:
    """Drift caught: the field list and the variable list disagree."""
    field = Field(
        "gains",
        "Real",
        array=2,
        base_index=1,
        unit="m",
        display_unit="cm",
    )

    component = _component().with_parameter(field, start=(1.5, 2.5))
    variables = component.variables

    assert component.parameters == (field,)
    assert [v.name for v in variables] == ["gains[1]", "gains[2]"]
    assert [v.member for v in variables] == ["gains[0]", "gains[1]"]
    assert [v.start for v in variables] == [1.5, 2.5]
    assert [v.start_text for v in variables] == ["1.5", "2.5"]
    assert all(v.causality == "parameter" for v in variables)
    assert all(v.variability == "fixed" for v in variables)
    assert all(v.unit == "m" for v in variables)
    assert all(v.display_unit == "cm" for v in variables)


def test_with_parameter_repeats_a_scalar_start_over_every_element() -> None:
    """Drift caught: one authored start applies to only the first element."""
    field = Field("counts", "Integer", array=2, base_index=1, unit="1")

    component = _component().with_parameter(field, start=3)

    assert [v.name for v in component.variables] == ["counts[1]", "counts[2]"]
    assert [v.member for v in component.variables] == [
        "counts[0]",
        "counts[1]",
    ]
    assert [v.start_text for v in component.variables] == ["3", "3"]


def test_array_parameter_expansion_honours_base_index() -> None:
    """Drift caught: the FMI suffix and the C member index move together."""
    field = Field("samples", "Real", array=2, base_index=1)

    variables = parameter_variables(field)

    assert [v.name for v in variables] == ["samples[1]", "samples[2]"]
    assert [v.member for v in variables] == ["samples[0]", "samples[1]"]


def test_with_port_derives_input_and_output_variables() -> None:
    """Drift caught: an input loses its neutral start or an output gains one."""
    input_port = PortGroup(
        name="u",
        definition="Signal",
        direction="in",
        causality="input",
        fields=(Field("value", "Real"),),
        doc=None,
    )
    output_port = PortGroup(
        name="y",
        definition="Signal",
        direction="out",
        causality="output",
        fields=(Field("value", "Real"),),
        doc=None,
    )

    component = _component().with_port(input_port).with_port(output_port)
    incoming, outgoing = component.variables

    assert component.ports == (input_port, output_port)
    assert (incoming.name, incoming.member) == ("u", "u.value")
    assert incoming.causality == "input"
    assert (incoming.start, incoming.start_text) == (0.0, "0.0")
    assert (outgoing.name, outgoing.member) == ("y", "y.value")
    assert outgoing.causality == "output"
    assert (outgoing.start, outgoing.start_text) == (None, None)


def test_with_port_expands_named_fields_into_member_paths() -> None:
    """Drift caught: a multi-field port loses its dotted member names."""
    port = PortGroup(
        name="u",
        definition="Payload",
        direction="in",
        causality="input",
        fields=(
            Field("level", "Real"),
            Field("samples", "Real", array=2, base_index=1),
        ),
        doc=None,
    )

    component = _component().with_port(port)

    assert [v.name for v in component.variables] == [
        "u.level",
        "u.samples[1]",
        "u.samples[2]",
    ]
    assert [v.member for v in component.variables] == [
        "u.level",
        "u.samples[0]",
        "u.samples[1]",
    ]


def test_without_variable_removes_one_name_and_refuses_a_missing_name() -> None:
    """Drift caught: a removal silently drops every variable."""
    component = _component((_variable("a"), _variable("b")))

    trimmed = component.without_variable("a")

    assert [v.name for v in trimmed.variables] == ["b"]
    with pytest.raises(ValueError, match="No variable named 'missing'"):
        component.without_variable("missing")


def test_port_variables_honour_per_member_causality_and_description() -> None:
    """Drift caught: a mixed port collapses every member to one causality."""
    port = PortGroup(
        name="sig",
        definition="Mixed",
        direction=None,
        causality="input",
        fields=(Field("in1", "Real"), Field("out1", "Real")),
        doc="port doc",
        member_causalities=("input", "output"),
        member_descriptions=("in doc", "out doc"),
    )

    variables = port_variables(port)

    assert [
        (v.name, v.causality, v.description, v.start) for v in variables
    ] == [
        ("sig.in1", "input", "in doc", 0.0),
        ("sig.out1", "output", "out doc", None),
    ]


def test_flat_port_rule_is_whole_port_not_per_member() -> None:
    """Drift caught: a multi-field port names one member after the port."""
    port = PortGroup(
        name="u",
        definition="Signal",
        direction="in",
        causality="input",
        fields=(Field("value", "Real"), Field("extra", "Real")),
        doc=None,
    )

    variables = port_variables(port)

    assert [v.name for v in variables] == ["u.value", "u.extra"]
