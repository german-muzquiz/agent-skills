### Bug fix

**You own the repro, root cause, fix, and verification.**

1. Reproduce the user's failure on the matching surface with the repository's test runner, app, or CLI. If needed, narrow the trigger or add temporary local instrumentation. Ask for help only after explaining the exact gap in access or evidence.
2. Trace the affected path and check regression history. List plausible mechanisms, test the split that rules out the most at once, and revise or discard hypotheses as evidence comes in. Confirm the first bad state with runtime evidence before planning the fix (**Fix Root Causes**).
3. Make the smallest change supported by the evidence. Sketch boundaries and data shape if the fix spans components. Use a Plan agent for substantial design work or a general-purpose agent for a bounded implementation or review, per **Subagents**, when useful. Remove speculative edits and temporary probes.
4. If there is a cheap regression test, show it failing for the original reason and passing with the fix. Keep each delivery unit green when the repository requires it; a fail-before run supplies evidence without committing a broken build.
5. Replay the original repro on the same surface (**Prove It Works**). Unit tests can cover a branch but cannot substitute for the original scenario. Flag any verification gap. Follow repository delivery rules; use [Opening a PR](opening-a-pr.md) for an authorized PR.

**Reply:** what broke, root cause, fix, and the relevant failing-then-passing repro output.
