---
id: IMP-003
type: imp
title: Static exported model interface view
summary: The Python export writes a thin <stem>.py loader and canonical <stem>.json from one Reduction; the loader builds a typed ModelInterface and prebuilt ModelIndex at import, with JSON format_version 2 and named refusals for ambiguous keys and JSON-unsafe values.
date: 2026-12-02
status: implemented
---

# Static exported model interface view

- **Question:** should the Python export expose a static, artifact-aligned model view instead of only the authoring `Reduction`?
- **Evidence:** the `python` representation returned the authoring `Reduction` from one module — internal dataclasses, no artifact identity, no component-qualified lookup — so a consumer that never loads the FMU had no stable view.
- **Change:** emit canonical `<stem>.json` plus a thin `<stem>.py` loader. At import it reads sibling JSON into the typed `ModelInterface`, builds `ModelIndex` once, and serves them through `model_interface()`/`model_index()` without copy or rescan; it imports stdlib and `model_interface`, never core. `reduction()` remains only behind `include_reduction=True`. JSON is `to_dict()` at `format_version` 2, where variables spell `data_type` and fields and parameters keep `type_name`.
- **Acceptance:** both artifacts are written; `json.loads(<stem>.json)` equals `model_interface().to_dict()`; keys are unique and duplicates raise.
- **Acceptance:** equal reductions are byte-identical; name, GUID, and FMI version match; JSON-unsafe values are refused.
- **Acceptance:** the loader imports stdlib and `model_interface`, never `core`.
- **Outcome:** implemented. `generate_python_model` writes both files; the module is the thin loader over canonical JSON with `MODEL_INTERFACE`, `MODEL_INDEX`, and both accessors, and the example writes 28 files. Export refuses ambiguous keys and JSON-unsafe values. Verification: the implementation change carries `pytest` and `ruff check src tests`; breakdown checks are `pb check --strict` and `pb node-size --strict`.
