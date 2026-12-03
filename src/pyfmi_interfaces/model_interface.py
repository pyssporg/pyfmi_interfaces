"""Stable, immutable static model interface view and its runtime index.

These types are the consumer contract for a generated ``<stem>.py`` and its
canonical ``<stem>.json``. They mirror the JSON schema and import only the
standard library: importing this module must not import
:mod:`pyfmi_interfaces.core` or any artifact family.

A :class:`ModelInterface` is the model payload; a :class:`ModelIndex` is built
once from it and exposes read-only component-qualified lookups. The model is
immutable, and the index never rescans or copies the interface on access.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import TypeAlias

#: A value the canonical JSON artifact can carry.
JSONValue: TypeAlias = (
    bool
    | int
    | float
    | str
    | None
    | list["JSONValue"]
    | dict[str, "JSONValue"]
)


@dataclass(frozen=True, slots=True)
class InterfaceAttribute:
    """One ordered ``(name, value)`` pair, as the JSON object carries it."""

    name: str
    value: JSONValue

    def to_dict(self) -> dict[str, object]:
        return {"name": self.name, "value": self.value}


@dataclass(frozen=True, slots=True)
class InterfaceEnumerationItem:
    """One ``(name, value)`` item of an FMI enumeration definition."""

    name: str
    value: int

    def to_dict(self) -> dict[str, object]:
        return {"name": self.name, "value": self.value}


@dataclass(frozen=True, slots=True)
class InterfaceEnumeration:
    """One named FMI enumeration type definition."""

    name: str
    items: tuple[InterfaceEnumerationItem, ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "name": self.name,
            "items": [item.to_dict() for item in self.items],
        }


@dataclass(frozen=True, slots=True)
class InterfaceUnitBase:
    """One base-unit factor of an FMI unit definition."""

    name: str
    value: str

    def to_dict(self) -> dict[str, object]:
        return {"name": self.name, "value": self.value}


@dataclass(frozen=True, slots=True)
class InterfaceUnitDefinition:
    """One FMI unit definition: a unit name and its base-unit factors."""

    name: str
    base_unit: tuple[InterfaceUnitBase, ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "name": self.name,
            "base_unit": [item.to_dict() for item in self.base_unit],
        }


@dataclass(frozen=True, slots=True)
class InterfaceField:
    """One parameter or port payload field.

    ``unit``, ``display_unit``, and ``declared_type`` are producer-supplied
    metadata; they are omitted from the canonical JSON when absent so an older
    document without them renders the same bytes.
    """

    name: str
    type_name: str
    array: int | None
    base_index: int
    unit: str | None = None
    display_unit: str | None = None
    declared_type: str | None = None

    def to_dict(self) -> dict[str, object]:
        data: dict[str, object] = {
            "name": self.name,
            "type_name": self.type_name,
            "array": self.array,
            "base_index": self.base_index,
        }
        if self.unit is not None:
            data["unit"] = self.unit
        if self.display_unit is not None:
            data["display_unit"] = self.display_unit
        if self.declared_type is not None:
            data["declared_type"] = self.declared_type
        return data


@dataclass(frozen=True, slots=True)
class InterfacePort:
    """One port usage with its attributes and payload fields."""

    name: str
    definition: str
    direction: str | None
    causality: str
    doc: str | None
    attributes: tuple[InterfaceAttribute, ...]
    fields: tuple[InterfaceField, ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "name": self.name,
            "definition": self.definition,
            "direction": self.direction,
            "causality": self.causality,
            "doc": self.doc,
            "attributes": [item.to_dict() for item in self.attributes],
            "fields": [item.to_dict() for item in self.fields],
        }


@dataclass(frozen=True, slots=True)
class InterfaceVariable:
    """One FMI scalar variable qualified by its component name.

    ``data_type`` is the FMI primitive; the canonical JSON spells the same value
    as ``data_type``. The ``start`` annotation follows the scalar contract, while
    an array variable may carry the list of its elements at runtime.
    ``declared_type`` names the matching enumeration, and ``unit`` and
    ``display_unit`` are producer-supplied metadata. ``declared_type`` and
    ``display_unit`` are omitted from the canonical JSON when absent.
    """

    component: str
    name: str
    value_reference: int
    data_type: str
    causality: str
    variability: str | None
    start: float | int | bool | str | None
    start_text: str | None
    unit: str | None
    description: str | None
    index: int
    member: str | None
    initial: str | None
    declared_type: str | None = None
    display_unit: str | None = None

    def to_dict(self) -> dict[str, object]:
        data: dict[str, object] = {
            "name": self.name,
            "data_type": self.data_type,
            "causality": self.causality,
            "variability": self.variability,
            "value_reference": self.value_reference,
            "index": self.index,
            "description": self.description,
            "member": self.member,
            "start": self.start,
            "start_text": self.start_text,
            "unit": self.unit,
            "initial": self.initial,
        }
        if self.declared_type is not None:
            data["declared_type"] = self.declared_type
        if self.display_unit is not None:
            data["display_unit"] = self.display_unit
        return data


@dataclass(frozen=True, slots=True)
class InterfaceComponent:
    """One exported component and its complete static interface.

    ``enumerations`` and ``unit_definitions`` mirror the component's FMI type
    and unit definitions; both are omitted from the canonical JSON when empty.
    """

    name: str
    model_name: str
    guid: str
    doc: str | None
    parameters: tuple[InterfaceField, ...]
    ports: tuple[InterfacePort, ...]
    variables: tuple[InterfaceVariable, ...]
    attributes: tuple[InterfaceAttribute, ...]
    capabilities: tuple[InterfaceAttribute, ...]
    initial_unknowns: tuple[int, ...] | None
    enumerations: tuple[InterfaceEnumeration, ...] = ()
    unit_definitions: tuple[InterfaceUnitDefinition, ...] = ()

    def to_dict(self) -> dict[str, object]:
        data: dict[str, object] = {
            "name": self.name,
            "model_name": self.model_name,
            "guid": self.guid,
            "doc": self.doc,
            "parameters": [item.to_dict() for item in self.parameters],
            "ports": [item.to_dict() for item in self.ports],
            "variables": [item.to_dict() for item in self.variables],
            "attributes": [item.to_dict() for item in self.attributes],
            "capabilities": [item.to_dict() for item in self.capabilities],
            "initial_unknowns": (
                None
                if self.initial_unknowns is None
                else list(self.initial_unknowns)
            ),
        }
        if self.enumerations:
            data["enumerations"] = [
                item.to_dict() for item in self.enumerations
            ]
        if self.unit_definitions:
            data["unit_definitions"] = [
                item.to_dict() for item in self.unit_definitions
            ]
        return data


@dataclass(frozen=True, slots=True)
class InterfaceIdentity:
    """The export identity that names and hashes the components."""

    system: str
    direct: bool
    guid: str | None

    def to_dict(self) -> dict[str, object]:
        return {
            "system": self.system,
            "direct": self.direct,
            "guid": self.guid,
        }


@dataclass(frozen=True, slots=True)
class InterfaceExperiment:
    """The export unit's optional default experiment."""

    start_time: float | None
    stop_time: float | None
    tolerance: float | None
    step_size: float | None

    def to_dict(self) -> dict[str, object]:
        return {
            "start_time": self.start_time,
            "stop_time": self.stop_time,
            "tolerance": self.tolerance,
            "step_size": self.step_size,
        }


