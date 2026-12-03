"""The generated typed Python model and JSON view are deterministic and faithful.

Assertions run against the written files, so a writer that ignores
:func:`render_python_model` or the interface builder cannot pass. The central
cases import the module and check the typed payload, the cached index, and the
canonical mapping against ``json.loads`` of the adjacent ``.json``.
"""

from __future__ import annotations

import importlib.util
import json
from dataclasses import replace
from pathlib import Path
from types import ModuleType

import pytest

from pyfmi_interfaces import generate_python_model
from pyfmi_interfaces.core.model import (
    Component,
    Enumeration,
    Experiment,
    ExportIdentity,
    Field,
    PortGroup,
    Reduction,
    UnitDefinition,
    Variable,
)
from pyfmi_interfaces.model_description.document import (
    FMI_VERSION,
    model_description_document,
)
from pyfmi_interfaces.model_interface import (
    InterfaceVariable,
    ModelIndex,
    ModelInterface,
)
from pyfmi_interfaces.python import render_python_model

pytestmark = pytest.mark.component

GUID = "{01234567-89ab-cdef-0123-456789abcdef}"

EXPECTED_IMPORTS = """\
from pathlib import Path

from pyfmi_interfaces.model_interface import (
    ModelIndex,
    ModelInterface,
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


def _enum_reduction() -> Reduction:
    component = _scale_component()
    variables = tuple(
        replace(variable, unit="m/s", display_unit="km/h")
        if variable.name == "u"
        else variable
        for variable in component.variables
    )
    mode = Variable(
        name="mode",
        type_name="Enumeration",
        causality="parameter",
        variability="fixed",
        value_reference=None,
        index=None,
        start=0,
        start_text="0",
        declared_type="Mode",
    )
    component = replace(
        component,
        parameters=(
            *component.parameters,
            Field("speed", "Real", unit="m/s", display_unit="km/h"),
            Field("mode", "Enumeration", declared_type="Mode"),
        ),
        variables=(*variables, mode),
        enumerations=(
            Enumeration(name="Mode", items=(("Off", 0), ("On", 1))),
        ),
        unit_definitions=(
            UnitDefinition(
                name="m/s",
                base_unit=(("m", "1"), ("s", "-1")),
            ),
        ),
    )
    return replace(_rich_reduction(), components=(component,))


def _load(path: Path) -> ModuleType:
    name = f"_generated_{path.as_posix().replace('/', '_')}"
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_generate_writes_the_package_module_then_json(tmp_path: Path) -> None:
    """Drift caught: ``generate`` names or orders the files differently."""
    reduction = _rich_reduction()

    written = generate_python_model(reduction, tmp_path / "py")

    expected_py = tmp_path / "py" / "Demo.py"
    expected_json = tmp_path / "py" / "Demo.json"
    assert written == [expected_py, expected_json]
    assert expected_py.read_text(encoding="utf-8") == render_python_model(
        reduction
    )
    assert json.loads(expected_json.read_text(encoding="utf-8"))["name"] == (
        "Demo"
    )


def test_model_interface_is_typed_and_cached(tmp_path: Path) -> None:
    """Drift caught: ``model_interface()`` returns a dict or a new object."""
    module_path, _ = generate_python_model(_rich_reduction(), tmp_path)
    module = _load(module_path)

    interface = module.model_interface()

    assert isinstance(interface, ModelInterface)
    assert not isinstance(interface, dict)
    assert module.model_interface() is interface
    assert module.MODEL_INTERFACE is interface


def test_model_index_is_typed_and_cached(tmp_path: Path) -> None:
    """Drift caught: ``model_index()`` deep-copies or rebuilds the index."""
    module_path, _ = generate_python_model(_rich_reduction(), tmp_path)
    module = _load(module_path)

    index = module.model_index()

    assert isinstance(index, ModelIndex)
    assert not isinstance(index, dict)
    assert module.model_index() is index
    assert module.MODEL_INDEX is index


def test_model_index_lookups_share_the_payload_objects(
    tmp_path: Path,
) -> None:
    """Drift caught: lookups return copies or a different component object."""
    module_path, _ = generate_python_model(_rich_reduction(), tmp_path)
    module = _load(module_path)
    index = module.model_index()

    component = next(
        item
        for item in module.MODEL_INTERFACE.components
        if item.name == "Scale"
    )
    variable = index.by_name[("Scale", "gain")]

    assert isinstance(variable, InterfaceVariable)
    assert index.variable("Scale", "gain") is variable
    assert index.by_value_reference[("Scale", 0)] is variable
    assert index.variable_by_value_reference("Scale", 0) is variable
    assert index.by_component["Scale"] is component


def test_model_index_maps_are_read_only(tmp_path: Path) -> None:
    module_path, _ = generate_python_model(_rich_reduction(), tmp_path)
    index = _load(module_path).model_index()

    with pytest.raises(TypeError):
        index.by_name[("Scale", "gain")] = index.by_name[("Scale", "gain")]


def test_generate_builds_the_interface_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Drift caught: the module and JSON build the interface separately."""
    import pyfmi_interfaces.python.export as export_module

    original = export_module.build_model_interface
    calls = []

    def counted(reduction):
        calls.append(reduction)
        return original(reduction)

    monkeypatch.setattr(export_module, "build_model_interface", counted)
    generate_python_model(_rich_reduction(), tmp_path)

    assert len(calls) == 1


