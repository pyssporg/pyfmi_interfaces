"""Modelica interface packages generated from a reduction.

The connector set is the Modelica mirror of the structured part of the FMI
interface: one ``connector`` per distinct structured port definition used by
the one exported component, with the same fields in the same order the FMI
reduction uses. A flat port, whose one scalar variable is named after the port,
needs no connector type; it is a bare scalar declaration in the partial model.
The names are configuration, not constants: the root package, the enclosing
``within`` clause, and the subpackage layout are arguments, and nothing
domain-specific is emitted.

Per exported component the package carries two more files: ``<Name>_Interface``,
a ``partial model`` holding the parameters, one bare scalar per flat port, and
one connector instance per structured port, and ``<Name>``, a model the
generator creates once and never rewrites. The
partial model is the generated plumbing; the model is the implementer's logic,
the Modelica counterpart of the C++ model file. A ``partial model`` is exempt
from balance checking, so the generated half always checks clean while the
implementer's half fails to build until it has equations.

A connector is a type, so a definition used by ports in different
directions cannot declare a direction that is true everywhere. The connectors are
undirected, and each port instance in ``<Name>_Interface`` carries ``input``,
``output``, or nothing when the usage is ``inout`` or undirected. Direction on
the instance is what an FMU export reads; direction on the type would forbid
reuse.

The subpackages are declared inside their parent, so their ``within`` clause is
the root package, nested under ``within`` when one is given; only the root
``package.mo`` carries the bare ``within`` clause.
"""

from __future__ import annotations

from pathlib import Path

from pyfmi_interfaces.core import (
    Component,
    Field,
    PortGroup,
    Reduction,
    modelica_type,
    port_is_flat,
    resolve,
)

#: Root package default. The generated files never embed a concrete model name.
DEFAULT_PACKAGE = "GeneratedInterfaces"

#: The primitive connector aliases every generated package carries.
PRIMITIVES = ("Real", "Integer", "Boolean", "String")

#: Subpackage names, also the ``package.order`` entries.
INTERFACES = "Interfaces"
GENERATED = "GeneratedInterfaces"

#: Suffix of the generated ``partial model`` for one exported component.
INTERFACE_SUFFIX = "_Interface"

INDENT = "  "

#: Modelica reserved words; a port named after one is spelled with a trailing
#: underscore, the same rule the C header uses for C keywords.
RESERVED = frozenset(
    """
    algorithm and annotation block break class connect connector constant
    constrainedby der discrete each else elseif end enumerated equation
    expandable extends external false final flow for function if import impure
    in initial inner input loop model not operator or outer output package
    parameter partial protected public pure record redeclare replaceable return
    stream then true try type when while within
    """.split()
)


def _instance_name(name: str) -> str:
    """A Modelica identifier for a connector instance, keyword-escaped."""
    return f"{name}_" if name in RESERVED else name


def _interface_model_name(component: Component) -> str:
    """Class name of the generated ``partial model`` for one component."""
    return f"{component.name}{INTERFACE_SUFFIX}"


def _port_definitions(
    component: Component,
) -> dict[str, tuple[Field, ...]]:
    """Field sets per distinct port definition in the component.

    Two usages of one definition must agree on the fields. Connectors stay
    undirected: direction belongs on the instance in the partial model, so one
    definition can serve an input and an output port.
    """
    fields_by_definition: dict[str, tuple[Field, ...]] = {}
    for port in component.ports:
        known = fields_by_definition.get(port.definition)
        if known is not None and known != port.fields:
            raise ValueError(
                f"port definition {port.definition!r} disagrees between "
                f"usages: {known} != {port.fields}"
            )
        fields_by_definition[port.definition] = port.fields
    return fields_by_definition


def _string_literal(text: str) -> str:
    """Modelica double-quoted string with its two escape characters."""
    escaped = text.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def _unit_modifiers(
    unit: str | None, display_unit: str | None
) -> str:
    """``(unit=..., displayUnit=...)`` for the supplied attributes, or empty."""
    modifiers: list[str] = []
    if unit is not None:
        modifiers.append(f"unit={_string_literal(unit)}")
    if display_unit is not None:
        modifiers.append(f"displayUnit={_string_literal(display_unit)}")
    return f"({', '.join(modifiers)})" if modifiers else ""


def _field_text(
    field: Field,
    *,
    unit: str | None = None,
    display_unit: str | None = None,
    qualified_enum: bool = False,
) -> str:
    """One connector member without its indent and terminator.

    An enumeration field uses its ``declared_type`` rather than the FMI
    ``Enumeration`` name. Connectors live beside the declarations, so they use
    the bare type; a parameter in the enclosing package qualifies it.
    """
    if field.type_name == "Enumeration":
        if field.declared_type is None:
            raise ValueError(
                f"enumeration field {field.name!r} needs a declared_type"
            )
        type_name = _instance_name(field.declared_type)
        if qualified_enum:
            type_name = f"{GENERATED}.{type_name}"
    else:
        type_name = modelica_type(field.type_name)
    if unit is None:
        unit = field.unit
    if display_unit is None:
        display_unit = field.display_unit
    modifiers = _unit_modifiers(unit, display_unit)
    if field.array is None:
        return f"{type_name} {field.name}{modifiers}"
    return f"{type_name} {field.name}[{field.array}]{modifiers}"


