---
id: CP-003
type: capability
title: Errors and refusals
summary: Generation fails with a named refusal for an unexported component, invalid SysML input, an ambiguous static view, a JSON-unsafe value, bad registry entries, a naive clock, or invalid packaging input.
date: 2026-12-02
status: current
---

# Errors and refusals

## Purpose

A producer diagnosing a rejected input uses this node as the catalogue of refusals; without it, callers cannot tell a validation failure from an unexpected crash.

---

Generation refuses invalid input instead of guessing: a bad request fails with a named, actionable error identifying the offending element, so the caller corrects the input rather than debug a silent misgeneration. The caller-facing categories are below. SysML and Python refusal conditions are `INFO-021` and `INFO-022`'s, registry name checks are `INFO-023`'s, and packaging cases with CLI exit policy are `INFO-008` and `INFO-009`'s.

| Trigger | Refused | What the caller can act on |
|---|---|---|
| Unexported requested component | That generation | The error names the component so the caller exports it or corrects the request |
| Invalid SysML-view input | SysML view generation | A named error identifies the offending input |
| Ambiguous static-view keys or a JSON-unsafe value | Python module and JSON generation | A named error identifies the duplicate key or offending owner |
| Unknown or unsafe representation name | Dispatch | A named error lists usable names so the caller chooses one |
| A clock without a timezone | FMI document generation | A named error requires an aware time so the caller supplies one |
| Invalid packaging input | Packaging | A refusal identifies the failing input or path |
