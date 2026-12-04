### Prototype

**You own the design decision.** Build a disposable instrument, then use [Feature](feature.md) for the real implementation.

1. State the decision: layout, density, interaction, timing, or another observable difference. If the decision is settled, skip the prototype.
2. When the design space is open, gather references through the repository's approved research tools and summarize the relevant directions. Skip this when the direction is set.
3. Build in an isolated scratch directory outside production source. Use the lightest local stack that renders the idea or the smallest script that exercises the behavior. Optimize for a quick answer rather than polish or abstractions.
4. Make competing variants cheap to compare (**Exhaust the Design Space**). For visual alternatives, use one labeled switcher so the same state and interaction can be viewed side by side or in quick succession.
5. Verify on the matching surface: drive the interaction and capture screenshots with an available browser or UI tool, or print output and timing from the behavioral probe. Explain any access gaps.
6. Present alternatives, tradeoffs, evidence, and a recommendation. Hand the chosen direction to [Feature](feature.md) for implementation.

**Reply:** decision, variants, evidence, recommendation, and the throwaway artifact's path.
