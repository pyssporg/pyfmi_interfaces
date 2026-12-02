---
id: CP-009
type: capability
title: Start a C++ model from supplied CoSimulation entry points
summary: A C++ implementer fills a model seam while generated code supplies the CoSimulation entry points and a runtime that steps the model.
date: 2026-12-02
status: current
---

# Start a C++ model from supplied CoSimulation entry points

## Purpose

A C++ implementer adopting the generated runtime uses this scenario to know which FMI entry points are supplied and which behaviour remains theirs; without it, they edit plumbing or miss a required function.

---

The C++ implementer asks: "give me the CoSimulation entry points my model plugs into, and leave the model behaviour to me."

They receive a generated runtime that exposes the standard CoSimulation entry points, moves values between those entry points and a small hook seam, and creates one model file for their equations. The runtime implements the FMI plumbing the variable set requires (`CP-005`), for a C++ environment that would otherwise write the entry points itself (`CP-006`).

It fits a model built around the generated seam: regeneration replaces the plumbing and the description whole while the implementer's model file stays untouched.

It strains at the binary: the runtime covers plumbing only, so equations and integration remain in the model seam (`CP-005`), whose concrete shape the runtime contract fixes (`INFO-015`); the event entry points are not implementer hooks and are reported as errors (`CP-005`). The package neither compiles the sources nor assembles the packaged archive (`CP-001`).

Done for the implementer: they fill the model seam, build, and a host steps the CoSimulation without touching generated code.
