# Linear workflows

`$LINEAR` denotes the absolute path to the skill's `scripts/linear.py`.
Values such as `TEAM_UUID` and `ISSUE_UUID` below are placeholders: resolve them
from query results. Load `schema TYPE` for uncertain input/selection fields.

## Find the workspace, team, person, and states

```bash
python3 "$LINEAR" whoami
python3 "$LINEAR" query teams --all --select 'nodes { id key name }'
python3 "$LINEAR" query users --args '{"filter":{"email":{"eq":"person@example.com"}}}' \
  --select 'nodes { id name email active } pageInfo { hasNextPage endCursor }'
python3 "$LINEAR" query workflowStates --all \
  --args '{"filter":{"team":{"key":{"eq":"ENG"}}}}' \
  --select 'nodes { id name type position }'
python3 "$LINEAR" query issueLabels --all \
  --args '{"filter":{"team":{"key":{"eq":"ENG"}}}}' \
  --select 'nodes { id name color }'
```

Workspace-wide labels may have no team: query those separately when needed.
Do not substitute English status names across teams. If several states represent
completion, ask which one the user intends.

## Read/search issues and their discussion

```bash
python3 "$LINEAR" query issue --args '{"id":"ENG-123"}' \
  --select 'id identifier title description url priority updatedAt team { id key } state { id name type } assignee { id name } project { id name }'

# Structured search: team + assignee + status type.
python3 "$LINEAR" query issues --all \
  --args '{"filter":{"team":{"key":{"eq":"ENG"}},"assignee":{"isMe":{"eq":true}},"state":{"type":{"eq":"started"}}}}' \
  --select 'nodes { id identifier title url state { name } }'

# Text search: inspect the live search field before choosing filters/arguments.
python3 "$LINEAR" schema Query --match searchIssues
python3 "$LINEAR" query searchIssues --args '{"term":"login timeout","first":25}' \
  --select 'nodes { id identifier title url } pageInfo { hasNextPage endCursor }'

# Get comments separately; include replies and quoted text when investigating.
python3 "$LINEAR" query comments --all \
  --args '{"filter":{"issue":{"id":{"eq":"ISSUE_UUID"}}}}' \
  --select 'nodes { id body quotedText createdAt resolvedAt user { id name } parent { id } }'
```

Archived records are often excluded by default. Pass `includeArchived: true` when
the selected root field supports it and the task includes archived work.

For nested connections (e.g. `issue.labels` or `project.documents`), add their
`first`, `after` and `pageInfo` explicitly. Prefer a filtered root connection for
`--all`. A single page with two matches can still be an incomplete list.

## Create, assign, update, and relate issues

Search first. Confirm the team and any supplied owner/project/status. Write this
JSON to a private temporary file, using actual IDs:

```json
{"input":{"teamId":"TEAM_UUID","title":"Fix login timeout","assigneeId":"USER_UUID","priority":2}}
```

```bash
python3 "$LINEAR" mutate issueCreate --args-file /private/path/create.json \
  --text input.description /private/path/description.md \
  --select 'success issue { id identifier title url }' --write

python3 "$LINEAR" mutate issueUpdate \
  --args '{"id":"ENG-123","input":{"stateId":"STATE_UUID"}}' \
  --select 'success issue { id identifier url state { name } }' --write

# Clear assignment, preserving other values.
python3 "$LINEAR" mutate issueUpdate \
  --args '{"id":"ENG-123","input":{"assigneeId":null}}' \
  --select 'success issue { id identifier url }' --write

# Incremental label edit; unrelated labels survive.
python3 "$LINEAR" mutate issueUpdate \
  --args '{"id":"ENG-123","input":{"addedLabelIds":["LABEL_UUID"],"removedLabelIds":["OLD_LABEL_UUID"]}}' \
  --select 'success issue { id identifier url }' --write
```

Priority values: 0 = none, 1 = urgent, 2 = high, 3 = normal, 4 = low.
For due dates use `YYYY-MM-DD`. Use `parentId` for sub-issues; `projectId`,
`projectMilestoneId`, `cycleId`, and `delegateId` are distinct associations.
Inspect `IssueUpdateInput`/`IssueCreateInput` for supported fields.

For blocking/related/duplicate relationships, inspect `issueRelationCreate` and
`IssueRelationCreateInput`; discover the relation enum and verify its direction.
A `labelIds` array replaces all labels; prefer `addedLabelIds`/`removedLabelIds`.
Read back the result and include its URL in the response.

## Comments

