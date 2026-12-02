---
id: CP-002
type: capability
title: Variable model
summary: The caller's reduction fixes one variable set, and every representation presents the same names, types, causality, and starts for it.
date: 2026-12-02
status: current
---

# Variable model

## Purpose

An integrator building the input reduction uses this node to know that the artifacts will carry one consistent variable set; without it, the same interface could be named or numbered differently in each output.

---

A caller-built `Reduction` fixes one variable set before any artifact is written;
no representation adds, drops, or renames a variable. Every output presents those
variables with the same names, types, causality, and starts, and value references
are unique within each component.

The set covers typed parameters, fixed lists expanded to scalars, port fields
under dotted names, discrete non-Real values, and inputs that carry a neutral
start while outputs omit one. A producer may also supply each variable's `unit`
and `initial`; both pass through to the FMI document verbatim and are never
authored or inferred here. How that set is composed and numbered is the input
model's design (`INFO-003`); the generated header's first-use order is
`INFO-006`'s.
