---
id: INFO-025
type: info
title: External Python libraries
summary: Per-library role, gain, and limitation: runtime pyssp_standard, build and test tools, fmpy as an independent oracle, and forbidden parser packages.
date: 2026-12-02
status: current
---

# External Python libraries

## Purpose

The maintainer adding or reviewing a dependency uses this table to see each
external Python library's role, gain, and cost; without it, a build or test tool
is mistaken for runtime and a parser package slips back in.

---

| Library | Role | Why used | Gain | Limitation |
|---|---|---|---|---|
| `pyssp_standard` (`experimental-pyssp-standard`) | runtime, test oracle | FMI XML, `.fmu` packaging, archive oracle (`tests/test_package.py`) | canonical XML, validation, archive | direct URL, one provider, API drift (`INFO-010`) |
| `setuptools`, `wheel` | build | PEP 517 build, version, package data (`pyproject.toml`) | wheel and sdist | build-only, `setuptools>=69` |
| `pytest` | dev/test | runner, fixtures, markers, subprocess | fault-specific levels and goldens | test-only, not shipped |
| `ruff` | dev/lint | explicit lint gate (`pyproject.toml`) | fast E/F subset | no formatter or typecheck |
| `fmpy` | dev/test oracle | independent FMI 2.0 parse of the generated description (`tests/test_oracles.py`) | XSD, variable-name, and model-structure validation | parses XML only; does not execute a model |
| `pyfmi_sysml`, `pyssp_sysml` | forbidden | parser coupling would make output an input | blocks output becoming input | no SysML or modelDescription read-back (`INFO-018`) |

Allowed imports and the import ban are `INFO-024`'s. `pyssp_standard` is the only
runtime dependency; the others are build or test tools. A build tool read as
runtime, or a parser package used as an input, is the failure this leaf names.
