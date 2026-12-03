---
id: CP-002
type: capability
title: Variable model
summary: The caller's reduction fixes one variable set, and every representation presents the same names, types, causality, starts, and value references, including producer-supplied enums and units; regeneration cannot add, drop, or rename a variable.
date: 2026-12-02
status: current
---

# Variable model

## Purpose

An integrator building the input reduction uses this node to know that the artifacts will carry one consistent variable set; without it, the same interface could be named or numbered differently in each output.

---

A caller-built `Reduction` fixes one variable set before any artifact is written; no representation adds, drops, or renames a variable, and regeneration cannot. Every output presents the same names, types, causality, starts, and value references. A variable may pin its value reference; otherwise the interface assigns the smallest free non-negative integer in declaration order, and `index` is its 1-based declaration position. The registry resolves both before dispatch.

A producer may supply each variable's unit, display unit, and initial, and each component's enumerations and unit definitions; all pass through verbatim and are never authored here (`INFO-018`). All six representations carry that enum and unit data: modelDescription, C headers and runtime, Modelica, SysML, and Python. How the set is composed is the input model's design (`INFO-003`); header first-use order is `INFO-006`'s.

It fails if the same reduction yields a different variable name, type, causality, start, or value reference on regeneration.
