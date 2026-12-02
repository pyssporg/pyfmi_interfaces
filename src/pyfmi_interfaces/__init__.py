"""Generate interface representations from a reduced interface model.

The caller supplies the reduction; this package is a pure representation
generator. Each representation pairs a stable name with one exporter, and the
registry can run them by name:

- :func:`representations` — every registered representation, in fixed order
- :func:`export` — write one named representation into an output directory
- :func:`export_all` — write several, each into ``<output_dir>/<name>/``
- :func:`register` — add a family representation to the registry
- :class:`Representation` — a name, a description, and its exporter

The built-in exporters are also public as one function per representation:

- :func:`generate_model_description` — ``modelDescription.xml``
- :func:`generate_c_headers` — C interface headers
- :func:`generate_c_runtime` — C++17 FMI 2.0 CoSimulation runtime
- :func:`generate_modelica` — Modelica connectors and package files
- :func:`generate_python_model` — a generated Python representation of the
  reduction
- :func:`generate_sysml` — a simple SysML v2 view of the reduction
- :func:`select_component` — the exported-component selection rule
- :func:`fmi2_headers` — the bundled FMI 2.0 standard C headers
- :class:`Annotation` — a tool id plus a validated verbatim XML payload
- :class:`ModelDescription` / :class:`ModelDescriptionXmlCodec` — the
  annotation-aware FMI 2.0 document view and its one canonical emitter
- :class:`ModelInterface` / :class:`ModelIndex` — the stable static interface
  view and its component-qualified index

Every exporter accepts a :class:`Reduction` and runs from that input alone. The
``.fmu`` archive is written by ``pyssp_standard``'s ``FMU`` facade; packaging
consumes a built modelDescription and binary, so it is not a representation.
Import ``FMU`` from ``pyssp_standard`` and call ``FMU.package``.

The stable static-interface types are imported eagerly; the authoring and
artifact families load on first access, so importing a generated static view
does not import :mod:`pyfmi_interfaces.core`.
"""

from __future__ import annotations

from importlib import import_module
from typing import TYPE_CHECKING

from pyfmi_interfaces.model_interface import (
    InterfaceAttribute,
    InterfaceComponent,
    InterfaceExperiment,
    InterfaceField,
    InterfaceIdentity,
    InterfacePort,
    InterfaceVariable,
    ModelIndex,
    ModelInterface,
)

if TYPE_CHECKING:
    from pyfmi_interfaces.c import generate_c_headers, generate_c_runtime
    from pyfmi_interfaces.core import (
        Annotation,
        AnnotationError,
        Component,
        Experiment,
        ExportIdentity,
        Reduction,
        Representation,
        Variable,
        export,
        export_all,
        fmi2_headers,
        register,
        representations,
        select_component,
    )
    from pyfmi_interfaces.model_description import (
        ModelDescription,
        ModelDescriptionXmlCodec,
        generate_model_description,
    )
    from pyfmi_interfaces.modelica import generate_modelica
    from pyfmi_interfaces.python import generate_python_model
    from pyfmi_interfaces.sysml import generate_sysml

__version__ = "0.6.0"

