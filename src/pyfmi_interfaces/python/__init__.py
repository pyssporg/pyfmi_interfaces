"""A generated Python representation of a reduction.

The family is an output emitter only: it reads the caller-built
:class:`~pyfmi_interfaces.core.Reduction` through ``core`` and writes a thin
Python loader over the canonical JSON mapping of
:mod:`pyfmi_interfaces.model_interface`. The loader builds the typed
:class:`~pyfmi_interfaces.model_interface.ModelInterface` and
:class:`~pyfmi_interfaces.model_interface.ModelIndex` at import from its sibling
JSON; ``include_reduction=True`` adds an optional compatibility ``reduction()``
that lazily imports ``core``. :func:`generate_python_model` writes both files;
:func:`render_python_model` returns the loader text for consumers that do their
own writing.
"""

from __future__ import annotations

from pyfmi_interfaces.python.export import (
    generate_python_model,
    render_python_model,
)

REPRESENTATIONS = (
    (
        "python",
        "Generated Python loader and canonical JSON interface",
        generate_python_model,
    ),
)

__all__ = ["REPRESENTATIONS", "generate_python_model", "render_python_model"]
