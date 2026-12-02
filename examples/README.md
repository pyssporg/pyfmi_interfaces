# pyfmi_interfaces examples

Build a `Reduction` by hand and export all six peer representations through the
registry: model description, C headers, C++17 runtime sources, the Modelica
package, the SysML v2 interface view, and the typed Python model interface
module with its canonical JSON view. The example uses two components, `Offset`
and `Scale`, that share the `Signal` port definition, so shared-type handling
is visible. `export_all` writes one directory per representation name. The library
writes sources and never compiles or packages an FMU.

## Run

From the workspace root, in the workspace venv:

```bash
python repos/pyfmi_interfaces/examples/build_reduction_artifacts.py
```

Everything lands under `examples/artifacts/`. Those files are checked in as
reference output so the representations can be read without running the
example; a clean run writes 28 files:

| Path | What |
| --- | --- |
| `model-description/` | One FMI 2.0 model description per component |
| `c/` | One shared common header plus one header per component |
| `runtime/` | C++17 runtime, headers, hook stubs, and bundled `fmi2/` headers |
| `modelica/GeneratedInterfaces/` | Modelica package with a partial model and implementer per component |
| `sysml/Demo.sysml` | SysML v2 interface view with both components |
| `python/Demo.py` | Thin loader: reads `Demo.json` at import and exposes `ModelInterface`/`ModelIndex` constants and accessors; needs no `core` |
| `python/Demo.json` | Canonical JSON payload, equal to `model_interface().to_dict()` |

Expected output from a clean `examples/artifacts/`:

```text
repos/pyfmi_interfaces/examples/artifacts/model-description/Offset/modelDescription.xml
repos/pyfmi_interfaces/examples/artifacts/model-description/Scale/modelDescription.xml
repos/pyfmi_interfaces/examples/artifacts/c/Demo_InterfaceCommon.h
repos/pyfmi_interfaces/examples/artifacts/c/Demo_Offset.h
repos/pyfmi_interfaces/examples/artifacts/c/Demo_Scale.h
repos/pyfmi_interfaces/examples/artifacts/runtime/Demo_InterfaceCommon.h
repos/pyfmi_interfaces/examples/artifacts/runtime/Demo_Offset.h
repos/pyfmi_interfaces/examples/artifacts/runtime/Demo_Scale.h
repos/pyfmi_interfaces/examples/artifacts/runtime/Demo_Offset_fmi.cpp
repos/pyfmi_interfaces/examples/artifacts/runtime/Demo_Offset_hooks.h
repos/pyfmi_interfaces/examples/artifacts/runtime/Demo_Offset_model.cpp
repos/pyfmi_interfaces/examples/artifacts/runtime/Demo_Scale_fmi.cpp
repos/pyfmi_interfaces/examples/artifacts/runtime/Demo_Scale_hooks.h
repos/pyfmi_interfaces/examples/artifacts/runtime/Demo_Scale_model.cpp
repos/pyfmi_interfaces/examples/artifacts/runtime/fmi2/fmi2FunctionTypes.h
repos/pyfmi_interfaces/examples/artifacts/runtime/fmi2/fmi2Functions.h
repos/pyfmi_interfaces/examples/artifacts/runtime/fmi2/fmi2TypesPlatform.h
repos/pyfmi_interfaces/examples/artifacts/modelica/GeneratedInterfaces/GeneratedInterfaces.mo
repos/pyfmi_interfaces/examples/artifacts/modelica/GeneratedInterfaces/Interfaces.mo
repos/pyfmi_interfaces/examples/artifacts/modelica/GeneratedInterfaces/Offset.mo
repos/pyfmi_interfaces/examples/artifacts/modelica/GeneratedInterfaces/Offset_Interface.mo
repos/pyfmi_interfaces/examples/artifacts/modelica/GeneratedInterfaces/Scale.mo
repos/pyfmi_interfaces/examples/artifacts/modelica/GeneratedInterfaces/Scale_Interface.mo
repos/pyfmi_interfaces/examples/artifacts/modelica/GeneratedInterfaces/package.mo
repos/pyfmi_interfaces/examples/artifacts/modelica/GeneratedInterfaces/package.order
repos/pyfmi_interfaces/examples/artifacts/sysml/Demo.sysml
repos/pyfmi_interfaces/examples/artifacts/python/Demo.py
repos/pyfmi_interfaces/examples/artifacts/python/Demo.json
```

The hook stubs, component model sources, and implementer Modelica models are
write-if-absent, so an in-place rerun does not reprint them. `tests/test_examples.py`
runs the script into a temporary directory and compares all 28 files
byte-for-byte, so the checked-in copy cannot drift. After a deliberate output
change, refresh it with:

```bash
UPDATE_EXAMPLE_ARTIFACTS=1 python -m pytest tests/test_examples.py
```

That rewrite is refused when `CI` is set. Pass `--out DIR` to write elsewhere.

## Setup

The workspace venv:

```bash
python -m venv .venv-experimental
source .venv-experimental/bin/activate
pip install --no-deps -r requirements-experimental.txt
pip install -r requirements-thirdparty.txt
```

`requirements-experimental.txt` installs `pyfmi_interfaces` and its
`pyssp_standard` provider.