def _modelica_literal(
    type_name: str,
    text: str,
    *,
    declared_type: str | None = None,
    enum_items: dict[int, str] | None = None,
) -> str:
    """Modelica spelling of one FMI start value.

    An enumeration start is an FMI item value, so it becomes the item name
    qualified by its declared type; the integer is never emitted.
    """
    if type_name == "String":
        return _string_literal(text)
    if type_name == "Boolean":
        return "true" if text.strip().lower() in ("true", "1") else "false"
    if type_name == "Enumeration" and declared_type is not None and enum_items:
        try:
            value = int(text)
        except ValueError:
            return text
        item = enum_items.get(value)
        if item is not None:
            return (
                f"{GENERATED}.{_instance_name(declared_type)}."
                f"{_instance_name(item)}"
            )
    return text


def _enumerations(
    component: Component,
) -> dict[str, tuple[tuple[str, int], ...]]:
    """Enumeration items per name in the component.

    ``resolve`` already refuses a duplicate name within the component, so this
    is a direct read of the one component's declarations.
    """
    return {
        enumeration.name: enumeration.items
        for enumeration in component.enumerations
    }


def _parameter_declarations(component: Component) -> list[str]:
    """``parameter`` lines carrying the value each parameter was authored with.

    A parameter whose elements have no authored value stays unbound rather than
    guessing one, so the tool refuses to simulate until someone supplies it.
    Units come from the field, falling back to the derived parameter variable
    the caller authored.
    """
    parameters = {
        variable.name: variable
        for variable in component.variables
        if variable.causality == "parameter"
    }
    enum_items = {
        enumeration.name: {
            value: item for item, value in enumeration.items
        }
        for enumeration in component.enumerations
    }
    lines: list[str] = []
    for field in component.parameters:
        members = field.members()
        variables = [
            parameters.get(f"{field.name}{suffix}") for suffix, _ in members
        ]
        values = [
            variable.start_text if variable is not None else None
            for variable in variables
        ]
        unit = field.unit
        if unit is None:
            unit = next(
                (
                    variable.unit
                    for variable in variables
                    if variable is not None and variable.unit is not None
                ),
                None,
            )
        display_unit = field.display_unit
        if display_unit is None:
            display_unit = next(
                (
                    variable.display_unit
                    for variable in variables
                    if variable is not None
                    and variable.display_unit is not None
                ),
                None,
            )
        declaration = f"{INDENT}parameter {_field_text(field, unit=unit, display_unit=display_unit, qualified_enum=True)}"
        if all(value is not None for value in values):
            items = enum_items.get(field.declared_type or "")
            literals = [
                _modelica_literal(
                    field.type_name,
                    value,
                    declared_type=field.declared_type,
                    enum_items=items,
                )
                for value in values
            ]
            if field.array is None:
                declaration += f" = {literals[0]}"
            else:
                declaration += f" = {{{', '.join(literals)}}}"
        lines.append(f"{declaration};")
    return lines


def _flat_port_text(port: PortGroup) -> str:
    """One flat port as a bare scalar declaration, without indent or terminator.

    A flat port contributes one variable named after the port, so its single
    field carries the type and unit attributes, and the declaration is named
    for the port rather than the field.
    """
    field = port.fields[0]
    if field.type_name == "Enumeration":
        if field.declared_type is None:
            raise ValueError(
                f"enumeration field {field.name!r} needs a declared_type"
            )
        type_name = f"{GENERATED}.{_instance_name(field.declared_type)}"
    else:
        type_name = modelica_type(field.type_name)
    modifiers = _unit_modifiers(field.unit, field.display_unit)
    return (
        f"{port.modelica_qualifier}{type_name} "
        f"{_instance_name(port.name)}{modifiers}"
    )


def _interface_text(parent: str, component: Component) -> str:
    """The generated ``partial model`` holding one component's plumbing."""
    name = _interface_model_name(component)
    lines = [f"within {parent};", "", f"partial model {name}"]
    lines.extend(_parameter_declarations(component))
    for port in component.ports:
        if port_is_flat(port):
            lines.append(f"{INDENT}{_flat_port_text(port)};")
            continue
        lines.append(
            f"{INDENT}{port.modelica_qualifier}{GENERATED}.{port.definition} "
            f"{_instance_name(port.name)};"
        )
    lines.append(f"end {name};")
    return "\n".join(lines) + "\n"


def _model_text(parent: str, component: Component) -> str:
    """Initial text of ``<Name>.mo``, written only when absent."""
    return "\n".join(
        [
            f"within {parent};",
            "",
            f"model {component.name}",
            f"{INDENT}extends {_interface_model_name(component)};",
            "equation",
            f"{INDENT}// TODO: implement the equations of {component.name}.",
            f"end {component.name};",
            "",
        ]
    )


