# Plain-variable example artifacts

Checked-in output of `examples/build_variables_artifacts.py`: the same
one-component `Demo` reduction (`Scale`) as `examples/artifacts/`, with the
interface authored as plain variables and no ports. These are reference files
for reading what the five representations look like without ports, and
`tests/test_examples.py` compares every generated file byte-for-byte. This
README is provenance and is not compared.

The file names match `examples/artifacts/`, so `diff -r` against that tree
shows exactly what ports change: the JSON `ports` payload, the C member paths,
and the Modelica connector declarations.

The script pins the model-description clock to `2026-01-01T00:00:00Z` so the
output is deterministic. Regenerate from the workspace root:

```bash
rm -rf repos/pyfmi_interfaces/examples/artifacts_plain
python repos/pyfmi_interfaces/examples/build_variables_artifacts.py
```

Refresh the copy after a deliberate output change:

```bash
UPDATE_EXAMPLE_ARTIFACTS=1 python -m pytest tests/test_examples.py
git diff examples/artifacts_plain/
```

The rewrite is refused when `CI` is set. Do not hand-edit these files.
