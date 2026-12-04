---
name: swarm
description: Divide a task among parallel workers or compare several attempts, then report one verified result. Use for /skill:swarm or an explicit request for parallel coverage.
disable-model-invocation: true
---

# Swarm

1. **Frame.** Name the goal, what counts as done, and the deliverable. Partition independent slices for coverage, or give each candidate the same brief for a comparison. In a comparison, choose the selection rule before seeing results.
2. **Delegate.** Use Pi's `Agent`: `Explore` for bounded lookups, `Plan` for planning, and `general-purpose` for implementation or review. Batch independent calls in parallel where supported and let them run in the background. Give each worker its slice, shared constraints, relevant paths, exact revision if it matters, and the evidence to return. Use `isolation: "worktree"` for writers who would otherwise conflict; provide a scoped snapshot if the task includes uncommitted changes. Use the default model unless a known configured model serves a stated comparison. Give concurrent workers separate outputs.
3. **Aggregate.** Continue useful work while Pi notifies you of results. Check evidence actually covers the assigned scope; reassign a missing lane when worthwhile, otherwise mark it as a gap. Apply the selection rule for a comparison. When combining code, verify the integrated diff and rerun relevant checks.
4. **Report.** Return the consolidated outcome, verified issues or changes, and gaps. A missing lane does not count as a pass.
