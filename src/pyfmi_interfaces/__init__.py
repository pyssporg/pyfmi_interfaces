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

Every exporter accepts a :class:`Reduction` and runs from that input alone. The
``.fmu`` archive is written by ``pyssp_standard``'s ``FMU`` facade; packaging
consumes a built modelDescription and binary, so it is not a representation.
Import ``FMU`` from ``pyssp_standard`` and call ``FMU.package``.
"""

from pyfmi_interfaces.c import (
    REPRESENTATIONS as C_REPRESENTATIONS,
    generate_c_headers,
    generate_c_runtime,
)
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
    REPRESENTATIONS as MODEL_DESCRIPTION_REPRESENTATIONS,
    ModelDescription,
    ModelDescriptionXmlCodec,
    generate_model_description,
)
from pyfmi_interfaces.modelica import (
    REPRESENTATIONS as MODELICA_REPRESENTATIONS,
    generate_modelica,
)
from pyfmi_interfaces.python import (
    REPRESENTATIONS as PYTHON_REPRESENTATIONS,
    generate_python_model,
)
from pyfmi_interfaces.sysml import (
    REPRESENTATIONS as SYSML_REPRESENTATIONS,
    generate_sysml,
)

__version__ = "0.5.3"


def _register_builtin_representations() -> None:
    """Register every family's representations in the fixed public order."""
    declarations = (
        *MODEL_DESCRIPTION_REPRESENTATIONS,
        *C_REPRESENTATIONS,
        *MODELICA_REPRESENTATIONS,
        *SYSML_REPRESENTATIONS,
        *PYTHON_REPRESENTATIONS,
    )
    for name, description, exporter in declarations:
        register(Representation(name, description, exporter))


_register_builtin_representations()

__all__ = [
    "Annotation",
    "AnnotationError",
    "Component",
    "Experiment",
    "ExportIdentity",
    "ModelDescription",
    "ModelDescriptionXmlCodec",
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
