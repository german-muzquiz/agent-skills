### Visual parity

**You own pixel-exact equivalence.** The baseline is the spec.

1. Before editing, establish a screenshot harness for the current component across its states and capture the target if matching another implementation. Keep viewport, fonts, data, and environment stable. Without a baseline, report parity as unverified.
2. Keep the harness and baseline fixed during migration. Preserve the component's contract instead of restructuring it to pass a diff. Stop and ask if the baseline looks wrong.
3. Migrate shared primitives first, then one component at a time. Split only independent components; follow **Subagents** and use isolated worktrees for concurrent edits.
4. Run the harness on the matching surface and compare images. A nonzero diff is a failure. Inspect pixel deltas and repeat the local check until zero or report the blocker.
5. Follow repository delivery rules; use [Opening a PR](opening-a-pr.md) for authorized PRs, per component or safe batch.

**Reply:** components, their image diff results, harness and baseline paths, and remaining work.
