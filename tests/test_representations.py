"""Contract: one registry dispatches every representation of a reduction.

The registry is the public seam over the six built-in representations and any
extension a caller registers. These tests pin the fixed order, the
``export``/``export_all`` dispatch rules, option forwarding, extension
registration, and the validation that prevents partial output.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

import pytest

import pyfmi_interfaces.core.representation as representation_module
from pyfmi_interfaces import (
    Representation,
    export,
    export_all,
    register,
    representations,
)
from pyfmi_interfaces.core.model import (
    Component,
    Experiment,
    ExportIdentity,
    Field,
    PortGroup,
    Reduction,
    Variable,
)

pytestmark = pytest.mark.contract

BUILTIN_NAMES = [
    "model-description",
    "c",
    "runtime",
    "modelica",
    "sysml",
    "python",
]


def _reduction() -> Reduction:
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


def _duplicate_component_reduction() -> Reduction:
    component = _reduction().components[0]
    return replace(
        _reduction(),
        components=(component, replace(component, doc="Duplicate.")),
    )


def _duplicate_variable_reduction() -> Reduction:
    component = _reduction().components[0]
    variables = (*component.variables, replace(component.variables[0], index=99))
    return replace(
        _reduction(),
        components=(replace(component, variables=variables),),
    )


def _duplicate_value_reference_reduction() -> Reduction:
    component = _reduction().components[0]
    variables = (
        component.variables[0],
        replace(component.variables[1], value_reference=0),
        component.variables[2],
    )
    return replace(
        _reduction(),
        components=(replace(component, variables=variables),),
    )


def _unresolved_reduction() -> Reduction:
    """The standard reduction with every value reference and index cleared."""
    component = _reduction().components[0]
    variables = tuple(
        replace(variable, value_reference=None, index=None)
        for variable in component.variables
    )
    return replace(
        _reduction(),
        components=(replace(component, variables=variables),),
    )


def test_representations_are_registered_in_fixed_order():
    assert [item.name for item in representations()] == BUILTIN_NAMES


def test_every_representation_has_a_non_empty_unique_name_and_description():
    registered = representations()
    assert all(item.name for item in registered)
    assert all(item.description for item in registered)
    names = [item.name for item in registered]
    assert len(names) == len(set(names))


def test_export_writes_the_named_representation(tmp_path: Path):
    written = export(_reduction(), tmp_path, representation="sysml")

    assert written == [tmp_path / "Demo.sysml"]
    assert written[0].is_file()


def test_export_forwards_options_to_the_exporter(tmp_path: Path):
    written = export(
        _reduction(),
        tmp_path,
        representation="model-description",
        include_default_experiment=False,
    )

    xml = written[0].read_text(encoding="utf-8")
    assert "<DefaultExperiment" not in xml


def test_export_all_writes_every_builtin_into_its_own_directory(tmp_path: Path):
    written = export_all(_reduction(), tmp_path)

    assert list(written) == BUILTIN_NAMES
    expected = {
        "model-description": "model-description/Scale/modelDescription.xml",
        "c": "c/Demo_InterfaceCommon.h",
        "runtime": "runtime/Demo_Scale_fmi.cpp",
        "modelica": "modelica/GeneratedInterfaces/package.mo",
        "sysml": "sysml/Demo.sysml",
        "python": ["python/Demo.py", "python/Demo.json"],
    }
    for name, relatives in expected.items():
        paths = [path.relative_to(tmp_path).as_posix() for path in written[name]]
        if isinstance(relatives, str):
            relatives = [relatives]
        for relative in relatives:
            assert relative in paths
    assert all(path.is_file() for paths in written.values() for path in paths)


def test_export_all_accepts_a_bare_name(tmp_path: Path):
    written = export_all(_reduction(), tmp_path, names="sysml")

    assert list(written) == ["sysml"]
    assert sorted(path.name for path in tmp_path.iterdir()) == ["sysml"]
    assert written["sysml"] == [tmp_path / "sysml" / "Demo.sysml"]


def test_export_all_validates_every_name_before_writing(tmp_path: Path):
    with pytest.raises(ValueError):
        export_all(_reduction(), tmp_path, names=["sysml", "nope"])

    assert not (tmp_path / "sysml").exists()


@pytest.mark.parametrize(
    ("make_reduction", "message"),
    [
        (_duplicate_component_reduction, r"duplicate component name 'Scale'"),
        (
            _duplicate_variable_reduction,
            r"duplicate variable name 'gain' in component 'Scale'",
        ),
        (
            _duplicate_value_reference_reduction,
            r"duplicate value_reference 0 in component 'Scale'",
        ),
    ],
    ids=["component", "variable", "value-reference"],
)
def test_export_refuses_an_ambiguous_reduction_before_writing(
    tmp_path: Path,
    make_reduction: Callable[[], Reduction],
    message: str,
):
    with pytest.raises(ValueError, match=message):
        export(make_reduction(), tmp_path, representation="sysml")

    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize(
    ("make_reduction", "message"),
    [
        (_duplicate_component_reduction, r"duplicate component name 'Scale'"),
        (
            _duplicate_variable_reduction,
            r"duplicate variable name 'gain' in component 'Scale'",
        ),
        (
            _duplicate_value_reference_reduction,
            r"duplicate value_reference 0 in component 'Scale'",
        ),
    ],
    ids=["component", "variable", "value-reference"],
)
def test_export_all_refuses_an_ambiguous_reduction_before_writing(
    tmp_path: Path,
    make_reduction: Callable[[], Reduction],
    message: str,
):
    with pytest.raises(ValueError, match=message):
        export_all(make_reduction(), tmp_path, names="sysml")

    assert list(tmp_path.iterdir()) == []


def test_a_unique_reduction_still_exports_through_both_seams(tmp_path: Path):
    single = export(_reduction(), tmp_path / "one", representation="sysml")
    everything = export_all(_reduction(), tmp_path / "all", names="sysml")

    assert single == [tmp_path / "one" / "Demo.sysml"]
    assert everything == {"sysml": [tmp_path / "all" / "sysml" / "Demo.sysml"]}


def test_export_rejects_an_unknown_representation(tmp_path: Path):
    with pytest.raises(ValueError) as excinfo:
        export(_reduction(), tmp_path, representation="nope")

    message = str(excinfo.value)
    assert "nope" in message
    assert "sysml" in message


def test_a_custom_representation_can_be_registered(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    calls = []

    def exporter(reduction: Reduction, output_dir: Path) -> list[Path]:
        calls.append((reduction, output_dir))
        return []

    custom = Representation("custom", "custom test", exporter)
    monkeypatch.setattr(representation_module, "_REGISTRY", {"custom": custom})

    assert representations() == (custom,)
    written = export(_reduction(), tmp_path, representation="custom")

    assert written == []
    assert len(calls) == 1
    assert calls[0][1] == tmp_path


def _assert_resolved(reduction: Reduction) -> None:
    variables = reduction.components[0].variables
    assert [variable.value_reference for variable in variables] == [0, 1, 2]
    assert [variable.index for variable in variables] == [1, 2, 3]
    assert all(variable.value_reference is not None for variable in variables)


def _resolver_representation(calls: list[Reduction]) -> Representation:
    def exporter(reduction: Reduction, output_dir: Path) -> list[Path]:
        calls.append(reduction)
        return []

    return Representation("resolver", "resolver test", exporter)


def test_export_resolves_none_value_references_before_the_exporter(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    calls: list[Reduction] = []
    custom = _resolver_representation(calls)
    monkeypatch.setattr(representation_module, "_REGISTRY", {"resolver": custom})

    written = export(
        _unresolved_reduction(), tmp_path, representation="resolver"
    )

    assert written == []
    assert len(calls) == 1
    _assert_resolved(calls[0])


def test_export_all_resolves_none_value_references_before_the_exporter(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    calls: list[Reduction] = []
    custom = _resolver_representation(calls)
    monkeypatch.setattr(representation_module, "_REGISTRY", {"resolver": custom})

    written = export_all(_unresolved_reduction(), tmp_path, names="resolver")

    assert written == {"resolver": []}
    assert len(calls) == 1
    _assert_resolved(calls[0])


def test_register_rejects_a_duplicate_name():
    duplicate = Representation(
        "sysml", "duplicate", lambda reduction, output_dir: []
    )

    with pytest.raises(ValueError, match="sysml"):
        register(duplicate)


def test_register_rejects_an_empty_name():
    with pytest.raises(ValueError):
        register(Representation("", "description", lambda reduction, output: []))


def test_register_rejects_an_empty_description():
    with pytest.raises(ValueError):
        register(
            Representation("empty-description", "", lambda reduction, output: [])
        )


@pytest.mark.parametrize("name", ["../escape", "a/b", ".", ".."])
def test_register_rejects_an_unsafe_name(name: str):
    with pytest.raises(ValueError, match="safe directory token"):
        register(Representation(name, "description", lambda reduction, output: []))
