"""A simple SysML v2 view of a caller-built reduction.

The view is output only: it presents the exported components, their port
definitions, and the optional root wrapper as SysML v2 definitions. Nothing
here parses SysML; the reduction is still the sole input, read through
:mod:`pyfmi_interfaces.core`.

The text is deterministic and contains no timestamp, path, or ambient read, so
the same reduction always renders the same view.
"""

from __future__ import annotations

import re
from pathlib import Path

from pyfmi_interfaces.core import Field, Reduction

INDENT = "  "

#: A name that needs no quoting; anything else is a quoted SysML name.
BARE_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

#: SysML v2 keywords that cannot be bare names, so they are quoted instead.
#: Derived from the alpha keywords in ``SysMLv2Lexer.g4`` (sysmlpy 0.96.4,
#: itself generated from the OMG SysML v2 specification) minus the grammar's
#: ``unreservedKeyword`` set, which is the only keyword group its ``name`` rule
#: accepts bare. pycps_sysml2's smaller ``RESERVED_IDENTIFIERS`` is a subset.
RESERVED_NAMES = frozenset(
    {
        "about", "abstract", "accept", "action", "actor", "after", "alias",
        "all", "allocate", "allocation", "analysis", "and", "as", "assert",
        "assign", "assoc", "assume", "at", "attribute", "bind", "binding",
        "bool", "by", "calc", "case", "chains", "class", "classifier",
        "comment", "composite", "concern", "conjugate", "conjugates",
        "conjugation", "connect", "connection", "connector", "const",
        "constant", "constraint", "datatype", "decide", "def", "default",
        "defined", "dependency", "derived", "differences", "disjoining",
        "disjoint", "do", "doc", "else", "end", "entry", "enum", "event",
        "exhibit", "exit", "expose", "expr", "false", "featured", "featuring",
        "filter", "first", "flow", "for", "fork", "frame", "from", "hastype",
        "if", "implies", "import", "in", "include", "individual", "inout",
        "interface", "intersects", "inv", "inverse", "inverting", "istype",
        "item", "join", "library", "loop", "merge", "message", "meta",
        "metadata", "namespace", "new", "nonunique", "not", "null",
        "objective", "occurrence", "of", "or", "ordered", "out", "package",
        "parallel", "part", "perform", "port", "portion", "private",
        "protected", "public", "redefines", "redefinition", "ref",
        "references", "render", "rendering", "rep", "require", "requirement",
        "return", "satisfy", "send", "snapshot", "specialization",
        "specializes", "stakeholder", "standard", "state", "struct",
        "subclassifier", "subject", "subset", "subsets", "subtype",
        "succession", "terminate", "then", "timeslice", "to", "transition",
        "true", "typed", "typing", "unions", "until", "use", "variant",
        "variation", "verification", "verify", "via", "view", "viewpoint",
        "when", "while", "xor",
    }
)

#: Characters a file stem may keep; everything else becomes an underscore.
STEM_UNSAFE = re.compile(r"[^A-Za-z0-9_.-]")


def _name(text: str) -> str:
    """Spell a SysML name; quote anything that is not a safe bare identifier."""
    if BARE_NAME.match(text) and text not in RESERVED_NAMES:
        return text
    escaped = text.replace("\\", "\\\\").replace("'", "\\'")
    return f"'{escaped}'"


def _literal(type_name: str, text: str) -> str:
    """SysML spelling of one FMI start value, mirroring Modelica's rule."""
    if type_name == "String":
        escaped = text.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    return text


def _doc(text: str) -> str:
    """One ``doc`` comment, with ``*/`` defused so it cannot close early."""
    return f"doc /* {text.replace('*/', '* /')} */"


def _array_suffix(field: Field) -> str:
    """The ``[N]`` multiplicity of an array field, or nothing for a scalar."""
    return "" if field.array is None else f"[{field.array}]"


def _port_definition(definition: str, fields: tuple[Field, ...]) -> list[str]:
    lines = [f"{INDENT}port def {_name(definition)} {{"]
    for field in fields:
        lines.append(
            f"{INDENT * 2}attribute {_name(field.name)} : "
            f"{field.type_name}{_array_suffix(field)};"
        )
    lines.append(f"{INDENT}}}")
    return lines


