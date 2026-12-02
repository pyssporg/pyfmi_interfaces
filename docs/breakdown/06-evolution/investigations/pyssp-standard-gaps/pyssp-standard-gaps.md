---
id: INFO-014
type: info
title: Which pyssp_standard gaps stay open
summary: Whether the package can emit the FMI SourceFiles element is open; the pinned upstream model does not expose it, and VendorAnnotations is a separate deliberate local bridge.
date: 2026-12-02
status: current
---

# Which pyssp_standard gaps stay open

## Purpose

The maintainer deciding whether to emit an FMI element uses this investigation to see which pinned-model gaps remain open; without it, a missing SourceFiles entry is patched locally or mistaken for a package defect.

---

The question is whether the pinned `experimental-pyssp-standard` build lets this package emit `SourceFiles`, the FMI 2.0 list of runtime source files with `fileName`, `language`, and related attributes.

The upstream document model exposes `SourceFiles` nowhere, and hand-written XML is not an acceptable workaround. Listing the generated C++17 runtime sources and their language therefore remains blocked; the fix belongs upstream.

- Question: can the package emit a `SourceFiles` entry at all? Evidence status: open; no upstream support exists.
- Result: re-check after any provider bump whether `SourceFiles` is modelled; the pinned version is owned by `INFO-010`.
- Decision: the local `VendorAnnotations` bridge is deliberate and owned by `INFO-020`.
