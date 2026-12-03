"""C interface headers for one exported component.

One pair of files is written for the component: a common header with the port
payload structs and the value-reference mapping type, and one component header
with its FMI guid macro, its value-reference enum and its C++ instance helper.

The common header is valid C11 and C++17. A String payload field switches
storage by language: ``std::string`` under ``__cplusplus`` because the runtime
casts port storage to that type, and ``const char*`` for a C consumer. Only the
instance helper is always C++, because FMI 2.0 needs the storage and the
mapping to be laid out together.
"""

from __future__ import annotations

from pathlib import Path

from pyfmi_interfaces.core import (
    DATA_TYPE_TAGS,
    Component,
    Field,
    Reduction,
    Variable,
    c_type,
    resolve,
    sanitize_identifier,
)
from pyfmi_interfaces.core.identity import model_guid

#: Default for a member whose declaration carries no authored start value.
IMPLICIT_DEFAULT = "{}"

#: Marker that starts and ends the C++-only section of a header.
CPP_BEGIN = "#ifdef __cplusplus"
CPP_END = "#endif  /* __cplusplus */"

#: C11 and C++17 keywords; a port field or parameter may not use them as a
#: struct member name, so the emitter appends ``_`` (``auto`` -> ``auto_``).
#: The interface field name and the FMI variable name are unaffected; only the
#: C spelling of the member differs.
RESERVED = frozenset(
    """
    _Alignas _Alignof _Atomic _Bool _Complex _Generic _Imaginary _Noreturn
    _Static_assert _Thread_local alignas alignof and and_eq asm auto bitand
    bitor bool break case catch char char8_t char16_t char32_t class compl
    concept const consteval constexpr constinit const_cast continue co_await
    co_return co_yield decltype default delete do double dynamic_cast else
    enum explicit export extern false float for friend goto if inline int
    long mutable namespace new noexcept not not_eq nullptr operator or or_eq
    private protected public register reinterpret_cast requires restrict
    return short signed sizeof static static_assert static_cast struct switch
    template this thread_local throw true try typedef typeid typename union
    unsigned using virtual void volatile wchar_t while xor xor_eq
    """.split()
)


def _escape(name: str) -> str:
    """A C identifier spelling of ``name`` that is not a keyword."""
    return f"{name}_" if name in RESERVED else name


def member_expression(member: str) -> str:
    """C++ member access for a variable member, keyword-escaped."""
    escaped = []
    for part in member.split("."):
        base, bracket, index = part.partition("[")
        escaped.append(f"{_escape(base)}{bracket}{index}")
    return ".".join(escaped)


def common_header_name(package: str) -> str:
    """File name of the package-wide header."""
    return f"{package}_InterfaceCommon.h"


def header_stem(package: str, component: str) -> str:
    """The ``<package>_<component>`` stem the C symbols are built from."""
    return f"{package}_{component}"


def component_header_name(package: str, component: str) -> str:
    """File name of one component header."""
    return f"{header_stem(package, component)}.h"


def _data_type_tag(package: str, type_name: str) -> str:
    """``<PKG>_DATA_<TAG>`` for an FMI primitive."""
    tag = DATA_TYPE_TAGS[type_name]
    return f"{sanitize_identifier(package)}_DATA_{tag}"


def _c_string(value: str | None) -> str:
    """A C string literal, or the empty string when the field is absent."""
    if value is None:
        return '""'
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def _field_declaration(field: Field) -> list[str]:
    """Declaration lines for one port payload field.

    A non-String field keeps one C/C++ spelling and one line. A String field
    switches storage by language so the common header stays valid C11: the
    runtime's ``std::string*`` casts need ``std::string`` in C++, while a pure
    C consumer sees ``const char*``. A fixed array keeps its ``[N]`` suffix in
    both spellings.
    """
    name = _escape(field.name)
    suffix = "" if field.array is None else f"[{field.array}]"
    if field.type_name != "String":
        return [f"  {c_type(field.type_name, cpp=True)} {name}{suffix};"]
    return [
        CPP_BEGIN,
        f"  {c_type(field.type_name, cpp=True)} {name}{suffix};",
        "#else",
        f"  {c_type(field.type_name, cpp=False)} {name}{suffix};",
        CPP_END,
    ]


def _default_text(variable: Variable) -> str:
    """C++ initializer for one variable's start value."""
    if variable.start_text is None:
        return IMPLICIT_DEFAULT
    if variable.type_name == "String":
        escaped = variable.start_text.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    return variable.start_text