@dataclass(frozen=True, slots=True)
class ModelInterface:
    """The complete static model interface view of one reduction."""

    format: str
    format_version: int
    name: str
    fmi_version: str
    root: str | None
    identity: InterfaceIdentity
    experiment: InterfaceExperiment | None
    attributes: tuple[InterfaceAttribute, ...]
    generation_tool: str | None
    components: tuple[InterfaceComponent, ...]

    def to_dict(self) -> dict[str, object]:
        """Return the canonical JSON-compatible mapping of this view."""
        return {
            "format": self.format,
            "format_version": self.format_version,
            "name": self.name,
            "fmi_version": self.fmi_version,
            "root": self.root,
            "identity": self.identity.to_dict(),
            "experiment": (
                None if self.experiment is None else self.experiment.to_dict()
            ),
            "attributes": [item.to_dict() for item in self.attributes],
            "generation_tool": self.generation_tool,
            "components": [item.to_dict() for item in self.components],
        }

    @classmethod
    def from_json(cls, path: str | Path) -> ModelInterface:
        """Load one canonical JSON artifact into the typed view."""
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: Mapping[str, object]) -> ModelInterface:
        """Build the typed view from a canonical JSON mapping."""
        root = _object(data, "ModelInterface")
        identity = _identity(
            _get(root, "identity", "ModelInterface"), "ModelInterface.identity"
        )
        experiment_data = _get(root, "experiment", "ModelInterface")
        experiment = (
            None
            if experiment_data is None
            else _experiment(experiment_data, "ModelInterface.experiment")
        )
        components_data = _array(
            _get(root, "components", "ModelInterface"),
            "ModelInterface.components",
        )
        return cls(
            format=_str(_get(root, "format", "ModelInterface"), "format"),
            format_version=_int(
                _get(root, "format_version", "ModelInterface"),
                "format_version",
            ),
            name=_str(_get(root, "name", "ModelInterface"), "name"),
            fmi_version=_str(
                _get(root, "fmi_version", "ModelInterface"), "fmi_version"
            ),
            root=_optional_str(
                _get(root, "root", "ModelInterface"), "root"
            ),
            identity=identity,
            experiment=experiment,
            attributes=_attributes(
                _get(root, "attributes", "ModelInterface"),
                "ModelInterface.attributes",
            ),
            generation_tool=_optional_str(
                _get(root, "generation_tool", "ModelInterface"),
                "generation_tool",
            ),
            components=tuple(
                _component(item, f"ModelInterface.components[{index}]")
                for index, item in enumerate(components_data)
            ),
        )


