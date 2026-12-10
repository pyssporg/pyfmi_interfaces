# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.7.0] - 2026-12-10

### Added

- A typed static model interface: `model_interface.py` defines `ModelInterface`,
  `ModelIndex`, and the `Interface*` dataclasses as an immutable view of one
  component, exported eagerly from the package root. The Python representation
  now writes a thin `<stem>.py` loader plus the canonical `<stem>.json` form
  from one typed `Reduction` build. At import the loader reads the sibling
  JSON, builds the immutable `ModelInterface` and typed `ModelIndex` once, and
  exposes `MODEL_INTERFACE`, `MODEL_INDEX`, `model_interface()`, and
  `model_index()`; it imports stdlib and `pyfmi_interfaces.model_interface`,
  never `pyfmi_interfaces.core`, and needs no FMU. The JSON schema is version 2
  and spells variable data types as `data_type`, while fields and parameters
  keep `type_name`. The loader is not standalone: keep the `.py` and `.json`
  together. `include_reduction=True` optionally adds a compatibility
  `reduction()` that lazily imports `core`.
- The generated C++ runtime carries a runtime context: the component header
  gains a `void* runtime_context` member and a `{stem}_VrInfo` value-reference
  struct, and the runtime defines `{stem}_RuntimeContext`, a `{stem}_context()`
  accessor, and string storage for the instance name.
- Per-member port causality and reduction metadata, and Modelica flat
  connectors with the `port_is_flat` core helper.
- Core helpers: `Enumeration` and `UnitDefinition` model types,
  `parameter_variables`, `port_variables`, `resolve`, `default_start`,
  `format_start`, and `model_guid`.

### Changed

- The package root loads the static-interface types eagerly and defers the
  representation exporters to a module `__getattr__`, so importing a generated
  static view no longer imports `pyfmi_interfaces.core`.
- FMI start values are normalized to one spelling in the core model and across
  representations and test fixtures.

### Removed

- `generate_sysml`, the `sysml` representation, and the `pyfmi_sysml2` shim
  package; SysML export belongs to `pyfmi_sysml`.
- `select_component`, `component_guid` (replaced by `model_guid`), and the
  `C_TYPES`, `CPP_TYPES`, `INPUT_START`, and `MODELICA_TYPES` spelling tables
  from the core public surface.

## [0.6.0] - 2026-12-02

### Added

- A representation registry: `Representation`, `register`, `representations`,
  `export`, and `export_all`, with the six built-in representations registered
  in fixed order.
- Peer SysML v2 (`generate_sysml`) and Python model (`generate_python_model`)
  representations, exported from the same caller-built `Reduction`.
- Contract and component tests for the registry, SysML, the Python model, and
  the example artifacts.

### Changed

- Present `pyfmi_interfaces` as a representation generator; `.fmu` packaging
  remains upstream in `pyssp_standard`.
- Rework the product breakdown and the example: two components share one port
  definition, and the generated artifacts are checked in as reference output.

### Docs

- Rebuild the intent, product, architecture, implementation, verification,
  operation, and evolution layers around the representation model.

## [0.5.3] - 2026-11-24

### Changed

- Follow the sibling package renames: the `experimental-pyssp-standard`
  dependency URL now points at the `pyssp_standard_exp` repository, and the
  layering test forbids the renamed `pyssp_sysml`/`pycps_sysml` parser packages.

### Docs

- Correct README install and version guidance, link the contributor documents,
  and document the venv-based test and lint commands; align the release notes.

### Tests and examples

- Align the examples walkthrough with `--out` and a run-first README.

## [0.5.2] - 2026-11-23

### Added

- `ExportIdentity.guid` carries an optional caller-supplied FMI `guid`
  through `resolve_guid()`, the modelDescription writer, and the generated
  component header macro. A producer that authors its own modelDescription can
  now keep one guid across the document and the C runtime; `None` keeps the
  frozen uuid5 rule unchanged.

### Changed

- `component_header(...)` and `generate_c_headers(...)` accept the override
  from `reduction.identity.guid`; an empty override is a `ValueError`.

## [0.5.1] - 2026-11-22

### Added

- Add `user_data` to the generated instance struct plus two model hooks,
  `<stem>_model_reset` (from `fmi2Reset`, before the instance fields are
  cleared) and `<stem>_model_free` (from `fmi2FreeInstance`), so implementer
  state survives a reset and is released on free; the hooks header and the
  model template carry all five bodies.
- Generate a C++17 FMI 2.0 CoSimulation runtime per exported component with
  `pyfmi c-runtime`: `<stem>_fmi.cpp`, a regenerated `<stem>_hooks.h`, a
  once-only `<stem>_model.cpp` implementer seam, and copies of the bundled FMI
  2.0 headers under `fmi2/`.
- Add `--omit` to `c-runtime`, which drops the named FMI entry points and leaves
  a marker for an implementer-supplied definition.
- Generate a `<Name>_Interface` partial model per exported component, carrying
  the parameters with their authored values and one connector instance per port.
