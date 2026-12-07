# Task tracker: ClickUp

Product, roadmap and deadlines for this repo live as **Tasks** in ClickUp, separate from the issue tracker (see `issue-tracker.md`). Skills read this file to find the Task that a Spec points to, to move it between status roles, and to create or start Tasks in this project's format.

A `TODO(setup): ...` marker is a gap the user hasn't filled. A skill that needs an ID or a status marked this way treats it as unknown: it prints the manual action for the user instead of guessing. A gap in the description format means the project has none: write a plain description and keep what is already there.

## Location

- **Tool**: ClickUp
- **Workspace**: `<name>` (ID `<workspace-id>`)
- **Space**: `<name>` (ID `<space-id>`)
- **Default list**: `<name>` (ID `<list-id>`). New Tasks go here unless the user names another list.
- **Other lists** (optional): one line each, `<name>` (ID `<list-id>`): <when to use it>.

## Status roles

The skills speak in status roles, never in real status names. This table maps each role to the status string in the default list. Before moving a Task, check which list it is in, and use that list's table when it has one. Status names are case-sensitive.

| Role | Status in our ClickUp | Meaning |
| --- | --- | --- |
| `a-fazer` | `<status>` | Planned, not started |
| `em-andamento` | `<status>` | Someone is working on it |
| `em-revisao` | `<status>` | A PR is open and under review |
| `concluido` | `<status>` | Done: released or delivered |

No skill applies `concluido`: done depends on release and delivery, which is a human decision.

If another list uses different status names, add one table per list under its name.

## Custom fields

Fields the skills fill when creating or starting a Task. Leave the table empty if none matter.

| Field | ID | Type | When to fill |
| --- | --- | --- | --- |
| `<name>` | `<field-id>` | `<type>` | <rule, e.g. "always, on create"> |

## Task description format

Every Task description follows this format. Skills that write a description complete the missing parts and keep what is already there.

```markdown
<the project's description template, e.g. a context section and a done criterion section>
```

## Task ↔ Issue link

- A **Spec** points to exactly one **Task**. A large roadmap Task may have several Specs.
- A small bug is one Task for one Issue, without a Spec.
- The Spec's first line is `ClickUp: <task-url>`, and the Task gets a link back to the Spec. Tickets inherit the link through their Spec, so they don't repeat it.

## Owner repo for cross-repo Specs

<rule that decides which repo hosts the Spec when the work spans repos, e.g. "the repo that owns the contract" or "the repo where most of the change lands". When the rule doesn't settle it, the skill asks the user.>

## Operations

Use the ClickUp MCP tools when they are available (names vary by client; examples below). Without them, print the action for the user to do by hand: the Task URL, and the exact status, field or text to apply.

- **Read a Task**: by ID or URL (e.g. `clickup_get_task`).
- **Move a Task to a role**: set its status to the real name in **Status roles** (e.g. `clickup_update_task` with `status`).
- **Update a description**: write the full description in markdown, keeping the existing content (e.g. `clickup_update_task` with `markdown_description`).
- **Add a link to a Task**: post a comment with the URL (e.g. `clickup_create_task_comment`).
- **Create a Task**: in the default list, with the description format above (e.g. `clickup_create_task`).
