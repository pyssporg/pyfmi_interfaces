---
title: Verification
summary: Test levels, the fault each owns, and the fixtures and goldens behind them.
---

# Verification

## Contents

<!-- pb:index:start -->
<!-- GENERATED FILE — do not edit. Regenerate with `pb registers`. -->
- **TEST-001** [Test strategy](test-strategy.md) — Five pytest levels plus an unused slow qualifier split faults the others cannot see, all run under the default not-slow gate, and no current test carries slow.
- **TEST-002** [Contract-level agreement](cross-artifact-gate.md) — The contract suite proves every emitter runs from a Reduction alone and reproducibly, the header GUID matches the document, the document emitter round-trips against XSD, and the registry validates every name before dispatching in fixed order.
- **TEST-003** [Fixtures and goldens](oracles-and-fixtures.md) — Reductions are built inline, committed goldens live only under tests/golden/package/ and compare byte-for-byte, and UPDATE_GOLDENS rewrites locally but is refused whenever CI is set.
<!-- pb:index:end -->