def _package_text(package: str, within: str | None) -> str:
    header = f"within {within};" if within is not None else "within ;"
    return "\n".join(
        [
            header,
            f"package {package}",
            f'{INDENT}annotation(uses(Modelica(version="4.0.0")));',
            f"end {package};",
            "",
        ]
    )


def _enclosing_package_text(package: str, within: str | None) -> str:
    """One minimal package enclosing the generated root on a ``within`` path.

    It carries no content beyond the class itself, so the generated package
    resolves when loaded from the top of the hierarchy.
    """
    header = f"within {within};" if within is not None else "within ;"
    return "\n".join([header, f"package {package}", f"end {package};", ""])


def _order_text(component: Component) -> str:
    lines = [
        INTERFACES,
        GENERATED,
        _interface_model_name(component),
        component.name,
    ]
    return "\n".join(lines) + "\n"


def _parent_scope(package: str, within: str | None) -> str:
    """Fully qualified name of the root package, as a subpackage sees it."""
    return package if within is None else f"{within}.{package}"


def _interfaces_text(parent: str) -> str:
    lines = [f"within {parent};", f"package {INTERFACES}"]
    for type_name in PRIMITIVES:
        lines.append(
            f"{INDENT}connector {type_name}Input = input {type_name};"
        )
        lines.append(
            f"{INDENT}connector {type_name}Output = output {type_name};"
        )
    lines.append(f"end {INTERFACES};")
    return "\n".join(lines) + "\n"


def _generated_text(
    parent: str,
    definitions: dict[str, tuple[Field, ...]],
    enumerations: dict[str, tuple[tuple[str, int], ...]],
    flat_definitions: set[str],
) -> str:
    lines = [f"within {parent};", f"package {GENERATED}"]
    for name in sorted(enumerations):
        items = ", ".join(
            _instance_name(item) for item, _ in enumerations[name]
        )
        lines.append(
            f"{INDENT}type {_instance_name(name)} = enumeration({items});"
        )
    for name in sorted(definitions):
        fields = definitions[name]
        if name in flat_definitions:
            continue
        lines.append(f"{INDENT}connector {name}")
        for field in fields:
            lines.append(f"{INDENT * 2}{_field_text(field)};")
        lines.append(f"{INDENT}end {name};")
        lines.append("")
    lines.append(f"end {GENERATED};")
    return "\n".join(lines) + "\n"


def generate_modelica(
    reduction: Reduction,
    output_dir: str | Path,
    *,
    package: str = DEFAULT_PACKAGE,
    within: str | None = None,
) -> list[Path]:
    """Write the Modelica interface package and return every file it wrote.

    ``reduction`` is the one-component interface model.
    The package lives under ``output_dir/<within path>/<package>/``; a
    non-default ``within`` also emits the minimal enclosing packages and their
    ``package.order`` files so the hierarchy loads from its top. The generated
    root holds ``package.mo``, ``package.order``, ``Interfaces.mo`` (the four
    primitive input/output aliases), ``GeneratedInterfaces.mo`` (the
    enumeration types and one connector per port definition), and the
    component's ``<Name>_Interface.mo`` (parameters and connector instances) plus
    ``<Name>.mo`` (created once, never rewritten). The ``within`` clause is
    carried only in the generated root ``package.mo``; enclosing packages carry
    only their own structural clause.
    """
    if within is not None:
        within = within.strip() or None
    reduction = resolve(reduction)
    component = reduction.component
    definitions = _port_definitions(component)
    enumerations = _enumerations(component)
    flat_definitions = {
        port.definition for port in component.ports if port_is_flat(port)
    }

    output = Path(output_dir)
    within_parts = within.split(".") if within is not None else []
    root = output.joinpath(*within_parts, package)
    parent = _parent_scope(package, within)
    files = {
        root / "package.mo": _package_text(package, within),
        root / "package.order": _order_text(component),
        root / f"{INTERFACES}.mo": _interfaces_text(parent),
        root / f"{GENERATED}.mo": _generated_text(
            parent, definitions, enumerations, flat_definitions
        ),
    }
    for depth in range(1, len(within_parts) + 1):
        enclosing = output.joinpath(*within_parts[:depth])
        enclosing_package = within_parts[depth - 1]
        enclosing_within = ".".join(within_parts[: depth - 1]) or None
        child = within_parts[depth] if depth < len(within_parts) else package
        files[enclosing / "package.mo"] = _enclosing_package_text(
            enclosing_package, enclosing_within
        )
        files[enclosing / "package.order"] = f"{child}\n"
    name = _interface_model_name(component)
    files[root / f"{name}.mo"] = _interface_text(parent, component)

    for path, text in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    written = list(files)
    model = root / f"{component.name}.mo"
    if not model.exists():
        model.write_text(_model_text(parent, component), encoding="utf-8")
        written.append(model)
    return sorted(written)
