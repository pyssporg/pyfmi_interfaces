---
title: Implementation
summary: Per-family emitters, the CLI, and the pyssp_standard API facts they rely on.
---

# Implementation

## Contents

<!-- pb:index:start -->
<!-- GENERATED FILE — do not edit. Regenerate with `pb registers`. -->
- **INFO-005** [modelDescription generation](model-description.md) — model_description/document.py is the one emitter; it resolves the reduction, assembles a pyssp_standard FMI 2 document including enum and unit definitions, serializes, validates, and writes it.
- **INFO-006** [C header generation](c-headers.md) — generate_c_headers writes one common header that compiles as C11 and C++17 plus one header per component, with enumeration typedefs, C-visible writability and unit metadata, and a C++17 instance helper; a direct FMU model uses a single-name header.
- **INFO-007** [Modelica generation](modelica.md) — generate_modelica writes a configurable root package, nested under any within path with minimal enclosing packages, with enumeration types, unit modifiers, undirected connectors, and per-component generated and implementer-owned models.
- **INFO-008** [FMU packaging](packaging.md) — pyfmi_interfaces has no archive writer; FMU.stage and FMU.package own layout, validation, staging, and archive verification, and the CLI binds only the linux64 platform and FMI version.
- **INFO-009** [CLI](cli.md) — The pyfmi entry point has one package subcommand, prints one written path per line, exits 1 on handled input errors, and leaves argument errors at argparse's exit 2.
- **INFO-010** [pyssp_standard API facts](pyssp-standard-api.md) — The codec returns str, interface type and capabilities are both required, Boolean starts are text, enumeration and unit definitions pass through, ModelStructure indexes are 1-based, and package_archive normalizes modes and epoch; the pinned provider is experimental-pyssp-standard v0.9.4.dev0.
- **INFO-015** [C++ runtime generation and model hooks](c-runtime-generation-and-model-hooks.md) — c/runtime.py writes a C++17 FMI 2.0 CoSimulation runtime with 38 entry points, integer-backed enumerations, a five-hook model seam plus implementer-owned user_data, regenerates the C headers, copies the FMI headers, and creates the model file once.
- **INFO-020** [Tool annotations](tool-annotations.md) — The ordered, tool-independent VendorAnnotations layer in the one modelDescription emitter keeps verbatim payloads and round-trips its own output, without becoming an input path or a Reduction importer.
- **INFO-021** [SysML v2 view generation](sysml.md) — generate_sysml writes one <safe-package-stem>.sysml from the same Reduction, with enum defs, unit metadata, port defs, part defs, an optional root wrapper, and ValueError on invalid input; there is no parser and no CLI.
- **INFO-022** [Python model generation and typed static interface view](python-model.md) — generate_python_model writes a thin <stem>.py loader and canonical <stem>.json from one Reduction; the loader builds typed ModelInterface/ModelIndex at import, including enumeration/unit definitions and declared-type/display-unit metadata, and export refuses ambiguous keys and JSON-unsafe values.
<!-- pb:index:end -->
