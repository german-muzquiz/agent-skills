---
name: interrogate
description: Challenge a change or design with independent reviewers and report verified failures. Use for /skill:interrogate, adversarial review, or checking blind spots.
disable-model-invocation: true
---

# Interrogate

Find concrete ways a change can fail its intent. Report findings without applying fixes.

1. Establish the intent and named scope. Otherwise use the diff from the merge base with the confirmed target branch through the scoped working tree. State any assumptions about the intended behavior.
2. Use a focused local review for a small change. For an explicit multi-review request, fan out a few independent Pi `Agent` calls with `subagent_type: "general-purpose"`. Give each reviewer the intent, exact revision or diff, and a distinct lens where useful. Request read-only work in a shared checkout. For review checks that need writes, use `isolation: "worktree"` and provide the scoped uncommitted diff separately so the reviewer sees the right version. Use local tests or bounded probes of the relevant behavior. Ask for the expected behavior, actual result, and the evidence for each finding. An empty report is valid.
3. Independently verify findings against the same revision and environment. Merge findings with the same cause. Keep unsupported suspicions separate from verified findings. If checks could not run, say what evidence is missing.
4. Report the intent, findings in severity order, and coverage gaps. Each finding names the user-facing effect, a location, and evidence. Say when there are no verified findings.
