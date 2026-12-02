---
id: INFO-005
type: info
title: modelDescription generation
summary: model_description/document.py is the one emitter; it assembles a pyssp_standard FMI 2 document from the reduction, serializes, validates, and writes it.
date: 2026-12-02
status: current
---

# modelDescription generation

## Purpose

A maintainer changing the FMI document emitter uses this contract to know every field and validation step it owns; without it, a field silently diverges from the library codec or the reduction.

---

`model_description_document()` builds an `Fmi2ModelDescriptionDocument`; nothing in `model_description/document.py` writes XML by hand (`model_description/document.py:81`). Fields:

| Field | Contract | Source |
|---|---|---|
| `fmiVersion` | `"2.0"` | `model_description/document.py:106` |
| `modelName` | `<system>.<component>`, or the bare definition for a direct model | `model_description/document.py:107` |
| `guid` | `uuid5` over the frozen key `pyssp_sysml2/<system>/<component>` (`pyssp_sysml2/<definition>` for a direct model), braced; `ExportIdentity.guid` overrides it verbatim | `core/model.py:153`; `core/identity.py:51` |
| `generationTool` | `"pyfmi_interfaces tooling"` | `model_description/document.py:110` |
| `generationDateAndTime` | injected clock, default `2000-01-01T00:00:00Z`; a naive datetime is refused | `model_description/document.py:111`; `core/identity.py:19` |
| `variableNamingConvention` | `"structured"` | `model_description/document.py:112` |
| `interface_type`, `capabilities` | `CoSimulation` with `modelIdentifier=<component>`; both required | `model_description/document.py:115` |
| `ScalarVariable` | one per reduction variable, carrying `variability` and `start_text` | `model_description/document.py:117`; `CP-002` |
| `ModelStructure` | outputs and initial unknowns in `component.outputs` order, using the 1-based `Variable.index` | `model_description/document.py:103` |
| `DefaultExperiment` | from `Reduction.experiment`; optional doubles omitted when absent, none means no element; tolerance renders with `str(value)` | `model_description/document.py:60`; `pyssp_standard/standard/fmi2/codec/model_description_xml_codec.py:344` |

`SourceFiles` is not emitted: the pinned model exposes it nowhere (`INFO-014`). `render_model_description()` serializes with `Fmi2ModelDescriptionXmlCodec` and validates with `Fmi2ModelDescriptionValidator` before returning (`model_description/document.py:139`); `generate_model_description()` writes `<output>/<Component>/modelDescription.xml` and raises `ValueError` for an unexported name (`model_description/document.py:158`). `INFO-004` owns the determinism strategy; this leaf the concrete values; `INFO-010` the typed start spelling.
