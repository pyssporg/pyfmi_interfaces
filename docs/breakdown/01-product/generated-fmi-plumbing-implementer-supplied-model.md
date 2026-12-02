---
id: CP-005
type: capability
title: Generated FMI plumbing, implementer-supplied model
summary: The runtime implements the FMI 2.0 CoSimulation entry points from the variable set; equations and event logic stay in a model file the generator creates once.
date: 2026-12-02
status: current
---

# Generated FMI plumbing, implementer-supplied model

## Purpose

An implementer deciding what they must write uses this node to know the runtime covers the FMI plumbing; without it, they cannot tell generated code from model code they own.

---

The generated runtime implements the FMI 2.0 CoSimulation entry points the variable set requires, so the implementer supplies only model behaviour. Every variable is reachable through its value reference, with parameters settable only before initialization ends, inputs at any time, and outputs read-only (`CP-002`).

Equations and integration belong in a model file the generator creates once and never rewrites; regeneration replaces the generated plumbing and modelDescription whole while the implementer's implementation stays untouched. The concrete seam between generated code and model code is `INFO-015`'s contract.

The library does not compile the runtime or package the result. The implementer builds the binary and packages the `.fmu` afterward (`CP-001`, `INFO-008`). Unsupported features such as FMU state, derivatives, and the event entry points are reported as errors rather than silently ignored.
