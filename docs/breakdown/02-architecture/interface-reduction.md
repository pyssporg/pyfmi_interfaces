---
id: INFO-003
type: info
title: Interface reduction
summary: core/ owns the interface model; a caller constructs one Reduction, and this leaf owns how its types compose the variable set and resolve optional value references and indices, with dispatch and guid derivation owned elsewhere.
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
constructs one `Reduction`. `Component`, `PortGroup`, `Field`, and `Variable`
describe structure; `Enumeration` and `UnitDefinition` carry FMI type and unit
definitions; `ExportIdentity` and `Experiment` carry identity and experiment.
Cross-representation agreement is `CP-002`'s.

Parameters are typed with a start; fixed lists expand per element; ports
contribute `<port>.<field>`, except a scalar `value` member that takes the port
name; Integer, Boolean, String, and Enumeration are discrete, only Real
continuous. A variable may leave `value_reference` and `index` unset: `resolve`
keeps a supplied reference, gives each unset one the smallest free integer in
declaration order, and writes the 1-based position as `index`. The registry
resolves before dispatch and each family at entry, then refuses duplicates.

Builders append to immutable values: `Component.with_variable(s)`,
`without_variable`, `with_parameter`, and `with_port` derive variables through
`parameter_variables` and `port_variables`; `Reduction.with_component` and
`without_component` mirror that. Unit, display unit, declared type, `initial`,
`capabilities`, `enumerations`, `unit_definitions`, and `generation_tool` pass
through verbatim. Dispatch is `INFO-023`'s; guid derivation is `INFO-005`'s.
