---
id: INFO-005
type: info
title: modelDescription generation
summary: model_description/document.py is the one emitter; it resolves the reduction, assembles a pyssp_standard FMI 2 document including enum and unit definitions, serializes, validates, and writes it.
date: 2026-12-02
status: current
---

# modelDescription generation

## Purpose

A maintainer changing the FMI document emitter uses this contract to know every field and validation step it owns; without it, a field silently diverges from the library codec or the reduction.

---

`model_description_document()` resolves the reduction, then builds an `Fmi2ModelDescriptionDocument`; nothing in `model_description/document.py` writes XML by hand (`model_description/document.py:87`). Fields:

| Field | Contract | Source |
|---|---|---|
| `fmiVersion` | `"2.0"` | `model_description/document.py:128` |
| `modelName` | `<system>.<component>`, or the bare definition for a direct model | `model_description/document.py:129` |
| `guid` | `uuid5` over `pyssp_sysml2/<system>/<component>` (or `<definition>` direct), braced; `ExportIdentity.guid` wins | `core/model.py:340`; `core/identity.py:77` |
| `generationTool` | `"pyfmi_interfaces tooling"` | `model_description/document.py:132` |
| `generationDateAndTime` | injected clock, default `2000-01-01T00:00:00Z`; naive is refused | `model_description/document.py:133`; `core/identity.py:35` |
| `variableNamingConvention` | `"structured"` | `model_description/document.py:138` |
| `interface_type`, `capabilities` | `CoSimulation`, `modelIdentifier=<component>`; both required | `model_description/document.py:141` |
| `UnitDefinitions` | one `Fmi2Unit` per `unit_definitions`, base units verbatim | `model_description/document.py:146` |
| `TypeDefinitions` | one `Fmi2TypeDefinition` per `enumerations`, items at authored values | `model_description/document.py:150` |
| `ScalarVariable` | one per variable, carrying `variability` and `start_text` | `model_description/document.py:162`; `CP-002` |
| `declaredType`, `unit`, `displayUnit` | `declared_type` plus `unit`/`displayUnit` on the type element, omitted when `None`; Enumeration has no unit attribute | `model_description/document.py:177` |
| `ModelStructure` | outputs and initial unknowns in `component.outputs` order, using the 1-based `Variable.index` | `model_description/document.py:187` |
| `DefaultExperiment` | from `Reduction.experiment`, absent doubles omitted; tolerance uses `str(value)` | `model_description/document.py:66`; `pyssp_standard/standard/fmi2/codec/model_description_xml_codec.py:344` |

`SourceFiles` is omitted (`INFO-014`). `render_model_description()` resolves, serializes, validates (`model_description/document.py:195`); `generate_model_description()` resolves and writes `<output>/<Component>/modelDescription.xml`, refusing an unknown name (`model_description/document.py:217`). `INFO-004` owns determinism; `INFO-010` start spelling.
