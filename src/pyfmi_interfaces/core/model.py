"""The reduced FMI interface model every artifact generator reads.

A :class:`Component` carries the fields, the port groups and the scalar
variables of one exported part definition; the generators map these objects
onto their own output format and never re-derive the variable set.

A :class:`Reduction` is the complete, caller-built input of every generator:
the exported components, the export identity, the package name, and the export
unit's experiment.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from pyfmi_interfaces.core.spelling import (
    DISCRETE_TYPES,
    INPUT_START,
    format_start,
)


@dataclass(frozen=True)
class Enumeration:
    """One named FMI ``Enumeration`` type definition.

    ``name`` is the FMI ``declaredType`` a variable references; ``items`` maps
    each item name to its integer value in declaration order. The caller authors
    both; this package emits them verbatim and never invents an item.
    """

    name: str
    items: tuple[tuple[str, int], ...]


@dataclass(frozen=True)
class UnitDefinition:
    """One FMI ``UnitDefinitions`` entry: a unit name and its base units."""

    name: str
    base_unit: tuple[tuple[str, str], ...] = ()


@dataclass(frozen=True)
class Field:
    """One declared member: a scalar, or a fixed-length array.

    ``base_index`` shifts the emitted ``[i]`` suffixes; the default 0 keeps the
    FMI 0-based convention, 1 targets OMC-built Modelica FMUs. ``unit`` and
    ``display_unit`` are producer-supplied and pass through to the variables the
    convenience builders derive from this field.
    """

    name: str
    type_name: str
    array: int | None = None
    base_index: int = 0
    unit: str | None = None
    display_unit: str | None = None
    declared_type: str | None = None

    def members(self) -> list[tuple[str, str]]:
        """``(fmi_suffix, member_expression)`` for every element.

        The suffix is the FMI-facing index, offset by ``base_index``; the C
        member is always zero-based, because the array the header declares has
        exactly ``array`` elements whatever the FMI names say.
        """
        if self.array is None:
            return [("", self.name)]
        start = self.base_index
        return [
            (f"[{i}]", f"{self.name}[{i - start}]")
            for i in range(start, start + self.array)
        ]


@dataclass(frozen=True)
class Variable:
    """One FMI ScalarVariable, with its C member expression.

    ``start`` is the authored typed value (the neutral ``INPUT_START`` value
    for an input); ``start_text`` is that value already formatted for FMI, so no
    generator formats a value. ``unit``, ``display_unit``, and ``initial`` are
    producer-supplied FMI attributes passed through verbatim; the library never
    invents them. ``declared_type`` names the matching :class:`Enumeration` when
    ``type_name`` is ``"Enumeration"``.

    ``value_reference`` and ``index`` may be left ``None``; :func:`resolve`
    fills them before export. A supplied ``value_reference`` is kept and
    reserved; ``index`` is always the 1-based declaration position.
    """

    name: str
    type_name: str
    causality: str
    variability: str | None
    value_reference: int | None = None
    index: int | None = None
    description: str | None = None
    member: str = ""
    start: object | None = None
    start_text: str | None = None
    unit: str | None = None
    initial: str | None = None
    declared_type: str | None = None
    display_unit: str | None = None

    @property
    def writable(self) -> bool:
        """Whether the C mapping may write through this value reference."""
        return self.causality != "output"

    @property
    def c_name(self) -> str:
        """Name stem of the generated value-reference enumerator.

        A port variable follows its C member path: a flattened scalar port
        keeps ``<port>.value`` even though its FMI name is the bare port, and
        an array port keeps its ``base_index`` suffix because its FMI name
        already carries it. A parameter uses its FMI name, because the C array
        stays zero-based while ``base_index`` may lift the FMI suffix.
        """
        if self.causality == "parameter" or "." in self.name:
            return self.name
        return self.member


@dataclass(frozen=True)
class PortGroup:
    """A port usage: its payload fields, attributes, and their FMI variables."""

    name: str
    definition: str
    direction: str | None
    causality: str
    fields: tuple[Field, ...]
    doc: str | None
    attributes: tuple[tuple[str, object], ...] = ()

    @property
    def modelica_qualifier(self) -> str:
        """Modelica declaration prefix for the connector field."""
        if self.direction == "in":
            return "input "
        if self.direction == "out":
            return "output "
        return ""


@dataclass(frozen=True)
class Component:
    """A leaf part definition and its complete FMI interface.

    ``attributes`` keeps the authored part-definition attributes as
    ``(name, value)`` pairs in declaration order. ``capabilities`` carries
    producer-supplied extra FMI interface attributes, already formatted, emitted
    verbatim. ``initial_unknowns`` overrides the ``ModelStructure``
    ``InitialUnknowns`` indices; ``None`` keeps the output-derived default.
    ``enumerations`` and ``unit_definitions`` are the component's FMI type and
    unit definitions, emitted verbatim.
    """

    name: str
    doc: str | None
    parameters: tuple[Field, ...]
    ports: tuple[PortGroup, ...]
    variables: tuple[Variable, ...]
    attributes: tuple[tuple[str, object], ...] = ()
    capabilities: tuple[tuple[str, str], ...] = ()
    initial_unknowns: tuple[int, ...] | None = None
    enumerations: tuple[Enumeration, ...] = ()
    unit_definitions: tuple[UnitDefinition, ...] = ()

    @property
    def outputs(self) -> tuple[Variable, ...]:
        return tuple(v for v in self.variables if v.causality == "output")

    @property
    def vr_count(self) -> int:
        return len(self.variables)

    def with_variable(self, variable: Variable) -> Component:
        """Return a copy with ``variable`` appended to the variable set."""
        return replace(self, variables=self.variables + (variable,))

    def with_variables(self, *variables: Variable) -> Component:
        """Return a copy with every argument appended to the variable set."""
        return replace(self, variables=self.variables + variables)

    def without_variable(self, name: str) -> Component:
        """Return a copy without the variable named ``name``."""
        remaining = tuple(v for v in self.variables if v.name != name)
        if len(remaining) == len(self.variables):
            raise ValueError(
                f"No variable named {name!r} in component {self.name!r}"
            )
        return replace(self, variables=remaining)

    def with_parameter(self, field: Field, **values: object) -> Component:
        """Return a copy with a parameter field and its variables appended.

        ``values`` are forwarded to :func:`parameter_variables`; the field's
        unit and display unit are the defaults.
        """
        return replace(
            self,
            parameters=self.parameters + (field,),
            variables=self.variables + parameter_variables(field, **values),
        )

    def with_port(self, port: PortGroup) -> Component:
        """Return a copy with a port and its derived variables appended."""
        return replace(
            self,
            ports=self.ports + (port,),
            variables=self.variables + port_variables(port),
        )


def parameter_variables(
    field: Field,
    *,
    start: object | None = None,
    start_text: str | None = None,
    unit: str | None = None,
    display_unit: str | None = None,
    description: str | None = None,
    initial: str | None = None,
    variability: str | None = "fixed",
) -> tuple[Variable, ...]:
    """Build the parameter variables for one field, one per array element.

    ``start`` and ``start_text`` may be a per-element sequence matching the
    array length; a scalar applies to every element. ``unit`` and
    ``display_unit`` default to the field's values.
    """
    unit = field.unit if unit is None else unit
    display_unit = field.display_unit if display_unit is None else display_unit
    starts = _per_element(start, field.array)
    texts = _per_element(start_text, field.array)
    variables: list[Variable] = []
    for position, (suffix, member) in enumerate(field.members()):
        element_start = starts[position]
        element_text = texts[position]
        if element_text is None and element_start is not None:
            element_text = format_start(field.type_name, element_start)
        variables.append(
            Variable(
                name=f"{field.name}{suffix}",
                type_name=field.type_name,
                causality="parameter",
                variability=variability,
                description=description,
                member=member,
                start=element_start,
                start_text=element_text,
                unit=unit,
                initial=initial,
                declared_type=field.declared_type,
                display_unit=display_unit,
            )
        )
    return tuple(variables)


def port_variables(port: PortGroup) -> tuple[Variable, ...]:
    """Build the scalar variables a port contributes, one per field element.

    A scalar ``value`` member takes the port name; every other member is named
    ``<port>.<field>[i]``. ``out`` is an output; ``in``, ``inout``, and
    undirected ports are inputs. Inputs carry the neutral start of their
    primitive, outputs none.
    """
    causality = "output" if port.direction == "out" else "input"
    variables: list[Variable] = []
    for field in port.fields:
        for suffix, member in field.members():
            if field.name == "value" and not suffix:
                name = port.name
            else:
                name = f"{port.name}.{field.name}{suffix}"
            start = None
            start_text = None
            if causality == "input":
                start = INPUT_START.get(field.type_name)
                start_text = format_start(field.type_name, start)
            variables.append(
                Variable(
                    name=name,
                    type_name=field.type_name,
                    causality=causality,
                    variability=(
                        "discrete"
                        if field.type_name in DISCRETE_TYPES
                        else None
                    ),
                    description=port.doc,
                    member=f"{port.name}.{member}",
                    start=start,
                    start_text=start_text,
                    unit=field.unit,
                    declared_type=field.declared_type,
                    display_unit=field.display_unit,
                )
            )
    return tuple(variables)


def _per_element(value: object, array: int | None) -> tuple[object | None, ...]:
    if array is None:
        return (value,)
    if isinstance(value, (list, tuple)) and len(value) == array:
        return tuple(value)
    return (value,) * array


@dataclass(frozen=True)
class ExportIdentity:
    """How the export unit names the components it exports.

    A container root exports leaf components as ``<system>.<component>``. A
    part definition that is itself the FMU model (``:> FmuModel``) exports
    itself under its bare name, so the FMI identity of a direct FMU is the
    definition name rather than ``<name>.<name>``.

    ``guid`` is an optional caller-supplied guid used verbatim for every
    component; ``None`` keeps the frozen uuid5-derived guid.
    """

    system: str
    direct: bool
    guid: str | None = None

    def model_name(self, component: str) -> str:
        """FMI ``modelName`` of one exported component."""
        return component if self.direct else f"{self.system}.{component}"

    def guid_key(self, component: str) -> str:
        """Frozen uuid5 name of one exported component's guid."""
        # Frozen for byte-identical GUIDs from earlier releases; never rename
        # the namespace.
        scope = "pyssp_sysml2" if self.direct else f"pyssp_sysml2/{self.system}"
        return f"{scope}/{component}"


