---
id: CP-004
type: capability
title: Set a model up for first use and keep it in step when its interface changes
summary: An implementer generates interfaces to start coding, then regenerates after an interface change; tests prove the model seam survives and the regenerated C++ and Modelica build, while removal cleanup stays open.
date: 2026-12-02
status: current
---

# Set a model up for first use and keep it in step when its interface changes

## Purpose

An implementer planning their first build uses this use case to know what a generated interface guarantees; without it, they cannot tell whether regeneration or hand reconciliation keeps code in step.

---

The implementer asks for the interfaces their model must satisfy, and for them again when the interface moves, so they can absorb a change without reconciling artifacts by hand.

Done means the generated artifacts and implementation agree, the variable contract holds (`CP-002`), and the implementation compiles against the new artifacts. The first generation is the starting contract (`CP-001`); later consistency comes from regeneration (`INFO-004`).

It fails when a change forces a hand-merge of a generated file or a re-copied variable list: regeneration replaces generated files whole and merges no edits. The implementer's code belongs only to the model seam, created once and never rewritten (`CP-005`).

Proven for an additive change (`tests/test_regeneration.py`): markers in both model seams survive regeneration, generated surfaces change, the C++ sources compile with `g++`, and `omc` checks the Modelica package. Generated files are replaced whole. Unproven: removed-component cleanup leaves stale files, and only `linux64` is exercised.
