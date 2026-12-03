---
title: Architecture
summary: High-level design: decomposition, the input interface, the export registry, determinism, and dependency and external-import bounds.
---

# Architecture

## Contents

<!-- pb:index:start -->
<!-- GENERATED FILE — do not edit. Regenerate with `pb registers`. -->
- **INFO-002** [Module map](module-map.md) — One core package, one subpackage per representation family, the packaging family, bundled FMI headers, a stable model-interface runtime module whose default generated loader stays free of core, and a deprecated shim, with a one-way core-to-family dependency and registry declarations that must exist.
- **INFO-003** [Interface reduction](interface-reduction.md) — core/ owns the interface model; a caller constructs one Reduction, and this leaf owns how its types compose the variable set and resolve optional value references and indices, with dispatch and guid derivation owned elsewhere.
- **INFO-004** [Determinism model](determinism.md) — Reproducibility is designed: the guid, the generation clock, and archive metadata are pinned so the same reduction and clock produce identical bytes, and any unpinned input breaks it.
- **INFO-023** [Representation export](representation-export.md) — One Representation seam and registry map a caller-built Reduction onto six peer outputs; export writes one, export_all writes one directory per name, names are validated first, and .fmu packaging stays outside.
- **INFO-024** [Dependency management and limitations](dependency-management-and-limitations.md) — One direct-URL pyssp_standard pin, the allowed external imports, and the install, platform, and build bounds.
- **INFO-025** [External Python libraries](external-python-libraries.md) — Per-library role, gain, and limitation: runtime pyssp_standard, build and test tools, fmpy as an independent oracle, and forbidden parser packages.
<!-- pb:index:end -->
