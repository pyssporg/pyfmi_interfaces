---
id: CP-011
type: capability
title: Mirror the interface into a SysML v2 view
summary: A SysML modeler imports a parts-and-ports view with every component and port and none of the FMI transport identity.
date: 2026-12-02
status: current
---

# Mirror the interface into a SysML v2 view

## Purpose

A SysML v2 modeler bringing the interface into an architecture model uses this scenario to know the view carries structure without FMI identity; without it, they expect value references or treat the view as an input.

---

The SysML v2 modeler asks: "give me a parts-and-ports view of the interface I can bring into my architecture model."

They receive a SysML v2 package with one part per component, its documentation and parameters, and its ports with direction; the view carries no FMI IDs, guids, or value references. It mirrors the same components and ports as the FMI-facing representations (`CP-001`), for a modeler who needs structure rather than transport identity (`CP-006`).

It fits an architecture model as a generated view: regeneration replaces it whole, and identical input yields the same view.

It strains as input: the view is output only and no command registers it (`INFO-021`, `INFO-018`), and invalid or ambiguous interface input is refused rather than guessed (`CP-003`). What the view mirrors and what it omits is fixed by the SysML contract (`INFO-021`).

Done for the modeler: the view imports into the architecture model with every component and port present and nothing invented.