def _parameter_variable(component: Component, member: str) -> Variable | None:
    """The parameter variable stored in ``member``, if any."""
    for variable in component.variables:
        if variable.causality == "parameter" and variable.member == member:
            return variable
    return None


def _parameter_member(component: Component, field: Field) -> str:
    """C++ member declaration for one parameter, with its default."""
    storage = c_type(field.type_name, cpp=True)
    name = _escape(field.name)
    if field.array is None:
        variable = _parameter_variable(component, field.name)
        default = IMPLICIT_DEFAULT if variable is None else _default_text(variable)
        return f"  {storage} {name} = {default};"

    elements = [
        _parameter_variable(component, f"{field.name}[{position}]")
        for position in range(field.array)
    ]
    if any(element is None for element in elements):
        return f"  {storage} {name}[{field.array}] = {IMPLICIT_DEFAULT};"
    values = ", ".join(_default_text(element) for element in elements)
    return f"  {storage} {name}[{field.array}] = {{{values}}};"


def interface_common_header(package: str, component: Component) -> str:
    """Text of ``<Pkg>_InterfaceCommon.h``.

    Port definitions appear in first-use order; a component lists its ports in
    declaration order.
    """
    upper = sanitize_identifier(package)
    guard = f"{upper}_INTERFACECOMMON_H"
    lines = [
        f"#ifndef {guard}",
        f"#define {guard}",
        "",
        "#include <stdbool.h>",
        "#include <stddef.h>",
        "#include <stdint.h>",
        "",
        f"/* Generated from interface package {package}. Do not edit manually. */",
        "",
    ]
    if any(
        field.type_name == "String"
        for port in component.ports
        for field in port.fields
    ):
        lines.extend(["#ifdef __cplusplus", "#include <string>", "#endif", ""])

    seen: set[str] = set()
    for port in component.ports:
        if port.definition in seen:
            continue
        seen.add(port.definition)
        lines.append(f"typedef struct {package}_{port.definition} {{")
        for field in port.fields:
            lines.extend(_field_declaration(field))
        lines.append(f"}} {package}_{port.definition};")
        lines.append("")

    data_types = [
        f"  {upper}_DATA_NONE = 0,",
        f"  {upper}_DATA_REAL = 1,",
        f"  {upper}_DATA_INTEGER = 2,",
        f"  {upper}_DATA_BOOLEAN = 3,",
        f"  {upper}_DATA_STRING = 4,",
    ]
    if component.enumerations or any(
        variable.type_name == "Enumeration"
        for variable in component.variables
    ):
        data_types.append(f"  {upper}_DATA_ENUMERATION = 5,")
    lines.extend(
        [
            f"typedef enum {package}_DataType {{",
            *data_types,
            f"}} {package}_DataType;",
            "",
            f"typedef struct {package}_VrMapping {{",
            "  void* data;",
            f"  {package}_DataType type;",
            "  bool writable;",
            f"}} {package}_VrMapping;",
            "",
            f"#endif  /* {guard} */",
            "",
        ]
    )
    return "\n".join(lines)


