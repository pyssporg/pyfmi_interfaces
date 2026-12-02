"""A generated Python representation of a reduction.

The family is an output emitter only: it reads the caller-built
:class:`~pyfmi_interfaces.core.Reduction` through ``core`` and writes a Python
module that rebuilds the same reduction as :mod:`pyfmi_interfaces.core`
dataclasses. :func:`generate_python_model` writes the module;
:func:`render_python_model` returns its text for consumers that do their own
writing.
"""

from __future__ import annotations

from pyfmi_interfaces.python.export import (
    generate_python_model,
    render_python_model,
)

REPRESENTATIONS = (
    ("python", "Generated Python model module", generate_python_model),
)

__all__ = ["REPRESENTATIONS", "generate_python_model", "render_python_model"]
