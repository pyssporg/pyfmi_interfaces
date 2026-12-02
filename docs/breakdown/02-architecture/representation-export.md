---
id: INFO-023
type: info
title: Representation export
summary: One Representation seam and registry map a caller-built Reduction onto six peer outputs; export writes one, export_all writes one directory per name, names are validated first, and .fmu packaging stays outside.
date: 2026-12-02
status: current
---

# Representation export

## Purpose

The integrator adding a representation uses this node to see the registry seam
and the six built-ins in order; without it, a dispatch is added outside the
registry or packaging is mistaken for a representation.

---

Representations are exported through one seam and one registry. The
`Representation` interface is one name, one description, and one exporter
callable; a family declares its own representations, and the facade registers
every family's declarations into a single ordered registry. The six built-ins
appear in fixed order — `model-description`, `c`, `runtime`, `modelica`,
`sysml`, `python` — and callers may register additional representations at
runtime (`CP-001`).

`export` dispatches exactly one named representation with its options, while
`export_all` writes each selected name into its own directory under the output
root. Every name is validated before any file is written, so a bad selection
fails without leaving a partial tree. Both read the caller-built `Reduction` and
nothing else (`INFO-003`).

Packaging is not a representation: `fmu/` declares none, and `pyfmi package`
stays outside the registry (`INFO-017`, `INFO-018`). No representation is read
back as an input.
