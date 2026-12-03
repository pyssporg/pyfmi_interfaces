---
id: INFO-021
type: info
title: SysML v2 view generation
summary: generate_sysml writes one <safe-package-stem>.sysml from the same Reduction, with enum defs, unit metadata, port defs, part defs, an optional root wrapper, and ValueError on invalid input; there is no parser and no CLI.
date: 2026-12-02
status: current
---

# SysML v2 view generation

## Purpose

A modeler reading the generated SysML view uses this contract to know what it mirrors and which inputs it refuses; without it, the view drifts from the reduction or silently accepts an ambiguous model.

---

`generate_sysml(reduction, output_dir)` writes exactly `<output_dir>/<safe-package-stem>.sysml` and returns that path; `render_sysml` returns the same text without writing (`sysml/export.py:344`, `sysml/export.py:307`). `export` and `export_all` dispatch to the same generator (`INFO-023`).

Every declared name passes through `_name` (`sysml/export.py:71`): a bare `[A-Za-z_][A-Za-z0-9_]*` identifier is emitted unchanged unless it is a SysML v2 keyword, and every other name is single-quoted with `\` and `'` backslash-escaped. The reserved set is every alpha keyword in the SysML v2 lexer except the grammar's contextually unreserved names, so a component `part`, a port `in`, and a definition `port` are emitted as `'part'`, `'in'`, and `'port'`; this rule follows SysML v2, not Modelica's double quotes.

A scalar parameter start is literalised by `_literal` (`sysml/export.py:79`): a `String` start becomes a double-quoted SysML string with `\` and `"` backslash-escaped, mirroring Modelica's rule, while every other type passes through verbatim. An array parameter keeps its multiplicity and no start.

`package <name> {` wraps the file (`sysml/export.py:335`). One `enum def` per distinct enumeration comes first, with every item at its authored integer; one `port def` per distinct port definition makes each field an attribute; one `part def` per component turns docs into `doc` comments, parameters into attributes carrying scalar starts, and ports into `in`/`out port` declarations (`sysml/export.py:176`, `sysml/export.py:187`, `sysml/export.py:218`). An enum-typed member uses its declared type, and producer-supplied unit and displayUnit become nested `attribute unit = "..."` and `attribute displayUnit = "..."` metadata sourced from the field or its matching variables (`sysml/export.py:147`). An optional root wrapper appears when `reduction.root` is set, the identity is not direct, and no component already has that name (`sysml/export.py:246`).

Enumeration definitions come first in first-seen order, port definitions follow in first-seen order, components follow in reduction order, and the root wrapper comes last; identical text and bytes carry no timestamp, FMI IDs, guids, value references, or mappings (`sysml/export.py:307`).

An empty package name, duplicate component names, one port-definition name with different fields, and one enumeration name with different items raise `ValueError` (`sysml/export.py:272`). SysML is never input, and no command is registered (`INFO-018`). The `.sysml` stem keeps `[A-Za-z0-9_.-]`, replaces others with `_`, and falls back to `model` when empty (`sysml/export.py:353`).
