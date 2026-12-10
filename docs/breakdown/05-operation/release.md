---
id: INFO-011
type: info
title: Release process
summary: Tag the single-sourced version after a green matrix, let wheels.yml publish the wheel and sdist, and smoke-test the wheel in a clean venv.
date: 2026-12-02
status: current
---

# Release process

## Purpose

The maintainer cutting a release uses this runbook to set the version, tag, and smoke-test the published wheel; without it, a tag without a matching provider asset ships an uninstallable wheel.

---

The version is single-sourced in `pyfmi_interfaces.__version__` (`src/pyfmi_interfaces/__init__.py:74`); setuptools reads it through `dynamic = ["version"]` (`pyproject.toml:7`), and the current release is the top `CHANGELOG.md` entry. Cut a release in this order:

1. Confirm `main` is green on Python 3.11 and 3.12 (`.github/workflows/tests.yml:15`) and the tree is clean.
2. Set `__version__` to the release version and commit it; the tag must equal it.
3. Push tag `v<version>`; `wheels.yml` triggers on `v*` (`.github/workflows/wheels.yml:6`), builds `python -m build --wheel --sdist`, asserts exactly one wheel and one sdist with no `0.0.0`, matches the sdist version to the wheel, checks the tag against the imported `__version__` (`.github/workflows/wheels.yml:64`), uploads `dist/`, and attaches the files to the GitHub release with `fail_on_unmatched_files: true`.
4. Install the built wheel into a clean virtual environment, verify that it
   imports (`pyfmi_interfaces.__version__` matches the tag, `pyfmi --help`
   works, and `representations()` lists the five exporters), then run
   `examples/build_reduction_artifacts.py` from the source checkout against
   the installed wheel; the example is a checkout-only developer tool and is
   not shipped in the wheel.

The runtime provider is a direct-URL wheel; its pin and the install condition that the sibling release asset exists are owned by `INFO-010`.