def test_json_and_module_mapping_are_equal(tmp_path: Path) -> None:
    """Drift caught: the loader's typed view and the canonical JSON disagree."""
    module_path, json_path = generate_python_model(
        _rich_reduction(), tmp_path
    )
    module = _load(module_path)

    data = json.loads(json_path.read_text(encoding="utf-8"))
    assert data == module.model_interface().to_dict()
    assert ModelInterface.from_json(json_path) == module.model_interface()


def test_generated_module_requires_its_canonical_json(tmp_path: Path) -> None:
    """The thin loader is deliberately not standalone."""
    module_path, json_path = generate_python_model(_rich_reduction(), tmp_path)

    json_path.unlink()
    with pytest.raises(FileNotFoundError):
        _load(module_path)


def test_initial_unknowns_are_json_lists(tmp_path: Path) -> None:
    """Drift caught: a tuple in ``to_dict`` breaks JSON round-trip equality."""
    reduction = replace(
        _rich_reduction(),
        components=(
            replace(_scale_component(), initial_unknowns=(3, 4)),
        ),
    )

    module_path, json_path = generate_python_model(reduction, tmp_path)
    module = _load(module_path)
    data = json.loads(json_path.read_text(encoding="utf-8"))

    assert data["components"][0]["initial_unknowns"] == [3, 4]
    assert data == module.model_interface().to_dict()


def test_to_dict_uses_data_type_and_format_version_two(
    tmp_path: Path,
) -> None:
    """Drift caught: variables keep ``type_name`` or the version stays 1."""
    reduction = _rich_reduction()

    _, json_path = generate_python_model(reduction, tmp_path)
    interface = json.loads(json_path.read_text(encoding="utf-8"))

    assert interface["format"] == "pyfmi_interfaces.model-interface"
    assert interface["format_version"] == 2
    for component in interface["components"]:
        for variable in component["variables"]:
            assert "data_type" in variable
            assert "type_name" not in variable
        for parameter in component["parameters"]:
            assert "type_name" in parameter
        for port in component["ports"]:
            for field in port["fields"]:
                assert "type_name" in field


def test_interface_matches_the_model_description_identity(
    tmp_path: Path,
) -> None:
    """Drift caught: name, guid, or FMI version diverges from the XML view."""
    reduction = _rich_reduction()

    _, json_path = generate_python_model(reduction, tmp_path)
    interface = json.loads(json_path.read_text(encoding="utf-8"))

    assert interface["fmi_version"] == FMI_VERSION == "2.0"
    assert len(interface["components"]) == len(reduction.components)
    for component, entry in zip(
        reduction.components, interface["components"], strict=True
    ):
        document = model_description_document(reduction, component)
        assert entry["model_name"] == document.model_name
        assert entry["guid"] == document.guid
        assert entry["guid"] == GUID
        assert interface["fmi_version"] == document.fmi_version


