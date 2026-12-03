# pyfmi_interfaces

Export one caller-built interface `Reduction` as six peer representations, usable
in different environments: FMI 2.0 `modelDescription.xml`, C interface headers,
a C++17 runtime with a model seam, a Modelica package, a SysML v2 interface
view, and a generated typed Python model interface module with a canonical JSON
view. One registry maps each representation name to its exporter, so every
output is a projection or serializer of the same reduction. No representation is
accepted as an input.

**Library boundary.** Every representation consumes a `Reduction` the caller
constructs. FMI XML is built, serialized, and validated *only* through
`pyssp_standard.standard.fmi2`. What crosses to another project is the
representation's concrete files — modelDescription, C headers, C++ runtime
sources, Modelica text, SysML v2 text, or the generated Python model interface
module and its canonical JSON view. `.fmu` packaging is separate and consumes a
built modelDescription and binary, not a `Reduction` alone.
**This package does not build C/C++ code.** It writes sources; compiling,
linking, and producing the `.so` are the implementer's steps.

The distribution is `pyfmi-interfaces`; the old import name `pyfmi_sysml2` still
re-exports this package for one deprecation window. New code imports
`pyfmi_interfaces`.

- Users: this file, `examples/`, and `pyfmi --help`.
- Contributors: [`AGENTS.md`](AGENTS.md), then
  [`docs/breakdown/00-intent/intent.md`](docs/breakdown/00-intent/intent.md).
- Current contracts and design: [`docs/breakdown/README.md`](docs/breakdown/README.md).

## Install

The runtime dependency is a direct-URL wheel pinned to a sibling GitHub release
(`experimental-pyssp-standard` v0.9.4.dev0), so the tag must exist before an
install resolves. `pyfmi_interfaces` is version 0.6.0 and requires Python 3.11
or newer.

```bash
python3 -m venv venv
./venv/bin/pip install -e ".[dev]"
```

From a built wheel, `pip install pyfmi_interfaces-<version>-py3-none-any.whl`
resolves the same URL.

## Quickstart

Construct the input yourself; no reader participates. The runnable version of
this block is `examples/build_reduction_artifacts.py`.

```python
from datetime import datetime, timezone
from pathlib import Path

from pyfmi_interfaces import (
    Component,
    Experiment,
    ExportIdentity,
    Reduction,
    Variable,
    generate_c_headers,
    generate_c_runtime,
    generate_model_description,
    generate_modelica,
    generate_python_model,
    generate_sysml,
)
from pyfmi_interfaces.core import Field, PortGroup

reduction = Reduction(
    components=(
        Component(
            name="Scale",
            doc=None,
            parameters=(Field("gain", "Real"),),
            ports=(
                PortGroup(
                    name="u",
                    definition="Signal",
                    direction="in",
                    causality="input",
                    fields=(Field("value", "Real"),),
                    doc=None,
                ),
                PortGroup(
                    name="y",
                    definition="Signal",
                    direction="out",
                    causality="output",
                    fields=(Field("value", "Real"),),
                    doc=None,
                ),
            ),
            variables=(
                Variable(
                    name="gain",
                    type_name="Real",
                    causality="parameter",
                    variability="fixed",
                    value_reference=0,
                    index=1,
                    description=None,
                    member="gain",
                    start=2.0,
                    start_text="2.0",
                ),
                Variable(
                    name="u",
                    type_name="Real",
                    causality="input",
                    variability=None,
                    value_reference=1,
                    index=2,
                    description=None,
                    member="u.value",
                    start=0.0,
                    start_text="0",
                ),
                Variable(
                    name="y",
                    type_name="Real",
                    causality="output",
                    variability=None,
                    value_reference=2,
                    index=3,
                    description=None,
                    member="y.value",
                ),
            ),
        ),
    ),
    identity=ExportIdentity("Root", False),
    package="Demo",
    experiment=Experiment(start_time=0.0, stop_time=1.0, step_size=0.1),
    root="Root",
)

out = Path("build")
generate_model_description(
    reduction,
    out / "model-description",
    generation_time=datetime(2026, 1, 1, tzinfo=timezone.utc),
)
generate_c_headers(reduction, out / "c")
generate_c_runtime(reduction, out / "runtime")
generate_modelica(reduction, out / "modelica")
generate_sysml(reduction, out / "sysml")
generate_python_model(reduction, out / "python")
```

Every generator takes the `Reduction` first and an output directory second.
`generation_time=None` uses the fixed epoch `2000-01-01T00:00:00Z`; pass a
timezone-aware datetime for any other stamp, and a naive datetime is refused.
`fmi2_headers()` returns the bundled FMI 2.0 standard headers as real file
paths. `select_component(reduction, name)` returns the named exported component
or raises `ValueError`.

A `Reduction` already fixes the exported components, the naming rule, and each
field's array index base; construct those once and pass the same object to every
exporter. A variable may omit `value_reference` and `index`: `resolve` keeps a
pinned reference, gives each unset one the smallest free integer in declaration
order, and writes the 1-based position as `index`. Components also carry
producer-supplied `enumerations` and `unit_definitions`, and fields and variables
carry `unit`/`display_unit`; every representation emits them. Frozen values have
builders, so `component.with_parameter(Field("gain", "Real"), start=2.0)` appends
both the parameter field and its variable, and `with_port` does the same for a
port.

