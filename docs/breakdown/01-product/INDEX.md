---
title: Product
summary: Use cases, requirements, and the promised representations a consumer relies on.
---

# Product

## Contents

<!-- pb:index:start -->
<!-- GENERATED FILE — do not edit. Regenerate with `pb registers`. -->
- **CP-001** [Representation contract](artifact-contract.md) — Six peer representations of one reduction share the same input, while .fmu packaging stays separate.
- **CP-002** [Variable model](variable-model.md) — The caller's reduction fixes one variable set, and every representation presents the same names, types, causality, and starts for it.
- **CP-003** [Errors and refusals](errors-and-refusals.md) — Generation fails with a named refusal for an unexported component, invalid SysML input, an ambiguous static view, a JSON-unsafe value, bad registry entries, a naive clock, or invalid packaging input.
- **CP-004** [Set a model up for first use and keep it in step when its interface changes](set-a-model-up-for-first-use-and-keep-it-in-step-when-its-interface-changes.md) — An implementer generates interfaces to start coding, then regenerates after an interface change; success is artifacts and code agreeing without hand reconciliation.
- **CP-005** [Generated FMI plumbing, implementer-supplied model](generated-fmi-plumbing-implementer-supplied-model.md) — The runtime implements the FMI 2.0 CoSimulation entry points from the variable set; equations and event logic stay in a model file the generator creates once.
- **CP-006** [Representation rationale](representation-rationale.md) — Each built-in representation serves a different consumer environment, so the six are distinct deliverables rather than format variants of one artifact.
<!-- pb:index:end -->
