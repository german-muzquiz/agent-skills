### Runtime forensics

**You own the diagnosis from the live process.** Leave the fix for a separate request.

1. Capture the symptom on the affected surface with available tools: CPU profile for a spin, heap snapshot for a leak, browser trace for a rendering glitch, or targeted logs for a loop. Use a local or explicitly authorized environment.
2. Reduce the artifact to the hottest path, a retainer chain to a GC root, or the call that repeatedly schedules work. Use an Explore agent per **Subagents** for a bounded read of a large capture; keep the excerpts and finding in the main thread (**Guard the Context Window**).
3. Test the suspected mechanism with a reversible probe in an isolated reproduction if needed. Change shared or serving processes only with explicit authorization and according to repo rules. Remove temporary instrumentation and distinguish a confirmed cause from a supported hypothesis.
4. Map the finding to source: file, symbol, and the line that allocates, blocks, or schedules. For a fix, route follow-up to [Bug fix](bug-fix.md) or [Perf issue](perf-issue.md).

**Reply:** signal, reduced finding, source location, confirmation or limits, and artifact paths.
