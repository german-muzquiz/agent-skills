### Eval

**You own the experiment design. Plan, blind, run, synthesize.**

1. Define the variant and write three to six observable success criteria for the judge. Keep the rubric and experiment design away from runners.
2. Prepare equivalent, isolated environments for the repository under evaluation, exposing only the assigned variant and context an organic task would have. Use ordinary project names for candidate-visible paths, files, and prompts; omit evaluation cues such as benchmark, rubric, and score. Keep other variants, judges, and scoring materials out of view.
3. Give each runner the same organic user request. State the goal without asking which skills or files were used. If Pi agents are available, follow **Subagents** for implementation runners and an independent review agent. Use separate worktrees for concurrent writes and compare models only when the relevant provider/model IDs are known and configured. Run sequentially when that is enough.
4. Give one judge all comparable outputs in a single pass, labeled anonymously with the rubric and without model or variant names. Use a different configured model family when available and useful; disclose a shared model or self-review. Inspect every output yourself and reconcile disputes with evidence.
5. Verify process claims from artifacts, not self-report. Use only user-provided or explicitly available artifacts scoped to this repository. Read a Pi transcript only when its exact path and repo scope are verified; never scan session directories for matches. Check actual file reads and resulting code; report missing transcripts, unverified process, or any limits to blinding or comparability.

**Reply:** variant, rubric, per-run evidence, judge's verdict, evidence gaps, your synthesis, and whether to promote the variant.
