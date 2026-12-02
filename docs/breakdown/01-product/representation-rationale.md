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

The six built-ins serve different consumer environments; they are not alternative renderings of one file (`CP-001`). A form belongs when its consumer would otherwise hand-translate the interface; the table names that consumer and the cost of removing the form.

| Representation | Consumer and environment | Why it exists |
|---|---|---|
| `model-description` | FMI hosts, master algorithms, and `pyfmi package` | The machine-readable FMI 2.0 interface FMI hosts read; `pyfmi package` has no input without it (`INFO-005`, `INFO-008`). |
| `c` | C implementers and hosts linking the model | Carries the value-reference map, typed payloads, and per-component headers, so a host does not guess names, directions, or layouts and fail to link (`INFO-006`). |
| `runtime` | C++ implementers who want the FMI entry points supplied | Implements the FMI 2.0 CoSimulation entry points and a five-hook seam, so equations and event logic stay implementer-owned (`INFO-015`, `CP-005`). |
| `modelica` | Modelica modelers and tools | Ships connectors and a generated partial interface model the implementer-owned model extends, so a modeler does not translate ports and parameters by hand (`INFO-007`). |
| `sysml` | Modelers reading the interface in SysML v2 tooling | Gives a `.sysml` view of parts and ports with no FMI IDs, guids, or value references: the interface, not the executable bindings (`INFO-021`). |
| `python` | Python harnesses, scripts, and tests | Gives a typed `ModelInterface`/`ModelIndex` and canonical JSON importable without the authoring core, so a consumer neither parses an FMU nor imports authoring dataclasses (`INFO-022`). |

The registry can add a representation, which earns a row on the same test (`INFO-023`). `.fmu` packaging is absent: it consumes a built modelDescription and binary, not a `Reduction`, so it follows export (`CP-001`, `INFO-009`).
