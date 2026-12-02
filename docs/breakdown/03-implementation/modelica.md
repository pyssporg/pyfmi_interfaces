---
id: INFO-007
type: info
title: Modelica generation
summary: generate_modelica writes a configurable root package with undirected connectors plus, per component, a generated partial model whose port instances carry direction, and an implementer-owned model created once.
date: 2026-12-02
status: current
---

# Modelica generation

## Purpose

A modeler importing the generated Modelica package uses this contract to know the file layout and which halves are generated versus implementer-owned; without it, the implementer edits plumbing or the package is mistaken for an FMU.

---

`generate_modelica()` writes one package under `<output>/<package>/`, default `GeneratedInterfaces` (`modelica/package.py:229`). `package.mo` carries `within` and the Modelica 4.0.0 `uses` annotation; `package.order` lists `Interfaces`, `GeneratedInterfaces`, then each component's interface model and model; `Interfaces.mo` holds the four primitive aliases; `GeneratedInterfaces.mo` declares one `connector` per distinct port definition (`modelica/package.py:189`).

Per component, `<Name>_Interface.mo` is a `partial model` with one `parameter` per reduction parameter with its value or unbound, plus one connector instance per port, regenerated whole (`modelica/package.py:146`). `<Name>.mo` extends `<Name>_Interface` with an empty `equation` and TODO, created once and never rewritten (`modelica/package.py:160`).

Connectors stay undirected; the port instances carry `input`/`output`, or nothing for `inout` or undirected (`modelica/package.py:17`). Keyword-named ports gain a trailing underscore; fields keep type and array size, arrays expanding to scalars (`modelica/package.py:69`). `package` and `within` are configuration, the latter nesting the root and carried only in the root `package.mo`, and all names come from the `Reduction` (`modelica/package.py:229`). It is not an FMU: no export annotation, no executable; a wrapper around a compiled FMU is a non-goal (`INFO-018`).
