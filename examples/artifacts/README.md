# Example artifacts

Checked-in output of `examples/build_reduction_artifacts.py`. These are
reference files for reading what the six representations look like, and
`tests/test_examples.py` runs the example and compares every generated file
byte-for-byte. This README is provenance and is not compared.

The script builds a two-component `Demo` reduction (`Offset` and `Scale`) that
shares the `Signal` port definition, and pins the model-description clock to
`2026-01-01T00:00:00Z` so the output is deterministic. Regenerate from the
workspace root:

```bash
rm -rf repos/pyfmi_interfaces/examples/artifacts
python repos/pyfmi_interfaces/examples/build_reduction_artifacts.py
```

`runtime/<Component>_model.cpp` and the implementer
`modelica/GeneratedInterfaces/<Component>.mo` files are written only when
absent, so a clean run creates them and an in-place rerun keeps the checked-in
versions. Refresh the copy after a deliberate output change:

```bash
UPDATE_EXAMPLE_ARTIFACTS=1 python -m pytest tests/test_examples.py
git diff examples/artifacts/
```

The rewrite is refused when `CI` is set. Do not hand-edit these files.
