### Authoring or modifying a skill

**You own the skill's voice.**

1. Use a skill directory with a `SKILL.md` file. Give it a lowercase, hyphenated `name` and a `description` that says both what it does and when Pi should load it. Use paths relative to the skill directory for bundled files.
2. Keep only instructions that change a decision. Point to types, READMEs, or config instead of restating them. Apply **Encode Lessons in Structure** when a repeated rule could be a check. Link to another skill only if it is available to the intended reader.
3. Check the frontmatter and resolve every path. In a Pi instance where the skill is discoverable, check startup diagnostics and `/skill:<name>`; interactive edits take effect after `/reload`. Try a representative request when routing or structure changed. Report anything you could only validate statically.
4. Follow the repository's delivery process. Use [Opening a PR](opening-a-pr.md) if a PR is requested.

**Reply:** the skill's purpose, key design decisions, and validation notes.
