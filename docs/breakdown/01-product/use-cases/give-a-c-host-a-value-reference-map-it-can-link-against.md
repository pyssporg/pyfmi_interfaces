---
id: CP-008
type: capability
title: Give a C host a value-reference map it can link against
summary: A C implementer builds against generated headers that name every variable's value reference and memory layout without a hand-copied map.
date: 2026-12-02
status: current
---

# Give a C host a value-reference map it can link against

## Purpose

A C implementer linking a host against generated declarations uses this scenario to know every variable is addressable by value reference; without it, they hand-copy a map that drifts from the model.

---

The C implementer asks: "give me the value references and per-component memory layouts my host must link against."

They receive one shared declaration of the port payloads and one per component that lists each variable's value reference, direction, and writability, all matching the same identity the description carries. The headers present the same variable set and value references as every other representation (`CP-002`), for a linking host that would otherwise translate them by hand (`CP-006`).

It fits a C host or a C-implemented model: the declarations are the contract the host compiles against, and regeneration replaces them whole when the interface moves.

It strains at implementation: the headers declare storage and identity but supply no model behaviour, so equations stay with the implementer (`CP-005`). Name spelling, array layout, and first-use order are the generated header's contract, not this scenario's (`INFO-006`).

Done for the implementer: the host compiles against the headers and addresses every variable by value reference without a hand-copied map.
