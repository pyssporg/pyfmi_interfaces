"""One canonical FMI ``start`` spelling every producer reads."""

import pytest

from pyfmi_interfaces.core.spelling import default_start, format_start


def test_format_start_is_the_one_fmi_spelling() -> None:
    """Drift caught: a producer formats a start with its own spelling."""
    assert format_start("Real", 2) == "2.0"
    assert format_start("Real", 0.5) == "0.5"
    assert format_start("Integer", 3) == "3"
    assert format_start("Enumeration", 1) == "1"
    assert format_start("Boolean", False) == "false"
    assert format_start("Boolean", "true") == "true"
    assert format_start("String", 'a"b') == 'a"b'
    assert format_start("Real", None) is None


def test_format_start_refuses_a_non_finite_real() -> None:
    """Drift caught: NaN or infinity reaches the artifact as text."""
    with pytest.raises(ValueError, match="non-finite"):
        format_start("Real", float("nan"))


def test_default_start_is_the_neutral_input_value() -> None:
    """Drift caught: a producer repeats the primitive-to-zero map."""
    assert default_start("Real") == 0.0
    assert default_start("String") == ""
    assert default_start("Unknown") is None
