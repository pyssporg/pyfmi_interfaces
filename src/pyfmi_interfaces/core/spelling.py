"""How an FMI primitive is spelled in every generated artifact.

All four spelling tables — C, C++, ``*_DataType`` tag, and Modelica — live in
this one module on purpose. The commitment that every generator reads one
shared variable set only holds if the generators also share the primitive
spelling: distributing the tables into the artifact families would let the C
header, the runtime, and the Modelica connector disagree about what a ``Real``
is. A new primitive is added once, here.
"""

from __future__ import annotations

import re
from math import isfinite

#: FMI primitive name to C type used by the generated headers.
C_TYPES = {
    "Real": "double",
    "Integer": "int",
    "Boolean": "bool",
    "String": "const char*",
    "Enumeration": "int",
}

#: FMI primitive name to the C++ member type used inside ``*_Instance``.
CPP_TYPES = {
    "Real": "double",
    "Integer": "int",
    "Boolean": "bool",
    "String": "std::string",
    "Enumeration": "int",
}

#: FMI primitive name to the generated ``*_DataType`` enumerator suffix.
DATA_TYPE_TAGS = {
    "Real": "REAL",
    "Integer": "INTEGER",
    "Boolean": "BOOLEAN",
    "String": "STRING",
    "Enumeration": "ENUMERATION",
}

#: FMI 2.0 allows ``continuous`` variability only for Real variables.
DISCRETE_TYPES = ("Integer", "Boolean", "String", "Enumeration")

#: FMI 2.0 requires a start value on inputs; the caller authors none, so the
#: neutral zero value of each primitive stands in.
INPUT_START = {
    "Real": 0.0,
    "Integer": 0,
    "Boolean": False,
    "String": "",
    "Enumeration": 0,
}

#: FMI primitive name to the Modelica type used in connectors.
MODELICA_TYPES = {
    "Real": "Real",
    "Integer": "Integer",
    "Boolean": "Boolean",
    "String": "String",
}


def c_type(type_name: str, *, cpp: bool = False) -> str:
    """C or C++ storage type for an FMI primitive."""
    table = CPP_TYPES if cpp else C_TYPES
    return table.get(type_name, table["Real"])


def modelica_type(type_name: str) -> str:
    """Modelica type for an FMI primitive (unknown types keep their name)."""
    return MODELICA_TYPES.get(type_name, type_name)


def default_start(type_name: str) -> object | None:
    """Neutral zero start FMI 2.0 requires on a writable input.

    One table, one lookup: every producer that must supply a start for an
    input without an authored value reads this instead of repeating the
    primitive-to-zero map. An unknown primitive keeps ``None``.
    """
    return INPUT_START.get(type_name)


def format_start(type_name: str, value: object | None) -> str | None:
    """Format one typed start value as the FMI ``start`` text.

    One spelling for every producer. The XML codec writes this text as the
    attribute value, the C header and Modelica generator re-quote a String
    themselves, and the generated Python view keeps it verbatim. A Real uses the
    shortest decimal that round-trips to the same double; a String is raw, never
    quoted, because quoting belongs to the consumer.
    """
    if value is None:
        return None
    if type_name == "Boolean":
        if isinstance(value, str):
            enabled = value.strip().lower() in ("true", "1")
        else:
            enabled = bool(value)
        return "true" if enabled else "false"
    if type_name == "String":
        return str(value)
    if type_name in ("Integer", "Enumeration"):
        return str(int(value))
    number = float(value)
    if not isfinite(number):
        raise ValueError(f"non-finite floating point start: {value!r}")
    return repr(number)


def sanitize_identifier(text: str) -> str:
    """Upper-case a dotted or bracketed name into a C identifier fragment."""
    return re.sub(r"[^0-9A-Za-z]", "_", text).upper()
