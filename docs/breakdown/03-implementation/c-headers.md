---
id: INFO-006
type: info
title: C header generation
summary: generate_c_headers writes one common header that compiles as C11 and C++17 plus one header per component, with enumeration typedefs, C-visible writability and unit metadata, and a C++17 instance helper; a direct FMU model uses a single-name header.
date: 2026-12-02
status: current
---

# C header generation

## Purpose

An implementer compiling against the generated C headers uses this contract to fill the value-reference map correctly; without it, a host guesses member names, directions, and array layouts and fails to link.

---

`generate_c_headers()` writes `<prefix>_InterfaceCommon.h` then one `<prefix>_<Component>.h` per exported component. Both headers compile as C11 and C++17; only the instance helper is C++-only because it needs C++ member defaults and `nullptr` (`c/headers.py:357`). `component=NAME` keeps one component and raises `KeyError` for an unknown name; `prefix` defaults to `Reduction.package` (`c/headers.py:396`). `generate_c_runtime()` regenerates the same headers (`c/runtime.py:1101`), and `header_stem()` uses the bare name for a direct model (`c/headers.py:79`).

Components follow `reduction.components` order; `interface_common_header` assumes it is name-sorted for first-use port order (`c/headers.py:175`).

The common header holds the include guard, standard headers, one payload `typedef struct` per distinct port definition, the `<prefix>_DataType` enum, and `<prefix>_VrMapping` with `void* data`, `DataType type`, and `bool writable`. When any component declares an enumeration, `DataType` also gains `<PREFIX>_DATA_ENUMERATION = 5` (`c/headers.py:226`). A field is declared from the shared spelling tables (`core/spelling.py`): Real, Integer, Boolean, and Enumeration keep one C/C++ spelling. A String field switches storage by language — `std::string` under `#ifdef __cplusplus` and `const char*` under `#else` — so a pure-C consumer compiles while the runtime's `std::string*` casts in `fmi2GetString`/`fmi2SetString` still match the C++ storage (`c/headers.py:113`). The `<string>` include stays C++-guarded. Fixed arrays keep `[N]` in both spellings, and a keyword-named member gains a trailing underscore.

Each component header holds `<PREFIX>_<COMPONENT>_GUID` matching the document guid, one `<stem>_<Enumeration>` typedef with an item constant at each authored value, one `<PREFIX>_<COMPONENT>_VR_<VARIABLE>` per variable, `VrCount`, and a C-visible `<stem>_VrInfo`/`<stem>_VR_INFO[]` table outside `#ifdef __cplusplus` (`c/headers.py:246`). Each row carries `value_reference`, `DataType type`, and `bool writable`, so a C host sees per-variable writability without entering the C++ instance helper; when a variable carries a unit or display unit, the table also carries `const char* unit` and `const char* display_unit`, with an empty string where absent (`c/headers.py:311`). Inside `#ifdef __cplusplus` the header also declares an instance with `vr_map[]`, parameter defaults, one payload per port, `<stem>_initialize_vr_map()`, implementer-owned `user_data`, and the shell-owned `runtime_context` the runtime points at its context. VR labels follow `Variable.c_name`: a flattened scalar port keeps `VR_Y_VALUE` (`core/model.py:115`). Outputs are not writable; keywords gain a trailing underscore; arrays stay fixed-size, zero-based, `Field.base_index` shifts only FMI names and VR labels, and string defaults are C-escaped (`c/headers.py:140`).