The `.fmu` archive is written by `pyssp_standard`'s `FMU` facade, exposed here as
the `pyfmi package` command; packaging consumes a built modelDescription and
binary, not a `Reduction` alone.

## Representation registry

The registry is the uniform entry point (`INFO-023`). Built-ins, in registration
order, are `model-description`, `c`, `runtime`, `modelica`, `sysml`, and
`python`.

```python
from pyfmi_interfaces import export, export_all, representations

for representation in representations():
    print(representation.name, representation.description)

export(
    reduction,
    out / "model-description",
    representation="model-description",
    generation_time=datetime(2026, 1, 1, tzinfo=timezone.utc),
)

written = export_all(
    reduction,
    out,
    options={
        "model-description": {
            "generation_time": datetime(2026, 1, 1, tzinfo=timezone.utc)
        }
    },
)
```

`export` writes one representation. `export_all` writes `<out>/<name>/` for each
selected representation and returns `dict[str, list[Path]]`; `names=[...]`
narrows the set and `options={name: {...}}` passes per-representation keyword
options. The individual `generate_*` functions above remain available when you
want typed options or a direct call.

## SysML v2 representation

`generate_sysml(reduction, output_dir)` writes exactly one
`<output_dir>/<safe-package-stem>.sysml`: one `port def` per distinct port
definition, one `part def` per component, and an optional root `part def` when
the reduction has a non-direct root identity. `render_sysml()` in
`pyfmi_interfaces.sysml.export` returns the text without writing.

The representation is output-only. The package never parses SysML, never
constructs a `Reduction` from a SysML model, and adds no `pyfmi` command for it.
It carries no FMI IDs, guids, or value references, so it is a view of the
interface, not a regenerable input. `export(..., representation="sysml")` and
`export_all` write the same file as the direct generator.

## Python representation

`generate_python_model(reduction, output_dir)` writes `<output_dir>/<stem>.py`
and `<output_dir>/<stem>.json` from one reduction, returning `[py, json]`. The
stem is the package with unsafe characters replaced; `render_python_model()` in
`pyfmi_interfaces.python.export` returns the module text without writing.

The generated module is a thin loader. At import it reads the sibling
`<stem>.json`, builds one `MODEL_INTERFACE: ModelInterface` and one
`MODEL_INDEX: ModelIndex`, and `model_interface()` / `model_index()` return
those objects directly with no copy and no rescan. It imports the standard
library and `pyfmi_interfaces.model_interface`, never `pyfmi_interfaces.core`.
The module is not standalone: keep `<stem>.py` and `<stem>.json` together.
`reduction()` is available only with the explicit `include_reduction=True`
compatibility flag, and its core import stays lazy inside the function.

The public types live in `pyfmi_interfaces.model_interface`: `ModelInterface`,
`ModelIndex`, `InterfaceComponent`, `InterfacePort`, `InterfaceField`,
`InterfaceVariable`, `InterfaceAttribute`, `InterfaceIdentity`, and
`InterfaceExperiment`. `ModelIndex` holds read-only `MappingProxyType` maps
`by_name` keyed `(component, name)`, `by_value_reference` keyed
`(component, value_reference)`, and `by_component`, plus `variable()` and
`variable_by_value_reference()`. The package facade loads families lazily and
re-exports these types, so importing the generated module does not import
`pyfmi_interfaces.core`.

The JSON is canonical:
`json.loads(<stem>.json) == model_interface().to_dict()`. Its `format_version`
is 2 because variables use the JSON key `data_type` instead of `type_name`;
fields and parameters keep `type_name`. Both files are deterministic, carry no
clock, and equal reductions produce byte-identical output. Export refuses
duplicate component names, duplicate variable names per component, and duplicate
value references per component before writing, and refuses JSON-unsafe values
(bytes, non-string dict keys, non-finite floats, custom objects) with an
owner-named error. Neither file is an input, no parser exists, and no `pyfmi`
command is registered, so both artifacts are Python API output only.

## CLI

`pyfmi` has one subcommand, `package`, which writes a deterministic `.fmu`
archive from an already generated `modelDescription.xml` and binary. Every
written path is printed on stdout. Handled input errors print `pyfmi: <message>`
on stderr and exit 1; argument errors keep argparse's exit 2.

```text
usage: pyfmi [-h] COMMAND ...

pyfmi package -o OUT --model-description PATH --binary PATH \
    [--platform linux64] [--header PATH] [--resource PATH] [--documentation PATH]
```

The six representations are exposed through the registry, each backed by a
Python generator function; `pyfmi` only packages because it has no `Reduction`
input. See `examples/` for a complete export-then-package walkthrough.

## Development

Install the dev extra as above, then run everything through the venv:

```bash
venv/bin/python -m pytest               # everything, slow included
venv/bin/python -m pytest -m "not slow" # the CI subset
venv/bin/ruff check src tests
```

`UPDATE_GOLDENS=1` rewrites the byte-compared goldens locally and has no effect
when `CI` is set; review the diff before committing a golden. Contributor
rules, layering, and the oracle set are in [`AGENTS.md`](AGENTS.md).
