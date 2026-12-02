---
id: CP-001
type: capability
title: Representation contract
summary: Six peer representations share one caller-built reduction as their only model input; .fmu packaging is separate and delegates its archive.
date: 2026-12-02
status: current
---

# Representation contract

## Purpose

An integrator choosing artifacts uses this node to see the six representations and their one shared input; without it, packaging is mistaken for a seventh representation.

---

The package promises six peer representations of one caller-built `Reduction`: modelDescription XML, C interface headers, a C++ runtime, a Modelica package, a SysML v2 interface view, and a typed Python interface module with a canonical JSON view. All six read that single reduction as their only model input and return the artifacts they write. No exporter consumes another representation's output as an input or parses its own output back; the C runtime reuses its family's header emitter, and the generated Python module loads its sibling canonical JSON by design.

Because all six derive from the same reduction, they present one variable set, not six independently derived ones (`CP-002`). They promise a shared input, not identical content. Registration, naming, and fixed order are `INFO-023`'s; agreement evidence is `TEST-002`'s, and each form's distinct consumer is `CP-006`'s.

`.fmu` packaging is not a representation: `pyfmi package` delegates archive assembly to `pyssp_standard`'s `FMU` facade, so this package writes no archive (`INFO-008`).

It fails if an exporter invents or re-derives a variable outside the reduction.
