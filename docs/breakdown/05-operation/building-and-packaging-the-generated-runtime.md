---
id: INFO-016
type: info
title: Building and packaging the generated runtime
summary: The library emits C++17 sources and never compiles them; the implementer builds the shared library, names it after modelIdentifier, and pyfmi package delegates to pyssp_standard.FMU.package for linux64.
date: 2026-12-02
status: current
---

# Building and packaging the generated runtime

## Purpose

The implementer turning generated sources into an FMU uses this leaf to compile, package, and re-run the generator; without it, the build command or archive layout is guessed and a stale binary ships.

---

The library writes sources and never compiles them; the implementer's build produces the FMU. `INFO-015` owns the generated file set and lifecycle; the generator invokes no compiler and writes no build script (`src/pyfmi_interfaces/c/runtime.py:11`).

Compile the regenerated runtime and the model file as C++17 into a shared library whose stem equals the component's `modelIdentifier` (`CP-001`), with `<out>` and `<out>/fmi2` on the include path:

```bash
g++ -std=c++17 -shared -fPIC -I<out> -I<out>/fmi2 \
  <out>/Controller_Controller_fmi.cpp <out>/Controller_Controller_model.cpp \
  -o <out>/Controller.so
```

After an interface change, re-run the generator, rebuild, and repackage (`CP-004`); `INFO-015` owns which generated file survives regeneration. `pyfmi package` delegates to `pyssp_standard.FMU.package`, placing the binary under `binaries/linux64/` and headers under `sources/`, with `--resource` and `--documentation` optional (`INFO-008`; archive normalization `INFO-010`). `--platform` accepts only `linux64`, and the archive carries one binary directory (`INFO-018`).
