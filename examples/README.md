# pyfmi_interfaces examples

## Run

From the workspace root, in the workspace venv:

```bash
python repos/pyfmi_interfaces/examples/build_reduction_artifacts.py
python repos/pyfmi_interfaces/examples/build_variables_artifacts.py
```

## What they build

Each script builds one `Reduction` for the same `Scale` component (`gain`
parameter, input `u`, output `y`), then exports all five peer representations
through the registry: model description, C headers, C++17 runtime sources, the
Modelica package, and the typed Python model interface module with its canonical
JSON view. `export_all` writes one directory per representation name and never
compiles or packages an FMU. A clean run writes 19 files under each artifact
directory.

- `build_reduction_artifacts.py` declares `u` and `y` as `Signal` ports and
  writes `examples/artifacts/`.
- `build_variables_artifacts.py` authors the same interface as plain
  variables, with no ports, and writes `examples/artifacts_plain/`.

The two trees share their file names, so `diff -r examples/artifacts
examples/artifacts_plain` shows exactly what ports change: the JSON `ports`
payload, the C member paths, and the Modelica connector declarations.

## Artifact map

Same relative layout and file names under `examples/artifacts/` and
`examples/artifacts_plain/`:

| Path | What |
| --- | --- |
| `model-description/modelDescription.xml` | FMI 2.0 model description for `Scale` |
| `c/` | One shared common header plus `Scale`'s interface header |
| `runtime/` | C++17 runtime, headers, hook stubs, and bundled `fmi2/` headers |
| `modelica/GeneratedInterfaces/` | Modelica package with the partial model and `Scale` implementer |
| `python/Demo.py` | Thin loader: reads `Demo.json` at import and exposes `ModelInterface`/`ModelIndex` constants and accessors; needs no `core` |
| `python/Demo.json` | Canonical JSON payload, equal to `model_interface().to_dict()` |

Expected output from a clean `examples/artifacts/`:

```text
repos/pyfmi_interfaces/examples/artifacts/model-description/modelDescription.xml
repos/pyfmi_interfaces/examples/artifacts/c/Demo_InterfaceCommon.h
repos/pyfmi_interfaces/examples/artifacts/c/Demo_Scale.h
repos/pyfmi_interfaces/examples/artifacts/runtime/Demo_InterfaceCommon.h
repos/pyfmi_interfaces/examples/artifacts/runtime/Demo_Scale.h
repos/pyfmi_interfaces/examples/artifacts/runtime/Demo_Scale_fmi.cpp
repos/pyfmi_interfaces/examples/artifacts/runtime/Demo_Scale_hooks.h
repos/pyfmi_interfaces/examples/artifacts/runtime/Demo_Scale_model.cpp
repos/pyfmi_interfaces/examples/artifacts/runtime/fmi2/fmi2FunctionTypes.h
repos/pyfmi_interfaces/examples/artifacts/runtime/fmi2/fmi2Functions.h
repos/pyfmi_interfaces/examples/artifacts/runtime/fmi2/fmi2TypesPlatform.h
repos/pyfmi_interfaces/examples/artifacts/modelica/GeneratedInterfaces/GeneratedInterfaces.mo
repos/pyfmi_interfaces/examples/artifacts/modelica/GeneratedInterfaces/Interfaces.mo
repos/pyfmi_interfaces/examples/artifacts/modelica/GeneratedInterfaces/Scale.mo
repos/pyfmi_interfaces/examples/artifacts/modelica/GeneratedInterfaces/Scale_Interface.mo
repos/pyfmi_interfaces/examples/artifacts/modelica/GeneratedInterfaces/package.mo
repos/pyfmi_interfaces/examples/artifacts/modelica/GeneratedInterfaces/package.order
repos/pyfmi_interfaces/examples/artifacts/python/Demo.py
repos/pyfmi_interfaces/examples/artifacts/python/Demo.json
```

## Provenance

Those files are checked in as reference output so the representations can be
read without running the examples; `tests/test_examples.py` runs each script
into a temporary directory and compares all 19 files byte-for-byte, so the
checked-in copies cannot drift. The hook stubs, component model source, and
implementer Modelica model are write-if-absent, so an in-place rerun does not
reprint them. After a deliberate output change, refresh the copies with:

```bash
UPDATE_EXAMPLE_ARTIFACTS=1 python -m pytest tests/test_examples.py
```

That rewrite is refused when `CI` is set. Pass `--out DIR` to write elsewhere.
