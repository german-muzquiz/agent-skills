### Trace forensics

**You own the diagnosis from an existing capture.** Use the artifact as a fixed dataset.

1. Identify the format and use an available parser: DevTools or a trace parser for browser profiles, a text reader for a spindump, heap tooling for a snapshot. Use an Explore agent per **Subagents** if a large artifact needs a bounded read.
2. Reduce large datasets to a queryable view, such as SQLite rows for samples, frames, or heap nodes. Use direct inspection when the artifact is small.
3. Follow the evidence: hot frames and call stacks for CPU time, retainer chains to a GC root for leaks, or a stuck thread and its wait reason for a spindump.
4. Map the result to file, symbol, and line. Resolve symbols when possible and report missing mappings.
5. Compare comparable before and after captures when available. Without corroboration, report the strongest hypothesis the capture supports. Keep this read-only; route fixes to [Bug fix](bug-fix.md) or [Perf issue](perf-issue.md), and live capture to [Runtime forensics](runtime-forensics.md). Checkpoint: `n/a, read-only forensics`.

**Reply:** artifact and format, finding, source location, evidence paths, and confirmation or limits.
