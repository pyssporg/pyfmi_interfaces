"""The shared Reduction surface every representation family builds on.

Families import the variable model, the primitive spelling tables, the export
identity, the representation seam, and the bundled headers here; core imports
no family, so the dependency arrow points one way.
"""

from __future__ import annotations

from pyfmi_interfaces.core.annotations import Annotation, AnnotationError
from pyfmi_interfaces.core.identity import (
    DEFAULT_GENERATION_TIME,
    FMI_VERSION,
    GENERATION_TIME_FORMAT,
    GUID_NAMESPACE,
    model_guid,
    format_generation_time,
    guid,
    resolve_guid,
    utc_now,
)
from pyfmi_interfaces.core.model import (
    Component,
    Enumeration,
    Experiment,
    ExportIdentity,
    Field,
    PortGroup,
    Reduction,
    UnitDefinition,
    Variable,
    check_unique,
    parameter_variables,
    port_is_flat,
    port_variables,
    resolve,
)
from pyfmi_interfaces.core.representation import (
    Representation,
    export,
    export_all,
    register,
    representations,
)
from pyfmi_interfaces.core.resources import fmi2_headers
from pyfmi_interfaces.core.spelling import (
    CPP_TYPES,
    C_TYPES,
    DATA_TYPE_TAGS,
    DISCRETE_TYPES,
    INPUT_START,
    MODELICA_TYPES,
    c_type,
    default_start,
    format_start,
    modelica_type,
    sanitize_identifier,
)

__all__ = [
    "CPP_TYPES",
    "C_TYPES",
    "DATA_TYPE_TAGS",
    "Annotation",
    "AnnotationError",
    "DEFAULT_GENERATION_TIME",
    "DISCRETE_TYPES",
    "INPUT_START",
    "MODELICA_TYPES",
    "Component",
    "Enumeration",
    "Experiment",
    "ExportIdentity",
    "FMI_VERSION",
    "Field",
    "GENERATION_TIME_FORMAT",
    "GUID_NAMESPACE",
    "PortGroup",
    "Reduction",
    "Representation",
    "UnitDefinition",
    "Variable",
    "c_type",
    "check_unique",
    "default_start",
    "model_guid",
    "export",
    "export_all",
    "fmi2_headers",
    "format_generation_time",
    "format_start",
    "guid",
    "modelica_type",
    "parameter_variables",
    "port_is_flat",
    "port_variables",
    "register",
    "representations",
    "resolve",
    "resolve_guid",
    "sanitize_identifier",
    "utc_now",
]
