"""The generated Python model is deterministic and rebuilds the reduction.

Assertions run against the written module, so a writer that ignores
:func:`render_python_model` cannot pass. The central case imports the file and
compares the ``reduction()`` it returns with the hand-built input.
"""

from __future__ import annotations

import importlib.util
from dataclasses import replace
from pathlib import Path
from types import ModuleType

import pytest

from pyfmi_interfaces import generate_python_model
from pyfmi_interfaces.core.model import (
    Component,
    Experiment,
    ExportIdentity,
    Field,
    PortGroup,
    Reduction,
    Variable,
)
from pyfmi_interfaces.python import render_python_model

pytestmark = pytest.mark.component

GUID = "{01234567-89ab-cdef-0123-456789abcdef}"

EXPECTED_IMPORTS = """\
from pyfmi_interfaces.core import (
    Component,
    Experiment,
    ExportIdentity,
    Field,
    PortGroup,
    Reduction,
    Variable,
)
"""


def _scale_component() -> Component:
    return Component(
        name="Scale",
        doc="Scales an input by a gain.",
        parameters=(
            Field("gain", "Real"),
            Field("gains", "Real", array=2, base_index=1),
        ),
        ports=(
            PortGroup(
                name="u",
                definition="Signal",
                direction="in",
                causality="input",
                fields=(
                    Field("value", "Real"),
                    Field("vector", "Real", array=2),
                ),
                doc="Input signal.",
                attributes=(("unit", "m/s"), ("limits", (0.0, 1.0))),
            ),
            PortGroup(
                name="y",
                definition="Signal",
                direction="out",
                causality="output",
                fields=(Field("value", "Real"), Field("quality", "Integer")),
                doc=None,
                attributes=(("unit", "m/s"),),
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
                name="gains",
                type_name="Real",
                causality="parameter",
                variability="fixed",
                value_reference=1,
                index=2,
                description=None,
                member="gains",
                start=[1.0, 2.0],
                start_text="{1.0, 2.0}",
            ),
            Variable(
                name="u",
                type_name="Real",
                causality="input",
                variability=None,
                value_reference=2,
                index=3,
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
                value_reference=3,
                index=4,
                description=None,
                member="y.value",
            ),
        ),
        attributes=(
            ("quantity", "dimensionless"),
            ("limits", {"min": 0.0, "max": 10.0}),
        ),
    )


def _rich_reduction() -> Reduction:
    return Reduction(
        components=(_scale_component(),),
        identity=ExportIdentity("Root", False, GUID),
        package="Demo",
        experiment=Experiment(
            start_time=0.0,
            stop_time=2.0,
            tolerance=1e-6,
            step_size=0.1,
        ),
        root="Root",
        attributes=(("author", "tests"), ("revision", 3)),
    )


def _load(path: Path) -> ModuleType:
    name = f"_generated_{path.as_posix().replace('/', '_')}"
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_generate_writes_the_package_module(tmp_path: Path) -> None:
    """Drift caught: ``generate`` names the file differently from the package."""
    reduction = _rich_reduction()

    written = generate_python_model(reduction, tmp_path / "py")

    expected = tmp_path / "py" / "Demo.py"
    assert written == [expected]
    assert expected.read_text(encoding="utf-8") == render_python_model(reduction)


def test_written_module_round_trips_the_reduction(tmp_path: Path) -> None:
    """Drift caught: the generated literal loses or changes an authored value."""
    reduction = _rich_reduction()

    path = generate_python_model(reduction, tmp_path)[0]
    module = _load(path)

    assert module.reduction() == reduction


def test_generated_source_compiles_with_the_public_import_block(
    tmp_path: Path,
) -> None:
    reduction = _rich_reduction()

    path = generate_python_model(reduction, tmp_path)[0]
    source = path.read_text(encoding="utf-8")

    compile(source, str(path), "exec")
    assert '__all__ = ["reduction"]' in source
    assert "def reduction()" in source
    assert EXPECTED_IMPORTS in source


def test_two_renders_are_byte_identical() -> None:
    reduction = _rich_reduction()

    assert render_python_model(reduction) == render_python_model(reduction)


def test_empty_package_still_writes_model_module(tmp_path: Path) -> None:
    """An empty reduction is faithful, so the fallback stem is ``model``."""
    reduction = Reduction(
        components=(),
        identity=ExportIdentity("Root", True),
        package="",
    )

    path = generate_python_model(reduction, tmp_path)[0]

    assert path.name == "model.py"
    assert path.is_file()
    assert _load(path).reduction() == reduction


def test_duplicate_component_names_are_allowed(tmp_path: Path) -> None:
    first = _scale_component()
    second = replace(first, doc="A second component with the same name.")
    reduction = Reduction(
        components=(first, second),
        identity=ExportIdentity("Root", False),
        package="Demo",
    )

    path = generate_python_model(reduction, tmp_path)[0]

    assert _load(path).reduction() == reduction


def test_one_port_definition_with_different_fields_is_allowed(
    tmp_path: Path,
) -> None:
    component = replace(
        _scale_component(),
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
                fields=(Field("value", "Real"), Field("quality", "Integer")),
                doc=None,
            ),
        ),
    )
    reduction = Reduction(
        components=(component,),
        identity=ExportIdentity("Root", False),
        package="Demo",
    )

    path = generate_python_model(reduction, tmp_path)[0]

    assert _load(path).reduction() == reduction


def test_custom_object_in_variable_start_is_refused(tmp_path: Path) -> None:
    reduction = _rich_reduction()
    component = reduction.components[0]
    variables = tuple(
        replace(variable, start=object()) if variable.name == "gain" else variable
        for variable in component.variables
    )
    broken = replace(
        reduction, components=(replace(component, variables=variables),)
    )

    with pytest.raises(TypeError, match=r"Scale\.gain\.start must be"):
        generate_python_model(broken, tmp_path)


@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
def test_non_finite_variable_start_is_refused(
    tmp_path: Path, value: float
) -> None:
    reduction = _rich_reduction()
    component = reduction.components[0]
    variables = tuple(
        replace(variable, start=value) if variable.name == "gain" else variable
        for variable in component.variables
    )
    broken = replace(
        reduction, components=(replace(component, variables=variables),)
    )

    with pytest.raises(
        TypeError, match=r"Scale\.gain\.start must be a finite float"
    ):
        generate_python_model(broken, tmp_path)


@pytest.mark.parametrize(
    "name", ["start_time", "stop_time", "tolerance", "step_size"]
)
@pytest.mark.parametrize("value", [float("nan"), float("inf")])
def test_non_finite_experiment_field_is_refused(
    tmp_path: Path, name: str, value: float
) -> None:
    reduction = _rich_reduction()
    assert reduction.experiment is not None
    broken = replace(
        reduction,
        experiment=replace(reduction.experiment, **{name: value}),
    )

    with pytest.raises(
        TypeError, match=rf"Experiment\.{name} must be a finite float"
    ):
        generate_python_model(broken, tmp_path)