- Generate `<Name>.mo`, the implementer-owned model that extends the partial
  model; created once and never rewritten. `package.order` lists both.
- Add `tests/iterative/`, an executable walkthrough that renames a port,
  regenerates in place, and shows the build failing at the model line; run as a
  slow test.
- Add `--component NAME` to `c-headers` and `c-runtime` (API:
  `generate_c_headers(..., component=None)` and
  `generate_c_runtime(..., component=None)`) to emit one exported component plus
  the common header; an unknown name raises `KeyError`.

### Changed

- Read the FMI `DefaultExperiment` from the composition's typed experiment
  container (`Experiment` / `DefaultExperiment`) instead of the retired
  `pyssp_default_start_time` / `pyssp_default_stop_time` tags; `stepSize` is
  emitted when the container declares one. Bumps to 0.3.0 with the dialect
  release it follows.
- Port fields are filtered by the dialect's `classify_attribute`: an attribute
  typed as FMU metadata, SSP metadata, a parameter set, or an experiment is
  authoring data, not a signal field.
- Split the package into artifact families (`c/`, `model_description/`,
  `modelica/`, `fmu/`) over the shared `core/` model, reduction, spelling, and
  identity code.
- `pyfmi package` now delegates to `pyssp_standard`'s `FMU` facade.
- The Modelica oracle now also checks each generated partial model and builds a
  hand-written model against it, because `checkModel` does not balance-check.
- Every generator accepts a `Reduction` (or a sequence of components) only; the
  architecture/source branch is gone, so no module in this package imports a
  SysML parser at any time. The source-taking commands and the `to_reduction`
  bridge moved to the new `pyfmi_sysml` composition package.

### Removed

- Drop the flat-connector refusal: flattening is export-time data, never model
  data, so this library has nothing to refuse.
- Remove the `pyssp_*` control-tag plumbing: the `core.CONTROL` and
  `FLAT_CONNECTOR_ATTR` imports, the control-name filters on ports and port
  fields, and the inline applied-set model literal (now the `applied` fixture).
- Drop the in-package FMU archive writer; packaging is owned by
  `pyssp_standard`.
- Remove `core/reduction.py` and the eight SysML-only exports
  (`architecture`, `component`, `components`, `direction_causality`,
  `export_identity`, `fmu_units`, `resolve_system`, `to_reduction`) from the
  `core` and top-level facades; `ExportIdentity` now comes from `core.model`.
- Remove the `model-description`, `c-headers`, `c-runtime`, and `modelica`
  subcommands and their source-option helpers from the `pyfmi` CLI; they live
  in `pyfmi-sysml`. `pyfmi package` stays here.
- Drop `pycps-sysml2` from the runtime dependencies and from the packaging
  metadata.

### Fixed

- `--base-index` no longer offsets storage: generated C arrays stay zero-based
  with exactly `array` elements, and only the FMI element names and VR enum
  labels shift, so `base_index=1` indexes `gains[0]..[n-1]` instead of one past
  the end.

## [0.5.0] - 2026-11-22

### Renamed

- Rename the distribution from `pyfmi_sysml2` to `pyfmi-interfaces` and the
  importable package from `pyfmi_sysml2` to `pyfmi_interfaces`. The
  `pyfmi_sysml2` import name remains as a deprecated compatibility shim that
  re-exports the public surface and registers every `pyfmi_interfaces`
  submodule, so existing imports keep working for one deprecation window.
- The console script stays `pyfmi`, now targeting `pyfmi_interfaces.cli:main`.

### Changed

- The generated `modelDescription.xml` now stamps `generationTool` as
  `pyfmi_interfaces tooling` instead of `pyfmi_sysml2 tooling`. Model GUIDs and
  the `pyssp_sysml2` GUID namespace are unchanged.

## [0.4.0] - 2026-11-20

### Added

- Restore the typed `Variable.start`: parameters keep their authored value and
  inputs their neutral `INPUT_START` value, while `Variable.start_text` remains
  the formatted FMI text. A `Reduction` therefore loses no start information.
- Add `Component.attributes` and `PortGroup.attributes`, carrying the authored
  part-definition and port-definition attributes as `(name, value)` pairs in
  declaration order, so a consumer never re-resolves the architecture.
- Add `Reduction.root`, the selected composition or system name, or `None` when
  no root was resolved.

### Changed

- A `Reduction` is now the complete parser-free generator input: package, root,
  typed starts, variables, and authored attributes cross the seam together.

### Fixed

- Typed start values and authored attributes are no longer discarded when a
  reduction crosses the library boundary.

## [0.2.0] - 2026-11-09

### Added

- Emit a `#define <UPPER_STEM>_GUID "{...}"` macro in every generated C
  component header, matching `modelDescription.xml`.
- Export a marked `FmuModel` definition directly, named by itself.

### Changed

- Thread `base_index` through field members, C headers, and the model
  description.
- Default `generation_time` to the fixed FMI epoch for reproducible output.
- Resolve export candidates by stored key; declare library imports in fixtures.
- Harden the ecosystem CI workflows and seed the `CHANGELOG.md`.

