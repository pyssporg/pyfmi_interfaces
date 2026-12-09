---
id: INFO-007
type: info
title: Modelica generation
summary: generate_modelica writes a configurable package, nested under any within path with minimal enclosing packages, with enumeration types, unit modifiers, flat scalar ports beside undirected connectors for structured ports, and the component's generated and implementer-owned models.
date: 2026-12-02
status: current
---

# Modelica generation

## Purpose

A modeler importing the generated Modelica package uses this contract to know the file layout and which halves are generated versus implementer-owned; without it, the implementer edits plumbing or the package is mistaken for an FMU.

---

`generate_modelica()` writes one package under `<output>/<package>/`, default `GeneratedInterfaces` (`modelica/package.py:418`). `package.mo` carries `within` and the Modelica 4.0.0 `uses` annotation; `package.order` lists `Interfaces`, `GeneratedInterfaces`, then the component's interface model and model; `Interfaces.mo` holds the four primitive aliases; `GeneratedInterfaces.mo` declares one `connector` per distinct structured port definition (a flat `value`-only scalar definition emits none, because no nested instance uses it) and one `type ... = enumeration(...)` per named enumeration (`modelica/package.py:392`, `modelica/package.py:379`).

A non-default `within` nests the root at `<output>/<within path>/<package>/` and also writes the minimal enclosing packages plus their `package.order` files, so the hierarchy loads from its top. The configured `within` appears only in the generated root `package.mo`; each enclosing package carries only its own structural clause.

For the component, `<Name>_Interface.mo` is a `partial model` with one `parameter` per reduction parameter with its value or unbound, plus one declaration per port, regenerated whole (`modelica/package.py:295`): a flat port emits a bare scalar declaration named for the port, a structured port emits a connector instance (`modelica/package.py:300`). An enumeration parameter is typed by its declared type, qualified `<Generated>.<enum>`, and its start is the authored item name rather than the integer (`modelica/package.py:158`). `<Name>.mo` extends `<Name>_Interface` with an empty `equation` and TODO, created once and never rewritten (`modelica/package.py:312`).

A flat port follows the central `port_is_flat` rule: exactly one contributed variable named after the port (`core/model.py:310`), equivalently one `value` field with no array. Its bare declaration uses `modelica_type` for a primitive or `<Generated>.<enum>` for an Enumeration, with the field's `(unit=..., displayUnit=...)` (`modelica/package.py:272`). Structured connectors stay undirected; their port instances carry `input`/`output`, or nothing for `inout` or undirected (`modelica/package.py:300`). A parameter or connector field carries `(unit=..., displayUnit=...)` when the producer supplied either; a parameter falls back from the field to its derived variables (`modelica/package.py:113`). Keyword-named ports gain a trailing underscore; fields keep type and array size as `[N]` multiplicity, never expanded into scalars (`modelica/package.py:125`). Two usages of one port definition with disagreeing fields, or one enumeration name with differing items inside the component, are refused with a `ValueError` before anything is written (`modelica/package.py:86`, `modelica/package.py:188`). `package` and `within` are configuration, and all names come from the `Reduction` (`modelica/package.py:418`). It is not an FMU: no export annotation, no executable; a wrapper around a compiled FMU is a non-goal (`INFO-018`).
