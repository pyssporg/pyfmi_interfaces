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
URL to the `v0.9.4.dev0` release asset (`pyproject.toml:15`, `:20`). The pin is
deliberate: the asset is immutable, the tag must exist before install, and one
provider owns `pyssp_standard`. Upgrades replace the URL and re-verify output.

| Source | Allowed imports |
|---|---|
| `pyssp_standard` | production: `standard.fmi2.model`, `.codec`, `.validation` only in `model_description/`; `FMU` only in `fmu/`; test: `pyssp_standard.common.archive` |
| stdlib | all modules; `model_interface.py` is stdlib-only |
| `pycps_sysml`, `pyssp_sysml` | none |
| `fmpy`, `pytest`, `ruff` | tests/dev only |

Why each library is used, its gain, and its limitation are `INFO-025`'s.
`src/` has no other third-party import; `core/` none. Limits: Python >=3.11
(`pyproject.toml:10`), `linux64` only (`AGENTS.md:92`), no compile/build step
(`AGENTS.md:89`), and the loader needs sibling JSON (`INFO-022`).
FMI 2.0 CoSimulation only; Model Exchange, FMI 3.0, parser, and model physics
are refused (`INFO-018`). Failure: an unpinned sibling, private import, or
missing oracle hides as a package defect.
