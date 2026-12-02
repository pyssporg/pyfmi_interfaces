---
id: CP-004
type: capability
title: Set a model up for first use and keep it in step when its interface changes
summary: An implementer generates interfaces to start coding, then regenerates after an interface change; success is artifacts and implementation agreeing and compiling without hand reconciliation.
date: 2026-12-02
status: current
---

# Set a model up for first use and keep it in step when its interface changes

## Purpose

An implementer planning their first build uses this use case to know what a generated interface guarantees; without it, they cannot tell whether regeneration or hand reconciliation keeps code in step.

---

The implementer asks: give me the interfaces my model must satisfy, and give them to me again when the interface moves. They are the engineer writing and maintaining the implementation behind a specified interface, and they want to start from generated interfaces rather than a hand-copied variable list and to absorb an interface change without reconciling artifacts by hand.

Done means that after every change the generated artifacts and the implementation agree, the variable contract still holds (`CP-002`), and the implementation compiles against the new artifacts. The first generation is the starting contract (`CP-001`); later consistency comes from regeneration (`INFO-004`), never from editing generated files.

It fails when a change forces the implementer to hand-merge a generated file or re-copy the variable list, because regeneration replaces generated files wholesale and merges no edits. The implementer's code then belongs only to the model seam, which is created once and never rewritten (`CP-005`).
