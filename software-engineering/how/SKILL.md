---
name: how
description: "Use for \"how does X work\", code walkthroughs before changing something, and placement / ownership / layering questions (\"where should this live\", \"which package owns this\", \"is this the right layer\"). Explains subsystem architecture, runtime flow, onboarding mental models. Use /skill:why for motivation."
disable-model-invocation: true
---

# How

Explore the codebase to answer "how does X work?" questions.

If the scope is ambiguous, state your interpretation and explore. The user can redirect.

## 1. Explain

Trace a representative path from its entry point through its dependencies, data, and result. For a substantial subsystem, optionally ask Pi's `Agent` with `subagent_type: "general-purpose"` for a read-only investigation. Give it the user's question and this brief:

> You are writing an architectural explanation for a senior engineer. Explore the codebase and write an explanation that a senior engineer unfamiliar with this area could read and walk away with a solid mental model. They should understand the architecture well enough to start working in it confidently. Do not modify files. Cite source locations for the entry point, ownership boundaries, and runtime flow.

## 2. Present

Verify the relevant references and tell the story in execution order. Explain who owns the behavior and where a change belongs. Mark uncertain branches as such.