def _object(value: object, owner: str) -> Mapping[str, object]:
    if not isinstance(value, Mapping):
        raise TypeError(
            f"{owner} must be a JSON object; got {type(value).__name__}"
        )
    return value


def _array(value: object, owner: str) -> list[object]:
    if not isinstance(value, list):
        raise TypeError(
            f"{owner} must be a JSON array; got {type(value).__name__}"
        )
    return value


def _get(mapping: Mapping[str, object], key: str, owner: str) -> object:
    try:
        return mapping[key]
    except KeyError:
        raise ValueError(f"{owner} is missing {key!r}") from None


def _str(value: object, owner: str) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{owner} must be a string; got {type(value).__name__}")
    return value


def _optional_str(value: object, owner: str) -> str | None:
    return None if value is None else _str(value, owner)


def _int(value: object, owner: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{owner} must be an integer; got {type(value).__name__}")
    return value


def _optional_int(value: object, owner: str) -> int | None:
    return None if value is None else _int(value, owner)


def _number(value: object, owner: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{owner} must be a number; got {type(value).__name__}")
    return float(value)


def _optional_number(value: object, owner: str) -> float | None:
    return None if value is None else _number(value, owner)


def _bool(value: object, owner: str) -> bool:
    if not isinstance(value, bool):
        raise TypeError(f"{owner} must be a boolean; got {type(value).__name__}")
    return value


def _attribute(value: object, owner: str) -> InterfaceAttribute:
    data = _object(value, owner)
    return InterfaceAttribute(
        name=_str(_get(data, "name", owner), f"{owner}.name"),
        value=_get(data, "value", owner),
    )


def _attributes(value: object, owner: str) -> tuple[InterfaceAttribute, ...]:
    return tuple(
        _attribute(item, f"{owner}[{index}]")
        for index, item in enumerate(_array(value, owner))
    )


def _enumeration_item(value: object, owner: str) -> InterfaceEnumerationItem:
    data = _object(value, owner)
    return InterfaceEnumerationItem(
        name=_str(_get(data, "name", owner), f"{owner}.name"),
        value=_int(_get(data, "value", owner), f"{owner}.value"),
    )


def _enumeration(value: object, owner: str) -> InterfaceEnumeration:
    data = _object(value, owner)
    items = _array(_get(data, "items", owner), f"{owner}.items")
    return InterfaceEnumeration(
        name=_str(_get(data, "name", owner), f"{owner}.name"),
        items=tuple(
            _enumeration_item(item, f"{owner}.items[{index}]")
            for index, item in enumerate(items)
        ),
    )


def _enumerations(
    value: object, owner: str
) -> tuple[InterfaceEnumeration, ...]:
    return tuple(
        _enumeration(item, f"{owner}[{index}]")
        for index, item in enumerate(_array(value, owner))
    )


def _unit_base(value: object, owner: str) -> InterfaceUnitBase:
    data = _object(value, owner)
    return InterfaceUnitBase(
        name=_str(_get(data, "name", owner), f"{owner}.name"),
        value=_str(_get(data, "value", owner), f"{owner}.value"),
    )


def _unit_definition(value: object, owner: str) -> InterfaceUnitDefinition:
    data = _object(value, owner)
    base = _array(_get(data, "base_unit", owner), f"{owner}.base_unit")
    return InterfaceUnitDefinition(
        name=_str(_get(data, "name", owner), f"{owner}.name"),
        base_unit=tuple(
            _unit_base(item, f"{owner}.base_unit[{index}]")
            for index, item in enumerate(base)
        ),
    )


def _unit_definitions(
    value: object, owner: str
) -> tuple[InterfaceUnitDefinition, ...]:
    return tuple(
        _unit_definition(item, f"{owner}[{index}]")
        for index, item in enumerate(_array(value, owner))
    )


def _field(value: object, owner: str) -> InterfaceField:
    data = _object(value, owner)
    return InterfaceField(
        name=_str(_get(data, "name", owner), f"{owner}.name"),
        type_name=_str(_get(data, "type_name", owner), f"{owner}.type_name"),
        array=_optional_int(_get(data, "array", owner), f"{owner}.array"),
        base_index=_int(_get(data, "base_index", owner), f"{owner}.base_index"),
        unit=_optional_str(data.get("unit"), f"{owner}.unit"),
        display_unit=_optional_str(
            data.get("display_unit"), f"{owner}.display_unit"
        ),
        declared_type=_optional_str(
            data.get("declared_type"), f"{owner}.declared_type"
        ),
    )


def _fields(value: object, owner: str) -> tuple[InterfaceField, ...]:
    return tuple(
        _field(item, f"{owner}[{index}]")
        for index, item in enumerate(_array(value, owner))
    )


def _port(value: object, owner: str) -> InterfacePort:
    data = _object(value, owner)
    return InterfacePort(
        name=_str(_get(data, "name", owner), f"{owner}.name"),
        definition=_str(
            _get(data, "definition", owner), f"{owner}.definition"
        ),
        direction=_optional_str(
            _get(data, "direction", owner), f"{owner}.direction"
        ),
        causality=_str(
            _get(data, "causality", owner), f"{owner}.causality"
        ),
        doc=_optional_str(_get(data, "doc", owner), f"{owner}.doc"),
        attributes=_attributes(
            _get(data, "attributes", owner), f"{owner}.attributes"
        ),
        fields=_fields(_get(data, "fields", owner), f"{owner}.fields"),
    )


def _variable(
    value: object, component: str, owner: str
) -> InterfaceVariable:
    data = _object(value, owner)
    return InterfaceVariable(
        component=component,
        name=_str(_get(data, "name", owner), f"{owner}.name"),
        value_reference=_int(
            _get(data, "value_reference", owner), f"{owner}.value_reference"
        ),
        data_type=_str(
            _get(data, "data_type", owner), f"{owner}.data_type"
        ),
        causality=_str(
            _get(data, "causality", owner), f"{owner}.causality"
        ),
        variability=_optional_str(
            _get(data, "variability", owner), f"{owner}.variability"
        ),
        start=_get(data, "start", owner),
        start_text=_optional_str(
            _get(data, "start_text", owner), f"{owner}.start_text"
        ),
        unit=_optional_str(data.get("unit"), f"{owner}.unit"),
        description=_optional_str(
            _get(data, "description", owner), f"{owner}.description"
        ),
        index=_int(_get(data, "index", owner), f"{owner}.index"),
        member=_optional_str(
            _get(data, "member", owner), f"{owner}.member"
        ),
        initial=_optional_str(
            _get(data, "initial", owner), f"{owner}.initial"
        ),
        declared_type=_optional_str(
            data.get("declared_type"), f"{owner}.declared_type"
        ),
        display_unit=_optional_str(
            data.get("display_unit"), f"{owner}.display_unit"
        ),
    )


def _component(value: object, owner: str) -> InterfaceComponent:
    data = _object(value, owner)
    name = _str(_get(data, "name", owner), f"{owner}.name")
    unknowns = _get(data, "initial_unknowns", owner)
    return InterfaceComponent(
        name=name,
        model_name=_str(
            _get(data, "model_name", owner), f"{owner}.model_name"
        ),
        guid=_str(_get(data, "guid", owner), f"{owner}.guid"),
        doc=_optional_str(_get(data, "doc", owner), f"{owner}.doc"),
        parameters=_fields(
            _get(data, "parameters", owner), f"{owner}.parameters"
        ),
        ports=tuple(
            _port(item, f"{owner}.ports[{index}]")
            for index, item in enumerate(
                _array(_get(data, "ports", owner), f"{owner}.ports")
            )
        ),
        variables=tuple(
            _variable(item, name, f"{owner}.variables[{index}]")
            for index, item in enumerate(
                _array(_get(data, "variables", owner), f"{owner}.variables")
            )
        ),
        attributes=_attributes(
            _get(data, "attributes", owner), f"{owner}.attributes"
        ),
        capabilities=_attributes(
            _get(data, "capabilities", owner), f"{owner}.capabilities"
        ),
        initial_unknowns=(
            None
            if unknowns is None
            else tuple(
                _int(item, f"{owner}.initial_unknowns[{index}]")
                for index, item in enumerate(
                    _array(unknowns, f"{owner}.initial_unknowns")
                )
            )
        ),
        enumerations=_enumerations(
            data.get("enumerations", []), f"{owner}.enumerations"
        ),
        unit_definitions=_unit_definitions(
            data.get("unit_definitions", []), f"{owner}.unit_definitions"
        ),
    )


def _identity(value: object, owner: str) -> InterfaceIdentity:
    data = _object(value, owner)
    return InterfaceIdentity(
        system=_str(_get(data, "system", owner), f"{owner}.system"),
        direct=_bool(_get(data, "direct", owner), f"{owner}.direct"),
        guid=_optional_str(_get(data, "guid", owner), f"{owner}.guid"),
    )


def _experiment(value: object, owner: str) -> InterfaceExperiment:
    data = _object(value, owner)
    return InterfaceExperiment(
        start_time=_optional_number(
            _get(data, "start_time", owner), f"{owner}.start_time"
        ),
        stop_time=_optional_number(
            _get(data, "stop_time", owner), f"{owner}.stop_time"
        ),
        tolerance=_optional_number(
            _get(data, "tolerance", owner), f"{owner}.tolerance"
        ),
        step_size=_optional_number(
            _get(data, "step_size", owner), f"{owner}.step_size"
        ),
    )


class ModelIndex:
    """Read-only component-qualified lookups built once from a model."""

    __slots__ = ("_by_name", "_by_value_reference", "_by_component")

    def __init__(self, interface: ModelInterface) -> None:
        by_name: dict[tuple[str, str], InterfaceVariable] = {}
        by_value_reference: dict[tuple[str, int], InterfaceVariable] = {}
        by_component: dict[str, InterfaceComponent] = {}
        for component in interface.components:
            if component.name in by_component:
                raise ValueError(
                    f"duplicate component name {component.name!r}: component "
                    "names must be unique across the reduction"
                )
            by_component[component.name] = component
            for variable in component.variables:
                name_key = (component.name, variable.name)
                if name_key in by_name:
                    raise ValueError(
                        f"duplicate variable name {variable.name!r} in "
                        f"component {component.name!r}: variable names must be "
                        "unique within a component"
                    )
                by_name[name_key] = variable
                reference_key = (component.name, variable.value_reference)
                if reference_key in by_value_reference:
                    raise ValueError(
                        f"duplicate value_reference {variable.value_reference!r} "
                        f"in component {component.name!r}: value references must "
                        "be unique within a component"
                    )
                by_value_reference[reference_key] = variable
        self._by_name = MappingProxyType(by_name)
        self._by_value_reference = MappingProxyType(by_value_reference)
        self._by_component = MappingProxyType(by_component)

    @property
    def by_name(self) -> Mapping[tuple[str, str], InterfaceVariable]:
        """Variables keyed by ``(component name, variable name)``."""
        return self._by_name

    @property
    def by_value_reference(self) -> Mapping[tuple[str, int], InterfaceVariable]:
        """Variables keyed by ``(component name, value reference)``."""
        return self._by_value_reference

    @property
    def by_component(self) -> Mapping[str, InterfaceComponent]:
        """Components keyed by exported component name."""
        return self._by_component

    def variable(self, component: str, name: str) -> InterfaceVariable:
        """Return one variable by component and name."""
        return self._by_name[(component, name)]

    def variable_by_value_reference(
        self, component: str, value_reference: int
    ) -> InterfaceVariable:
        """Return one variable by component and FMI value reference."""
        return self._by_value_reference[(component, value_reference)]


__all__ = [
    "JSONValue",
    "InterfaceAttribute",
    "InterfaceComponent",
    "InterfaceEnumeration",
    "InterfaceEnumerationItem",
    "InterfaceExperiment",
    "InterfaceField",
    "InterfaceIdentity",
    "InterfacePort",
    "InterfaceUnitBase",
    "InterfaceUnitDefinition",
    "InterfaceVariable",
    "ModelIndex",
    "ModelInterface",
]
