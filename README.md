# pyfmi_interfaces

Export one caller-built interface `Reduction` as six peer representations, usable
in different environments: FMI 2.0 `modelDescription.xml`, C interface headers,
a C++17 runtime with a model seam, a Modelica package, a SysML v2 interface
view, and a generated Python model module. One registry maps each representation
name to its exporter, so every output is a projection or serializer of the same
reduction. No representation is accepted as an input.

**Library boundary.** Every representation consumes a `Reduction` the caller
constructs. FMI XML is built, serialized, and validated *only* through
`pyssp_standard.standard.fmi2`. What crosses to another project is the
representation's concrete files — modelDescription, C headers, C++ runtime
sources, Modelica text, SysML v2 text, or the generated Python module. `.fmu`
packaging is separate and consumes a built modelDescription and binary, not a
`Reduction` alone.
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
install resolves. `pyfmi_interfaces` is version 0.5.3 and requires Python 3.11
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
exporter. The `.fmu` archive is written by `pyssp_standard`'s `FMU` facade,
exposed here as the `pyfmi package` command; packaging consumes a built
modelDescription and binary, not a `Reduction` alone.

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

`generate_python_model(reduction, output_dir)` writes exactly one
`<output_dir>/<safe-package-stem>.py`: a self-contained module that imports the
core dataclasses, defines `__all__ = ["reduction"]`, and whose `reduction()`
rebuilds a `Reduction` equal to the input, interfaces included.
`render_python_model()` in `pyfmi_interfaces.python.export` returns the text
without writing.

The module is deterministic, carries no timestamp, and has no parser or `pyfmi`
command. Unlike the SysML representation it is a faithful serializer, not a
structural validation: an empty package, duplicate component names, and one
port-definition name with different fields are allowed and represented as given.
A value that cannot be written as a Python literal, such as a custom object or a
non-finite float, raises `TypeError` naming the owner. Python source is never an
input. The generated module is ordinary Python: a caller can import it and pass
its `reduction()` back to `export` or `export_all`, but the package itself ships
no importer and never parses the module.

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
