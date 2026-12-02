"""SysML v2 views generated from a reduction.

The family is an output emitter only: it reads the caller-built
:class:`~pyfmi_interfaces.core.Reduction` through ``core`` and never parses
SysML. :func:`generate_sysml` writes the view; :func:`render_sysml` returns its
text for tests and consumers that do their own writing.
"""

from __future__ import annotations

from pyfmi_interfaces.sysml.export import generate_sysml, render_sysml

REPRESENTATIONS = (
    ("sysml", "SysML v2 interface view", generate_sysml),
)

__all__ = ["REPRESENTATIONS", "generate_sysml", "render_sysml"]
