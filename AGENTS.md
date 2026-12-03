# AGENTS

## Vision first (required)

Before you read code, edit files, or plan a change, read the project vision:

**`docs/breakdown/00-intent/intent.md`**

It states why this repository exists. The binding rules are
`docs/breakdown/00-intent/commitments.md` and the refusals are
`docs/breakdown/00-intent/non-goals.md`. Together they are the first documents
to read, not references of last resort.

- Read it in full before making any change to code, tests, docs, or artifacts.
- Judge every proposed change against it. If a change conflicts with the vision,
  its commitments, goals, or non-goals, stop and surface the conflict; do not
  implement it silently.
- If the work shows the long-term direction is wrong, change the vision
  deliberately first, then the code. Never let the repository drift away from
  its stated intent.

## Rules

1. **Don't assume. Surface tradeoffs.** If a contract is ambiguous, stop and say
   so rather than picking a behaviour silently.
2. **Minimum code that solves the problem.** Nothing speculative.
3. **Touch only what you must.** Clean up only your own mess.
4. **Define success criteria and verify.**

## Repository Focus

`pyfmi_interfaces` is a representation export framework: it takes a caller-built
component interface `Reduction` and exports five peer representations of it
through one registry — `modelDescription.xml`, C interface headers, a C++17
runtime with a five-hook model seam, a Modelica package with a partial-model
implementer seam, and a typed generated Python model interface module. `.fmu`
packaging stays separate. The `pyfmi` CLI, five generator functions, the registry
API (`Representation`, `register`, `representations`, `export`, `export_all`),
and `fmi2_headers` are the public surface.

- The input is always a `Reduction` the caller constructs and carries exactly one
  `Component`; all five representations read that same reduction and are never an
  input to an exporter.
- FMI XML is owned by `pyssp_standard.standard.fmi2`; this package maps the
  reduction onto it.
- System composition belongs to `pyssp_sysml`; SysML parsing and application
  belong to `pyfmi_sysml`. This package receives one component and never sees a
  system or a SysML document.
- The code is one `core/` package, including `core/representation.py`, plus one
  subpackage per representation family (`c/`, `model_description/`, `modelica/`,
  `python/`), the `fmu/` packaging family, and the bundled `fmi2_headers/`. A
  family imports `core/` or the stable `model_interface` module, and never
  another family; only the facade and `cli.py` import families. Each family
  declares a `REPRESENTATIONS` tuple that the facade registers; `fmu/` declares
  an empty tuple. `python/` registers no CLI command. `model_interface.py` is the
  stable consumer runtime module; the generated static view imports stdlib and
  it, never `core`, and loads the sibling canonical JSON.
- Packaging is upstream: `pyfmi package` delegates to `pyssp_standard`'s `FMU`
  facade, and `fmu/` only binds the command line to it.
- Current state, contracts, and design rationale live in `docs/breakdown/`; the
  code is the source of truth when the two disagree.

## Hard constraints

- **The input is always a `Reduction` the caller constructs and carries exactly
  one `Component`.** No module builds or imports a reduction for the caller, and
  system composition or SSP emission is not this repository's job. All five
  representations read that same reduction and are output-only: no parser for
  modelDescription, C, C++, Modelica, or Python, never an input to an exporter.
- **A new representation is one tuple entry; a new family adds one registration
  line.** Add `(name, description, exporter)` to a family's `REPRESENTATIONS`
  tuple; a new family also registers that tuple from the facade, which builds the
  `Representation`. Do not add a parallel dispatch table or a private registry.
- **Never hand-roll ElementTree for FMI XML.** Build, serialize, and validate
  through `pyssp_standard.standard.fmi2` (`Fmi2ModelDescriptionDocument`,
  `Fmi2ModelDescriptionXmlCodec`, `Fmi2ModelDescriptionValidator`).
- **Every representation is reproducible from the same inputs.** The FMI
  document's clock is a parameter, not an ambient read; a naive datetime is
  refused. The same reduction and clock produce byte-identical files, archive
  included; the Python representation carries no clock and is byte-identical for
  the same reduction.
- **The built representation is the unit under test.** Assertions run against
  the generated file or the packed `.fmu`, not against an intermediate string
  that the writer might not use.
- **One variable set.** Every exporter reads the reduction and the spelling
  tables in `pyfmi_interfaces.core`; none re-derives variables, causalities, or
  value references, and none keeps a private type table.
- **Never build generated code.** The package writes C++ sources; it does not
  invoke a compiler, emit a build system, or package an unbuilt binary. Build
  commands live only in documentation examples and the test harness.
- **`linux64` only.** Do not widen the platform allow-list without a decision.

## Code guidelines

- Keep changes direct and explicit. Minimize duplication, but do not hide the
  document assembly behind abstractions.
- Prefer one subpackage per representation family and one module per
  representation; an exporter returns the paths it wrote.
- Treat this as experimental software: interfaces need not be stable, and
  clarity outranks compatibility shims.
- Avoid thin wrappers unless they buy something substantial. A wrapper that only
  renames a library call is noise.
- Preserve user changes in a dirty worktree; never revert unrelated edits.

## Conventions

- `README.md` is the landing page for users; `AGENTS.md` is for contributors.
- Current state lives in `docs/breakdown/` leaves, in the present tense. Dated
  decisions live in `docs/archive/archive.zip`, read with `pb archive`; never
  add per-layer `decisions/` folders.
- Regenerate `docs/archive/README.md`, `design-choice-log.md`, and
  `traceability-map.md` with `pb registers`; never edit them by hand.
- Every fixture carries a `case.md` with the artifact, oracle, comparison, and
  update policy. Goldens are compared byte-for-byte; `UPDATE_GOLDENS=1`
  rewrites them locally and is ignored under `CI`.
- Keep docs aligned with the actual CLI, file layout, and dependency pins.

## Environment

- Python >= 3.11. No virtualenv is tracked; create one per checkout.
- Install: `python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"`. The
  runtime dependency is a direct-URL wheel pinned to a sibling GitHub release.
- Tests: `.venv/bin/python -m pytest -q`; the CI subset is
  `.venv/bin/python -m pytest -m "not slow"`.
- Lint: `.venv/bin/ruff check src tests`.
- Oracles: `gcc`/`g++` syntax-check and link the C/C++ artifacts, `fmpy`
  validates the modelDescription and loads the packaged FMU, and `omc` checks
  the Modelica package; each skips with a reason when absent.
- Breakdown checks:
  `python3 <pb> check --strict --root docs/breakdown` and
  `python3 <pb> node-size --strict --root docs/breakdown`, where `<pb>` is the
  product-breakdown skill's `scripts/pb`.
