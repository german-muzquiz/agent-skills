### Refactoring

**You own the behavior contract.** Change structure while preserving behavior. Separate bugs and new behavior into [Bug fix](bug-fix.md) or [Feature](feature.md); use a [Multi-phase plan](multi-phase-plan.md) for a cross-cutting migration.

1. Trace the affected subsystem and pin observable behavior with an existing test, a characterization test, or an equivalence harness before moving code. Type checking and linting support the pin but do not replace it.
2. Name the target shape in terms of modules, types, and callers (**Model the Domain**). Proceed only if the design removes invalid states, branches, or reader effort. For large boundary changes, a Plan agent can help evaluate the shape.
3. **Subtract Before You Add**. Remove dead code and redundant layers. Keep behavior green in each small step. Migrate all internal callers and delete the old API in one wave where repository compatibility rules allow. Check strings, docs, and back-references as well as typed usages. Use a general-purpose agent per **Subagents** if a bounded implementation or review helps.
4. Prove equivalence against the pin and the real artifact where possible: diff old and new output, replay a recorded baseline, or run a smoke scenario. Revert a speculative reshape that adds reader load. Order any commits so each slice stays green, and use [Opening a PR](opening-a-pr.md) when authorized.

**Reply:** structure changed, behavior pin, equivalence evidence, reader-load reduction, and remaining gaps.
