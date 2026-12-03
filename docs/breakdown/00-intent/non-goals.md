---
id: INFO-018
type: info
title: Non-goals
summary: Model Exchange, FMI 3.0, non-linux64 platforms, system composition, SysML parsing or views, inventing authoring attributes, model physics, a build step, a Modelica FMU wrapper, a representation parser, an authoring tool, placeholder completeness, and generated-surface patching.
date: 2026-12-02
status: current
---

# Non-goals

## Purpose

An implementer tempted to add an out-of-scope feature uses this node as the refusal list; without it, model physics or a build step gets pulled into the library.

---

Each refusal belongs to the implementer, another release, or no one.

| Refused here | Where it belongs |
|---|---|
| FMI Model Exchange and FMI 3.0 | A different backend or release |
| Binary platforms other than `linux64` | The implementer's build |
| System composition and multi-component reductions | `pyssp_sysml` |
| Parsing, applying, or rendering SysML v2 | `pyfmi_sysml` |
| Inventing arbitrary authoring attributes: units, declared variability or initial policy, and capabilities | The producer that authors them; this package emits producer-supplied values verbatim and never invents them |
| Model physics: equations, state integration, event handling | The model file (`CP-005`) |
| Compiling generated sources, emitting a build system, or producing the FMU binary | The implementer's build |
| A Modelica wrapper around a compiled FMU | A consumer, not this generator |
| A representation reader or parser back into a `Reduction` | Nobody; it would make output an input (`INFO-023`) |
| A representation authoring tool or editor | The caller's own tooling |
| Presenting generated placeholders as a complete FMU | The implementer, who fills the model seam |
| Patching, merging, or diff-aware rewriting of generated files | Regeneration replaces them whole |

Deterministic identity is derived, not refused: guid, modelName, and clock follow
the determinism contract (`INFO-004`, `INFO-005`).
