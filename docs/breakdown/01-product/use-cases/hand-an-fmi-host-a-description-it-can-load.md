---
id: CP-007
type: capability
title: Hand an FMI host a description it can load
summary: An integrator gives an FMI host the interface description it loads and finds the same variable set the model will implement.
date: 2026-12-02
status: current
---

# Hand an FMI host a description it can load

## Purpose

An integrator preparing an FMI host uses this scenario to know the description it loads matches the model it will build; without it, they re-copy the variable list or expect equations in the description.

---

The integrator asks: "give me the interface description my host reads, and let it match the model I am about to build."

They receive an FMI 2.0 description naming the system and each component, listing every variable with its type and causality, the starts the interface defines, and a stable identity. The description is the host's view of the same variable set every other representation carries (`CP-002`), and it is one distinct deliverable rather than a headline over the rest (`CP-006`).

It fits the first build and every regeneration: the caller rebuilds the description from the same interface model, so a changed variable appears without hand editing.

It strains where an implementer expects behaviour: the description binds no equations, so the model itself remains implementer-supplied (`CP-005`), and packaging it with a binary is separate from generating it (`CP-001`).

Done for the integrator: the host accepts the description and matches it to the built model with no hand-copied variable list.
