---
id: TEST-003
type: test
title: Fixtures and goldens
summary: Reductions are built inline, committed goldens live only under tests/golden/package/ and compare byte-for-byte, and UPDATE_GOLDENS rewrites locally but is refused whenever CI is set.
date: 2026-12-02
status: current
---

# Fixtures and goldens

## Purpose

The maintainer adding a representation uses this node to know how test inputs and goldens are produced and updated; without it, a test could pass against a stale golden or a hidden fixture file.

---

Test inputs are constructed inline in each module: a `Reduction` is the only input an emitter receives, so no fixture file stands between the test and the code. Goldens exist only under `tests/golden/package/` — `Scale.xml`, `layout/case.md`, and `layout/listing.txt`.

`tests/golden_utils.py` compares text and bytes exactly, and its only escape hatch is `UPDATE_GOLDENS=1`. That rewrite is refused whenever `CI` is set (`tests/conftest.py:31`), so CI can only compare: a golden updated there would agree with whatever the code did.

Each `case.md` records the conversion, the fault it guards, the level, the input, the expected bytes, the oracle, the comparison, allowed normalization, volatile fields, and the update policy, and names every golden by path (`tests/golden/package/layout/case.md`). Its oracle is `zipfile` reading back what the packager wrote, not an external tool.

No external compiler or simulator oracle runs in this suite today. A future `gcc`, `g++`, `fmpy`, or `omc` check must skip with a stated reason when its tool is absent, never pass silently.
