"""The typed static model interface view of a reduction.

The view is built directly from the caller's
:class:`~pyfmi_interfaces.core.Reduction` into the immutable
:mod:`pyfmi_interfaces.model_interface` types; nothing here parses an FMU or
reads the runtime interface. :func:`build_model_interface` produces the typed
view, :func:`render_interface_json` serializes its canonical mapping
deterministically, and :func:`check_unique` refuses a reduction whose
component-qualified keys would be ambiguous.

Every authored value is converted to JSON, never stringified: ``bytes``,
non-finite floats, dictionaries with non-string keys, and custom objects are
refused with a ``TypeError`` that names the owner.
"""

from __future__ import annotations

import json
import math
from typing import Any

from pyfmi_interfaces.core import (
    FMI_VERSION,
    Component,
    Field,
    PortGroup,
    Reduction,
    Variable,
    resolve_guid,
)
from pyfmi_interfaces.model_interface import (
    InterfaceAttribute,
    InterfaceComponent,
    InterfaceExperiment,
    InterfaceField,
    InterfaceIdentity,
    InterfacePort,
    InterfaceVariable,
    ModelInterface,
)

#: Format tag carried by every emitted interface document.
FORMAT = "pyfmi_interfaces.model-interface"

#: Version of the interface document schema.
FORMAT_VERSION = 2


def _json_value(value: object, owner: str) -> Any:
    """Convert one authored value to JSON data, or refuse it by owner name."""
    if value is None or isinstance(value, (bool, int, str)):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise TypeError(f"{owner} must be a finite float; got {value!r}")
        return value
    if isinstance(value, bytes):
        raise TypeError(f"{owner} must not be bytes; got {value!r}")
    if isinstance(value, (list, tuple)):
        return [
            _json_value(item, f"{owner}[{index}]")
            for index, item in enumerate(value)
        ]
    if isinstance(value, dict):
        converted: dict[str, Any] = {}
        for key, item in value.items():
            if not isinstance(key, str):
                raise TypeError(
                    f"{owner} must have string keys; got {key!r} "
                    f"({type(key).__name__})"
                )
            converted[key] = _json_value(item, f"{owner}[{key!r}]")
        return converted
    raise TypeError(
        f"{owner} must be None, bool, int, finite float, str, list, tuple, "
        f"or a string-keyed dict; got {type(value).__name__}"
    )


def _attributes(
    attributes: tuple[tuple[str, object], ...], owner: str
) -> tuple[InterfaceAttribute, ...]:
    """One typed attribute per authored ``(name, value)`` pair, in order."""
    return tuple(
        InterfaceAttribute(
            name=name,
            value=_json_value(value, f"{owner}.{name}"),
        )
        for name, value in attributes
    )


def _fields(fields: tuple[Field, ...]) -> tuple[InterfaceField, ...]:
    return tuple(
        InterfaceField(
            name=field.name,
            type_name=field.type_name,
            array=field.array,
            base_index=field.base_index,
        )
        for field in fields
    )


def _port(component: str, port: PortGroup) -> InterfacePort:
    return InterfacePort(
        name=port.name,
        definition=port.definition,
        direction=port.direction,
        causality=port.causality,
        doc=port.doc,
        attributes=_attributes(port.attributes, f"{component}.{port.name}"),
        fields=_fields(port.fields),
    )


def _variable(component: str, variable: Variable) -> InterfaceVariable:
    return InterfaceVariable(
        component=component,
        name=variable.name,
        value_reference=variable.value_reference,
        data_type=variable.type_name,
        causality=variable.causality,
        variability=variable.variability,
        start=_json_value(
            variable.start, f"{component}.{variable.name}.start"
        ),
        start_text=variable.start_text,
        unit=variable.unit,
        description=variable.description,
        index=variable.index,
        member=variable.member,
        initial=variable.initial,
    )


def _component(reduction: Reduction, component: Component) -> InterfaceComponent:
    name = component.name
    return InterfaceComponent(
        name=name,
        model_name=reduction.identity.model_name(name),
        guid=resolve_guid(reduction.identity, name),
        doc=component.doc,
        parameters=_fields(component.parameters),
        ports=tuple(_port(name, port) for port in component.ports),
        variables=tuple(
            _variable(name, variable) for variable in component.variables
        ),
        attributes=_attributes(component.attributes, name),
        capabilities=tuple(
            InterfaceAttribute(
                name=key,
                value=_json_value(value, f"{name}.capabilities.{key}"),
            )
            for key, value in component.capabilities
        ),
        initial_unknowns=component.initial_unknowns,
    )


def _experiment(reduction: Reduction) -> InterfaceExperiment | None:
    experiment = reduction.experiment
    if experiment is None:
        return None
    return InterfaceExperiment(
        start_time=_json_value(
            experiment.start_time, "Experiment.start_time"
        ),
        stop_time=_json_value(experiment.stop_time, "Experiment.stop_time"),
        tolerance=_json_value(experiment.tolerance, "Experiment.tolerance"),
        step_size=_json_value(experiment.step_size, "Experiment.step_size"),
    )


def check_unique(reduction: Reduction) -> None:
    """Refuse a reduction whose component-qualified keys are ambiguous.

    The index keys on ``(component, variable name)`` and
    ``(component, value_reference)``; a duplicate component name would also make
    the component itself ambiguous. Every ambiguity is a ``ValueError`` naming
    the offender, raised before anything is written.
    """
    seen_components: set[str] = set()
    for component in reduction.components:
        if component.name in seen_components:
            raise ValueError(
                f"duplicate component name {component.name!r}: component names "
                "must be unique across the reduction"
            )
        seen_components.add(component.name)

        names: set[str] = set()
        for variable in component.variables:
            if variable.name in names:
                raise ValueError(
                    f"duplicate variable name {variable.name!r} in component "
                    f"{component.name!r}: variable names must be unique within "
                    "a component"
                )
            names.add(variable.name)

        references: set[int] = set()
        for variable in component.variables:
            if variable.value_reference in references:
                raise ValueError(
                    f"duplicate value_reference {variable.value_reference!r} "
                    f"in component {component.name!r}: value references must be "
                    "unique within a component"
                )
            references.add(variable.value_reference)


def build_model_interface(reduction: Reduction) -> ModelInterface:
    """Build the typed model interface view of ``reduction``.

    Uniqueness is checked first, so an ambiguous reduction is a ``ValueError``;
    every authored value is then converted or refused with a ``TypeError``.
    Field order matches the documented schema exactly.
    """
    check_unique(reduction)
    return ModelInterface(
        format=FORMAT,
        format_version=FORMAT_VERSION,
        name=reduction.package,
        fmi_version=FMI_VERSION,
        root=reduction.root,
        identity=InterfaceIdentity(
            system=reduction.identity.system,
            direct=reduction.identity.direct,
            guid=reduction.identity.guid,
        ),
        experiment=_experiment(reduction),
        attributes=_attributes(reduction.attributes, "Reduction"),
        generation_tool=reduction.generation_tool,
        components=tuple(
            _component(reduction, component)
            for component in reduction.components
        ),
    )


def render_interface_json(interface: ModelInterface) -> str:
    """Return the deterministic JSON text of one typed model interface."""
    return (
        json.dumps(
            interface.to_dict(),
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
            sort_keys=False,
        )
        + "\n"
    )


__all__ = [
    "FORMAT",
    "FORMAT_VERSION",
    "build_model_interface",
    "check_unique",
    "render_interface_json",
]
