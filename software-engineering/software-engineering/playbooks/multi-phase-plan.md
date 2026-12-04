### Multi-phase or multi-PR plan

**You own the plan, not the implementation.** The plan is an evidence checklist an owner can run and an operator can audit.

1. When the approach is obvious and fits in one small unit, explain why a phased plan is unnecessary.
2. Settle empirical forks with a disposable [Prototype](prototype.md) when useful. Use a Plan agent per **Subagents** if an independent design pass helps. Ask the operator about product or preference choices that evidence cannot settle.
3. Write the plan file. Open with the outcome, stable unit IDs in delivery order, and a dependency graph showing which units can start from trunk and which need predecessors. Give each unit one change and a checklist: dependencies, files in scope, observable result, and verification (**Sequence Work into Verifiable Units**).
4. For applicable checks, name the behavior test, the live scenario and its pass condition, and the performance metric, probe, baseline to collect before editing, and failure threshold. Mark inapplicable checks with a reason. Identify interaction changes that need the operator's review before merge.
5. Hand back the plan path and stop. Implementation starts on the operator's explicit go.

**Reply:** plan path, units and dependencies, review gates, and what remains unproven.
