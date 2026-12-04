### Feature

**You own the design, review, and verification.**

1. Trace the affected subsystem and name the user-visible outcome. Choose the data shape before writing logic (**Model the Domain**): use a state machine, registry, or typed model where it removes ambiguity. For consequential cross-boundary changes, sketch the interfaces and use a Plan agent if a separate design pass helps.
2. Record the throughput checkpoint: blocking first steps, independent workstreams, shared mutable state, and the smallest safe decomposition. Mark inapplicable dimensions with a reason. Use one owner for tightly coupled changes; split independent artifacts and avoid shared writes (**Separate Before Serializing Shared State**). Update the checkpoint at phase boundaries.
3. Implement in small slices. Delegate bounded implementation or independent review when useful, per **Subagents**. Brief each worker with files, the named shape, and observable success criteria. If different designs could work, compare the meaningful tradeoffs or use [Prototype](prototype.md) for an empirical fork. Recheck upstream-derived files against their source and verify all consumers of a changed shared primitive.
4. Verify each slice before starting the next (**Sequence Work into Verifiable Units**). Drive the feature on the real surface and state any gaps. Keep commits and follow-ups small and ordered under the repository's rules. Use [Opening a PR](opening-a-pr.md) when authorized.

**Reply:** what you built, choices and tradeoffs, throughput checkpoint, evidence, and open decisions.