@dataclass(frozen=True)
class Experiment:
    """The export unit's ``DefaultExperiment``, in FMI 2.0 terms.

    All four are optional doubles, exactly as FMI 2.0.5 defines them; an absent
    field is omitted from the document.
    """

    start_time: float | None = None
    stop_time: float | None = None
    tolerance: float | None = None
    step_size: float | None = None


@dataclass(frozen=True)
class Reduction:
    """One export unit reduced to the input every artifact generator needs.

    ``components`` carries the complete variable set, ``identity`` the naming
    rule, ``package`` the default header/type prefix, ``root`` the optional root
    name, ``attributes`` the root part definition's authored attributes, and
    ``experiment`` the export unit's optional default experiment. A caller that
    already holds a ``Reduction`` can run any generator from that object alone.
    ``generation_tool`` is a producer-supplied ``generationTool`` string; ``None``
    keeps the package's default.
    """

    components: tuple[Component, ...]
    identity: ExportIdentity
    package: str
    experiment: Experiment | None = None
    root: str | None = None
    attributes: tuple[tuple[str, object], ...] = ()
    generation_tool: str | None = None

    def with_component(self, component: Component) -> Reduction:
        """Return a copy with ``component`` appended."""
        return replace(self, components=self.components + (component,))

    def without_component(self, name: str) -> Reduction:
        """Return a copy without the component named ``name``."""
        remaining = tuple(c for c in self.components if c.name != name)
        if len(remaining) == len(self.components):
            raise ValueError(f"No component named {name!r}")
        return replace(self, components=remaining)


