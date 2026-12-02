---
id: INFO-002
type: info
title: Module map
summary: One core package, one subpackage per representation family, the packaging family, bundled FMI headers, a stable model-interface runtime module whose default generated loader stays free of core, and a deprecated shim, with a one-way core-to-family dependency and registry declarations that must exist.
date: 2026-12-02
status: current
---

# Module map

## Purpose

The maintainer adding or reviewing a representation family uses this map to
confirm the package decomposition and the one-way dependency direction; without
it, a new family can import a sibling or break the registry seam.

---

The package decomposes into one `core/` package and one subpackage per
representation family; `core/` owns the interface model, the registry seam, and
the spelling rules (`INFO-003`, `INFO-023`, `CP-002`).

- `model_description/` emits the FMI 2.0 document (`INFO-005`).
- `c/` writes the C headers and C++17 runtime, copying bundled FMI headers (`INFO-006`, `INFO-015`).
- `modelica/` writes the package and partial model (`INFO-007`).
- `sysml/` writes the SysML v2 interface view (`INFO-021`).
- `python/` writes the typed loader and canonical JSON (`INFO-022`).
- `fmu/` binds `pyfmi package` upstream (`INFO-008`).

The deprecated `pyfmi_sysml2` shim re-exports it. `model_interface.py` is the
stable runtime module: the default generated loader imports stdlib and it, never
`core/`, while `include_reduction=True` opts in, lazily importing `core` and
rebuilding the input.

Imports are one-way: `core/` imports no family; each family imports `core/` or
`model_interface`, never a sibling; only the facade and CLI import families;
`fmu/` is bound only from the CLI. Its sole external dependency is
`pyssp_standard`. A sibling import breaks the one-way rule; a family without
`REPRESENTATIONS` is never registered.
