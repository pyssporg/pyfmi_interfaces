---
id: INFO-001
type: info
title: Intent
summary: Exports one caller-built component interface as several peer representations for implementer toolchains; it does not compose systems, parse SysML, define model behaviour, or build binaries, and delegates .fmu packaging upstream.
date: 2026-12-02
status: current
---

# Intent

## Purpose

A maintainer deciding whether a change belongs in this repository uses this node as the project's stated purpose; without it, packaging, parsing, or model physics lands in the wrong layer.

---

`pyfmi_interfaces` exists so an implementer can start from a specified interface
instead of a hand-copied variable list, and can regenerate that interface whole
when it changes. It takes one caller-built component interface and produces
several peer representations of it for the tools an implementer uses, each
serving a distinct consumer (`CP-001`, `CP-006`).

The implementer owns the model behaviour and the input interface model. The
package owns the representations and replaces generated surfaces whole on
regeneration; the implementer's model code is created once and stays theirs.

Scope is one component. System composition is `pyssp_sysml`'s; SysML parsing and
application is `pyfmi_sysml`'s; this package receives the one component that
results and never sees the system.

The package generates interfaces and artifacts. What it refuses is owned by
`INFO-018`; the principles that bind every change are `INFO-017`.
