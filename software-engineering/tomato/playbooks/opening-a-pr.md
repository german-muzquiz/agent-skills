### Opening a PR

Use this when a PR is explicitly authorized and the repository uses PRs. Otherwise hand back the verified diff and a draft title and body.

1. Follow the repository's branch and commit rules. Keep unrelated work out; isolate concurrent edits in separate worktrees. Review the diff for dead code, redundant abstractions, and unnecessary comments. Run the repository's required checks.
2. Title: `type(scope): subject`. Name a real symbol when it carries the change. Keep the body under 40 lines with these `##` headings in order, dropping empty ones: Why, What changed, Scope, Tradeoffs, Blast Radius, Verification. Cover rejected alternatives reviewers would ask about and link to evidence.
3. For stacks, verify each PR's base branch. With authorization to push and open the PR, use the repository's configured forge tool. On GitHub, `gh pr create` without `--draft` opens it ready for review. Report the link, base, and verification. Opening a PR does not start babysitting or authorize merging.
