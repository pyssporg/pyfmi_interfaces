"""Build a ``Reduction`` without ports and export all five representations.

Run from the workspace root:

    python repos/pyfmi_interfaces/examples/build_variables_artifacts.py

This is the port-free counterpart of ``build_reduction_artifacts.py``: the
same ``Scale`` interface -- one ``gain`` parameter, an input ``u``, and an
output ``y`` -- authored as plain ``Variable`` entries instead of
``PortGroup`` usages. The representations land under
``examples/artifacts_plain/`` unless ``--out`` is given, one directory per
registry name: model-description, c, runtime, modelica, and python. Those
files are checked in as reference output; the command regenerates them, and
diffing the two artifact trees shows what ports change. The script uses
``export_all``; it does not compile or package anything.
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
from pyfmi_interfaces.core import Field, Variable

GENERATION_TIME = datetime(2026, 1, 1, tzinfo=timezone.utc)
DEFAULT_OUT = Path(__file__).resolve().parent / "artifacts_plain"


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
        .with_variables(
            Variable(
                name="u",
                type_name="Real",
                causality="input",
                variability="continuous",
                member="u",
            ),
            Variable(
                name="y",
                type_name="Real",
                causality="output",
                variability="continuous",
                member="y",
            ),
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
        help="output directory (default: examples/artifacts_plain)",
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
