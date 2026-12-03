---
id: INFO-004
type: info
title: Determinism model
summary: Reproducibility is designed: the guid, the generation clock, and archive metadata are pinned so the same reduction and clock produce identical bytes, and any unpinned input breaks it.
date: 2026-12-02
status: current
---

# Determinism model

## Purpose

The producer regenerating a model uses this node to confirm which inputs are
pinned; without it, an ambient clock or namespace rename silently changes
stored bytes and guids.

---

Reproducibility is a designed property, not an accident of the environment.
Every input that would otherwise vary is pinned before an exporter runs: the
identity guid is derived rather than ambient, with the derivation owned by
`INFO-005`; the generation clock is an explicit parameter with a fixed default
rather than a wall-clock read; and archive metadata is normalized so filesystem
mtimes and modes never leak into the bytes. Given the same reduction and the
same clock, the output is byte-identical, archive included.

Failure: any unpinned input — an ambient clock, an identifier read from the
environment, or unstamped archive metadata — makes the output non-reproducible.
Archive normalization is `INFO-010`'s and is tested by
`tests/test_package.py:230` and `tests/test_package.py:239`. The five
representations' byte identity is `tests/test_cross_artifact.py:577`, and the
naive-clock refusal is `tests/test_cross_artifact.py:589`; these are `TEST-002`'s
evidence, not a claim that one test covers the archive too.
