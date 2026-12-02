---
title: Operation
summary: Local setup, the runnable example, the implementer's build, and release.
---

# Operation

## Contents

<!-- pb:index:start -->
<!-- GENERATED FILE — do not edit. Regenerate with `pb registers`. -->
- **INFO-011** [Release process](release.md) — Tag the single-sourced 0.5.3 version after a green matrix, let wheels.yml publish the wheel and sdist, and smoke-test the wheel in a clean venv.
- **INFO-012** [Local setup](local-setup.md) — Create a venv with Python 3.11 or newer, install the editable package with its dev extra from one provider, and run every command through that interpreter.
- **INFO-016** [Building and packaging the generated runtime](building-and-packaging-the-generated-runtime.md) — The library emits C++17 sources and never compiles them; the implementer builds the shared library, names it after modelIdentifier, and pyfmi package delegates to pyssp_standard.FMU.package for linux64.
- **INFO-019** [Build all six representations from one Reduction](export-all-example.md) — examples/build_reduction_artifacts.py builds a hand-made Reduction and calls export_all, writing model-description, c, runtime, modelica, sysml, and python under build/examples/reduction-artifacts/.
<!-- pb:index:end -->
