---
id: INFO-006
type: info
title: C header generation
summary: generate_c_headers writes one common header that compiles as C11 and C++17 plus one header per component, with C-visible writability metadata and a C++17 instance helper; a direct FMU model uses a single-name header.
date: 2026-12-02
status: current
---

# C header generation

## Purpose

An implementer compiling against the generated C headers uses this contract to fill the value-reference map correctly; without it, a host guesses member names, directions, and array layouts and fails to link.

---

`generate_c_headers()` writes `<prefix>_InterfaceCommon.h` then one `<prefix>_<Component>.h` per exported component. Both headers compile as C11 and C++17; only the instance helper is C++-only because it needs C++ member defaults and `nullptr` (`c/headers.py:225`). `component=NAME` keeps one component and raises `KeyError` for an unknown name; `prefix` defaults to `Reduction.package` (`c/headers.py:350`). `generate_c_runtime()` regenerates the same headers (`c/runtime.py:1088`), and `header_stem()` uses the bare name for a direct model (`c/headers.py:78`).

Components follow `reduction.components` order; `interface_common_header` assumes it is name-sorted for first-use port order (`c/headers.py:163`).

The common header holds the include guard, standard headers, one payload `typedef struct` per distinct port definition, the `<prefix>_DataType` enum, and `<prefix>_VrMapping` with `void* data`, `DataType type`, and `bool writable`. A field is declared from the shared spelling tables (`core/spelling.py`): Real, Integer, and Boolean keep one C/C++ spelling. A String field switches storage by language — `std::string` under `#ifdef __cplusplus` and `const char*` under `#else` — so a pure-C consumer compiles while the runtime's `std::string*` casts in `fmi2GetString`/`fmi2SetString` still match the C++ storage (`c/headers.py:104`). The `<string>` include stays C++-guarded. Fixed arrays keep `[N]` in both spellings, and a keyword-named member gains a trailing underscore.

Each component header holds `<PREFIX>_<COMPONENT>_GUID` matching the document guid, one `<PREFIX>_<COMPONENT>_VR_<VARIABLE>` per variable, `VrCount`, and a C-visible `<stem>_VrInfo`/`<stem>_VR_INFO[]` table outside `#ifdef __cplusplus`. Each row carries `value_reference`, `DataType type`, and `bool writable`, so a C host sees per-variable writability without entering the C++ instance helper (`c/headers.py:282`). Inside `#ifdef __cplusplus` the header also declares an instance with `vr_map[]`, parameter defaults, one payload per port, `<stem>_initialize_vr_map()`, implementer-owned `user_data`, and the shell-owned `runtime_context` the runtime points at its context. VR labels follow `Variable.c_name`: a flattened scalar port keeps `VR_Y_VALUE` (`core/model.py:72`). Outputs are not writable; keywords gain a trailing underscore; arrays stay fixed-size, zero-based, `Field.base_index` shifts only FMI names and VR labels, and string defaults are C-escaped (`c/headers.py:57`).
