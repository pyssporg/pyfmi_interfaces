"""The representation seam: one registry for every representation of a Reduction.

A :class:`Representation` pairs a stable name and a description with the
``generate_*`` function that writes it. Families declare their representations;
the package facade registers them, so a new representation in an existing family
is one tuple entry and a new family adds one facade registration line. Core
imports no family.

:func:`export` runs one registered representation into the given directory, and
:func:`export_all` runs a selection, each into its own
``<output_dir>/<name>/`` directory.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path

from pyfmi_interfaces.core.model import Reduction, check_unique, resolve

#: A representation name is a registry key and an ``export_all`` directory.
#: Reject separators and the two special directory entries.
SAFE_NAME = re.compile(r"^(?!\.\.?$)[A-Za-z0-9_.-]+$")


@dataclass(frozen=True)
class Representation:
    """One output representation of a reduction and the exporter that writes it."""

    name: str
    description: str
    export: Callable[..., list[Path]]


_REGISTRY: dict[str, Representation] = {}


def register(representation: Representation) -> None:
    """Add ``representation`` to the registry.

    A name and a description are required. Registering an equal object again is
    idempotent; the same name with a different object is a ``ValueError``.
    """
    if not representation.name:
        raise ValueError("Representation name must be non-empty")
    if not SAFE_NAME.fullmatch(representation.name):
        raise ValueError(
            f"Representation name {representation.name!r} must be one safe "
            "directory token"
        )
    if not representation.description:
        raise ValueError(
            f"Representation {representation.name!r} needs a description"
        )
    existing = _REGISTRY.get(representation.name)
    if existing is not None and existing != representation:
        raise ValueError(
            f"Representation {representation.name!r} is already registered"
        )
    _REGISTRY[representation.name] = representation


def representations() -> tuple[Representation, ...]:
    """Every registered representation, in registration order."""
    return tuple(_REGISTRY.values())


def _get(name: str) -> Representation:
    representation = _REGISTRY.get(name)
    if representation is None:
        available = ", ".join(_REGISTRY)
        raise ValueError(
            f"No representation named {name!r}; choose from: {available}"
        )
    return representation


def export(
    reduction: Reduction,
    output_dir: str | Path,
    *,
    representation: str,
    **options: object,
) -> list[Path]:
    """Write one representation of ``reduction`` with its exporter options."""
    reduction = resolve(reduction)
    check_unique(reduction)
    return _get(representation).export(reduction, output_dir, **options)


def export_all(
    reduction: Reduction,
    output_dir: str | Path,
    *,
    names: Iterable[str] | None = None,
    options: Mapping[str, Mapping[str, object]] | None = None,
) -> dict[str, list[Path]]:
    """Write several representations, each into ``<output_dir>/<name>/``.

    ``names`` defaults to every registered representation; a bare string is one
    name. Every selected name is validated before anything is written, so an
    unknown name leaves no partial output. ``options`` maps a representation
    name to that exporter's keyword arguments. The result keeps the selected
    order.
    """
    if names is None:
        selected = list(_REGISTRY)
    elif isinstance(names, str):
        selected = [names]
    else:
        selected = list(names)

    for name in selected:
        _get(name)

    reduction = resolve(reduction)
    check_unique(reduction)

    per_name = options or {}
    root = Path(output_dir)
    return {
        name: _get(name).export(
            reduction,
            root / name,
            **dict(per_name.get(name, {})),
        )
        for name in selected
    }
