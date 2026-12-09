"""Unit tests for the interface model helpers."""

from __future__ import annotations

import pytest

from pyfmi_interfaces.core import ExportIdentity
from pyfmi_interfaces.core.identity import resolve_guid
from pyfmi_interfaces.core.spelling import format_start
from pyfmi_interfaces.model_interface import (
    InterfaceComponent,
    InterfaceVariable,
    ModelIndex,
    ModelInterface,
)

pytestmark = pytest.mark.unit

BARE_GUID = "01234567-89ab-cdef-0123-456789abcdef"
BRACED_GUID = "{01234567-89ab-cdef-0123-456789abcdef}"


def _variable(name: str, value_reference: int) -> InterfaceVariable:
    return InterfaceVariable(
        name=name,
        value_reference=value_reference,
        data_type="Real",
        causality="parameter",
        variability="fixed",
        start=0.0,
        start_text=format_start("Real", 0.0),
        unit=None,
        description=None,
        index=value_reference + 1,
        member=name,
        initial=None,
    )


def _interface(*variables: InterfaceVariable) -> ModelInterface:
    component = InterfaceComponent(
        name="Scale",
        model_name="Scale",
        guid=BRACED_GUID,
        doc=None,
        parameters=(),
        ports=(),
        variables=variables,
        attributes=(),
        capabilities=(),
        initial_unknowns=None,
    )
    return ModelInterface(
        format="pyfmi_interfaces.model-interface",
        format_version=2,
        name="Demo",
        fmi_version="2.0",
        experiment=None,
        generation_tool=None,
        component=component,
    )


def test_export_identity_guid_key_is_the_model_name() -> None:
    assert ExportIdentity("Scale").guid_key() == "Scale"


@pytest.mark.parametrize("value", [BARE_GUID, BRACED_GUID])
def test_resolve_guid_prefers_an_override_verbatim(value: str) -> None:
    identity = ExportIdentity("Scale", value)

    assert resolve_guid(identity) == value


def test_resolve_guid_derives_when_there_is_no_override() -> None:
    assert resolve_guid(ExportIdentity("Scale")) == (
        "{f9f69d93-df75-5021-883a-efac00502b09}"
    )


@pytest.mark.parametrize("value", ["", "   "])
def test_guid_override_rejects_blank_values(value: str) -> None:
    with pytest.raises(ValueError, match="Scale"):
        resolve_guid(ExportIdentity("Scale", value))


def test_model_index_keys_by_name_and_value_reference() -> None:
    gain = _variable("gain", 0)
    index = ModelIndex(_interface(gain, _variable("u", 1)))

    assert index.by_name["gain"] is gain
    assert index.variable("gain") is gain
    assert index.by_value_reference[0] is gain
    assert index.variable_by_value_reference(0) is gain


def test_model_index_refuses_duplicate_keys() -> None:
    with pytest.raises(ValueError, match=r"duplicate variable name 'gain'"):
        ModelIndex(_interface(_variable("gain", 0), _variable("gain", 1)))
    with pytest.raises(ValueError, match=r"duplicate value_reference 0"):
        ModelIndex(_interface(_variable("gain", 0), _variable("u", 0)))


def test_from_dict_requires_a_single_component_shape() -> None:
    data = _interface(_variable("gain", 0)).to_dict()

    missing = dict(data)
    del missing["component"]
    with pytest.raises(ValueError, match="missing 'component'"):
        ModelInterface.from_dict(missing)

    old_shape = dict(data)
    old_shape["components"] = [old_shape.pop("component")]
    with pytest.raises(ValueError, match="missing 'component'"):
        ModelInterface.from_dict(old_shape)

    wrong_type = dict(data)
    wrong_type["component"] = []
    with pytest.raises(TypeError, match="ModelInterface.component"):
        ModelInterface.from_dict(wrong_type)
