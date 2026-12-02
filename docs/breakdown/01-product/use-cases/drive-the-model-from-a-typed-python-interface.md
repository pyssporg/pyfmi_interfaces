---
id: CP-012
type: capability
title: Drive the model from a typed Python interface
summary: A Python harness imports a typed interface and its canonical data and resolves every variable without the authoring package.
date: 2026-12-02
status: current
---

# Drive the model from a typed Python interface

## Purpose

A Python harness author importing the generated interface uses this scenario to know every variable is reachable as a typed value; without it, they parse the FMU or import the authoring package.

---

The Python harness author asks: "give me a typed interface and its canonical data I can import without the authoring package."

They receive a module that exposes the interface as typed objects, with lookups by name and by value reference, beside canonical data it loads at import. The typed view presents the same variable set as the other representations (`CP-002`), for a harness that would otherwise parse the FMU or rebuild the interface by hand (`CP-006`).

It fits a Python test or simulation harness: the module imports on its own, and equal interfaces produce byte-identical data.

It strains as a simulation: the module describes the interface, not the model, so behaviour stays implementer-supplied (`CP-005`). Ambiguous keys and values that cannot be represented safely are refused, with the owning conditions in the Python leaf (`CP-003`, `INFO-022`).

Done for the harness: it imports the module, resolves every variable by name or value reference, and the loaded data equals the canonical file.
