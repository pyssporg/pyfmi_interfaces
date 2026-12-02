---
id: INFO-022
type: info
title: Python model generation
summary: generate_python_model writes one <safe-package-stem>.py from the same Reduction; the module imports the core dataclasses and its reduction() round-trips an equal object, with TypeError on values that are not Python literals and no parser or CLI.
date: 2026-12-02
status: current
---

# Python model generation

## Purpose

A caller regenerating the model from Python uses this contract to know what the module contains and refuses; without it, a non-literal value is lost or the module diverges from the reduction.

---

`generate_python_model(reduction, output_dir)` writes exactly `<output_dir>/<safe-package-stem>.py` and returns that path; `render_python_model` returns the same text without writing (`python/export.py:104`). `export` and `export_all` dispatch here (`INFO-023`).

The module imports the core dataclasses and defines `__all__ = ["reduction"]`; `reduction()` returns a `Reduction` built from Python literals carrying the full reduction, so evaluating it rebuilds an equal object (`python/export.py:79`). The body is `pprint.pformat(reduction, width=88, sort_dicts=False)`, so ordering follows the reduction and every value is carried as written (`python/export.py:98`).

The output has no clock (`INFO-004`); the stem keeps `[A-Za-z0-9_.-]`, replaces other characters with `_`, and falls back to `model` when empty (`python/export.py:155`).

This is a faithful serializer: an empty package, duplicate component names, and one port-definition name with different fields are allowed and represented as given (`python/export.py:10`). A non-literal value raises `TypeError` naming the owner; the source is compiled once, and a syntax failure is a `ValueError` (`python/export.py:31`). Python source is never an input, and no command is registered, so the module is Python API only (`INFO-018`).
