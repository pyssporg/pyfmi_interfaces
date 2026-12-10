---
id: INFO-019
type: info
title: Build all five representations from one Reduction
summary: examples/build_reduction_artifacts.py and examples/build_variables_artifacts.py each build a one-component Reduction and call export_all, writing model-description, c, runtime, modelica, and python under examples/artifacts/ and examples/artifacts_plain/.
date: 2026-12-02
status: current
---

# Build all five representations from one Reduction

## Purpose

The implementer checking what one export produces runs this example to confirm all five representations land; without it, a missing representation is discovered only in a downstream consumer.

---

The example is the registry's happy path: `examples/build_reduction_artifacts.py` builds a one-component `Demo` reduction, `Scale`, with its `Signal` input and output ports, then calls `export_all` once, so all five names resolve without a parser or builder. Run it from the workspace root:

```bash
python repos/pyfmi_interfaces/examples/build_reduction_artifacts.py
```

Everything lands under `examples/artifacts/`, one directory per name: `model-description/` has `modelDescription.xml`, `c/` has the common header plus `Demo_Scale.h`, `runtime/` has the C++17 sources and its `fmi2/` headers, `modelica/GeneratedInterfaces/` has the package, and `python/` has the thin `Demo.py` loader that reads `Demo.json`, the canonical JSON. The plain-variables counterpart `examples/build_variables_artifacts.py` builds the same `Scale` reduction with no ports, authors `u` and `y` as direct `Variable` entries, and writes the same 19 file names under `examples/artifacts_plain/`; diffing the two trees shows what ports change. The checked-in files are reference output; `tests/test_examples.py` runs each example into a temporary directory and compares all 19 byte-for-byte. A clean run writes them; a rerun keeps write-if-absent stubs. Refresh the copies with `UPDATE_EXAMPLE_ARTIFACTS=1 python -m pytest tests/test_examples.py`, refused under `CI`. `--out DIR` writes elsewhere.

The run proves registry wiring and file layout, not compatibility: it writes sources and never compiles or packages an FMU, so a consumer must still build and check the runtime.
