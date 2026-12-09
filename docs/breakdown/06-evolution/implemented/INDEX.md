---
title: Implemented
summary: Completed improvements, kept as the record of what changed.
---

# Implemented

## Contents

<!-- pb:index:start -->
<!-- GENERATED FILE — do not edit. Regenerate with `bdf registers`. -->
- **IMP-002** [Re-pin pycps-sysml2 to the v0.3.0 release wheel](re-pin-pycps-sysml2-to-v0-3-0.md) — pyproject.toml pins the v0.3.0 wheel, so the dependency resolves the dialect API the code reads instead of the retired v0.2.0 pin
- **IMP-003** [Static exported model interface view](static-exported-model-interface-view.md) — The Python export writes a thin <stem>.py loader and canonical <stem>.json from one Reduction; the loader builds a typed ModelInterface and prebuilt ModelIndex at import, with JSON format_version 2 and named refusals for ambiguous keys and JSON-unsafe values.
<!-- pb:index:end -->