def component_header(
    package: str,
    component: Component,
    *,
    model_name: str,
    guid: str | None = None,
) -> str:
    """Text of the component header (no trailing newline).

    ``model_name`` is the FMI ``modelName`` from the reduction's identity, so
    the ``*_GUID`` macro uses the same key as ``generate_model_description``.
    A non-``None`` ``guid`` replaces the derived value verbatim.
    """
    stem = header_stem(package, component.name)
    upper = sanitize_identifier(package)
    upper_stem = sanitize_identifier(stem)
    guard = f"{upper_stem}_H"
    instance = f"{stem}_Instance"
    label = model_name
    header_guid = model_guid(model_name, guid=guid)
    lines = [
        f"#ifndef {guard}",
        f"#define {guard}",
        "",
        f'#include "{common_header_name(package)}"',
        "",
        f"/* Generated interface for {label}. Do not edit manually. */",
        "",
        f"#define {upper_stem}_GUID \"{header_guid}\"",
        "",
    ]
    for enumeration in component.enumerations:
        enum_type = f"{stem}_{enumeration.name}"
        item_prefix = f"{upper_stem}_{sanitize_identifier(enumeration.name)}"
        lines.append(f"typedef enum {enum_type} {{")
        for item_name, item_value in enumeration.items:
            item = f"{item_prefix}_{sanitize_identifier(item_name)}"
            lines.append(f"  {item} = {item_value},")
        lines.extend([f"}} {enum_type};", ""])
    lines.append(f"typedef enum {stem}_ValueReference {{")
    for variable in component.variables:
        entry = f"{upper_stem}_VR_{sanitize_identifier(variable.c_name)}"
        lines.append(f"  {entry} = {variable.value_reference},")
    lines.extend(
        [
            f"}} {stem}_ValueReference;",
            "",
            f"enum {{ {stem}_VrCount = {component.vr_count} }};",
            "",
        ]
    )
    if component.variables:
        has_units = any(
            variable.unit is not None or variable.display_unit is not None
            for variable in component.variables
        )
        lines.extend(
            [
                f"typedef struct {stem}_VrInfo {{",
                "  unsigned int value_reference;",
                f"  {package}_DataType type;",
                "  bool writable;",
            ]
        )
        if has_units:
            lines.extend(
                ["  const char* unit;", "  const char* display_unit;"]
            )
        lines.extend(
            [
                f"}} {stem}_VrInfo;",
                "",
                f"static const {stem}_VrInfo {stem}_VR_INFO[] = {{",
            ]
        )
        for variable in component.variables:
            entry = f"{upper_stem}_VR_{sanitize_identifier(variable.c_name)}"
            writable = "true" if variable.writable else "false"
            row = (
                f"  {{{entry}, {_data_type_tag(package, variable.type_name)}, "
                f"{writable}"
            )
            if has_units:
                row += f", {_c_string(variable.unit)}, "
                row += _c_string(variable.display_unit)
            row += "},"
            lines.append(row)
        lines.extend(
            [
                "};",
                f"enum {{ {stem}_VrInfoCount = {component.vr_count} }};",
                "",
            ]
        )
    lines.extend(
        [
            CPP_BEGIN,
            "#include <string>",
            "",
            f"struct {instance} {{",
            f"  {package}_VrMapping vr_map[{component.vr_count}] = {{}};",
        ]
    )
    for field in component.parameters:
        lines.append(_parameter_member(component, field))
    for port in component.ports:
        lines.append(f"  {package}_{port.definition} {_escape(port.name)} = {{}};")
    lines.extend(
        [
            "  /* Implementer-owned state; the runtime never reads or writes it. */",
            "  void* user_data = nullptr;",
            "  void* runtime_context = nullptr;"
            "  /* Shell-owned; the runtime sets it, the model reads it. */",
            "};",
            "",
        ]
    )

    lines.append(
        f"inline void {stem}_initialize_vr_map("
        f"{instance}* instance) {{"
    )
    lines.append(f"  for (size_t i = 0; i < {stem}_VrCount; ++i) {{")
    lines.append(f"    instance->vr_map[i] = {{nullptr, {upper}_DATA_NONE, false}};")
    lines.append("  }")
    for variable in component.variables:
        entry = f"{upper_stem}_VR_{sanitize_identifier(variable.c_name)}"
        writable = "true" if variable.writable else "false"
        lines.append(
            f"  instance->vr_map[{entry}] = "
            f"{{&instance->{member_expression(variable.member)}, "
            f"{_data_type_tag(package, variable.type_name)}, {writable}}};"
        )
    lines.extend(["}", "", CPP_END, f"#endif  /* {guard} */"])
    return "\n".join(lines)


def generate_c_headers(
    reduction: Reduction,
    output_dir: str | Path,
    *,
    prefix: str | None = None,
) -> list[Path]:
    """Write the C interface headers of ``reduction`` into ``output_dir``.

    ``reduction`` is the interface model of the one component; it already fixes
    the array index base. ``prefix`` defaults to the package name and decides
    the file names and the C type names. The returned list starts with the
    common header, followed by the component header. The component header
    carries a ``<PREFIX>_<COMPONENT>_GUID`` macro with the same guid the
    modelDescription generator writes, including a caller-supplied
    ``reduction.identity.guid``.
    """
    reduction = resolve(reduction)
    package = prefix or reduction.package
    component = reduction.component
    identity = reduction.identity

    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)

    written: list[Path] = []

    common_path = directory / common_header_name(package)
    common_path.write_text(
        interface_common_header(package, component), encoding="utf-8"
    )
    written.append(common_path)

    path = directory / component_header_name(package, component.name)
    path.write_text(
        component_header(
            package,
            component,
            model_name=identity.model_name,
            guid=identity.guid,
        ),
        encoding="utf-8",
    )
    written.append(path)

    return written
