# agent-skills

Personal Agent Skills, loaded by pi (as a package) and Claude Code (as a plugin).

- `general/`: skills the model sees and picks on its own.
- `software-engineering/`: `tomato` is the only visible skill. Every other skill here sets
  `disable-model-invocation: true`; tomato reads them from `../<name>/SKILL.md` when a
  trigger names them, and a person can still run them by name.

## pi

Add the folder to `packages` in `~/.pi/agent/settings.json`, then `/reload`:

```json
{ "packages": ["/Users/german/code/agent-skills"] }
```

## Claude Code

```
claude plugin marketplace add ~/code/agent-skills
claude plugin install agent-skills@personal
```

Skills are namespaced: `/agent-skills:tomato`, `/agent-skills:tdd`. Claude Code runs a
copy cached per commit: commit a change, then run
`claude plugin marketplace update personal && claude plugin update agent-skills@personal`
and restart the session.
