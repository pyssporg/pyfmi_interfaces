---
id: TEST-002
type: test
title: Contract-level agreement
summary: The contract suite proves every emitter runs from a Reduction alone, all six agree on one variable set, each representation is byte-deterministic, the header GUID matches the document, the document emitter round-trips against XSD, and the registry validates every name before dispatching in fixed order.
date: 2026-12-02
status: current
---

# Contract-level agreement

## Purpose

The maintainer changing an emitter or the registry uses this node to see which cross-writer agreements are enforced and where; without it, one representation can drift from the others and still pass its own component tests.

---

The `contract` marker owns one fault: two writers that should agree diverge while each stays internally valid. Four files carry it.

- Every emitter accepts a caller-built `Reduction` and nothing else (`tests/test_reduction_inputs.py:123`); all six are generated from one reduction, modelDescription and the Python view agree on names, FMI types, causalities, value references, and starts, the C header and runtime agree on the value-reference set, and Modelica/SysML agree on parameters, ports, and expanded scalar count (`tests/test_cross_artifact.py:474`).
- Each of the six is byte-identical across two runs from the same reduction and fixed clock, including the clockless Python and SysML views (`tests/test_cross_artifact.py:577`); the older C-header-only check remains at `tests/test_reduction_inputs.py:163`.
- A naive generation clock is refused (`tests/test_cross_artifact.py:589`), and modelDescription, C headers, and runtime each refuse an unknown component (`tests/test_cross_artifact.py:606`).
- The C header's GUID macro equals the modelDescription `guid` over default, bare, and braced overrides (`tests/test_reduction_inputs.py:175`).
- The single document emitter parses and re-serializes byte-identically, keeps annotation names, order, and payloads, and validates against the FMI 2.0 XSD (`tests/test_model_description_annotations.py:110`, `tests/test_model_description_annotations.py:119`, `tests/test_model_description_annotations.py:216`).
- The registry lists the six built-ins in fixed order, `export`/`export_all` write one directory per name, and every name is validated before any file is written (`tests/test_representations.py:114`, `tests/test_representations.py:145`, `tests/test_representations.py:171`).

There is no product-side cross-artifact parser or mutation harness; the contract tests compare the written artifacts directly, using test-local parsers for the text formats. A new emitter that bypasses the reduction, or a registry change that writes before validating, fails here rather than at the component or system level.
