---
name: arena
description: Compare independent candidates for the same difficult design or implementation, pick a base, and verify the strongest coherent result. Use for /skill:arena or an explicit request for parallel alternatives.
disable-model-invocation: true
---

# Arena

1. **Frame.** Define one artifact, a shared task brief, and three to six observable success criteria. Keep the judging rubric separate from the candidate briefs. For consequential choices, start with two or three candidates.
2. **Generate.** Use Pi's `Agent` with `subagent_type: "Plan"` for designs or `"general-purpose"` for implementations. Submit independent calls together in a parallel tool batch where available. Run them in the background and continue useful work until Pi notifies you. Give each candidate the same base, brief, and evidence requirements. Use `isolation: "worktree"` for concurrent edits in a Git repository. If the brief needs uncommitted changes, supply an explicit snapshot of just that scope; a fresh worktree does not include them. Give writers separate disposable directories when worktrees are unsuitable. Ask each for its artifact or branch, rationale, and verification. Omit `model` unless the comparison calls for known configured models; set `thinking` independently.
3. **Judge.** Label the outputs without model names. Ask a fresh `general-purpose` agent for a read-only review against the rubric. Use a different configured model family when useful; disclose a shared model or skipped review. Read each candidate yourself and resolve disagreements with evidence. If fewer than two candidates returned usable artifacts, report that the comparison could not run.
4. **Synthesize.** Pick the simplest candidate that meets the criteria. Keep one design, folding in only improvements that fit it. If the outputs disagree on the goal, tighten the brief before trying again.
5. **Verify.** Run the relevant checks on the final artifact. Report the chosen base and why, useful ideas from each alternative, failed or missing candidates, and the evidence for the result. Follow repo rules for writes and delivery.