#: Public authoring and exporter names, loaded on first attribute access.
_LAZY_IMPORTS: dict[str, tuple[str, str]] = {
    "Annotation": ("pyfmi_interfaces.core", "Annotation"),
    "AnnotationError": ("pyfmi_interfaces.core", "AnnotationError"),
    "Component": ("pyfmi_interfaces.core", "Component"),
    "Experiment": ("pyfmi_interfaces.core", "Experiment"),
    "ExportIdentity": ("pyfmi_interfaces.core", "ExportIdentity"),
    "ModelDescription": (
        "pyfmi_interfaces.model_description",
        "ModelDescription",
    ),
    "ModelDescriptionXmlCodec": (
        "pyfmi_interfaces.model_description",
        "ModelDescriptionXmlCodec",
    ),
    "Reduction": ("pyfmi_interfaces.core", "Reduction"),
    "Representation": ("pyfmi_interfaces.core", "Representation"),
    "Variable": ("pyfmi_interfaces.core", "Variable"),
    "export": ("pyfmi_interfaces.core", "export"),
    "export_all": ("pyfmi_interfaces.core", "export_all"),
    "fmi2_headers": ("pyfmi_interfaces.core", "fmi2_headers"),
    "generate_c_headers": ("pyfmi_interfaces.c", "generate_c_headers"),
    "generate_c_runtime": ("pyfmi_interfaces.c", "generate_c_runtime"),
    "generate_model_description": (
        "pyfmi_interfaces.model_description",
        "generate_model_description",
    ),
    "generate_modelica": (
        "pyfmi_interfaces.modelica",
        "generate_modelica",
    ),
    "generate_python_model": (
        "pyfmi_interfaces.python",
        "generate_python_model",
    ),
    "generate_sysml": ("pyfmi_interfaces.sysml", "generate_sysml"),
    "register": ("pyfmi_interfaces.core", "register"),
    "representations": ("pyfmi_interfaces.core", "representations"),
    "select_component": ("pyfmi_interfaces.core", "select_component"),
}

#: Names whose first access must also install the built-in representations.
_REGISTRY_NAMES = frozenset(
    {"export", "export_all", "register", "representations"}
)

_BUILTINS_REGISTERED = False


def _register_builtin_representations() -> None:
    """Register every family's representations in the fixed public order."""
    global _BUILTINS_REGISTERED
    if _BUILTINS_REGISTERED:
        return
    from pyfmi_interfaces.c import REPRESENTATIONS as C_REPRESENTATIONS
    from pyfmi_interfaces.core import Representation, register
    from pyfmi_interfaces.model_description import (
        REPRESENTATIONS as MODEL_DESCRIPTION_REPRESENTATIONS,
    )
    from pyfmi_interfaces.modelica import (
        REPRESENTATIONS as MODELICA_REPRESENTATIONS,
    )
    from pyfmi_interfaces.python import (
        REPRESENTATIONS as PYTHON_REPRESENTATIONS,
    )
    from pyfmi_interfaces.sysml import (
        REPRESENTATIONS as SYSML_REPRESENTATIONS,
    )

    declarations = (
        *MODEL_DESCRIPTION_REPRESENTATIONS,
        *C_REPRESENTATIONS,
        *MODELICA_REPRESENTATIONS,
        *SYSML_REPRESENTATIONS,
        *PYTHON_REPRESENTATIONS,
    )
    for name, description, exporter in declarations:
        register(Representation(name, description, exporter))
    _BUILTINS_REGISTERED = True


def __getattr__(name: str) -> object:
    """Load one public authoring or exporter name on first access."""
    if name in _REGISTRY_NAMES:
        _register_builtin_representations()
    try:
        module_name, attribute = _LAZY_IMPORTS[name]
    except KeyError:
        raise AttributeError(
            f"module {__name__!r} has no attribute {name!r}"
        ) from None
    value = getattr(import_module(module_name), attribute)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    """List public names without importing their modules."""
    return sorted(set(globals()) | set(__all__))


__all__ = [
    "Annotation",
    "AnnotationError",
    "Component",
    "Experiment",
    "ExportIdentity",
    "InterfaceAttribute",
    "InterfaceComponent",
    "InterfaceExperiment",
    "InterfaceField",
    "InterfaceIdentity",
    "InterfacePort",
    "InterfaceVariable",
    "ModelDescription",
    "ModelDescriptionXmlCodec",
    "ModelIndex",
    "ModelInterface",
    "Reduction",
    "Representation",
    "Variable",
    "__version__",
    "export",
    "export_all",
    "fmi2_headers",
    "generate_c_headers",
    "generate_c_runtime",
    "generate_model_description",
    "generate_modelica",
    "generate_python_model",
    "generate_sysml",
    "register",
    "representations",
    "select_component",
]
