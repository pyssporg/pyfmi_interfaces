---
id: INFO-012
type: info
title: Local setup
summary: Create a venv with Python 3.11 or newer, install the editable package with its dev extra from one provider, and run every command through that interpreter.
date: 2026-12-02
status: current
---

# Local setup

## Purpose

The contributor starting from a checkout uses this runbook to create the one interpreter and install the package; without it, the provider is installed twice or commands run against the wrong Python.

---

The checkout ships no virtual environment, so create one per checkout and install the package with its dev extra (`README.md:37`):

```bash
python3 -m venv venv
./venv/bin/pip install -e ".[dev]"
```

The dev extra adds `fmpy`, `pytest`, and `ruff`; the runtime dependency is a direct-URL wheel, not an index lookup, so the pinned sibling release must exist before the install resolves (`INFO-010`). In a workspace venv that already carries the editable provider, install this tree with `--no-deps` instead. Keep one provider: `experimental-pyssp-standard` supplies the `pyssp_standard` import package, so do not add a PyPI `pyssp_standard` release to the same venv.

Python 3.11 or newer is required (`pyproject.toml:10`). Run commands through the venv:

```bash
./venv/bin/pyfmi --help
./venv/bin/ruff check src tests
./venv/bin/python -m pytest -m "not slow"
./venv/bin/python -m pytest
```

`UPDATE_GOLDENS=1 ./venv/bin/python -m pytest` rewrites goldens locally and has no effect when `CI` is set; review the diff before committing. The editable install provides the `pyfmi` console script.