def test_default_module_is_a_thin_loader(tmp_path: Path) -> None:
    """Drift caught: a default module embeds payload or authoring types."""
    reduction = _rich_reduction()

    module_path, _ = generate_python_model(reduction, tmp_path)
    source = module_path.read_text(encoding="utf-8")

    assert "Reduction(" not in source
    assert "from pyfmi_interfaces.core" not in source
    assert "InterfaceVariable(" not in source
    assert "ModelInterface.from_json(" in source
    assert "Path(__file__).with_suffix('.json')" in source
    assert "import copy" not in source
    assert "import json" not in source
    assert "import pprint" not in source


def test_default_module_compiles_with_the_public_shape(
    tmp_path: Path,
) -> None:
    reduction = _rich_reduction()

    path = generate_python_model(reduction, tmp_path)[0]
    source = path.read_text(encoding="utf-8")

    compile(source, str(path), "exec")
    assert (
        "__all__ = ['MODEL_INDEX', 'MODEL_INTERFACE', 'model_index', "
        "'model_interface']"
    ) in source
    assert "MODEL_INTERFACE: ModelInterface = ModelInterface.from_json(" in source
    assert (
        "MODEL_INDEX: ModelIndex = ModelIndex(MODEL_INTERFACE)" in source
    )
    assert "def model_interface() -> ModelInterface:" in source
    assert "def model_index() -> ModelIndex:" in source
    assert "def reduction()" not in source
    assert EXPECTED_IMPORTS in source


def test_compatibility_reduction_round_trips_with_a_lazy_core_import(
    tmp_path: Path,
) -> None:
    reduction = _rich_reduction()

    module_path = generate_python_model(
        reduction, tmp_path, include_reduction=True
    )[0]
    source = module_path.read_text(encoding="utf-8")
    module = _load(module_path)

    assert module.reduction() == reduction
    assert "def reduction() -> Reduction:" in source
    assert "    return Reduction(" in source
    prefix, _, suffix = source.partition("def reduction()")
    assert "from pyfmi_interfaces.core" not in prefix
    assert "\n    from pyfmi_interfaces.core import (\n" in suffix


def _dict_order_reduction(*, reverse: bool) -> Reduction:
    start = {"y": 2, "x": 1} if reverse else {"x": 1, "y": 2}
    limits = {"max": 10.0, "min": 0.0} if reverse else {"min": 0.0, "max": 10.0}
    component = _scale_component()
    variables = tuple(
        replace(variable, start=start) if variable.name == "gain" else variable
        for variable in component.variables
    )
    return replace(
        _rich_reduction(),
        components=(
            replace(
                component,
                variables=variables,
                attributes=(("quantity", "dimensionless"), ("limits", limits)),
            ),
        ),
    )


def test_dict_insertion_order_does_not_change_rendered_bytes(
    tmp_path: Path,
) -> None:
    """Equal reductions render identical JSON whatever the authored dict order."""
    forward = _dict_order_reduction(reverse=False)
    reverse = _dict_order_reduction(reverse=True)
    assert forward == reverse

    forward_py, forward_json = generate_python_model(forward, tmp_path / "fwd")
    reverse_py, reverse_json = generate_python_model(reverse, tmp_path / "rev")
    assert forward_json.read_bytes() == reverse_json.read_bytes()
    assert forward_py.read_bytes() == reverse_py.read_bytes()

    forward_inc_py, forward_inc_json = generate_python_model(
        forward, tmp_path / "fwd-inc", include_reduction=True
    )
    reverse_inc_py, reverse_inc_json = generate_python_model(
        reverse, tmp_path / "rev-inc", include_reduction=True
    )
    assert forward_inc_json.read_bytes() == reverse_inc_json.read_bytes()
    assert forward_inc_py.read_bytes() == reverse_inc_py.read_bytes()
    assert _load(forward_inc_py).reduction() == _load(reverse_inc_py).reduction()


