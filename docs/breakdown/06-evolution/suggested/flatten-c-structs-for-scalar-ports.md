---
id: IMP-004
type: imp
title: Flatten C structs for scalar ports
summary: Proposal — name a flat scalar port directly in the generated C struct instead of wrapping it in a one-field typedef, so the C member matches its bare FMI name
date: 2026-12-09
status: suggested
---

# Flatten C structs for scalar ports

## Purpose

The maintainer weighing C-interface changes uses this proposal to decide whether a flat scalar port should keep a one-field struct wrapper; without a decision, the C member stays nested beside a bare FMI name.

---

A flat port is one whose single variable is named after the port. Modelica now declares it as a bare scalar (`modelica/package.py:301`), and modelDescription, C, and Python already name its FMI variable with the bare port name. C alone keeps a nested shape: it emits `typedef struct <package>_<definition> { <type> value; }` (`c/headers.py:191`), a member `<definition> <port>` (`c/headers.py:334`), and a value-reference map entry `&instance-><port>.value` (`c/headers.py:357-358`). The `.value` is deliberate today (`core/model.py:114-126`).

The proposal stops wrapping a flat port. For a definition whose fields are the flat single `value` scalar, the generated component declares `<type> <port>` directly, with no typedef and no `.value` member; the value-reference map uses `&instance-><port>`. Structured and array ports keep their typedef, instance, and member path. The rule is the existing flat-port predicate `port_is_flat` (`core/model.py:310`), so no new authoring data is introduced.

The trade-off is a C API break for consumers that name the generated struct type or write `.value` for a flat port; the bare member also becomes the FMI name, which is already true in the modelDescription. A typedef-only alias cannot preserve both spellings in one struct, so the change needs a migration note rather than compatibility shims.

- Question: should a flat scalar port carry a one-field struct in C when every other representation names it as one scalar?
- Evidence: Modelica emits a bare scalar (`modelica/package.py:301`); C emits a typedef, an instance, and a `.value` map entry (`c/headers.py:191,334,357-358`).
- Acceptance: a flat port emits a bare typed C member and a value-reference map entry without `.value`; structured and array ports are byte-identical to today; the header passes the gcc syntax check; the generated names equal the modelDescription names.
- Acceptance: regeneration replaces the header whole; the same reduction and inputs stay byte-identical.
- Depends on: none; reuses `core/model.py:310`.
- Status: suggested; not implemented.
