---
id: INFO-015
type: info
title: C++ runtime generation and model hooks
summary: c/runtime.py writes a C++17 FMI 2.0 CoSimulation runtime with 38 entry points, integer-backed enumerations, a five-hook model seam plus implementer-owned user_data, regenerates the C headers, copies the FMI headers, and creates the model file once.
date: 2026-12-02
status: current
---

# C++ runtime generation and model hooks

## Purpose

A consumer building the generated FMI runtime uses this contract to know which entry points, hooks, and file lifecycle it gets; without it, the implementer edits generated plumbing or misses a required function.

---

`generate_c_runtime()` regenerates the C headers, writes `<stem>_fmi.cpp` and `<stem>_hooks.h` (both regenerated) plus `<stem>_model.cpp` (created once, never rewritten) for the component, and copies the three bundled FMI headers into `<out>/fmi2/` (`c/runtime.py:1101`). It defines 38 C-linkage C++17 entry points in `RUNTIME_FUNCTIONS` (`c/runtime.py:35`).

Five hooks take `<stem>_Instance*`: `<stem>_model_initialize`, `<stem>_model_do_step` (`fmi2Real`, `fmi2Real`), `<stem>_model_terminate`, `<stem>_model_reset`, and `<stem>_model_free` (`c/runtime.py:133`). `fmi2ExitInitializationMode` calls initialize, `fmi2DoStep` calls do_step, and `fmi2Terminate` calls terminate; `fmi2Reset` resets before clearing, keeps `user_data`, and propagates status; `fmi2FreeInstance` calls free before the delete and ignores status (`c/runtime.py:682`). The default step returns `fmi2Error`, the other four `fmi2OK` (`c/runtime.py:214`).

The hooks see shell-owned data without changing their signatures. `<stem>_hooks.h` declares `<stem>_RuntimeContext` with `callbacks`, `instance_name`, and a `value_set` mask of length `<stem>_VrCount`, plus `<stem>_context(instance)` that casts `runtime_context` (`c/runtime.py:133`). The private handle owns the instance-name copy, the mask, and the context; `fmi2Instantiate` copies `instanceName`, points the context at the handle-owned copy and mask, and sets `model->runtime_context` (`c/runtime.py:592`). Each `fmi2Set*` marks its written value reference, `fmi2DoStep` clears the mask after the hook returns whatever its status, and `fmi2Reset` preserves and re-points `runtime_context` alongside `user_data` while clearing the mask (`c/runtime.py:445`, `c/runtime.py:738`, `c/runtime.py:720`).

An `Enumeration` variable is stored as `fmi2Integer` and mapped as `<PREFIX>_DATA_ENUMERATION`; when a component has one, `fmi2GetInteger`/`fmi2SetInteger` accept either `DATA_INTEGER` or `DATA_ENUMERATION` (`c/runtime.py:369`, `c/runtime.py:450`).

`<stem>_Instance` ends with implementer-owned `void* user_data = nullptr;` and shell-owned `void* runtime_context = nullptr;`; the runtime never touches `user_data` (`c/headers.py:369`). Nine stubs return `fmi2Error`: the FMU-state/serialization functions, `fmi2GetDirectionalDerivative`, and both real derivative calls (`c/runtime.py:753`). The four event entry points — `fmi2EnterEventMode`, `fmi2NewDiscreteStates`, `fmi2EnterContinuousTimeMode`, and `fmi2CompletedIntegratorStep` — are unsupported too: each logs `fmi2Error` with `<name>: not supported` and returns `fmi2Error` without writing its output arguments (`c/runtime.py:864`). Integer and string status error; real exposes only `fmi2LastSuccessfulTime` and boolean only `fmi2Terminated` (`c/runtime.py:962`). One private handle holds the model, callbacks, name, value-set mask, context, logging, phase, and times; get/set validate the batch before writing (`c/runtime.py:255`, `CP-005`). `--omit` takes repeatable or comma-separated `fmi2*` names, banners omissions, and raises `ValueError` on an unknown name (`c/runtime.py:102`).
