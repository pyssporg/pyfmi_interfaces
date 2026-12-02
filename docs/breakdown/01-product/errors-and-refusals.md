---
id: CP-003
type: capability
title: Errors and refusals
summary: Generation fails with a named refusal for an unexported component where selection is supported, invalid SysML input, an ambiguous static view or JSON-unsafe value, an unknown representation name, a naive clock, or invalid packaging input.
date: 2026-12-02
status: current
---

# Errors and refusals

## Purpose

A producer diagnosing a rejected input uses this node as the catalogue of refusals; without it, callers cannot tell a validation failure from an unexpected crash.

---

Generation refuses invalid input instead of guessing: a bad request fails with a named, actionable error identifying the offending element, so the caller corrects the input rather than debug a silent misgeneration. Each caller-facing category below defers its conditions to the owning leaf.

| Trigger | Refused | Owner |
|---|---|---|
| An unexported requested component (where component selection is supported) | That generation | `INFO-005`, `INFO-006`, `INFO-015` |
| Invalid SysML-view input | SysML view generation | `INFO-021` |
| Ambiguous static-view keys or a JSON-unsafe value | Python module and JSON generation | `INFO-022` |
| Unknown or unsafe representation name | Dispatch | `INFO-023` |
| A clock without a timezone | FMI document generation | `INFO-004` |
| Invalid packaging input | Packaging | `INFO-008`, `INFO-009` |
