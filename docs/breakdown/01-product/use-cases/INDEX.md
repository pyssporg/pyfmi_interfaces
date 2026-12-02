---
title: Use cases
summary: The actor-visible scenarios a consumer of the generated representations relies on.
---

# Use cases

## Contents

<!-- pb:index:start -->
<!-- GENERATED FILE — do not edit. Regenerate with `pb registers`. -->
- **CP-004** [Set a model up for first use and keep it in step when its interface changes](set-a-model-up-for-first-use-and-keep-it-in-step-when-its-interface-changes.md) — An implementer generates interfaces to start coding, then regenerates after an interface change; tests prove the model seam survives and the regenerated C++ and Modelica build, while removal cleanup stays open.
- **CP-007** [Hand an FMI host a description it can load](hand-an-fmi-host-a-description-it-can-load.md) — An integrator gives an FMI host the interface description it loads and finds the same variable set the model will implement.
- **CP-008** [Give a C host a value-reference map it can link against](give-a-c-host-a-value-reference-map-it-can-link-against.md) — A C implementer builds against generated headers that name every variable's value reference and memory layout without a hand-copied map.
- **CP-009** [Start a C++ model from supplied CoSimulation entry points](start-a-c-model-from-supplied-cosimulation-entry-points.md) — A C++ implementer fills a model seam while generated code supplies the CoSimulation entry points and a runtime that steps the model.
- **CP-010** [Extend a generated Modelica interface instead of writing connectors](extend-a-generated-modelica-interface-instead-of-writing-connectors.md) — A Modelica modeler extends a partial interface model and its directed connectors, leaving equations in an implementer-owned model.
- **CP-011** [Mirror the interface into a SysML v2 view](mirror-the-interface-into-a-sysml-v2-view.md) — A SysML modeler imports a parts-and-ports view with every component and port and none of the FMI transport identity.
- **CP-012** [Drive the model from a typed Python interface](drive-the-model-from-a-typed-python-interface.md) — A Python harness imports a typed interface and its canonical data and resolves every variable without the authoring package.
<!-- pb:index:end -->
