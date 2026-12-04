### Perf issue

**You own the measurement.** Tie every fix to a measured mechanism.

1. Capture a baseline on the matching surface with the repository's runner or an available profiler. Record workload and environment, elapsed time or resource cost, work completed, errors, sample count, and spread. Repeat under comparable cache and load conditions so the expected effect can clear noise (**Explain the Number**).
2. Trace the code and test the cheapest hypothesis first:
   1. Skip work nobody uses.
   2. Reuse work already done.
   3. Do less work.
   4. Defer it until needed.
   5. Move it off the user-visible path.
   6. Run independent work concurrently.
   7. Make the work cheaper.

   Stop when an earlier option meets the target.
3. Plan the fix from the evidence. Clarify boundaries for cross-component work; use agents per **Subagents** for scoped planning, implementation, or review when useful. Verify each attempt before moving on (**Sequence Work into Verifiable Units**).
4. Capture the post-fix trace with the same workload and compare artifacts. Check that work completed and behavior still match. Report an inconclusive or mismatched run as a gap. Include evidence in an authorized PR using [Opening a PR](opening-a-pr.md).

Use [Hillclimb](hillclimb.md) for repeated improvement against a sustained target.

**Reply:** baseline, post-fix number, delta, measurement conditions, and artifact paths.
