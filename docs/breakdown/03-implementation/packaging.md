---
id: INFO-008
type: info
title: FMU packaging
summary: pyfmi_interfaces has no archive writer; FMU.stage and FMU.package own layout, validation, staging, and archive verification, and the CLI binds only the linux64 platform and FMI version.
date: 2026-12-02
status: current
---

# FMU packaging

## Purpose

An integrator packing a built FMU uses this contract to know that this package writes no archive and which layout the upstream facade guarantees; without it, a second writer or an unverified archive would appear.

---

`pyfmi_interfaces` has no archive writer and no local staging layer; `fmu/__init__.py` only binds the command line to `pyssp_standard.FMU` (`fmu/__init__.py:71`). `FMU.stage` owns layout and validation: the FMI 2.0 gate, `modelIdentifier` against each binary stem, directory expansion, duplicate-name refusal, group placement, and the executable bit (`pyssp_standard/facades/fmu.py:156`). `FMU.package` owns temporary or explicit staging and verifies `modelDescription.xml` at the zip root and the binary under `binaries/<platform>/` (`pyssp_standard/facades/fmu.py:236`).

The archive layout is fixed: `modelDescription.xml` at the zip root, never nested; `binaries/linux64/<modelIdentifier>.so`; `sources/` for each `--header`; and `resources/` and `documentation/` only when supplied (`tests/test_package.py:162`). The CLI pins `linux64` and passes `fmi_version="2.0"`; a direct caller imports `FMU` and chooses its own platform token and version (`fmu/__init__.py:70`).

`package_archive` owns sorted entries, the FMI epoch, and normalized modes, recorded in `INFO-010`; the determinism model is `INFO-004`.
