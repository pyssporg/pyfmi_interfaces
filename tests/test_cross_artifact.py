"""Contract: the five representations agree on one reduction and are stable.

Every case builds the same inline single-component ``Reduction`` and lets all
five exporters read it. Assertions run against the written artifacts, so a
writer that bypasses the reduction cannot pass.

Equality actually proven, per artifact pair:

* ``modelDescription.xml`` vs the Python ``ModelInterface``: names, FMI data
  types, causalities, variabilities, value references, and authored start text.
* C header and generated runtime vs the Python view: the value-reference set,
  the per-variable data type, and writability. The C translation unit names
  variables by their C member path (keyword-escaped and flattened), so its enum
  symbols are not compared with the FMI names; the runtime carries no complete
  variable table and reads the count from the C header.
* Modelica vs the Python view: parameter and port declarations, field names and
  types, array multiplicities, and the total expanded scalar count of parameters
  plus port fields.

Fields that cannot be compared: ``modelDescription`` is the only artifact that
carries per-ScalarVariable ``index``, ``unit``, ``initial``, and ``description``;
Modelica models parameters and ports rather than flattened variables; C and the
runtime have no ``startText`` field. Those are left to the component tests for
each representation instead of being claimed here.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

from pyfmi_interfaces import (
    generate_c_headers,
    generate_c_runtime,
    generate_model_description,
    generate_modelica,
    generate_python_model,
)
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
    port_is_flat,
)
from pyfmi_interfaces.core.spelling import format_start
from pyfmi_interfaces.model_interface import ModelInterface

pytestmark = pytest.mark.contract

GENERATION_TIME = datetime(2026, 1, 1, tzinfo=timezone.utc)

#: Independent copy of the FMI primitive -> C tag mapping the header expects.
EXPECTED_TYPE_TAGS = {
    "Real": "REAL",
    "Integer": "INTEGER",
    "Boolean": "BOOLEAN",
    "String": "STRING",
}


def _echo() -> Component:
    """Mixed primitives, a fixed array, and a multi-field port payload."""
    return Component(
        name="Echo",
        doc=None,
        parameters=(Field("count", "Integer"),),
        ports=(
            PortGroup(
                name="u",
                definition="Payload",
                direction="in",
                causality="input",
                fields=(
                    Field("level", "Real"),
                    Field("enabled", "Boolean"),
                    Field("label", "String"),
                    Field("samples", "Real", array=2),
                ),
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
                name="count",
                type_name="Integer",
                causality="parameter",
                variability="fixed",
                value_reference=0,
                index=1,
                description=None,
                member="count",
                start=3,
                start_text="3",
            ),
            Variable(
                name="u.level",
                type_name="Real",
                causality="input",
                variability=None,
                value_reference=1,
                index=2,
                description=None,
                member="u.level",
                start=1.0,
                start_text="1.0",
            ),
            Variable(
                name="u.enabled",
                type_name="Boolean",
                causality="input",
                variability=None,
                value_reference=2,
                index=3,
                description=None,
                member="u.enabled",
                start=True,
                start_text="true",
            ),
            Variable(
                name="u.label",
                type_name="String",
                causality="input",
                variability=None,
                value_reference=3,
                index=4,
                description=None,
                member="u.label",
                start="",
                start_text=format_start("String", ""),
            ),
            Variable(
                name="u.samples[0]",
                type_name="Real",
                causality="input",
                variability=None,
                value_reference=4,
                index=5,
                description=None,
                member="u.samples[0]",
                start=0.0,
                start_text=format_start("Real", 0.0),
            ),
            Variable(
                name="u.samples[1]",
                type_name="Real",
                causality="input",
                variability=None,
                value_reference=5,
                index=6,
                description=None,
                member="u.samples[1]",
                start=0.0,
                start_text=format_start("Real", 0.0),
            ),
            Variable(
                name="y",
                type_name="Real",
                causality="output",
                variability=None,
                value_reference=6,
                index=7,
                description=None,
                member="y.value",
            ),
        ),
    )


def _reduction(
    component: Component,
    *,
    experiment: Experiment | None = None,
) -> Reduction:
    return Reduction(
        component=component,
        identity=ExportIdentity(component.name),
        package="Demo",
        experiment=experiment
        or Experiment(start_time=0.0, stop_time=1.0, step_size=0.1),
    )


def _generate_all(
    reduction: Reduction, root: Path
) -> dict[str, list[Path]]:
    """Run all five built-in exporters from the one reduction."""
    return {
        "model_description": generate_model_description(
            reduction,
            root / "model-description",
            generation_time=GENERATION_TIME,
        ),
        "c_headers": generate_c_headers(reduction, root / "c"),
        "c_runtime": generate_c_runtime(reduction, root / "runtime"),
        "modelica": generate_modelica(reduction, root / "modelica"),
        "python": generate_python_model(reduction, root / "python"),
    }


def _tree(root: Path) -> dict[str, bytes]:
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def _xml_variables(
    root: ET.Element,
) -> list[tuple[str, str, str, str | None, int, str | None]]:
    """Name, type, causality, variability, VR, and start text per variable."""
    model_variables = root.find("ModelVariables")
    assert model_variables is not None
    variables: list[tuple[str, str, str, str | None, int, str | None]] = []
    for element in model_variables.findall("ScalarVariable"):
        type_element = next(child for child in element if child.tag != "Annotations")
        variables.append(
            (
                element.attrib["name"],
                type_element.tag,
                element.attrib["causality"],
                element.attrib.get("variability"),
                int(element.attrib["valueReference"]),
                type_element.attrib.get("start"),
            )
        )
    return variables


def _python_variables(
    component,
) -> list[tuple[str, str, str, str | None, int, str | None]]:
    return [
        (
            variable.name,
            variable.data_type,
            variable.causality,
            variable.variability,
            variable.value_reference,
            variable.start_text,
        )
        for variable in component.variables
    ]


def _optional_int(text: str | None) -> int | None:
    return None if text is None else int(text)


def _c_enum_and_info(
    path: Path,
) -> tuple[str, dict[str, int], dict[int, tuple[str, bool]]]:
    """Header stem, enum symbols by VR, and VR info by value."""
    text = path.read_text(encoding="utf-8")
    stem = path.stem
    enum_match = re.search(
        rf"typedef enum {re.escape(stem)}_ValueReference \{{(.*?)\}}"
        rf" {re.escape(stem)}_ValueReference;",
        text,
        re.S,
    )
    assert enum_match is not None
    enum_by_name = {
        name: int(value)
        for name, value in re.findall(r"(\w+) = (\d+)", enum_match.group(1))
    }

    info_match = re.search(
        rf"{re.escape(stem)}_VR_INFO\[\] = \{{(.*?)\n\}};",
        text,
        re.S,
    )
    assert info_match is not None
    info: dict[int, tuple[str, bool]] = {}
    for line in info_match.group(1).splitlines():
        entry = re.search(
            r"\{\s*(\w+),\s*\w+_DATA_(\w+),\s*(true|false)\s*\},", line
        )
        if entry is None:
            continue
        info[enum_by_name[entry.group(1)]] = (
            entry.group(2),
            entry.group(3) == "true",
        )
    return stem, enum_by_name, info


def _modelica_connectors(path: Path) -> dict[str, tuple[str, ...]]:
    """Fields per connector definition, as ``(name, type, array)``."""
    text = path.read_text(encoding="utf-8")
    connectors: dict[str, tuple[tuple[str, str, int | None], ...]] = {}
    for block in re.finditer(
        r"^  connector (\w+)\n(.*?)^  end \1;$", text, re.M | re.S
    ):
        fields = []
        for line in block.group(2).splitlines():
            match = re.match(
                r"^    (Real|Integer|Boolean|String) (\w+)"
                r"(?:\[(\d+)\])?;$",
                line,
            )
            if match is not None:
                fields.append(
                    (match.group(2), match.group(1), _optional_int(match.group(3)))
                )
        connectors[block.group(1)] = tuple(fields)
    return connectors


def _modelica_interface(
    path: Path,
) -> tuple[
    list[tuple[str, str, int | None]],
    list[tuple[str, str, str | None]],
]:
    text = path.read_text(encoding="utf-8")
    parameters = [
        (match.group(2), match.group(1), _optional_int(match.group(3)))
        for match in re.finditer(
            r"^  parameter (Real|Integer|Boolean|String) (\w+)"
            r"(?:\[(\d+)\])?(?: = .*)?;$",
            text,
            re.M,
        )
    ]
    ports = []
    for match in re.finditer(
        r"^  (input |output )?"
        r"((?:Real|Integer|Boolean|String)|GeneratedInterfaces\.\w+)"
        r" (\w+)(?:\([^)]*\))?;$",
        text,
        re.M,
    ):
        qualifier, type_name, name = match.group(1), match.group(2), match.group(3)
        definition = (
            None
            if not type_name.startswith("GeneratedInterfaces.")
            else type_name.split(".", 1)[1]
        )
        ports.append(
            (name, definition, {"input ": "in", "output ": "out"}.get(qualifier))
        )
    return parameters, ports


def _expanded(fields: tuple[tuple[str, str, int | None], ...]) -> int:
    return sum(1 if array is None else array for _, _, array in fields)


def test_five_representations_agree_on_one_variable_set(tmp_path: Path) -> None:
    """Drift caught: one writer adds, drops, or retypes a variable alone."""
    component = _echo()
    reduction = _reduction(component)
    paths = _generate_all(reduction, tmp_path)
    interface = ModelInterface.from_json(paths["python"][1])
    python = interface.component

    assert python.name == component.name

    modelica_root = tmp_path / "modelica" / "GeneratedInterfaces"
    connectors = _modelica_connectors(modelica_root / "GeneratedInterfaces.mo")

    description = ET.fromstring(
        (tmp_path / "model-description" / "modelDescription.xml").read_text(
            encoding="utf-8"
        )
    )
    assert python.model_name == description.attrib["modelName"]
    assert python.guid == description.attrib["guid"]
    assert _xml_variables(description) == _python_variables(python)

    header = tmp_path / "c" / f"Demo_{component.name}.h"
    stem, enum_by_name, info = _c_enum_and_info(header)
    assert len(enum_by_name) == len(python.variables)
    assert sorted(enum_by_name.values()) == sorted(
        variable.value_reference for variable in python.variables
    )
    expected_info = {
        variable.value_reference: (
            EXPECTED_TYPE_TAGS[variable.data_type],
            variable.causality != "output",
        )
        for variable in python.variables
    }
    assert info == expected_info

    runtime = (tmp_path / "runtime" / f"{stem}_fmi.cpp").read_text(
        encoding="utf-8"
    )
    hooks = (tmp_path / "runtime" / f"{stem}_hooks.h").read_text(
        encoding="utf-8"
    )
    assert f"std::array<bool, {stem}_VrCount>" in runtime
    assert f"length {stem}_VrCount;" in hooks
    parameter_switch = re.search(
        rf"static bool {re.escape(stem)}_is_parameter_vr"
        r"\(fmi2ValueReference vr\) \{(.*?)\n\}",
        runtime,
        re.S,
    )
    assert parameter_switch is not None
    cases = re.findall(r"case (\w+):", parameter_switch.group(1))
    parameter_vrs = sorted(
        variable.value_reference
        for variable in python.variables
        if variable.causality == "parameter"
    )
    assert sorted(enum_by_name[name] for name in cases) == parameter_vrs

    modelica_parameters, modelica_ports = _modelica_interface(
        modelica_root / f"{component.name}_Interface.mo"
    )
    assert modelica_parameters == [
        (field.name, field.type_name, field.array)
        for field in component.parameters
    ]
    assert modelica_ports == [
        (
            port.name,
            None if port_is_flat(port) else port.definition,
            port.direction,
        )
        for port in component.ports
    ]
    modelica_count = _expanded(tuple(modelica_parameters)) + sum(
        1 if definition is None else _expanded(connectors[definition])
        for _, definition, _ in modelica_ports
    )
    assert modelica_count == len(python.variables)


def test_every_representation_is_byte_deterministic(tmp_path: Path) -> None:
    """Drift caught: one representation embeds a clock, path, or unordered map."""
    reduction = _reduction(_echo())
    first = tmp_path / "first"
    second = tmp_path / "second"

    _generate_all(reduction, first)
    _generate_all(reduction, second)

    assert _tree(first) == _tree(second)


def test_naive_generation_time_is_refused(tmp_path: Path) -> None:
    """Drift caught: a naive time is guessed at instead of refused."""
    with pytest.raises(ValueError, match="timezone-aware"):
        generate_model_description(
            _reduction(_echo()),
            tmp_path,
            generation_time=datetime(2026, 1, 1),
        )

    assert list(tmp_path.iterdir()) == []


def _metadata_component() -> Component:
    """One component carrying an enum, unit definitions, and unit metadata.

    Every value reference is left ``None`` so the artifacts must agree on the
    numbering the exporters derive, not on numbers supplied here.
    """
    return Component(
        name="Thermal",
        doc=None,
        parameters=(
            Field("temperature", "Real", unit="K", display_unit="degC"),
            Field("mode", "Enumeration", declared_type="Mode"),
        ),
        ports=(
            PortGroup(
                name="u",
                definition="Signal",
                direction="in",
                causality="input",
                fields=(
                    Field("value", "Real", unit="K", display_unit="degC"),
                ),
                doc=None,
            ),
            PortGroup(
                name="y",
                definition="Signal",
                direction="out",
                causality="output",
                fields=(
                    Field("value", "Real", unit="K", display_unit="degC"),
                ),
                doc=None,
            ),
        ),
        variables=(
            Variable(
                name="temperature",
                type_name="Real",
                causality="parameter",
                variability="fixed",
                value_reference=None,
                index=None,
                member="temperature",
                start=273.15,
                start_text="273.15",
                unit="K",
                display_unit="degC",
            ),
            Variable(
                name="mode",
                type_name="Enumeration",
                causality="parameter",
                variability="fixed",
                value_reference=None,
                index=None,
                member="mode",
                start=1,
                start_text="1",
                declared_type="Mode",
            ),
            Variable(
                name="u",
                type_name="Real",
                causality="input",
                variability=None,
                value_reference=None,
                index=None,
                member="u.value",
                start=0.0,
                start_text=format_start("Real", 0.0),
                unit="K",
                display_unit="degC",
            ),
            Variable(
                name="y",
                type_name="Real",
                causality="output",
                variability=None,
                value_reference=None,
                index=None,
                member="y.value",
                unit="K",
                display_unit="degC",
            ),
        ),
        enumerations=(Enumeration("Mode", (("Off", 0), ("On", 1))),),
        unit_definitions=(UnitDefinition("K", (("K", "1"),)),),
    )


def _metadata_reduction() -> Reduction:
    return _reduction(
        _metadata_component(),
        experiment=Experiment(start_time=0.0, stop_time=1.0),
    )


def test_enum_units_and_auto_references_agree_across_all_five(
    tmp_path: Path,
) -> None:
    """Drift caught: one writer loses an enum, a unit, or the VR numbering."""
    paths = _generate_all(_metadata_reduction(), tmp_path)
    interface = ModelInterface.from_json(paths["python"][1])
    python = interface.component

    header = tmp_path / "c" / "Demo_Thermal.h"
    _, enum_by_name, _ = _c_enum_and_info(header)
    xml_root = ET.fromstring(
        (tmp_path / "model-description" / "modelDescription.xml").read_text(
            encoding="utf-8"
        )
    )
    xml_variables = _xml_variables(xml_root)
    xml_vrs = [entry[4] for entry in xml_variables]
    python_vrs = [variable.value_reference for variable in python.variables]

    assert python_vrs == [0, 1, 2, 3]
    assert [variable.index for variable in python.variables] == [1, 2, 3, 4]
    assert xml_vrs == python_vrs == list(enum_by_name.values())

    simple_type = xml_root.find("TypeDefinitions/SimpleType")
    assert simple_type is not None
    assert simple_type.attrib["name"] == "Mode"
    assert [
        item.attrib
        for item in simple_type.findall("Enumeration/Item")
    ] == [
        {"name": "Off", "value": "0"},
        {"name": "On", "value": "1"},
    ]

    header_text = header.read_text(encoding="utf-8")
    assert "typedef enum Demo_Thermal_Mode {" in header_text
    assert "DEMO_THERMAL_MODE_OFF = 0," in header_text
    assert "DEMO_THERMAL_MODE_ON = 1," in header_text

    modelica_generated = (
        tmp_path / "modelica" / "GeneratedInterfaces" / "GeneratedInterfaces.mo"
    ).read_text(encoding="utf-8")
    modelica_interface = (
        tmp_path / "modelica" / "GeneratedInterfaces" / "Thermal_Interface.mo"
    ).read_text(encoding="utf-8")
    assert "type Mode = enumeration(Off, On);" in modelica_generated
    assert "connector Signal" not in modelica_generated
    assert 'input Real u(unit="K", displayUnit="degC");' in modelica_interface
    assert 'output Real y(unit="K", displayUnit="degC");' in modelica_interface
    assert (
        'parameter Real temperature(unit="K", displayUnit="degC") = 273.15;'
        in modelica_interface
    )

    assert [
        (item.name, item.value) for item in python.enumerations[0].items
    ] == [("Off", 0), ("On", 1)]
    assert python.enumerations[0].name == "Mode"

    temperature_xml = next(
        element
        for element in xml_root.findall("ModelVariables/ScalarVariable")
        if element.attrib["name"] == "temperature"
    )
    temperature_real = temperature_xml.find("Real")
    assert temperature_real is not None
    assert temperature_real.attrib["unit"] == "K"
    assert temperature_real.attrib["displayUnit"] == "degC"
    assert (
        '{DEMO_THERMAL_VR_TEMPERATURE, DEMO_DATA_REAL, true, "K", "degC"},'
        in header_text
    )

    python_temperature = next(
        variable
        for variable in python.variables
        if variable.name == "temperature"
    )
    assert python_temperature.unit == "K"
    assert python_temperature.display_unit == "degC"
    python_field = next(
        field for field in python.parameters if field.name == "temperature"
    )
    assert python_field.unit == "K"
    assert python_field.display_unit == "degC"

    unit = xml_root.find("UnitDefinitions/Unit")
    assert unit is not None
    assert unit.attrib["name"] == "K"
    base_unit = unit.find("BaseUnit")
    assert base_unit is not None
    assert base_unit.attrib == {"K": "1"}

    definition = python.unit_definitions[0]
    assert definition.name == "K"
    assert [(base.name, base.value) for base in definition.base_unit] == [
        ("K", "1")
    ]

    mode_xml = next(
        element
        for element in xml_root.findall("ModelVariables/ScalarVariable")
        if element.attrib["name"] == "mode"
    )
    mode_enumeration = mode_xml.find("Enumeration")
    assert mode_enumeration is not None
    assert mode_enumeration.attrib["declaredType"] == "Mode"
    assert "unit" not in mode_enumeration.attrib
    assert "displayUnit" not in mode_enumeration.attrib
