---
id: INFO-020
type: info
title: Tool annotations
summary: The ordered, tool-independent VendorAnnotations layer in the one modelDescription emitter keeps verbatim payloads and round-trips its own output, without becoming an input path or a Reduction importer.
date: 2026-12-02
status: current
---

# Tool annotations

## Purpose

A tool integrator uses this contract to know how annotations survive emission and round-trip; without it, the payload is re-spelled or mistaken for an input path.

---

FMI 2.0's extension is `VendorAnnotations`, an ordered list of `Tool` entries with a `name` and an opaque payload (`core/annotations.py:1`). `core/annotations.py` defines the tool-independent `Annotation(name, payload)`; `model_description/document.py` defines the view `ModelDescription(document, annotations)` and `ModelDescriptionXmlCodec` (`core/annotations.py:43`, `model_description/document.py:202`).

The payload is a verbatim XML fragment. `Annotation` validates well-formedness by wrapping the fragment in one synthetic element, and the emitter emits it unchanged, so a tool's markup and whitespace stay byte-stable; an empty payload is allowed (`core/annotations.py:25`).

Annotations follow insertion order and each `name` is preserved; duplicate names are refused (`model_description/document.py:213`). When annotations exist the `VendorAnnotations` block is inserted before `ModelVariables`; with none the bytes are exactly the library codec's output (`model_description/document.py:399`).

`ModelDescriptionXmlCodec.parse()` is a codec round-trip for this package's emitted document, keeping annotations in order and payload bytes intact; the raw fragment is recovered by byte offset, and explicit `false` capabilities and Real `start` spellings are restored (`model_description/document.py:428`). It is not an exporter input and not a `Reduction` importer; representations remain output-only (`INFO-018`, `INFO-023`).

Plain and annotated documents validate against the shipped FMI 2 XSD (`tests/test_model_description_annotations.py:210`).
