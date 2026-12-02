---
id: INFO-025
type: info
title: External Python libraries
summary: Per-library role, gain, and limitation: runtime pyssp_standard, build/test tools, reserved fmpy, undeclared tomli fallback, and forbidden parsers.
date: 2026-12-02
status: current
---

# External Python libraries

## Purpose

The maintainer adding or reviewing a dependency uses this table to see each
external Python library's role, gain, and cost; without it, a build or test tool
is mistaken for runtime and a retired parser slips back in.

---

Only `experimental-pyssp-standard` is runtime; `setuptools` and `wheel` build,
`pytest` and `ruff` verify, `fmpy` is reserved, `tomli` is an undeclared 3.10
fallback, and the parser packages are forbidden.

| Library | Role | Why used | Gain | Limitation |
|---|---|---|---|---|
| `pyssp_standard` (`experimental-pyssp-standard`) | runtime, test oracle | FMI XML, `.fmu` packaging, test archive (`AGENTS.md:44`, `:59`) | canonical XML/validation/archive | direct URL, one provider, API drift (`INFO-024`) |
| `setuptools`, `wheel` | build | PEP 517 build, version, package data (`pyproject.toml:3`, `:41`) | wheel/sdist | build-only, `setuptools>=69` |
| `pytest` | dev/test | runner, fixtures, markers, subprocess (`pyproject.toml:51`) | fault-specific levels/goldens | test-only, not shipped |
| `ruff` | dev/lint | explicit lint gate (`pyproject.toml:47`) | fast E/F subset | no formatter/typecheck |
| `fmpy` | dev/reserved | optional FMU/simulator oracle (`pyproject.toml:23`; `AGENTS.md:127`) | future FMU check | unused; absent skips; extra install |
| `tomli` | test fallback | 3.10 `tomllib` fallback (`tests/test_layering.py:19`) | none on >=3.11 | undeclared, outside support |
| `pycps_sysml`, `pyssp_sysml` | forbidden | retired parsers (`tests/test_layering.py:42`) | blocks parser coupling/input loops | no SysML/modelDescription read-back (`INFO-018`) |

Allowed imports/import ban are `INFO-024`'s; product refusals are `INFO-018`'s.
Failure: a build/test/reserved library looks runtime, or a retired parser
returns.
