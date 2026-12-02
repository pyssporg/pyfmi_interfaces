---
id: INFO-009
type: info
title: CLI
summary: The pyfmi entry point has one package subcommand, prints one written path per line, exits 1 on handled input errors, and leaves argument errors at argparse's exit 2.
date: 2026-12-02
status: current
---

# CLI

## Purpose

A developer driving generation from a shell uses this contract to know which command exists, what it requires, and what a non-zero exit means; without it, packaging failures and usage errors are indistinguishable.

---

`pyproject.toml` maps `pyfmi = "pyfmi_interfaces.cli:main"`; `cli.py` collects the family `COMMANDS` tuples, today only `fmu`'s, concatenates them in `--help` order, and hands them to `core.cli.run()` without parsing arguments itself (`cli.py:22`). `core/cli.py` owns the `Command(name, help, description, configure, handler)` shape, `build_parser()`, and `print_paths()`, which writes one written path per line (`core/cli.py:27`).

The one subcommand is `pyfmi package -o OUT --model-description PATH --binary PATH [--platform linux64] [--header PATH] [--resource PATH] [--documentation PATH]` (`fmu/__init__.py:20`). It requires the output path, a modelDescription, and a shared library whose stem equals the modelIdentifier; `--platform` admits only `linux64` (default `linux64`), and the three include options are repeatable (`fmu/__init__.py:40`). The handler calls `FMU.package` with the parsed arguments; the CLI adds no behaviour the API lacks (`fmu/__init__.py:70`).

`run()` parses first, so argument errors keep argparse's exit 2; it then catches `ValueError`, `KeyError`, and `FileNotFoundError`, prints `pyfmi: <message>` on stderr, and returns 1; anything unexpected propagates (`core/cli.py:74`). Representations remain Python functions discovered through `representations()`, `export()`, and `export_all()`, not commands (`INFO-023`).
