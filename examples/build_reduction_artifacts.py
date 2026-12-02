"""Build a ``Reduction`` by hand and export all six representations.

Run from the workspace root:

    python repos/pyfmi_interfaces/examples/build_reduction_artifacts.py

The representations land under ``examples/artifacts/`` unless ``--out`` is
given, one directory per registry name: model-description, c, runtime,
modelica, sysml, and python. Those files are checked in as reference output;
the command regenerates them. The script uses ``export_all``; it does not
compile or package anything.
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
    Variable,
    export_all,
)
from pyfmi_interfaces.core import Field, PortGroup

GENERATION_TIME = datetime(2026, 1, 1, tzinfo=timezone.utc)
DEFAULT_OUT = Path(__file__).resolve().parent / "artifacts"


def _signal_component(name: str, parameter: str, start: float) -> Component:
    """A ``Signal`` component: one parameter, an input ``u``, an output ``y``."""
    return Component(
        name=name,
        doc=None,
        parameters=(Field(parameter, "Real"),),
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
                name=parameter,
                type_name="Real",
                causality="parameter",
                variability="fixed",
                value_reference=0,
                index=1,
                description=None,
                member=parameter,
                start=start,
                start_text=str(start),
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
    )


def demo_reduction() -> Reduction:
    """Two components that share the ``Signal`` port definition."""
    return Reduction(
        components=(
            _signal_component("Offset", "bias", 1.0),
            _signal_component("Scale", "gain", 2.0),
        ),
        identity=ExportIdentity("Root", False),
        package="Demo",
        experiment=Experiment(start_time=0.0, stop_time=1.0, step_size=0.1),
        root="Root",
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
