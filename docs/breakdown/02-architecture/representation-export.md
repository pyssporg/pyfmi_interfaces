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

A `Representation` is one name, description, and exporter callable; families
declare them and the facade registers them into one ordered registry. Callers add one
through the public `register` seam, which refuses an empty name, unsafe token,
missing description, or conflict.

The six built-ins register in fixed order:

1. `model-description` emits the FMI 2.0 document.
2. `c` emits the C interface headers.
3. `runtime` emits the C++17 runtime and hook seam.
4. `modelica` emits the package and partial model.
5. `sysml` emits the SysML v2 interface view.
6. `python` emits the typed loader and canonical JSON.

`export` dispatches one representation; `export_all` writes one directory per
name. Each name is validated before any file is written, so a bad selection
leaves no partial tree. Both read the caller-built `Reduction` (`INFO-003`).

Packaging is not a representation: `fmu/` declares none; `pyfmi package` stays
outside (`CP-001`). Exporters never read a representation back as input; the
generated Python runtime loads its own sibling JSON (`INFO-022`).
