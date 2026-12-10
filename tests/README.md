# Tests

Five levels plus an orthogonal `slow` qualifier. Each level owns a fault the
others cannot see, so a green run at a lower level is not evidence for a higher
one.

| Marker | Level | What it can fail on | Where |
| --- | --- | --- | --- |
| `static` | source and repository policy | a rule that holds without running the package: layering (family isolation, registration completeness), the input rule (no module imports a parser), dependency shape, the documented facade, and the deprecated import name | `test_layering.py`, `test_import_shim.py` |
| `unit` | one object's behaviour | the bundled FMI 2.0 header set; the component-selection rule and the frozen export identity | `test_headers.py`, `test_interface_model.py` |
| `component` | one generated representation | the bytes of `modelDescription.xml`, the deterministic archive layout and metadata, the deterministic SysML v2 representation, the generated Python loader's typed `ModelInterface`/`ModelIndex` view, and importing that loader from its canonical JSON without `pyfmi_interfaces.core` | `test_model_description.py`, `test_model_interface_import.py`, `test_package.py`, `test_python_model.py`, `test_sysml.py` |
| `contract` | two directions must agree | the one document emitter (parse → serialize stability, ordered annotation payloads, XSD validity), a generator run from a hand-built `Reduction` producing the same bytes every time, and the representation registry with `export`/`export_all` dispatch | `test_model_description_annotations.py`, `test_reduction_inputs.py`, `test_representations.py` |
| `system` | the CLI and example end to end | argument parsing, exit codes, the files written by one `pyfmi package` invocation, and the runnable example against its checked-in artifacts | `test_cli.py`, `test_examples.py` |
| `slow` | runtime qualifier | a check too expensive for the default run; combined with the level above and excluded with `-m "not slow"`; no current test carries it | — |

`slow` combines with the level above; it never stands alone.

```bash
python -m pytest tests/                  # everything, slow included
python -m pytest tests/ -m "not slow"    # the CI subset
python -m pytest tests/ -m static        # policy only
```

## Where the evidence lives

- `tests/golden/<artifact>/<subject>/` — committed expected output, compared
  **byte for byte** by `tests/golden_utils.py`. A golden is not test output; it
  is a reviewed artifact.
- `examples/artifacts/` and `examples/artifacts_plain/` — the committed output
  of the two runnable examples, compared **byte for byte** by
  `tests/test_examples.py`. Each tree's `README.md` is provenance and is
  excluded from the comparison.
- `case.md` — the record next to each golden. It states the
  conversion, the requirement or fault the case guards, the level, the input,
  the expected bytes, the *independent* oracle, the comparison, what may be
  normalized, the volatile fields, the update policy, and the update history.
  Every golden is named by a backticked path in the record that governs it.
- Test inputs are constructed inline in each module. A `Reduction` is the only
  input a generator receives.

A representation test that only asserts "a file was written" is not evidence;
the fault must be visible in a compiled header, a validated document, or a byte
diff.

## Regenerating checked-in artifacts

Goldens are regenerated deliberately, never as a side effect of running the
suite:

```bash
UPDATE_GOLDENS=1 python -m pytest tests/test_package.py
git diff tests/golden/        # read every line before committing
```

The example artifacts are refreshed with their own flag:

```bash
UPDATE_EXAMPLE_ARTIFACTS=1 python -m pytest tests/test_examples.py
git diff examples/artifacts examples/artifacts_plain/
```

Both rewrites are refused whenever `CI` is set: `conftest.update_goldens()` and
`conftest.update_example_artifacts()` return `False` under `CI` regardless of
the flag, so CI can only compare. An artifact updated in CI would make the gate
agree with whatever the code did.

Committing a fixture change and the artifacts it moves happens in one commit,
with the `case.md` update history extended.
