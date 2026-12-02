---
id: INFO-001
type: info
title: Intent
summary: Exports one caller-built interface model as representations for FMI, C, C++, Modelica, SysML v2, and Python; it does not define model behaviour, build, or package.
date: 2026-12-02
status: current
---

# Intent

## Purpose

A maintainer deciding whether a change belongs in this repository uses this node as the project's stated purpose; without it, packaging, parsing, or model physics lands in the wrong layer.

---

`pyfmi_interfaces` exists so an implementer can start from a specified interface
instead of a hand-copied variable list, and can regenerate that interface whole
when it changes. It takes one caller-built interface model and produces several
representations of it for the tools an implementer uses: an FMI model
description, C headers, a C++ runtime, a Modelica package, a SysML v2 view, and a
typed Python interface module with a canonical JSON view.

The implementer owns the model behaviour and the input interface model. The
package owns the representations and replaces generated surfaces whole on
regeneration; the implementer's model code is created once and stays theirs.

The package generates interfaces and artifacts. It does not construct the input
interface model, parse an artifact back into one, compile the generated code, or
package a binary. Those remain with the caller, the implementer's build, and the
packaging step.
