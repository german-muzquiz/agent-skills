### Hillclimb

**You own the metric and the experiment.** Use this for sustained improvement against a measurable target. For a one-off fix, use [Bug fix](bug-fix.md) or [Perf issue](perf-issue.md).

1. Trace the architecture and choose a realistic workload that reproduces the complaint. Fix one metric, the better direction, and a stop rule with both a target and a minimum number of attempts. Use the user's thresholds or agree on meaningful ones.
2. Build and freeze a repeatable measurement harness (**Build the Lever**). Check that a contrasting workload yields the expected difference. Record time or resource limits, effective work count, errors, sample count and spread, and the regression gate. Use a summary such as the median across repeated runs instead of a single sample. Establish a baseline and a green gate before edits; if the harness changes, establish a new baseline.
3. Keep a `decision.tsv` outside tracked source, one row per attempt: ID, hypothesis, change, before, after, delta, tests, verdict, note. Read it before the next attempt.
4. Test one mechanism at a time. For performance, try the heuristics in [Perf issue](perf-issue.md) in order. Use a general-purpose agent per **Subagents** if an attempt benefits from delegation. Isolate concurrent edits in separate worktrees; measure sequentially if the runs would contend.
5. Compare before and after with the frozen harness and the regression gate. Keep only changes that beat measurement noise and preserve behavior. Revert only the failed attempt's edits and log the verdict. Recheck accepted changes on the combined head before starting another attempt. If committing, stage only each verified unit's files.
6. After a plateau, examine the limiting factor or try another class of change before stopping. Correctness and simplicity outrank the metric. Stop at the agreed predicate, when the remaining ideas cost more than they are worth, or when you need user input. Report unmet targets as unmet. For authorized delivery, use [Opening a PR](opening-a-pr.md).

**Reply:** metric and target, baseline and final numbers with delta, kept and reverted attempts, log path, and best next hypothesis.
