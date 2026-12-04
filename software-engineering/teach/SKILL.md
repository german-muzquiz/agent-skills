---
name: teach
description: Explain a subsystem or change plainly by combining how it works with the evidence for why it was designed that way. Use for /skill:teach or a request to teach a topic.
disable-model-invocation: true
---

# Teach

1. Infer what the reader wants to understand from the conversation: what they will change, debug, review, or learn. Focus on the part that serves their goal.
2. Read [How](../how/SKILL.md) for the runtime path and [Why](../why/SKILL.md) for design evidence. Follow the relevant method directly for a small question. For independent research on a larger question, give each Pi agent the specific question and the absolute path to the corresponding skill. Treat the two results separately until you can connect them without turning an inference into a fact.
3. Start with a plain definition, then walk one concrete example from input to result. Explain the problem each component solves, when the design matters, and the edge cases the reader needs. Use one name per concept.
4. Add a concise diagram or an existing screenshot when it is clearer than prose. For a complex flow, build up the diagram in small steps instead of presenting a wall of boxes. Use text when graphics are unavailable.
5. Polish with [Unslop](../../general/unslop/SKILL.md). Keep evidence and uncertainty intact. Return the explanation itself, at the depth the reader asked for.
