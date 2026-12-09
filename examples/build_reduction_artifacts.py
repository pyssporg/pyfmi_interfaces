"""Build a ``Reduction`` by hand and export all five representations.

Run from the workspace root:

    python repos/pyfmi_interfaces/examples/build_reduction_artifacts.py

The representations land under ``examples/artifacts/`` unless ``--out`` is
given, one directory per registry name: model-description, c, runtime,
modelica, and python. Those files are checked in as reference output; the
command regenerates them. The script uses ``export_all``; it does not compile
or package anything.
"""

from __future__ import annotations

import argparse
import os
from datetime import datetime, timezone
from pathlib import Path

from pyfmi_interfaces import (
    Component,
    Experiment,
    ExportIdentity,
    Reduction,
    export_all,
)
from pyfmi_interfaces.core import Field, PortGroup

GENERATION_TIME = datetime(2026, 1, 1, tzinfo=timezone.utc)
DEFAULT_OUT = Path(__file__).resolve().parent / "artifacts"


def _scale_component() -> Component:
    """``Scale``: one ``gain`` parameter, an input ``u``, and an output ``y``."""
    return (
        Component(
            name="Scale",
            doc=None,
            parameters=(),
            ports=(),
            variables=(),
            attributes=(),
        )
        .with_parameter(Field("gain", "Real"), start=2.0)
        .with_port(
            PortGroup(
                name="u",
                definition="Signal",
                direction="in",
                causality="input",
                fields=(Field("value", "Real"),),
                doc=None,
            )
        )
        .with_port(
            PortGroup(
                name="y",
                definition="Signal",
                direction="out",
                causality="output",
                fields=(Field("value", "Real"),),
                doc=None,
            )
        )
    )


def demo_reduction() -> Reduction:
    """One component interface, exported whole."""
    return Reduction(
        component=_scale_component(),
        identity=ExportIdentity("Scale"),
        package="Demo",
        experiment=Experiment(start_time=0.0, stop_time=1.0, step_size=0.1),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT,
        help="output directory (default: examples/artifacts)",
    )
    args = parser.parse_args()

    reduction = demo_reduction()
    written = export_all(
        reduction,
        args.out,
        options={"model-description": {"generation_time": GENERATION_TIME}},
    )

    for paths in written.values():
        for path in paths:
            print(os.path.relpath(path))


if __name__ == "__main__":
    main()
