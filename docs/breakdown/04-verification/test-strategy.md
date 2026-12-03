---
id: TEST-001
type: test
title: Test strategy
summary: Five pytest levels plus an unused slow qualifier split faults the others cannot see, all run under the default not-slow gate, and no current test carries slow.
date: 2026-12-02
status: current
---

# Test strategy

## Purpose

The maintainer planning a change uses this node to see which level catches which fault and where each level lives; without it, a failing suite reads as one undifferentiated gate.

---

The suite is organized by fault, not module. Five levels run under `python -m pytest -m "not slow"`, each owning a distinct fault (`tests/README.md`).

| Level | Fault it owns | Files |
| --- | --- | --- |
| `static` | policy that holds without executing: layering, the input rule, dependency shape, facade, deprecated import name | `test_layering.py`, `test_import_shim.py` |
| `unit` | one object's behaviour: the bundled FMI 2.0 headers, component selection, frozen export identity | `test_headers.py`, `test_interface_model.py` |
| `component` | one representation: modelDescription bytes, C headers and runtime, the Modelica package, archive layout, the SysML view, the typed Python loader/index and a core-free import, enum/unit metadata across representations, and external-tool acceptance | `test_c_headers.py`, `test_c_runtime.py`, `test_model_description.py`, `test_model_interface_import.py`, `test_modelica.py`, `test_oracles.py`, `test_package.py`, `test_python_model.py`, `test_sysml.py` |
| `contract` | two directions must agree: cross-artifact variable-set agreement and per-representation determinism; detail is `TEST-002` | `test_cross_artifact.py`, `test_model_description_annotations.py`, `test_reduction_inputs.py`, `test_representations.py` |
| `system` | the CLI and example end to end: parsing, exit codes, files one `pyfmi package` writes, and the example against its checked-in artifacts | `test_cli.py`, `test_examples.py` |

`slow` cannot stand alone; no test carries it, so the default gate and a full run select the same tests. Oracle-backed cases in `test_oracles.py` skip with a stated reason when `fmpy` or `omc` is absent; regeneration is confined to `test_package.py` and `test_examples.py` behind their update flags. Markers and the gate are declared in `pyproject.toml`; fixture and golden policy is `TEST-003`. A file that changes level without its marker row is a stale map.