def resolve(reduction: Reduction) -> Reduction:
    """Fill every variable's value reference and index, then return the copy.

    A supplied ``value_reference`` is reserved and kept; each ``None`` takes the
    smallest free non-negative integer in declaration order, so appending a
    variable never renumbers existing ones. ``index`` is always the 1-based
    declaration position. Exporters call this once at entry, so they read
    concrete integers and never re-derive the numbering themselves.
    """
    components: list[Component] = []
    for component in reduction.components:
        _check_component_definitions(component)
        components.append(
            replace(component, variables=_resolve_variables(component.variables))
        )
    return replace(reduction, components=tuple(components))


def _resolve_variables(variables: tuple[Variable, ...]) -> tuple[Variable, ...]:
    reserved = {
        variable.value_reference
        for variable in variables
        if variable.value_reference is not None
    }
    used = set(reserved)
    next_free = 0
    resolved: list[Variable] = []
    for position, variable in enumerate(variables, start=1):
        reference = variable.value_reference
        if reference is None:
            while next_free in used:
                next_free += 1
            reference = next_free
            used.add(reference)
            next_free += 1
        resolved.append(replace(variable, value_reference=reference, index=position))
    return tuple(resolved)


def _check_component_definitions(component: Component) -> None:
    enumerations: set[str] = set()
    for enumeration in component.enumerations:
        if enumeration.name in enumerations:
            raise ValueError(
                f"duplicate enumeration name {enumeration.name!r} in component "
                f"{component.name!r}"
            )
        enumerations.add(enumeration.name)
        if not enumeration.items:
            raise ValueError(
                f"enumeration {enumeration.name!r} in component "
                f"{component.name!r} needs at least one item"
            )
        item_names: set[str] = set()
        item_values: set[int] = set()
        for item_name, item_value in enumeration.items:
            if item_name in item_names:
                raise ValueError(
                    f"duplicate item {item_name!r} in enumeration "
                    f"{enumeration.name!r}"
                )
            if item_value in item_values:
                raise ValueError(
                    f"duplicate value {item_value!r} in enumeration "
                    f"{enumeration.name!r}"
                )
            item_names.add(item_name)
            item_values.add(item_value)

    unit_names: set[str] = set()
    for definition in component.unit_definitions:
        if definition.name in unit_names:
            raise ValueError(
                f"duplicate unit definition {definition.name!r} in component "
                f"{component.name!r}"
            )
        unit_names.add(definition.name)

    for variable in component.variables:
        if variable.type_name != "Enumeration":
            continue
        if variable.declared_type is None:
            raise ValueError(
                f"enumeration variable {variable.name!r} in component "
                f"{component.name!r} needs declared_type"
            )
        if variable.declared_type not in enumerations:
            raise ValueError(
                f"enumeration variable {variable.name!r} in component "
                f"{component.name!r} references unknown enumeration "
                f"{variable.declared_type!r}"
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


def select_component(reduction: Reduction, name: str) -> Component:
    """Return the exported component named ``name``.

    This is the one component-selection rule: a component is addressed by its
    exported name, and an unknown name is a ``ValueError`` rather than a silent
    miss. Generators call it instead of walking ``Reduction.components``
    themselves.
    """
    for candidate in reduction.components:
        if candidate.name == name:
            return candidate
    raise ValueError(f"No exported component named {name!r}")
