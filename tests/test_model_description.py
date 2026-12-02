"""Component tests for the ``modelDescription.xml`` emission path."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

from pyfmi_interfaces import generate_model_description
from pyfmi_interfaces.core import (
    Component,
    Experiment,
    ExportIdentity,
    Reduction,
    Variable,
)
from pyfmi_interfaces.model_description.document import render_model_description

pytestmark = pytest.mark.component

GENERATION_TIME = datetime(2026, 1, 1, tzinfo=timezone.utc)

BARE_GUID = "01234567-89ab-cdef-0123-456789abcdef"
BRACED_GUID = "{01234567-89ab-cdef-0123-456789abcdef}"

#: The frozen uuid5 guid of ``Root.Scale`` with no override.
DEFAULT_GUID = "{1cd5dff9-41fe-5fdf-abd6-fe39bc507661}"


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
        components=(component,),
        identity=ExportIdentity("Root", False, guid),
        package="Demo",
        experiment=Experiment(start_time=0.0, stop_time=1.0, step_size=0.1),
        root="Root",
    )


def test_default_experiment_is_present_by_default() -> None:
    xml = render_model_description(
        _reduction(), "Scale", generation_time=GENERATION_TIME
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

    assert "DefaultExperiment" not in xml


@pytest.mark.parametrize("value", [BARE_GUID, BRACED_GUID])
def test_guid_override_is_written_verbatim(value: str) -> None:
    xml = render_model_description(
        _reduction(value), "Scale", generation_time=GENERATION_TIME
    )

    assert ET.fromstring(xml).attrib["guid"] == value


def test_default_guid_is_unchanged() -> None:
    xml = render_model_description(
        _reduction(), "Scale", generation_time=GENERATION_TIME
    )

    assert ET.fromstring(xml).attrib["guid"] == DEFAULT_GUID


@pytest.mark.parametrize("value", ["", "   "])
def test_empty_guid_override_is_rejected(value: str) -> None:
    with pytest.raises(ValueError, match="Scale"):
        render_model_description(
            _reduction(value), "Scale", generation_time=GENERATION_TIME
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
        components=(component,),
        identity=ExportIdentity("Root", False, None),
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
                start_text="1.5",
                unit="K",
                initial="exact",
            ),
        ),
    )
    reduction = Reduction(
        components=(component,),
        identity=ExportIdentity("Root", False, None),
        package="Demo",
    )
    xml = render_model_description(reduction, "Scale", generation_time=GENERATION_TIME)
    root = ET.fromstring(xml)

    variable = root.find("ModelVariables/ScalarVariable")
    assert variable is not None
    assert variable.attrib["initial"] == "exact"
    real = variable.find("Real")
    assert real is not None
    assert real.attrib["unit"] == "K"


def test_capabilities_are_emitted_verbatim() -> None:
    reduction = _passthrough_reduction(
        capabilities=(
            ("canGetAndSetFMUstate", "false"),
            ("canHandleVariableCommunicationStepSize", "true"),
        ),
    )
    xml = render_model_description(reduction, "Scale", generation_time=GENERATION_TIME)
    interface = ET.fromstring(xml).find("CoSimulation")

    assert interface is not None
    assert interface.attrib["canGetAndSetFMUstate"] == "false"
    assert interface.attrib["canHandleVariableCommunicationStepSize"] == "true"


def test_initial_unknowns_override_is_respected() -> None:
    reduction = _passthrough_reduction(initial_unknowns=(1,))
    xml = render_model_description(reduction, "Scale", generation_time=GENERATION_TIME)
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
        _passthrough_reduction(), "Scale", generation_time=GENERATION_TIME
    )
    root = ET.fromstring(xml)

    initial = [
        u.attrib["index"]
        for u in root.findall("ModelStructure/InitialUnknowns/Unknown")
    ]
    assert initial == ["2"]


def test_generation_tool_override_is_used() -> None:
    reduction = Reduction(
        components=_passthrough_reduction().components,
        identity=ExportIdentity("Root", False, None),
        package="Demo",
        generation_tool="pyfmi_interop",
    )
    xml = render_model_description(reduction, "Scale", generation_time=GENERATION_TIME)

    assert ET.fromstring(xml).attrib["generationTool"] == "pyfmi_interop"


def test_generation_time_can_be_omitted() -> None:
    xml = render_model_description(
        _passthrough_reduction(),
        "Scale",
        generation_time=GENERATION_TIME,
        include_generation_time=False,
    )
    root = ET.fromstring(xml)

    assert "generationDateAndTime" not in root.attrib
    assert root.attrib["fmiVersion"] == "2.0"
    assert root.find("ModelVariables/ScalarVariable") is not None


def test_defaults_leave_existing_document_unchanged() -> None:
    xml = render_model_description(
        _passthrough_reduction(), "Scale", generation_time=GENERATION_TIME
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
