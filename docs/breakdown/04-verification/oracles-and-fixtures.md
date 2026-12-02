---
id: TEST-003
type: test
title: Fixtures and goldens
summary: Reductions are built inline, committed byte-compared artifacts live under tests/golden/package/ and examples/artifacts/, and update flags rewrite locally but are refused whenever CI is set.
date: 2026-12-02
status: current
---

# Fixtures and goldens

## Purpose

The maintainer adding a representation uses this node to know how test inputs and goldens are produced and which external tools accept the artifacts; without it, a test could pass against a stale golden or a hidden fixture file.

---

Test inputs are inline: a `Reduction` is the only emitter input, so no fixture file stands between test and code. Goldens exist only under `tests/golden/package/` — `Scale.xml`, `layout/case.md`, and `layout/listing.txt`. The example's 28 files are committed under `examples/artifacts/` and compared byte-for-byte by `tests/test_examples.py`; its `README.md` is provenance, not compared.

`tests/golden_utils.py` compares text and bytes exactly; its escape hatch is `UPDATE_GOLDENS=1`. The example uses `UPDATE_EXAMPLE_ARTIFACTS=1`. Both are refused when `CI` is set (`tests/conftest.py`), so CI can only compare: an artifact updated there would agree with the code.

Each `case.md` records the conversion, its fault, the input, the expected bytes, the oracle, the comparison, normalization, volatile fields, and the update policy, and names every golden by path (`tests/golden/package/layout/case.md`). Its oracle is `zipfile` reading back what the packager wrote, not an external tool.

## External oracles

The external tools below act as oracles. Each check skips with a stated reason when its tool is absent, never passes silently; every check runs in the default suite when its tool is installed.

| Tool | Test | What it accepts | When absent |
| --- | --- | --- | --- |
| `fmpy` | `tests/test_oracles.py::test_fmpy_validates_the_generated_model_description` (`tests/test_oracles.py:105`) | `fmpy.read_model_description` with XSD, variable-name, and model-structure validation parses the generated XML; `modelName`, `guid`, `coSimulation.modelIdentifier`, and every variable name and causality match the reduction | `pytest.importorskip("fmpy")` |
| `omc` | `tests/test_oracles.py::test_omc_checks_every_generated_modelica_component` (`tests/test_oracles.py:135`) | a temporary `.mos` script `loadFile`s `Demo/package.mo` and `checkModel`s `Demo.Scale_Interface` and `Demo.Scale`; `package.order` and the `.mo` files hold both expected models | `pytest.skip("omc is not available")` |
| `gcc`, `g++` | `tests/test_c_headers.py::test_c_headers_compile_in_c_and_cpp` (`tests/test_c_headers.py:139`) | the generated headers compile with `-fsyntax-only` as C11 and C++17 | `pytest.skip(f"{compiler} is not available")` |
| `g++` | `tests/test_c_runtime.py::test_runtime_context_and_value_set_are_shell_owned` (`tests/test_c_runtime.py:254`) | the generated runtime compiles, links against an implementer model, and runs its FMI calls | `pytest.skip("g++ is not available")` |
| `sysmlpy`, `pycps_sysml2` | `tests/test_sysml.py::test_sysmlpy_accepts_quoted_names_and_string_start` (`tests/test_sysml.py:319`), `tests/test_sysml.py::test_pycps_sysml2_accepts_quoted_names_and_string_start` (`tests/test_sysml.py:330`) | the generated SysML view parses as SysML v2 | `pytest.importorskip(..., reason=...)` |

The `fmpy` and `omc` cases carry the `component` marker and no `slow` marker, so the default gate runs them. The `fmpy` call passes the XML path as a string because fmpy 0.3.32 selects its XML branch only for `str`; a `Path` is treated as an FMU archive.
