"""Component tests for the ``modelDescription.xml`` emission path."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

from pyfmi_interfaces import generate_model_description
from pyfmi_interfaces.core import (
    Component,
    Enumeration,
    Experiment,
    ExportIdentity,
    Reduction,
    UnitDefinition,
    Variable,
)
from pyfmi_interfaces.core.spelling import format_start
from pyfmi_interfaces.model_description.document import render_model_description

pytestmark = pytest.mark.component

GENERATION_TIME = datetime(2026, 1, 1, tzinfo=timezone.utc)

BARE_GUID = "01234567-89ab-cdef-0123-456789abcdef"
BRACED_GUID = "{01234567-89ab-cdef-0123-456789abcdef}"

#: The uuid5-derived guid of ``model_name="Scale"`` with no override.
DEFAULT_GUID = "{f9f69d93-df75-5021-883a-efac00502b09}"


def _variable(
    name: str, causality: str, value_reference: int, index: int
) -> Variable:
    return Variable(
        name=name,
        type_name="Real",
        causality=causality,
        variability="continuous",
        value_reference=value_reference,
        index=index,
        description=None,
        member=name,
    )


def _reduction(guid: str | None = None) -> Reduction:
    component = Component(
        name="Scale",
        doc=None,
        parameters=(),
        ports=(),
        variables=(
            _variable("u", "input", 0, 1),
            _variable("y", "output", 1, 2),
        ),
    )
    return Reduction(
        component=component,
        identity=ExportIdentity("Scale", guid),
        package="Demo",
        experiment=Experiment(start_time=0.0, stop_time=1.0, step_size=0.1),
    )


def test_default_experiment_is_present_by_default() -> None:
    xml = render_model_description(
        _reduction(), generation_time=GENERATION_TIME
    )

    assert "<DefaultExperiment" in xml


def test_default_experiment_is_absent_when_excluded(tmp_path: Path) -> None:
    paths = generate_model_description(
        _reduction(),
        tmp_path,
        generation_time=GENERATION_TIME,
        include_default_experiment=False,
    )
    xml = paths[0].read_text(encoding="utf-8")

    assert paths == [tmp_path / "modelDescription.xml"]
    assert "DefaultExperiment" not in xml


@pytest.mark.parametrize("value", [BARE_GUID, BRACED_GUID])
def test_guid_override_is_written_verbatim(value: str) -> None:
    xml = render_model_description(
        _reduction(value), generation_time=GENERATION_TIME
    )

    assert ET.fromstring(xml).attrib["guid"] == value


def test_default_guid_is_unchanged() -> None:
    xml = render_model_description(
        _reduction(), generation_time=GENERATION_TIME
    )

    assert ET.fromstring(xml).attrib["guid"] == DEFAULT_GUID


@pytest.mark.parametrize("value", ["", "   "])
def test_empty_guid_override_is_rejected(value: str) -> None:
    with pytest.raises(ValueError, match="Scale"):
        render_model_description(
            _reduction(value), generation_time=GENERATION_TIME
        )


def _passthrough_reduction(**component_kwargs) -> Reduction:
    component = Component(
        name="Scale",
        doc=None,
        parameters=(),
        ports=(),
        variables=(
            _variable("u", "input", 0, 1),
            _variable("y", "output", 1, 2),
        ),
        **component_kwargs,
    )
    return Reduction(
        component=component,
        identity=ExportIdentity("Scale"),
        package="Demo",
    )


def test_unit_and_initial_are_emitted_verbatim() -> None:
    component = Component(
        name="Scale",
        doc=None,
        parameters=(),
        ports=(),
        variables=(
            Variable(
                name="u",
                type_name="Real",
                causality="input",
                variability="continuous",
                value_reference=0,
                index=1,
                description=None,
                member="u",
                start=1.5,
                start_text=format_start("Real", 1.5),
                unit="K",
                initial="exact",
            ),
        ),
    )
    reduction = Reduction(
        component=component,
        identity=ExportIdentity("Scale"),
        package="Demo",
    )
    xml = render_model_description(reduction, generation_time=GENERATION_TIME)
    root = ET.fromstring(xml)

    variable = root.find("ModelVariables/ScalarVariable")
    assert variable is not None
    assert variable.attrib["initial"] == "exact"
    real = variable.find("Real")
    assert real is not None
    assert real.attrib["unit"] == "K"


def test_enumeration_and_unit_definitions_are_emitted() -> None:
    component = Component(
        name="Scale",
        doc=None,
        parameters=(),
        ports=(),
        variables=(
            Variable(
                name="mode",
                type_name="Enumeration",
                causality="input",
                variability="discrete",
                value_reference=None,
                index=None,
                description=None,
                member="mode",
                start=1,
                start_text=format_start("Enumeration", 1),
                declared_type="Mode",
            ),
            Variable(
                name="temperature",
                type_name="Real",
                causality="input",
                variability="continuous",
                description=None,
                member="temperature",
                unit="K",
                display_unit="degC",
            ),
        ),
        enumerations=(
            Enumeration(name="Mode", items=(("Off", 0), ("On", 1))),
        ),
        unit_definitions=(
            UnitDefinition(name="K", base_unit=(("K", "1"),)),
        ),
    )
    reduction = Reduction(
        component=component,
        identity=ExportIdentity("Scale"),
        package="Demo",
    )
    xml = render_model_description(reduction, generation_time=GENERATION_TIME)
    root = ET.fromstring(xml)

    simple_type = root.find("TypeDefinitions/SimpleType")
    assert simple_type is not None
    assert simple_type.attrib["name"] == "Mode"
    enumeration = simple_type.find("Enumeration")
    assert enumeration is not None
    assert [
        item.attrib for item in enumeration.findall("Item")
    ] == [
        {"name": "Off", "value": "0"},
        {"name": "On", "value": "1"},
    ]

    unit = root.find("UnitDefinitions/Unit")
    assert unit is not None
    assert unit.attrib["name"] == "K"
    base_unit = unit.find("BaseUnit")
    assert base_unit is not None
    assert base_unit.attrib == {"K": "1"}

    mode, temperature = root.findall("ModelVariables/ScalarVariable")
    assert mode.attrib["valueReference"] == "0"
    enumeration_variable = mode.find("Enumeration")
    assert enumeration_variable is not None
    assert enumeration_variable.attrib["declaredType"] == "Mode"
    assert enumeration_variable.attrib["start"] == "1"
    assert "unit" not in enumeration_variable.attrib
    assert "displayUnit" not in enumeration_variable.attrib

    assert temperature.attrib["valueReference"] == "1"
    real = temperature.find("Real")
    assert real is not None
    assert real.attrib["unit"] == "K"
    assert real.attrib["displayUnit"] == "degC"
    assert "declaredType" not in real.attrib


def test_absent_enumeration_and_unit_definitions_add_no_elements() -> None:
    xml = render_model_description(
        _passthrough_reduction(), generation_time=GENERATION_TIME
    )
    root = ET.fromstring(xml)

    assert root.find("TypeDefinitions") is None
    assert root.find("UnitDefinitions") is None
    variable = root.find("ModelVariables/ScalarVariable")
    assert variable is not None
    real = variable.find("Real")
    assert real is not None
    assert "declaredType" not in real.attrib
    assert "displayUnit" not in real.attrib


def test_capabilities_are_emitted_verbatim() -> None:
    reduction = _passthrough_reduction(
        capabilities=(
            ("canGetAndSetFMUstate", "false"),
            ("canHandleVariableCommunicationStepSize", "true"),
        ),
    )
    xml = render_model_description(reduction, generation_time=GENERATION_TIME)
    interface = ET.fromstring(xml).find("CoSimulation")

    assert interface is not None
    assert interface.attrib["canGetAndSetFMUstate"] == "false"
    assert interface.attrib["canHandleVariableCommunicationStepSize"] == "true"


def test_initial_unknowns_override_is_respected() -> None:
    reduction = _passthrough_reduction(initial_unknowns=(1,))
    xml = render_model_description(reduction, generation_time=GENERATION_TIME)
    root = ET.fromstring(xml)

    outputs = [u.attrib["index"] for u in root.findall("ModelStructure/Outputs/Unknown")]
    initial = [
        u.attrib["index"]
        for u in root.findall("ModelStructure/InitialUnknowns/Unknown")
    ]
    assert outputs == ["2"]
    assert initial == ["1"]


def test_initial_unknowns_none_emits_all_outputs() -> None:
    xml = render_model_description(
        _passthrough_reduction(), generation_time=GENERATION_TIME
    )
    root = ET.fromstring(xml)

    initial = [
        u.attrib["index"]
        for u in root.findall("ModelStructure/InitialUnknowns/Unknown")
    ]
    assert initial == ["2"]


def test_generation_tool_override_is_used() -> None:
    reduction = Reduction(
        component=_passthrough_reduction().component,
        identity=ExportIdentity("Scale"),
        package="Demo",
        generation_tool="pyfmi_interop",
    )
    xml = render_model_description(reduction, generation_time=GENERATION_TIME)

    assert ET.fromstring(xml).attrib["generationTool"] == "pyfmi_interop"


def test_generation_time_can_be_omitted() -> None:
    xml = render_model_description(
        _passthrough_reduction(),
        generation_time=GENERATION_TIME,
        include_generation_time=False,
    )
    root = ET.fromstring(xml)

    assert "generationDateAndTime" not in root.attrib
    assert root.attrib["fmiVersion"] == "2.0"
    assert root.find("ModelVariables/ScalarVariable") is not None


def test_defaults_leave_existing_document_unchanged() -> None:
    xml = render_model_description(
        _passthrough_reduction(), generation_time=GENERATION_TIME
    )
    root = ET.fromstring(xml)
    interface = root.find("CoSimulation")
    variable = root.find("ModelVariables/ScalarVariable")
    real = variable.find("Real") if variable is not None else None

    assert root.attrib["generationTool"] == "pyfmi_interfaces tooling"
    assert root.attrib["generationDateAndTime"]
    assert interface is not None
    assert set(interface.attrib) == {"modelIdentifier"}
    assert variable is not None
    assert "initial" not in variable.attrib
    assert real is not None
    assert "unit" not in real.attrib
    initial = [
        u.attrib["index"]
        for u in root.findall("ModelStructure/InitialUnknowns/Unknown")
    ]
    assert initial == ["2"]


def test_reduction_metadata_is_emitted() -> None:
    """Drift caught: producer-supplied author/version/count are dropped."""
    component = Component(
        name="Meta",
        doc=None,
        parameters=(),
        ports=(),
        variables=(
            Variable(
                name="x",
                type_name="Real",
                causality="output",
                variability=None,
                value_reference=0,
                index=1,
                description=None,
                member="x",
            ),
        ),
        attributes=(),
    )
    reduction = Reduction(
        component=component,
        identity=ExportIdentity("Meta"),
        package="",
        author="pyssporg",
        version="1.2.3",
        number_of_event_indicators=0,
    )

    xml = render_model_description(reduction, generation_time=GENERATION_TIME)
    root = ET.fromstring(xml)

    assert root.attrib["author"] == "pyssporg"
    assert root.attrib["version"] == "1.2.3"
    assert root.attrib["numberOfEventIndicators"] == "0"
