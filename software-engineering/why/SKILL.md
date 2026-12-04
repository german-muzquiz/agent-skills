---
name: why
description: "Use for 'why does X work this way', 'why we picked Y', design rationale, regressions, postmortems, or data-backed thresholds. Returns a cited read on decisions and tradeoffs. Use /skill:how for runtime behavior."
disable-model-invocation: true
---

# Why

Use the code to locate the behavior, then follow its history with Git (`log`, `show`, `blame`) and read the relevant PR, issue, or design discussion if accessible. Use read-only forge tooling such as `gh pr view` when available. Cite what the authors wrote and where they wrote it. Mark explanations inferred from code or timing as inferences, and say what the record does not answer.
