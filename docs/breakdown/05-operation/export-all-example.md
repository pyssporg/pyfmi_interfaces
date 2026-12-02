---
id: INFO-019
type: info
title: Build all six representations from one Reduction
summary: examples/build_reduction_artifacts.py builds a two-component Reduction and calls export_all, writing model-description, c, runtime, modelica, sysml, and python under examples/artifacts/.
date: 2026-12-02
status: current
---

# Build all six representations from one Reduction

## Purpose

The implementer checking what one export produces runs this example to confirm all six representations land; without it, a missing representation is discovered only in a downstream consumer.

---

The example is the registry's happy path: `examples/build_reduction_artifacts.py` builds a two-component `Demo` reduction, `Offset` and `Scale`, that shares the `Signal` port definition, then calls `export_all` once, so all six names resolve without a parser or builder. Run it from the workspace root:

```bash
python repos/pyfmi_interfaces/examples/build_reduction_artifacts.py
```

Everything lands under `examples/artifacts/`, one directory per name: `model-description/` has one document per component, `c/` has the shared header plus one per component, `runtime/` has the C++17 sources and bundled `fmi2/` headers, `modelica/GeneratedInterfaces/` has the package, `sysml/Demo.sysml` has both components, and `python/Demo.py` rebuilds the reduction. The files are checked in as reference output and `tests/test_examples.py` runs it into a temporary directory and compares all 27 files byte-for-byte; a clean run writes them, and an in-place rerun keeps the write-if-absent stubs. Refresh the copy with `UPDATE_EXAMPLE_ARTIFACTS=1 python -m pytest tests/test_examples.py`, refused under `CI`. Pass `--out DIR` to write elsewhere.

The run proves registry wiring and file layout, not compatibility: it writes sources and never compiles or packages an FMU, so a consumer must still build and check the runtime.
