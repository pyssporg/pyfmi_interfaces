---
id: INFO-003
type: info
title: Interface reduction
summary: core/ owns the interface model; a caller constructs one Reduction, and this leaf owns how its types compose the variable set, with identity and registry rules owned elsewhere.
date: 2026-12-02
status: current
---

# Interface reduction

## Purpose

The producer constructing a `Reduction` uses this node to confirm the input every
exporter accepts and how the variable set is composed; without it, a caller
supplies a partial model or a second derivation.

---

`core/` owns the interface model, and that model is the only input exporters accept: a
caller constructs one `Reduction` and hands it to the registry; no module builds
or imports one for the caller. The public types
compose that input — `Component`, `PortGroup`, `Field`, and `Variable` describe
structure, `ExportIdentity` and `Experiment` carry identity and an optional
experiment, and `Reduction` is the assembled value.

The variable set is fixed when the reduction is built. Parameters are typed
values with a fixed start; fixed lists expand to one scalar per element; ports
contribute one variable per field named `<port>.<field>`, except a scalar `value`
member that takes the port name; `in`, `inout`, and undirected ports are inputs
and `out` is an output; Integer, Boolean, and String are discrete and only Real
is continuous; inputs carry a neutral start and outputs omit one; value
references are unique within a component and restart at zero per component.

The types also carry producer-supplied passthrough values: `Variable` has optional
`unit` and `initial`, `Component` has extra interface `capabilities` and an
optional `initial_unknowns` index override, and `Reduction` has an optional
`generation_tool`. These are emitted verbatim for callers that supply them and
never authored or invented by this package; their defaults leave existing
reductions unchanged.

The product requirement is `CP-002`; registry dispatch is `INFO-023`; identity
and clock are `INFO-004`.
