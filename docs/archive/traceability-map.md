<!-- GENERATED FILE — do not edit. Regenerate with `bdf registers`. -->

# Traceability Map

Generated from record front-matter: each decision names the leaf that
holds its outcome (`state:`). The breakdown never references a record —
the leaf is the source of truth; the record is how the state got there.

### Intent

- **AD-003** — State: `03-implementation/c-runtime-generation-and-model-hooks.md` (C++ runtime generation and model hooks) · Artifacts: `src/pyfmi_interfaces/c/runtime.py`, `src/pyfmi_interfaces/cli.py`, `tests/test_c_runtime.py`

### Product

- **AD-002** — State: `01-product/variable-model.md` (Variable model) · Artifacts: `src/pyfmi_interfaces/core/model.py`, `src/pyfmi_interfaces/modelica/package.py`
- **AD-004** — State: `01-product/variable-model.md` (Variable model) · Artifacts: `src/pyfmi_interfaces/core/model.py`, `tests/test_model_description.py`

### Architecture

- **AD-001** — State: `02-architecture/determinism.md` (Determinism model) · Artifacts: `src/pyfmi_interfaces/model_description/document.py`
- **AD-005** — State: `02-architecture/module-map.md` (Module map) · Artifacts: `src/pyfmi_interfaces/core/model.py`, `src/pyfmi_interfaces/core/spelling.py`, `src/pyfmi_interfaces/core/identity.py`, `src/pyfmi_interfaces/c/headers.py`, `src/pyfmi_interfaces/c/runtime.py`, `src/pyfmi_interfaces/model_description/document.py`, `src/pyfmi_interfaces/modelica/package.py`, `src/pyfmi_interfaces/fmu/__init__.py`, `tests/test_layering.py`
- **AD-006** — State: `03-implementation/model-description.md` (modelDescription generation) · Artifacts: `src/pyfmi_interfaces/model_description/document.py`, `src/pyfmi_interfaces/core/model.py`, `src/pyfmi_interfaces/__init__.py`, `tests/test_model_description.py`
- **AD-007** — State: `02-architecture/interface-reduction.md` (Interface reduction) · Artifacts: `src/pyfmi_interfaces/core/model.py`
- **AD-008** — State: `03-implementation/model-description.md` (modelDescription generation) · Artifacts: `src/pyfmi_interfaces/model_description/document.py`
- **AD-009** — State: `03-implementation/model-description.md` (modelDescription generation) · Artifacts: `src/pyfmi_interfaces/model_description/document.py`
- **AD-010** — State: `02-architecture/interface-reduction.md` (Interface reduction) · Artifacts: `src/pyfmi_interfaces/core/model.py`, `src/pyfmi_interfaces/model_description/document.py`, `src/pyfmi_interfaces/c/headers.py`, `src/pyfmi_interfaces/c/runtime.py`, `src/pyfmi_interfaces/modelica/package.py`, `src/pyfmi_interfaces/__init__.py`
- **AD-011** — State: `02-architecture/representation-export.md` (Representation export) · Artifacts: `src/pyfmi_interfaces/c/headers.py`, `src/pyfmi_interfaces/c/runtime.py`, `src/pyfmi_interfaces/sysml/export.py`, `src/pyfmi_interfaces/python/interface.py`, `src/pyfmi_interfaces/python/export.py`, `src/pyfmi_interfaces/modelica/package.py`, `examples/artifacts/c/Demo_Offset.h`, `examples/artifacts/c/Demo_Scale.h`, `examples/artifacts/runtime/Demo_Offset.h`, `examples/artifacts/runtime/Demo_Offset_fmi.cpp`, `examples/artifacts/runtime/Demo_Scale.h`, `examples/artifacts/runtime/Demo_Scale_fmi.cpp`, `tests/test_c_headers.py`, `tests/test_c_runtime.py`, `tests/test_python_model.py`, `tests/test_sysml.py`, `tests/test_modelica.py`, `tests/test_cross_artifact.py`, `tests/test_oracles.py`, `tests/test_regeneration.py`
