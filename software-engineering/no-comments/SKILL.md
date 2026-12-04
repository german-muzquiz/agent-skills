---
name: no-comments
description: Review comments and compiler or lint suppressions for redundancy, stale claims, and constraints better expressed in code. Use for /skill:no-comments or a comment cleanup.
disable-model-invocation: true
---

# No comments

Use the named files or diff. Otherwise use the current diff against the confirmed base, including scoped working changes. Preserve behavior and repository rules.

1. Inspect comments, lint suppressions, and TypeScript suppressions. For a broad diff, ask a Pi `Agent` with `subagent_type: "general-purpose"` for a read-only second opinion with file and line references. Ask for claims and evidence, not an edited diff.
2. Remove narration, commented-out code, and claims proven obsolete. Keep license notices, tool directives, public documentation, and explanations of non-obvious constraints. Trace what a warning or suppression protects before changing it. If the reason remains unclear, preserve it and report the gap.
3. When a comment compensates for a confusing API or an unenforced invariant, propose the smallest structural fix, test, or lint rule. Use [Architect](../architect/SKILL.md) for a change in shape. Keep fixes within the authorized scope and preserve the warning until its replacement is verified.
4. Review the final diff and run the appropriate checks, especially when a directive changes. Report what was removed, what was encoded in code, and what still deserves attention.
