---
id: IMP-001
type: imp
title: Interface hash for the exported artifact set
summary: Proposal: emit a deterministic hash of the reduced variable set so a consumer can tell an interface changed while the guid stays frozen
date: 2026-12-02
status: suggested
---

# Interface hash for the exported artifact set

## Purpose

The maintainer weighing change detection uses this proposal to scope an interface hash beside the frozen guid; without it, a consumer caching references misbinds after a variable change.

---

The guid is frozen for cross-release reproducibility (`INFO-004`; concrete value `INFO-005`), so changing a variable leaves it byte-identical while value references move. A consumer caching value references via the guid — a Simulink import block or a saved result — sees the same FMU and misbinds silently.

The proposal emits a deterministic interface hash over the reduced variable set: per component, ordered (name, type, causality, variability, value reference, count) tuples plus a schema version, as a consumable artifact beside the current outputs. The guid, `modelName`, and value-reference assignment stay unchanged. The sibling file follows `INFO-014`; vendor annotation is the follow-up. It spans `core/`, `model_description/`, and `fmu/` and documents change detection, not compatibility.

- Question: does the artifact carry a change signal beside the frozen guid? Evidence: no such signal exists.
- Acceptance: a one-variable mid-component change produces a different hash with an unchanged guid; one reduction and `generation_time` produce byte-identical content; the hash is read from the built artifact.
- Depends on: a hash carrier (`INFO-014`).
- Status: suggested; no plan or record yet.
