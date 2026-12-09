"""Runtime seam: shell-owned context, value-set tracking, and reset.

The generated runtime is the unit under test. The harness compiles it with an
implementer-supplied model whose five hooks inspect the runtime context from the
outside of the generated plumbing.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from pyfmi_interfaces import generate_c_runtime
from pyfmi_interfaces.core.model import (
    Component,
    Enumeration,
    Experiment,
    ExportIdentity,
    Field,
    PortGroup,
    Reduction,
    Variable,
)
from pyfmi_interfaces.core.spelling import format_start

pytestmark = pytest.mark.component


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
                start_text=format_start("Real", 0.0),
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
        component=component,
        identity=ExportIdentity("Demo.Scale"),
        package="Demo",
        experiment=Experiment(start_time=0.0, stop_time=1.0, step_size=0.1),
    )


def _enum_reduction() -> Reduction:
    """One enum input carrying an authored declared type and unit."""
    component = Component(
        name="Mode",
        doc=None,
        parameters=(),
        ports=(
            PortGroup(
                name="mode",
                definition="ModeSignal",
                direction="in",
                causality="input",
                fields=(
                    Field(
                        "value",
                        "Enumeration",
                        declared_type="Color",
                        unit="1",
                    ),
                ),
                doc=None,
            ),
        ),
        variables=(
            Variable(
                name="mode",
                type_name="Enumeration",
                causality="input",
                variability="discrete",
                value_reference=0,
                index=1,
                description=None,
                member="mode.value",
                start=0,
                start_text="0",
                unit="1",
                declared_type="Color",
            ),
        ),
        enumerations=(
            Enumeration(
                "Color",
                (("Off", 0), ("On", 1), ("Auto", 7)),
            ),
        ),
    )
    return Reduction(
        component=component,
        identity=ExportIdentity("Demo.Mode"),
        package="Demo",
    )


ENUM_MAIN = """\
#include <cstdio>

#include "Demo_Mode.h"
#include "fmi2/fmi2Functions.h"

int main() {
  fmi2CallbackFunctions callbacks{};
  fmi2Component c = fmi2Instantiate(
      "mode-instance", fmi2CoSimulation, DEMO_MODE_GUID, nullptr, &callbacks,
      fmi2False, fmi2False);
  if (c == nullptr) {
    std::fprintf(stderr, "instantiate failed\\n");
    return 1;
  }
  if (fmi2EnterInitializationMode(c) != fmi2OK ||
      fmi2ExitInitializationMode(c) != fmi2OK) {
    std::fprintf(stderr, "initialization failed\\n");
    return 1;
  }

  const fmi2ValueReference vr = DEMO_MODE_VR_MODE_VALUE;
  fmi2Integer value = DEMO_MODE_COLOR_AUTO;
  if (fmi2SetInteger(c, &vr, 1, &value) != fmi2OK) {
    std::fprintf(stderr, "set enum failed\\n");
    return 1;
  }
  value = DEMO_MODE_COLOR_OFF;
  if (fmi2GetInteger(c, &vr, 1, &value) != fmi2OK) {
    std::fprintf(stderr, "get enum failed\\n");
    return 1;
  }
  if (value != DEMO_MODE_COLOR_AUTO) {
    std::fprintf(stderr, "enum value changed: %d\\n", value);
    return 1;
  }

  fmi2FreeInstance(c);
  return 0;
}
"""


MODEL = """\
#include <cstdlib>
#include <cstring>

#include "Demo_Scale_hooks.h"

static int step = 0;

static bool any_value_set(const Demo_Scale_RuntimeContext* context) {
  for (size_t i = 0; i < Demo_Scale_VrCount; ++i) {
    if (context->value_set[i]) {
      return true;
    }
  }
  return false;
}

static Demo_Scale_RuntimeContext* required_context(
    Demo_Scale_Instance* instance) {
  Demo_Scale_RuntimeContext* context = Demo_Scale_context(instance);
  if (context == nullptr || context->callbacks == nullptr ||
      context->instance_name == nullptr || context->value_set == nullptr) {
    std::abort();
  }
  return context;
}

