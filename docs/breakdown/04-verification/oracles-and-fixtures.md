---
id: TEST-003
type: test
title: Fixtures and goldens
summary: Reductions are built inline, committed byte-compared artifacts live under tests/golden/package/ and examples/artifacts/, and update flags rewrite locally but are refused whenever CI is set.
date: 2026-12-02
status: current
---

# Fixtures and goldens

## Purpose

The maintainer adding a representation uses this node to know how test inputs and goldens are produced and updated; without it, a test could pass against a stale golden or a hidden fixture file.

---

Test inputs are inline: a `Reduction` is the only emitter input, so no fixture file stands between test and code. Goldens exist only under `tests/golden/package/` — `Scale.xml`, `layout/case.md`, and `layout/listing.txt`. The example's 27 files are committed under `examples/artifacts/` and compared byte-for-byte by `tests/test_examples.py`; its `README.md` is provenance, not compared.

`tests/golden_utils.py` compares text and bytes exactly; its escape hatch is `UPDATE_GOLDENS=1`. The example uses `UPDATE_EXAMPLE_ARTIFACTS=1`. Both are refused when `CI` is set (`tests/conftest.py`), so CI can only compare: an artifact updated there would agree with the code.

Each `case.md` records the conversion, its fault, the input, the expected bytes, the oracle, the comparison, normalization, volatile fields, and the update policy, and names every golden by path (`tests/golden/package/layout/case.md`). Its oracle is `zipfile` reading back what the packager wrote, not an external tool.

No external compiler or simulator oracle runs in this suite today. A future `gcc`, `g++`, `fmpy`, or `omc` check must skip with a stated reason when its tool is absent, never pass silently.
