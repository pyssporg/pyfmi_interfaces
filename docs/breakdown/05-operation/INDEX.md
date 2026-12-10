---
title: Operation
summary: Local setup, the runnable example, the implementer's build, and release.
---

# Operation

## Contents

<!-- pb:index:start -->
<!-- GENERATED FILE — do not edit. Regenerate with `bdf registers`. -->
- **INFO-011** [Release process](release.md) — Tag the single-sourced version after a green matrix, let wheels.yml publish the wheel and sdist, and smoke-test the wheel in a clean venv.
- **INFO-012** [Local setup](local-setup.md) — Create a venv with Python 3.11 or newer, install the editable package with its dev extra from one provider, and run every command through that interpreter.
- **INFO-016** [Building and packaging the generated runtime](building-and-packaging-the-generated-runtime.md) — The library emits C++17 sources and never compiles them; the implementer builds the shared library, names it after modelIdentifier, and pyfmi package delegates to pyssp_standard.FMU.package for linux64.
- **INFO-019** [Build all five representations from one Reduction](export-all-example.md) — examples/build_reduction_artifacts.py and examples/build_variables_artifacts.py each build a one-component Reduction and call export_all, writing model-description, c, runtime, modelica, and python under examples/artifacts/ and examples/artifacts_plain/.
<!-- pb:index:end -->