fmi2Status Demo_Scale_model_initialize(Demo_Scale_Instance* instance) {
  Demo_Scale_RuntimeContext* context = required_context(instance);
  if (std::strcmp(context->instance_name, "scale-instance") != 0) {
    return fmi2Error;
  }
  instance->user_data = reinterpret_cast<void*>(0x1234);
  return fmi2OK;
}

fmi2Status Demo_Scale_model_do_step(
    Demo_Scale_Instance* instance, fmi2Real current_communication_point,
    fmi2Real communication_step_size) {
  (void)current_communication_point;
  (void)communication_step_size;
  Demo_Scale_RuntimeContext* context = required_context(instance);
  ++step;
  if (step == 1) {
    return context->value_set[DEMO_SCALE_VR_U_VALUE] ? fmi2OK : fmi2Error;
  }
  if (step == 3) {
    return fmi2Error;
  }
  return any_value_set(context) ? fmi2Error : fmi2OK;
}

fmi2Status Demo_Scale_model_terminate(Demo_Scale_Instance* instance) {
  (void)required_context(instance);
  return fmi2OK;
}

fmi2Status Demo_Scale_model_reset(Demo_Scale_Instance* instance) {
  (void)required_context(instance);
  if (instance->user_data != reinterpret_cast<void*>(0x1234)) {
    return fmi2Error;
  }
  return fmi2OK;
}

fmi2Status Demo_Scale_model_free(Demo_Scale_Instance* instance) {
  (void)required_context(instance);
  return fmi2OK;
}
"""


MAIN = """\
#include <cstdio>
#include <cstring>

#include "Demo_Scale.h"
#include "fmi2/fmi2Functions.h"

static bool ok(bool condition, const char* message) {
  if (!condition) {
    std::fprintf(stderr, "%s\\n", message);
  }
  return condition;
}

