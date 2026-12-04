---
name: show-me-your-work
description: Keep a local decision log with evidence and verification for a multi-step task or handoff. Use for /skill:show-me-your-work or when the user asks for an audit trail.
disable-model-invocation: true
---

# Show me your work

Keep one append-only TSV for decisions that matter: choices between options, verified milestones, pivots, reverts, and blockers. A row records the UTC timestamp, phase, decision, reason, evidence pointer, and result. Use plain words. Point to a file, commit, or other artifact that supports the claim.

Start from the [template](references/decision-log-template.tsv), or run the [Bash helper](scripts/log.sh) using its absolute path:

```sh
bash /path/to/show-me-your-work/scripts/log.sh decisions.tsv phase decision reason evidence result
```

The helper adds a header on first use, keeps cells single-line, and escapes formula-leading cells. Keep the log outside tracked source unless the user requests it as a deliverable. Assign one writer so evidence and decisions stay in order. When taking over an existing log, append a `start` row identifying the handoff and the range you inherited.

Before handing off, spot-check decisions against actual commands and artifacts. Use only conversation evidence you can already see or a transcript at a verified, repo-scoped path; do not scan session directories. Correct errors by appending a row that names the earlier entry. For a substantial trail, a Pi `Agent` can independently check the log and the scoped artifacts. Report the path, open decisions, and any evidence gaps.
