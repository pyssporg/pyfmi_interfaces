---
id: CP-006
type: capability
title: Representation rationale
summary: Each built-in representation serves a different consumer environment, so the six are distinct deliverables rather than format variants of one artifact.
date: 2026-12-02
status: current
---

# Representation rationale

## Purpose

An implementer or integrator choosing which artifact to generate uses this node to match each representation to the toolchain that consumes it; without it, the six forms read as interchangeable format variants and a redundant export looks justified.

---

The six built-ins serve different consumer environments; they are not renderings of one file (`CP-001`). A form belongs when its consumer would otherwise hand-translate the interface, so each row names that consumer and why the form exists.

| Representation | Consumer and environment | Why it exists |
|---|---|---|
| `model-description` | FMI hosts and `pyfmi package` | The FMI 2.0 interface hosts read (`INFO-005`). |
| `c` | C implementers and linking hosts | The value-reference map and typed per-component layouts a host links against (`INFO-006`). |
| `runtime` | C++ implementers wanting the entry points supplied | CoSimulation entry points and a five-hook seam keeping model behaviour implementer-owned (`INFO-015`, `CP-005`). |
| `modelica` | Modelica modelers and tools | Connectors and a partial interface model the implementer extends (`INFO-007`). |
| `sysml` | SysML v2 modelers | A parts-and-ports view with no FMI IDs, guids, or value references (`INFO-021`). |
| `python` | Python harnesses and tests | A typed `ModelInterface`/`ModelIndex` and canonical JSON importable without the authoring core (`INFO-022`). |

`.fmu` packaging is excluded because it consumes a modelDescription and binary, not a `Reduction` (`INFO-008`).