int main() {
  char name[64];
  std::strcpy(name, "scale-instance");
  fmi2CallbackFunctions callbacks{};
  fmi2Component c = fmi2Instantiate(
      name, fmi2CoSimulation, DEMO_SCALE_GUID, nullptr, &callbacks,
      fmi2False, fmi2False);
  if (!ok(c != nullptr, "instantiate failed")) {
    return 1;
  }
  std::strcpy(name, "mutated");
  if (!ok(fmi2EnterInitializationMode(c) == fmi2OK, "enter init failed") ||
      !ok(fmi2ExitInitializationMode(c) == fmi2OK, "initialize hook failed")) {
    return 1;
  }

  fmi2EventInfo event_info{};
  event_info.newDiscreteStatesNeeded = fmi2True;
  event_info.terminateSimulation = fmi2True;
  event_info.nominalsOfContinuousStatesChanged = fmi2True;
  event_info.valuesOfContinuousStatesChanged = fmi2True;
  event_info.nextEventTimeDefined = fmi2True;
  event_info.nextEventTime = 7.0;
  fmi2Boolean enter_event_mode = fmi2True;
  fmi2Boolean terminate_simulation = fmi2True;
  if (!ok(fmi2EnterEventMode(c) == fmi2Error,
          "enter event mode should fail") ||
      !ok(fmi2NewDiscreteStates(c, &event_info) == fmi2Error,
          "new discrete states should fail") ||
      !ok(fmi2EnterContinuousTimeMode(c) == fmi2Error,
          "enter continuous time mode should fail") ||
      !ok(fmi2CompletedIntegratorStep(c, fmi2False, &enter_event_mode,
                                     &terminate_simulation) == fmi2Error,
          "completed integrator step should fail") ||
      !ok(event_info.newDiscreteStatesNeeded == fmi2True &&
              event_info.terminateSimulation == fmi2True &&
              event_info.nominalsOfContinuousStatesChanged == fmi2True &&
              event_info.valuesOfContinuousStatesChanged == fmi2True &&
              event_info.nextEventTimeDefined == fmi2True &&
              event_info.nextEventTime == 7.0,
          "event info was written") ||
      !ok(enter_event_mode == fmi2True && terminate_simulation == fmi2True,
          "integrator step outputs were written")) {
    return 1;
  }

  const fmi2ValueReference vr = DEMO_SCALE_VR_U_VALUE;
  const fmi2Real value = 3.0;
  if (!ok(fmi2SetReal(c, &vr, 1, &value) == fmi2OK, "set failed") ||
      !ok(fmi2DoStep(c, 0.0, 0.1, fmi2False) == fmi2OK, "step 1 failed") ||
      !ok(fmi2DoStep(c, 0.1, 0.1, fmi2False) == fmi2OK, "step 2 failed") ||
      !ok(fmi2DoStep(c, 0.2, 0.1, fmi2False) != fmi2OK, "step 3 should fail") ||
      !ok(fmi2DoStep(c, 0.3, 0.1, fmi2False) == fmi2OK, "step 4 failed")) {
    return 1;
  }

  if (!ok(fmi2SetReal(c, &vr, 1, &value) == fmi2OK, "reset set failed") ||
      !ok(fmi2Reset(c) == fmi2OK, "reset failed") ||
      !ok(fmi2DoStep(c, 0.4, 0.1, fmi2False) == fmi2OK, "step 5 failed") ||
      !ok(fmi2Terminate(c) == fmi2OK, "terminate failed")) {
    return 1;
  }

  fmi2FreeInstance(c);
  return 0;
}
"""


def test_runtime_context_and_value_set_are_shell_owned(tmp_path: Path) -> None:
    if shutil.which("g++") is None:
        pytest.skip("g++ is not available")

    generate_c_runtime(_reduction(), tmp_path)
    (tmp_path / "Demo_Scale_model.cpp").write_text(MODEL, encoding="utf-8")
    (tmp_path / "main.cpp").write_text(MAIN, encoding="utf-8")

    executable = tmp_path / "harness"
    compile_result = subprocess.run(
        [
            "g++",
            "-std=c++17",
            "-I",
            str(tmp_path),
            str(tmp_path / "Demo_Scale_fmi.cpp"),
            str(tmp_path / "Demo_Scale_model.cpp"),
            str(tmp_path / "main.cpp"),
            "-o",
            str(executable),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert compile_result.returncode == 0, compile_result.stderr

    run_result = subprocess.run(
        [str(executable)], capture_output=True, text=True, check=False
    )
    assert run_result.returncode == 0, run_result.stdout + run_result.stderr


def test_enumeration_is_read_and_written_through_integer(tmp_path: Path) -> None:
    """Drift caught: an enum VR is rejected by fmi2GetInteger/fmi2SetInteger."""
    if shutil.which("g++") is None:
        pytest.skip("g++ is not available")

    generate_c_runtime(_enum_reduction(), tmp_path)
    header = (tmp_path / "Demo_Mode.h").read_text(encoding="utf-8")
    source = (tmp_path / "Demo_Mode_fmi.cpp").read_text(encoding="utf-8")
    (tmp_path / "main.cpp").write_text(ENUM_MAIN, encoding="utf-8")

    assert "DEMO_DATA_ENUMERATION = 5," in (
        tmp_path / "Demo_InterfaceCommon.h"
    ).read_text(encoding="utf-8")
    assert (
        '{DEMO_MODE_VR_MODE_VALUE, DEMO_DATA_ENUMERATION, true, "1", ""},'
        in header
    )
    assert "DEMO_DATA_INTEGER, DEMO_DATA_ENUMERATION, false" in source
    assert "DEMO_DATA_INTEGER, DEMO_DATA_ENUMERATION, true" in source

    executable = tmp_path / "enum_harness"
    compile_result = subprocess.run(
        [
            "g++",
            "-std=c++17",
            "-I",
            str(tmp_path),
            str(tmp_path / "Demo_Mode_fmi.cpp"),
            str(tmp_path / "Demo_Mode_model.cpp"),
            str(tmp_path / "main.cpp"),
            "-o",
            str(executable),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert compile_result.returncode == 0, compile_result.stderr

    run_result = subprocess.run(
        [str(executable)], capture_output=True, text=True, check=False
    )
    assert run_result.returncode == 0, run_result.stdout + run_result.stderr
