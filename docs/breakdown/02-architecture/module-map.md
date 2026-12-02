---
id: INFO-002
type: info
title: Module map
summary: One core package, one subpackage per representation family, the packaging family, bundled FMI headers, a stable model-interface runtime module, and a deprecated shim, with a one-way core-to-family dependency and registry declarations that must exist.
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
representation family. `core/` owns the shared interface model, the
representation seam and registry, and the spelling rules; its contents are owned
by `INFO-003`, `INFO-023`, and `CP-002`. The families are `c/` (`INFO-006`,
`INFO-015`), `model_description/` (`INFO-005`), `modelica/` (`INFO-007`),
`sysml/` (`INFO-021`), and `python/` (`INFO-022`), plus `fmu/` for packaging
(`INFO-008`). Bundled FMI headers and a deprecated import shim complete the tree.

`model_interface.py` is the stable consumer runtime module. The generated loader
imports stdlib and it, never `core/`, and reads sibling JSON. Family imports
stay lazy, so importing the generated module does not import `core`.

The dependency direction is one-way: `core/` imports no family, each family
imports `core/` or the stable `model_interface` module and no sibling, and only
the facade and CLI import families; `fmu/` is bound only from the CLI. Its sole
external dependency is `pyssp_standard`.

Failure: a family importing a sibling breaks the one-way rule, and a family that
omits its `REPRESENTATIONS` declaration is never registered.