def _parameter_value(component, field: Field) -> str | None:
    """The authored start text of a scalar parameter, if there is one."""
    if field.array is not None:
        return None
    for variable in component.variables:
        if (
            variable.causality == "parameter"
            and variable.name == field.name
            and variable.start_text is not None
        ):
            return variable.start_text
    return None


def _part_definition(component) -> list[str]:
    lines = [f"{INDENT}part def {_name(component.name)} {{"]
    if component.doc:
        lines.append(f"{INDENT * 2}{_doc(component.doc)}")
    for field in component.parameters:
        value = _parameter_value(component, field)
        binding = (
            "" if value is None else f" = {_literal(field.type_name, value)}"
        )
        lines.append(
            f"{INDENT * 2}attribute {_name(field.name)} : "
            f"{field.type_name}{_array_suffix(field)}{binding};"
        )
    for port in component.ports:
        if port.doc:
            lines.append(f"{INDENT * 2}{_doc(port.doc)}")
        keyword = "port"
        if port.direction == "in":
            keyword = "in port"
        elif port.direction == "out":
            keyword = "out port"
        lines.append(
            f"{INDENT * 2}{keyword} {_name(port.name)} : "
            f"{_name(port.definition)};"
        )
    lines.append(f"{INDENT}}}")
    return lines


def _root_definition(reduction: Reduction) -> list[str] | None:
    """The root ``part def`` when the reduction exports a container root."""
    root = reduction.root
    if root is None or reduction.identity.direct:
        return None
    if any(component.name == root for component in reduction.components):
        return None
    lines = [f"{INDENT}part def {_name(root)} {{"]
    for component in reduction.components:
        lines.append(
            f"{INDENT * 2}part {_name(component.name)} : "
            f"{_name(component.name)};"
        )
    lines.append(f"{INDENT}}}")
    return lines


def _definitions(reduction: Reduction) -> dict[str, tuple[Field, ...]]:
    """Distinct port definitions in first-seen order, fields checked."""
    seen: dict[str, tuple[Field, ...]] = {}
    for component in reduction.components:
        for port in component.ports:
            known = seen.get(port.definition)
            if known is None:
                seen[port.definition] = port.fields
            elif known != port.fields:
                raise ValueError(
                    f"port definition {port.definition!r} has differing fields "
                    "between usages"
                )
    return seen


def _check_components(reduction: Reduction) -> None:
    seen: set[str] = set()
    for component in reduction.components:
        if component.name in seen:
            raise ValueError(
                f"duplicate component name {component.name!r}"
            )
        seen.add(component.name)


def render_sysml(reduction: Reduction) -> str:
    """Return the SysML v2 text of ``reduction``, ending in one newline.

    Port definitions come first, in first-seen order across the components;
    then one ``part def`` per component in component order; then the optional
    root wrapper. An empty package or a duplicate component name is a
    ``ValueError``, as is one definition name carrying two different field
    sets.
    """
    if not reduction.package:
        raise ValueError("Reduction.package is empty")
    _check_components(reduction)
    definitions = _definitions(reduction)

    blocks: list[list[str]] = []
    for definition, fields in definitions.items():
        blocks.append(_port_definition(definition, fields))
    for component in reduction.components:
        blocks.append(_part_definition(component))
    root = _root_definition(reduction)
    if root is not None:
        blocks.append(root)

    lines = [f"package {_name(reduction.package)} {{"]
    for position, block in enumerate(blocks):
        if position:
            lines.append("")
        lines.extend(block)
    lines.append("}")
    return "\n".join(lines) + "\n"


def generate_sysml(reduction: Reduction, output_dir: str | Path) -> list[Path]:
    """Write the SysML v2 view of ``reduction`` and return the one path.

    The file is ``<output_dir>/<safe-package-stem>.sysml``; parent directories
    are created and the text is written as UTF-8. The stem keeps
    ``[A-Za-z0-9_.-]`` and replaces every other character with ``_``, falling
    back to ``model`` when nothing is left.
    """
    text = render_sysml(reduction)
    stem = STEM_UNSAFE.sub("_", reduction.package) or "model"
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{stem}.sysml"
    path.write_text(text, encoding="utf-8")
    return [path]
