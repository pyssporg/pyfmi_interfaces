---
id: INFO-022
type: info
title: Python model generation and typed static interface view
summary: generate_python_model writes a thin <stem>.py loader and canonical <stem>.json from one Reduction; the loader builds typed ModelInterface/ModelIndex at import, including enumeration/unit definitions and declared-type/display-unit metadata, and export refuses ambiguous keys and JSON-unsafe values.
date: 2026-12-02
status: current
---

# Python model generation and typed static interface view

## Purpose

A caller consuming or regenerating the model from Python uses this contract to know the artifacts, the typed static view, and the refusals; without it, it parses the FMU or imports authoring dataclasses.

---

`generate_python_model(reduction, output_dir)` builds the typed interface once and renders both `<stem>.py` and `<stem>.json`, returning `[py, json]`; `render_python_model` returns the module text, and `export`/`export_all` dispatch here (`INFO-023`).

The module imports stdlib and `model_interface`, never `core`. At import it loads `<stem>.json` through `ModelInterface.from_json`, builds one `MODEL_INTERFACE: ModelInterface` and one `MODEL_INDEX: ModelIndex`, and `model_interface()`/`model_index()` return them without copy or rescan. The loader requires the JSON beside it. `reduction()` requires `include_reduction=True` and imports core lazily inside the function. `ModelInterface`, `ModelIndex`, `InterfaceComponent`, `InterfacePort`, `InterfaceField`, `InterfaceVariable`, `InterfaceAttribute`, `InterfaceEnumeration`, `InterfaceEnumerationItem`, `InterfaceUnitDefinition`, `InterfaceUnitBase`, and `InterfaceExperiment` live in the runtime module; `ModelIndex` holds read-only `MappingProxyType` maps `by_name` and `by_value_reference`, plus `variable()` and `variable_by_value_reference()`.

The JSON is canonical: `json.loads(<stem>.json) == model_interface().to_dict()`. Its top-level keys are `format`, `format_version`, `name`, `fmi_version`, `experiment`, `generation_tool`, and one `component` object. Its document field order is the fixed schema order (`sort_keys=False`), not alphabetical; nested dict-valued starts, attributes, and capabilities are canonicalized by sorting their keys recursively in `_json_value`, and lists keep their authored order. The builder resolves value references and indices first, so the payload carries concrete integers. The component's `enumerations` and `unit_definitions` are omitted when empty, field `unit`, `display_unit`, and `declared_type` when absent, and a variable's `declared_type` and `display_unit` when `None`; a variable's `unit` is always present. An older document without the new metadata therefore keeps the same bytes. Equal reductions therefore render the same JSON bytes whatever the user's dict insertion order. `format_version` is 2 because variables spell `data_type` while fields and parameters keep `type_name`. Export refuses duplicate variable names or value references within the component before writing, and refuses JSON-unsafe values (bytes, non-string keys, non-finite floats, custom objects) with an owner-named error. Equal reductions are byte-identical; neither file is an input and no command is registered (`INFO-018`).
