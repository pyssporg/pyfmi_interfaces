"""Build a ``Reduction`` by hand and export all six representations.

Run from the workspace root:

    python repos/pyfmi_interfaces/examples/build_reduction_artifacts.py

The representations land under ``build/examples/reduction-artifacts/`` unless
``--out`` is given, one directory per registry name: model-description, c,
runtime, modelica, sysml, and python. The script uses ``export_all``; it does not
compile or package anything.
"""

from __future__ import annotations

import argparse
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


def scale_reduction() -> Reduction:
    """One component with a parameter, an input port, and an output port."""
    component = Component(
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
    )
    return Reduction(
        components=(component,),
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
        default=Path("build/examples/reduction-artifacts"),
        help="output directory (default: build/examples/reduction-artifacts)",
    )
    args = parser.parse_args()

    reduction = scale_reduction()
    written = export_all(
        reduction,
        args.out,
        options={"model-description": {"generation_time": GENERATION_TIME}},
    )

    for paths in written.values():
        for path in paths:
            print(path)


if __name__ == "__main__":
    main()
