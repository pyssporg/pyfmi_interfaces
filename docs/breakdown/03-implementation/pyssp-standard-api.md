---
id: INFO-010
type: info
title: pyssp_standard API facts
summary: The codec returns str, interface type and capabilities are both required, Boolean starts are text, enumeration and unit definitions pass through, ModelStructure indexes are 1-based, and package_archive normalizes modes and epoch; the pinned provider is experimental-pyssp-standard v0.9.4.dev0.
date: 2026-12-02
status: current
---

# pyssp_standard API facts

## Purpose

A maintainer adapting this package to a new pyssp_standard release uses this table to see which behaviours are relied on; without it, a silent codec or archive change reaches the generated artifacts.

---

The pinned provider is `experimental-pyssp-standard` v0.9.4.dev0 (`pyproject.toml:20`). These are the behaviours this package relies on:

| API symbol | Relied-on behaviour | Source | Failure it prevents |
|---|---|---|---|
| `Fmi2ModelDescriptionXmlCodec.serialize` | returns `str`, not bytes; write it as UTF-8 | `pyssp_standard/standard/fmi2/codec/model_description_xml_codec.py:48` | a bytes object written as text |
| `Fmi2ModelDescriptionXmlCodec` | emits the interface element only when `interface_type` and `capabilities` are both set | `pyssp_standard/standard/fmi2/codec/model_description_xml_codec.py:165` | a silently missing `CoSimulation` |
| `Variable.start_text` | carries FMI text; a Boolean is `"true"`/`"false"`, never `str(True)` | `core/model.py:103` | an invalid Boolean start |
| `Fmi2ScalarVariable.unit` and `.initial` | are emitted verbatim on the type element and the `ScalarVariable`, and omitted when `None` | `pyssp_standard/standard/fmi2/codec/model_description_xml_codec.py:113,123` | a dropped producer-supplied unit or `initial` |
| `Fmi2Unit` / `Fmi2ModelDescriptionDocument.unit_definitions` | one unit definition per `UnitDefinition`, base units copied verbatim | `model_description/document.py:146` | a dropped or renamed unit definition |
| `Fmi2TypeDefinition` / `Fmi2ModelDescriptionDocument.type_definitions` | `type_name="Enumeration"`, items passed as `(name, str(value))` in declaration order | `model_description/document.py:150` | a dropped or reordered enumeration |
| `Fmi2ScalarVariable.declared_type` and `.type_attributes` | `declared_type` renders as `declaredType`; `displayUnit` passes in `type_attributes` and is omitted when `None` | `model_description/document.py:177` | a dropped declared type or display unit |
| `Fmi2InterfaceAttributes.extra_attributes` | are emitted verbatim after the known booleans, so a supplied `"false"` survives | `pyssp_standard/standard/fmi2/codec/model_description_xml_codec.py:188` | a coerced or dropped interface attribute |
| `Fmi2Unknown.index` | is the 1-based ScalarVariable position, not the 0-based `valueReference` | `tests/golden/package/Scale.xml:17`; `INFO-005` | a wrong `Outputs` index |
| `Fmi2ModelDescriptionValidator.validate` | performs semantic and XSD checks, separate from `serialize` | `pyssp_standard/standard/fmi2/validation/model_description_validation.py:61` | invalid XML on disk |
| `package_archive` | sorts entries, stamps the FMI epoch, and normalizes modes to `0o644`, with `0o755` under `binaries/` | `pyssp_standard/common/archive/archive.py:210` | a non-reproducible archive |
| `Fmi2ModelDescriptionSemanticValidator.validate_binary` | checks `fmiVersion=="2.0"`, an interface, and `modelIdentifier` against the binary stem | `pyssp_standard/standard/fmi2/validation/model_description_validation.py:37` | a mismatched binary |
| `platform_component` | is a path-safety check only and carries no platform allow-list | `pyssp_standard/common/archive/fmu_layout.py:6` | path traversal through a platform token |
