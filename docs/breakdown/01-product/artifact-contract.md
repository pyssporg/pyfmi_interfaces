---
id: CP-001
type: capability
title: Representation contract
summary: Six peer representations of one reduction share the same input, while .fmu packaging stays separate.
date: 2026-12-02
status: current
---

# Representation contract

## Purpose

An integrator choosing artifacts uses this node to see the six representations and their one shared input; without it, packaging is mistaken for a seventh representation.

---

The package promises six peer representations of one caller-built `Reduction`: modelDescription XML, C interface headers, a C++ runtime, a Modelica package, a SysML v2 interface view, and a typed Python interface module with a canonical JSON view. All six read that single reduction as their only model input and return the artifacts they write; none consumes another representation, and none parses its own output back.

Because all six derive from the same reduction, they present one variable set, not six independently derived ones (`CP-002`). Asking for one or all returns the same interface in different forms.

`.fmu` packaging is deliberately not a representation. It takes an already generated modelDescription and a built binary and wraps them into an archive; it is the caller's separate step, and this package writes no archive itself (`INFO-008`).

The promise is peer status and a shared input, not identical content: each representation carries what its format can. `INFO-023` owns registration, naming, and order; `TEST-002` the evidence of agreement; `CP-006` why each form serves a distinct consumer.