def test_both_artifacts_are_deterministic(tmp_path: Path) -> None:
    reduction = _rich_reduction()

    first = generate_python_model(reduction, tmp_path / "first")
    second = generate_python_model(reduction, tmp_path / "second")

    assert render_python_model(reduction) == render_python_model(
        _rich_reduction()
    )
    assert [path.read_bytes() for path in first] == [
        path.read_bytes() for path in second
    ]


def test_empty_package_still_writes_both_artifacts(tmp_path: Path) -> None:
    """An empty reduction is faithful, so the fallback stem is ``model``."""
    reduction = Reduction(
        components=(),
        identity=ExportIdentity("Root", True),
        package="",
    )

    module_path, json_path = generate_python_model(reduction, tmp_path)
    module = _load(module_path)

    assert module_path.name == "model.py"
    assert json_path.name == "model.json"
    interface = module.model_interface()
    assert isinstance(interface, ModelInterface)
    assert interface.components == ()
    assert interface.experiment is None
    assert module.MODEL_INDEX.by_name == {}
    assert json.loads(json_path.read_text(encoding="utf-8"))["components"] == []


def test_duplicate_component_names_are_refused(tmp_path: Path) -> None:
    first = _scale_component()
    second = replace(first, doc="A second component with the same name.")
    reduction = Reduction(
        components=(first, second),
        identity=ExportIdentity("Root", False),
        package="Demo",
    )

    with pytest.raises(ValueError, match=r"duplicate component name 'Scale'"):
        generate_python_model(reduction, tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_duplicate_variable_names_are_refused(tmp_path: Path) -> None:
    component = _scale_component()
    variables = (*component.variables, replace(component.variables[0], index=99))
    reduction = Reduction(
        components=(replace(component, variables=variables),),
        identity=ExportIdentity("Root", False),
        package="Demo",
    )

    with pytest.raises(
        ValueError, match=r"duplicate variable name 'gain' in component 'Scale'"
    ):
        generate_python_model(reduction, tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_duplicate_value_references_are_refused(tmp_path: Path) -> None:
    component = _scale_component()
    variables = (
        component.variables[0],
        replace(component.variables[1], value_reference=0),
        *component.variables[2:],
    )
    reduction = Reduction(
        components=(replace(component, variables=variables),),
        identity=ExportIdentity("Root", False),
        package="Demo",
    )

    with pytest.raises(
        ValueError,
        match=r"duplicate value_reference 0 in component 'Scale'",
    ):
        generate_python_model(reduction, tmp_path)
    assert list(tmp_path.iterdir()) == []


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

    module_path, _ = generate_python_model(
        reduction, tmp_path, include_reduction=True
    )

    assert _load(module_path).reduction() == reduction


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


def test_bytes_are_refused_by_owner(tmp_path: Path) -> None:
    reduction = _rich_reduction()
    component = reduction.components[0]
    broken = replace(
        reduction,
        components=(
            replace(component, attributes=(("blob", b"\x00"),)),
        ),
    )

    with pytest.raises(TypeError, match=r"Scale\.blob must not be bytes"):
        generate_python_model(broken, tmp_path)


def test_dictionary_with_non_string_keys_is_refused(tmp_path: Path) -> None:
    reduction = _rich_reduction()
    component = reduction.components[0]
    broken = replace(
        reduction,
        components=(replace(component, attributes=(("mapping", {1: "x"}),)),),
    )

    with pytest.raises(
        TypeError, match=r"Scale\.mapping must have string keys"
    ):
        generate_python_model(broken, tmp_path)


def test_lists_tuples_and_string_keyed_dicts_are_converted(
    tmp_path: Path,
) -> None:
    reduction = _rich_reduction()

    _, json_path = generate_python_model(reduction, tmp_path)
    interface = json.loads(json_path.read_text(encoding="utf-8"))

    component = interface["components"][0]
    assert component["attributes"] == [
        {"name": "quantity", "value": "dimensionless"},
        {"name": "limits", "value": {"min": 0.0, "max": 10.0}},
    ]
    assert component["ports"][0]["attributes"][1] == {
        "name": "limits",
        "value": [0.0, 1.0],
    }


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


def test_generate_resolves_value_references_and_indices(
    tmp_path: Path,
) -> None:
    """Drift caught: an exporter re-derives numbering instead of resolving."""
    reduction = _enum_reduction()
    mode = reduction.components[0].variables[-1]
    assert mode.value_reference is None
    assert mode.index is None

    _, json_path = generate_python_model(reduction, tmp_path)
    data = json.loads(json_path.read_text(encoding="utf-8"))

    variables = data["components"][0]["variables"]
    assert [variable["value_reference"] for variable in variables] == [
        0,
        1,
        2,
        3,
        4,
    ]
    assert [variable["index"] for variable in variables] == [1, 2, 3, 4, 5]
    assert variables[-1]["name"] == "mode"


def test_enum_definitions_and_units_are_in_the_json_payload(
    tmp_path: Path,
) -> None:
    """Drift caught: the canonical JSON drops enums or the new unit metadata."""
    _, json_path = generate_python_model(_enum_reduction(), tmp_path)
    component = json.loads(json_path.read_text(encoding="utf-8"))[
        "components"
    ][0]

    assert component["enumerations"] == [
        {
            "name": "Mode",
            "items": [
                {"name": "Off", "value": 0},
                {"name": "On", "value": 1},
            ],
        }
    ]
    assert component["unit_definitions"] == [
        {
            "name": "m/s",
            "base_unit": [
                {"name": "m", "value": "1"},
                {"name": "s", "value": "-1"},
            ],
        }
    ]

    mode = next(
        variable
        for variable in component["variables"]
        if variable["name"] == "mode"
    )
    assert mode["data_type"] == "Enumeration"
    assert mode["declared_type"] == "Mode"

    unit_variable = next(
        variable
        for variable in component["variables"]
        if variable["name"] == "u"
    )
    assert unit_variable["unit"] == "m/s"
    assert unit_variable["display_unit"] == "km/h"

    speed, mode_parameter = component["parameters"][-2:]
    assert speed["unit"] == "m/s"
    assert speed["display_unit"] == "km/h"
    assert mode_parameter["declared_type"] == "Mode"


def test_static_module_exposes_enum_and_unit_metadata(
    tmp_path: Path,
) -> None:
    """Drift caught: the generated static view exposes only the old mirror."""
    module_path, _ = generate_python_model(_enum_reduction(), tmp_path)
    module = _load(module_path)
    component = module.MODEL_INTERFACE.components[0]

    enumeration = component.enumerations[0]
    assert enumeration.name == "Mode"
    assert [(item.name, item.value) for item in enumeration.items] == [
        ("Off", 0),
        ("On", 1),
    ]
    definition = component.unit_definitions[0]
    assert definition.name == "m/s"
    assert [(base.name, base.value) for base in definition.base_unit] == [
        ("m", "1"),
        ("s", "-1"),
    ]

    mode = module.MODEL_INDEX.variable("Scale", "mode")
    assert mode.data_type == "Enumeration"
    assert mode.declared_type == "Mode"
    unit_variable = module.MODEL_INDEX.variable("Scale", "u")
    assert unit_variable.unit == "m/s"
    assert unit_variable.display_unit == "km/h"


def test_old_json_without_new_keys_still_loads(tmp_path: Path) -> None:
    """Drift caught: new optional keys become required for older documents."""
    _, json_path = generate_python_model(_rich_reduction(), tmp_path)
    data = json.loads(json_path.read_text(encoding="utf-8"))

    component = data["components"][0]
    assert "enumerations" not in component
    assert "unit_definitions" not in component
    for variable in component["variables"]:
        assert "declared_type" not in variable
        assert "display_unit" not in variable
    for parameter in component["parameters"]:
        assert "unit" not in parameter
        assert "display_unit" not in parameter
        assert "declared_type" not in parameter

    interface = ModelInterface.from_dict(data)
    assert interface.to_dict() == data
    assert interface == ModelInterface.from_json(json_path)
