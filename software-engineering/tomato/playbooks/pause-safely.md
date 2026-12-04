### Pause safely

**You own a clean stop.** Pause on an explicit request and leave a checkpoint a fresh session can follow.

1. Stop at a safe boundary. Finish the current atomic step or back out of it. Start nothing new; collect or stop any nested agents and account for their edits.
2. Preserve the work in its current worktree. Commit a local checkpoint only if authorized and consistent with repo rules; otherwise record the dirty state. Pausing needs no PR or push.
3. Write a durable resume note in a user-agreed or repo-scoped location outside tracked source. Record goal, branch and worktree, edits, verification and artifact paths, open decisions, and the first action on resume. Point to an existing decision log rather than duplicating it.

**Reply:** what is on disk, where the resume note lives, tree and commit state, and the first action on resume.
