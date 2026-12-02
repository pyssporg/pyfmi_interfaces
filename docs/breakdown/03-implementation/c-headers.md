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

`generate_c_headers()` writes `<prefix>_InterfaceCommon.h` then one `<prefix>_<Component>.h` per exported component as C11; only the instance helper needs C++17 (`c/headers.py:306`). `component=NAME` keeps one component and raises `KeyError` for an unknown name; `prefix` defaults to `Reduction.package` (`c/headers.py:327`). `generate_c_runtime()` regenerates the same headers (`c/runtime.py:1086`), and `header_stem()` uses the bare name for a direct model (`c/headers.py:76`).

Components follow `reduction.components` order; `interface_common_header` assumes it is name-sorted for first-use port order (`c/headers.py:149`, `c/headers.py:328`).

The common header holds the include guard, standard headers, one payload `typedef struct` per distinct port definition, the `<prefix>_DataType` enum, and `<prefix>_VrMapping` with `void* data`, `DataType type`, and `bool writable` (`c/headers.py:149`). A port field is declared with the C++ storage table: Real, Integer, and Boolean keep their scalar C spelling, while a String field is `std::string` under `#ifdef __cplusplus` (the common header then needs its C++ `<string>` include) so the runtime's `std::string*` casts in `fmi2GetString`/`fmi2SetString` match the storage (`c/headers.py:103`).

Each component header holds `<PREFIX>_<COMPONENT>_GUID` matching the document guid, one `<PREFIX>_<COMPONENT>_VR_<VARIABLE>` per variable, `VrCount`, and inside `#ifdef __cplusplus` an instance with `vr_map[]`, parameter defaults, one payload per port, `<stem>_initialize_vr_map()`, implementer-owned `user_data`, and the shell-owned `runtime_context` the runtime points at its context (`c/headers.py:211`). VR labels follow `Variable.c_name`: a flattened scalar port keeps `VR_Y_VALUE` (`core/model.py:72`). Outputs are not writable; keywords gain a trailing underscore; arrays stay fixed-size, zero-based, `Field.base_index` shifts only FMI names and VR labels, and string defaults are C-escaped (`c/headers.py:57`).
