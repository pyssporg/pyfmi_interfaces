---
id: INFO-017
type: info
title: Commitments
summary: One component as the single source of truth, outputs never inputs, reproducible output, generated plumbing not model behaviour, and no build step with packaging delegated upstream.
date: 2026-12-02
status: current
---

# Commitments

## Purpose

A reviewer checking a change against the project's binding principles uses this node as the invariant list; without it, a change that breaks the project's stance lands unnoticed.

---

Five principles bind every change; breaking one needs a vision edit.

- **One source of truth.** Every representation comes from the one component
  interface the caller builds; the package never derives a second model and never
  composes a system.
- **Outputs, never inputs.** Representations are generated, never read back as
  an exporter input.
- **Reproducible output.** The same interface model and the same injected clock
  produce byte-identical artifacts.
- **Generate plumbing, not model behaviour.** The runtime is generated;
  equations, integration, and event logic stay with the implementer.
- **Do not build; package upstream.** The package writes sources and artifacts;
  it never compiles them, produces a binary, or writes the `.fmu` archive
  itself. `pyfmi package` delegates archive assembly to `pyssp_standard`'s `FMU`
  facade.