```bash
python3 "$LINEAR" mutate commentCreate --args '{"input":{"issueId":"ISSUE_UUID"}}' \
  --text input.body /private/path/comment.md \
  --select 'success comment { id body url }' --write
python3 "$LINEAR" mutate commentUpdate --args '{"id":"COMMENT_UUID","input":{}}' \
  --text input.body /private/path/edited-comment.md \
  --select 'success comment { id body url }' --write
```

For replies, add `parentId` to the create input. For project or initiative
comments, use `projectId` or `initiativeId` in place of `issueId`.
Document comments use `documentContentId`: inspect `Document` and fetch its
content ID; it differs from the document ID. For resolving/reopening threads,
inspect `commentResolve`/`commentUnresolve` and use the top-level comment ID.

## Projects, milestones, and documents

```bash
python3 "$LINEAR" query projects --all \
  --args '{"filter":{"name":{"eq":"API v2"}}}' \
  --select 'nodes { id name url description }'
python3 "$LINEAR" mutate projectCreate \
  --args '{"input":{"name":"API v2","teamIds":["TEAM_UUID"]}}' \
  --text input.content /private/path/overview.md \
  --select 'success project { id name url }' --write

python3 "$LINEAR" query projectMilestones --all \
  --args '{"filter":{"project":{"id":{"eq":"PROJECT_UUID"}}}}' \
  --select 'nodes { id name targetDate }'
python3 "$LINEAR" mutate projectMilestoneCreate \
  --args '{"input":{"projectId":"PROJECT_UUID","name":"Beta","targetDate":"2027-03-31"}}' \
  --select 'success projectMilestone { id name }' --write

python3 "$LINEAR" query document --args '{"id":"DOCUMENT_UUID"}' \
  --select 'id title content url updatedAt'
python3 "$LINEAR" mutate documentCreate \
  --args '{"input":{"title":"Implementation plan","projectId":"PROJECT_UUID"}}' \
  --text input.content /private/path/plan.md \
  --select 'success document { id title url }' --write
python3 "$LINEAR" mutate documentUpdate \
  --args '{"id":"DOCUMENT_UUID","input":{}}' \
  --text input.content /private/path/revised-plan.md \
  --select 'success document { id title url }' --write
```

`Project.description` is the short summary; `Project.content` is the longer
Markdown overview. Documents attach to exactly one of project, issue, initiative,
team, cycle, or release; inspect `DocumentCreateInput` for the target ID fields.

For partial edits, fetch fresh content, perform an exact unique text replacement
locally, re-read to check `updatedAt`/content before writing, and submit only the
changed field. This is best-effort concurrency protection, not an atomic patch.
Check for active inline comments before replacing content: replacement can detach
anchors. Ask for review if preservation is uncertain. The Python helper does not
automatically apply templates, merge content, or guard comment anchors.

## Files and screenshots

```bash
python3 "$LINEAR" upload /private/path/screenshot.png --write
```

This performs Linear's `fileUpload` mutation and the signed storage PUT. Files
remain private; there is no public-upload switch. The result includes `assetUrl`,
Markdown, and `attached: false`. Uploading alone does not link the file anywhere.

- Inline image: insert the returned Markdown in a comment or description, then
  create/update it. Do not inline base64.
- Sidebar attachment: call `attachmentCreate` with an input containing `issueId`,
  `title`, and the returned `assetUrl` as `url`.
- External link attachment: `attachmentCreate` also accepts an external URL;
  ensure the user actually requested sharing that URL with Linear.

```bash
python3 "$LINEAR" mutate attachmentCreate \
  --args '{"input":{"issueId":"ISSUE_UUID","title":"Screenshot","url":"ASSET_URL"}}' \
  --select 'success attachment { id title url }' --write
python3 "$LINEAR" download 'https://uploads.linear.app/WORKSPACE/ASSET' \
  --output /private/path/linear-screenshot.png
```

Use the agent's image/file reader on the downloaded path. Downloads are limited
to `uploads.linear.app`, never overwrite files, and never follow redirects with
credentials. External/signed-storage URLs require an unauthenticated download
with an appropriate tool; never forward the Linear token. Signed URLs expire:
fetch the containing record again when one expires. Treat them as private.

## Markdown and cleanup

Create long Markdown with the agent's file-writing tool, then pass `--text`.
Use actual newlines. API mentions use the plain Linear resource/profile URL;
`@displayName` alone is not a reliable API mention. Include extensive implementation
notes in a collapsible section when appropriate:

```markdown
+++ Agent notes

Implementation details, reproduction steps, or investigation logs.

+++
```

Use uniquely named private temporary directories for arguments, downloaded files,
and Markdown. Remove sensitive temporary artifacts after the task. Never commit
workspace exports or credentials to a repository.
