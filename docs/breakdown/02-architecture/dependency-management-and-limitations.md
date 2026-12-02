---
id: INFO-024
type: info
title: Dependency management and limitations
summary: One direct-URL pyssp_standard pin, the allowed external imports, and the install, platform, and build bounds.
date: 2026-12-02
status: current
---

# Dependency management and limitations

## Purpose

The maintainer adding an import, changing the pin, or judging a platform request
uses this node to see the allowed external modules and their bounds; without it,
a private or sibling import is mistaken for a harmless dependency.

---

The package has one runtime dependency, `experimental-pyssp-standard`, pinned by
URL in `pyproject.toml` to the `v0.9.4.dev0` release asset. The pin is
deliberate: the asset is immutable, the tag must exist before install, and one
provider owns `pyssp_standard`. Upgrades replace the URL and re-verify output;
the pin's API facts are `INFO-010`'s and the install procedure is `INFO-012`'s.

| Source | Allowed imports |
|---|---|
| `pyssp_standard` | production: `standard.fmi2.model`, `.codec`, `.validation` only in `model_description/`; `FMU` only in `fmu/`; test: `pyssp_standard.common.archive` |
| stdlib | all modules; `model_interface.py` is stdlib-only |
| `pycps_sysml`, `pyssp_sysml` | none |
| `fmpy`, `pytest`, `ruff` | tests/dev only |

Role, gain, and limitation per library are `INFO-025`'s; `src/` has no other
third-party import and `core/` none.

Python 3.11 or newer is required, and the build backend needs `setuptools` and
`wheel`. Only `linux64` is supported, the package performs no compile or build
step (`INFO-017`), and only FMI 2.0 CoSimulation is generated. Model Exchange,
FMI 3.0, parser packages, and model physics are refused (`INFO-018`). A missing
oracle is a package defect, not a test gap (`TEST-003`).
