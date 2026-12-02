---
id: INFO-019
type: info
title: Build all six representations from one Reduction
summary: examples/build_reduction_artifacts.py builds a hand-made Reduction and calls export_all, writing model-description, c, runtime, modelica, sysml, and python under build/examples/reduction-artifacts/.
date: 2026-12-02
status: current
---

# Build all six representations from one Reduction

## Purpose

The implementer checking what one export produces runs this example to confirm all six representations land; without it, a missing representation is discovered only in a downstream consumer.

---

The example is the registry's happy path made runnable: `examples/build_reduction_artifacts.py:102` builds one `Demo`/`Scale` `Reduction` by hand and calls `export_all` once (`examples/build_reduction_artifacts.py:113`), so the six representation names resolve without a parser or a builder. Run it from the workspace root:

```bash
python repos/pyfmi_interfaces/examples/build_reduction_artifacts.py
```

Everything lands under the gitignored `build/examples/reduction-artifacts/`, one directory per name: `model-description/Scale/modelDescription.xml`, `c/` headers, `runtime/` C++17 sources plus the bundled `fmi2/` headers, `modelica/GeneratedInterfaces/`, `sysml/Demo.sysml`, and `python/Demo.py` (`examples/README.md:17`). Pass `--out DIR` to write elsewhere (`examples/build_reduction_artifacts.py:105`).

The run proves the registry wiring and the file layout, not compatibility: it writes sources and never compiles or packages an FMU, so a consumer must still build and check the runtime.
