"""Modelica interface package generation from a Reduction."""

from __future__ import annotations

from pyfmi_interfaces.modelica.package import (
    DEFAULT_PACKAGE,
    generate_modelica,
)

REPRESENTATIONS = (
    (
        "modelica",
        "Modelica connector package and implementer models",
        generate_modelica,
    ),
)

__all__ = ["DEFAULT_PACKAGE", "REPRESENTATIONS", "generate_modelica"]
