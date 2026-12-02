---
id: INFO-003
type: info
title: Interface reduction
summary: core/ owns the interface model; a caller constructs one Reduction, and this leaf owns how its types compose the variable set, with dispatch and guid derivation owned elsewhere.
date: 2026-12-02
status: current
---

# Interface reduction

## Purpose

The producer constructing a `Reduction` uses this node to confirm the input every
exporter accepts and how the variable set is composed; without it, a caller
supplies a partial model or a second derivation.

---

`core/` owns the interface model, the only input exporters accept: a caller
constructs one `Reduction` and hands it to the registry; nothing builds one for
the caller. `Component`, `PortGroup`, `Field`, and `Variable` describe structure;
`ExportIdentity` and `Experiment` carry identity and experiment; `Reduction` is
the assembled value. Cross-representation agreement is `CP-002`'s.

The set is fixed at build time. Parameters are typed with a start; fixed lists
expand to one scalar per element; ports contribute one variable per field named
`<port>.<field>`, except a scalar `value` member that takes the port name; `in`,
`inout`, and undirected ports are inputs, `out` an output; Integer, Boolean, and
String are discrete, only Real continuous; inputs carry a neutral start, outputs
omit one. Value references restart at zero per component and stay unique; the
registry refuses duplicates before writing.

Producer-supplied values pass through, never authored here: `Variable`'s optional
`unit` and `initial`, `Component`'s interface `capabilities` and optional
`initial_unknowns` override, and `Reduction`'s optional `generation_tool`.
Dispatch is `INFO-023`'s; guid and clock derivation are `INFO-005`'s.
