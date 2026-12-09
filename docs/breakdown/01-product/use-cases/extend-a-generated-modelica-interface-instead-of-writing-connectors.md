---
id: CP-010
type: capability
title: Extend a generated Modelica interface instead of writing connectors
summary: A Modelica modeler extends a partial interface model and its directed ports, flat scalars or structured connectors, leaving equations in an implementer-owned model.
date: 2026-12-02
status: current
---

# Extend a generated Modelica interface instead of writing connectors

## Purpose

A Modelica modeler importing the generated package uses this scenario to know which half they extend; without it, they rewrite connectors or mistake the package for a runnable FMU.

---

The Modelica modeler asks: "give me the connectors and a partial interface model I extend with equations."

They receive a package holding one connector per structured port definition and, for the component, a partial interface model with its parameters, a bare scalar per flat port, and a directed connector instance per structured port, beside an empty model to extend. The package presents the same variable set and directions as the other representations (`CP-002`), for a Modelica tool that would otherwise hand-build connectors (`CP-006`).

It fits model authoring inside a Modelica tool: regeneration replaces the generated interface halves whole while the implementer-owned model keeps its equations.

It strains where the modeler expects an FMU: the package is source, not a compiled unit and not a wrapper around a binary (`INFO-007`, `INFO-018`). Connector direction, aliasing, and array multiplicity are the package contract's (`INFO-007`).

Done for the modeler: the package loads with every port facing the right direction, and they extend the partial model without redefining a connector.
