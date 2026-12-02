---
id: INFO-006
type: info
title: C header generation
summary: generate_c_headers writes one plain-C common header plus one header per component; generate_c_runtime regenerates them too, and a direct FMU model uses a single-name header.
date: 2026-12-02
status: current
---

# C header generation

## Purpose

An implementer compiling against the generated C headers uses this contract to fill the value-reference map correctly; without it, a host guesses member names, directions, and array layouts and fails to link.

---

`generate_c_headers()` writes `<prefix>_InterfaceCommon.h` then one `<prefix>_<Component>.h` per exported component as C11; only the instance helper needs C++17 (`c/headers.py:296`). `component=NAME` keeps one component and raises `KeyError` for an unknown name; `prefix` defaults to `Reduction.package` (`c/headers.py:317`). `generate_c_runtime()` regenerates the same headers (`c/runtime.py:1058`), and `header_stem()` uses the bare name for a direct model (`c/headers.py:76`).

Components follow `reduction.components` order; `interface_common_header` assumes it is name-sorted for first-use port order (`c/headers.py:151`, `c/headers.py:318`).

The common header holds the include guard, standard headers, one payload `typedef struct` per distinct port definition, the `<prefix>_DataType` enum, and `<prefix>_VrMapping` with `void* data`, `DataType type`, and `bool writable` (`c/headers.py:148`).

Each component header holds `<PREFIX>_<COMPONENT>_GUID` matching the document guid, one `<PREFIX>_<COMPONENT>_VR_<VARIABLE>` per variable, `VrCount`, and inside `#ifdef __cplusplus` an instance with `vr_map[]`, parameter defaults, one payload per port, `<stem>_initialize_vr_map()`, and `user_data` (`c/headers.py:203`). VR labels follow `Variable.c_name`: a flattened scalar port keeps `VR_Y_VALUE` (`core/model.py:72`). Outputs are not writable; keywords gain a trailing underscore; arrays stay fixed-size, zero-based, `Field.base_index` shifts only FMI names and VR labels, and string defaults are C-escaped (`c/headers.py:57`).
