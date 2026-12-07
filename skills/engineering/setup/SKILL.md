---
name: setup
description: "Configure this repo for the engineering skills: make AGENTS.md the canonical agent file, set up its issue tracker and PR convention, triage labels, domain docs, and optional task tracker. Run once before first use of the other engineering skills; re-run to update."
disable-model-invocation: true
---

# Setup

Scaffold the per-repo configuration that the engineering skills assume:

- **Agent file**: `AGENTS.md` is canonical, so every agent (not only Claude Code) finds the configuration; `CLAUDE.md` only imports it
- **Issue tracker**: where issues live (GitHub by default; GitLab and local markdown are also supported out of the box), plus the PR convention
- **Triage labels**: the strings used for the five canonical triage roles, created on the tracker when missing
- **Domain docs**: where `GLOSSARY.md` and ADRs live, the docs the project already has, and the consumer rules for reading them
- **Task tracker** (optional): where the project's Tasks live (ClickUp), the map from status roles to real status names, and the rules that link Tasks to Issues

This is a prompt-driven skill, not a deterministic script. Explore, present what you found, confirm with the user, then write. Running it again updates what exists; it never duplicates.

## Process

### 1. Explore

Look at the current repo to understand its starting state. Read whatever exists; don't assume:

- `git remote -v` and `.git/config`: is this a GitHub or GitLab repo? Which one?
- `AGENTS.md` and `CLAUDE.md` at the repo root: does either exist? Does `CLAUDE.md` import `AGENTS.md` (an `@AGENTS.md` line, or a variant such as `@./AGENTS.md`)? Does it have content of its own besides that line? Is there already an `## Agent skills` section in either file?
- `GLOSSARY.md` and `GLOSSARY-MAP.md` at the repo root
- `docs/adr/` and any `src/*/docs/adr/` directories
- Architecture and contract docs the project already has: `ARCHITECTURE.md`, design or architecture notes under `docs/`, and contract files (OpenAPI/Swagger specs, `*.proto`, JSON Schema, GraphQL schemas, AsyncAPI specs). Note each path and a few words on what it covers.
- `docs/agents/`: does this skill's prior output already exist? If so, read it: re-running updates it. Note whether `docs/agents/task-tracker.md` exists.
- Whether ClickUp MCP tools are available in this session (tool names containing `clickup`; if your client loads tools on demand, search for them before concluding they're missing). This decides how Section D fills the task tracker file.
- `.scratch/`: a sign that a local-markdown issue tracker convention is already in use
- On GitHub or GitLab, the labels the tracker already has: `gh label list --limit 200` / `glab label list --per-page 100`. The default page size can hide existing labels.
- Monorepo signals: a `pnpm-workspace.yaml`, a `workspaces` field in `package.json`, or a populated `packages/*` with its own `src/`. These are present only in a genuinely large multi-package repo; their absence means single-context, which is almost every repo.

### 2. Present findings and ask

Summarise what's present and what's missing. Then take the sections in order. One section, one answer, then the next.

Lead each section with the recommended answer so the user can accept it in a word. Give a one-line explainer only when the choice genuinely branches; skip a question entirely when exploration already settled it.

**Section A: Issue tracker.**

> Explainer: The "issue tracker" is where issues live for this repo. Skills like `to-tickets`, `to-spec`, and `code-review` read from and write to it. They need to know whether to call `gh issue create`, write a markdown file under `.scratch/`, or follow some other workflow you describe. Pick the place you actually track work for this repo.

Default posture: these skills were designed for GitHub. If a `git remote` points at GitHub, propose that. If a `git remote` points at GitLab (`gitlab.com` or a self-hosted host), propose GitLab. Otherwise (or if the user prefers), offer:

- **GitHub**: issues live in the repo's GitHub Issues (uses the `gh` CLI)
- **GitLab**: issues live in the repo's GitLab Issues (uses the [`glab`](https://gitlab.com/gitlab-org/cli) CLI)
- **Local markdown**: issues live as files under `.scratch/<feature>/` in this repo (good for solo projects or repos without a remote)
- **Other** (Jira, Linear, etc.): ask the user to describe the workflow in one paragraph; the skill will record it as freeform prose

Record the choice in `docs/agents/issue-tracker.md`. The GitHub and GitLab templates carry a "PRs as a request surface" flag, defaulted **off**. Leave it off and don't raise it: a user who wants external PRs in the triage queue can flip the flag in the file later.

The GitHub and GitLab templates also carry the **pull request convention**, for the `pr` skill to read. Write it as in the template.

**Section B: Triage label vocabulary.** This section always runs: `to-spec` and `to-tickets` apply the `ready-for-agent` role whether or not a `triage` skill is installed. Ask exactly one question:

> Do you want to keep the default triage labels? (recommended: **yes**)

The defaults are the five canonical roles, each label string equal to its name: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. On **yes**, write them as-is. Only if the user says no, usually because their tracker already uses other names (e.g. `bug:triage` for `needs-triage`), collect the overrides so the skills apply existing labels instead of creating duplicates.

If `docs/agents/triage-labels.md` already exists, propose its current mapping instead of the defaults.

**Section C: Domain docs.**

- **Layout.** Default to **single-context** (one `GLOSSARY.md` + `docs/adr/` at the repo root). This fits almost every repo; write it without asking. Offer **multi-context** (a root `GLOSSARY-MAP.md` pointing to per-context `GLOSSARY.md` files) only when exploration found monorepo signals. Then confirm which layout they want.
- **Existing docs.** List the architecture and contract docs exploration found, and ask the user to confirm or trim the list. They go into `docs/agents/domain.md` so agents read them before exploring. Found nothing: skip the question and leave the section out.
- **External glossary.** Ask one question: does this project use the glossary of another repo (e.g. a shared contract or platform repo)? (recommended: **no**). On yes, record the repo and the command to fetch the glossary remotely, since not everyone has the repos cloned side by side. On GitHub: `gh api -H "Accept: application/vnd.github.raw" repos/<owner>/<repo>/contents/<path>/GLOSSARY.md`. On another host, ask the user for the command.

**Section D: Task tracker.** Ask exactly one question:

> Does this project track its Tasks in a task tracker, separate from the issue tracker? If so, which one? (recommended: **no**; **keep the current one** when `docs/agents/task-tracker.md` already exists)

- **No**: skip the rest of this section. Write no file and add no `### Task tracker` sub-block. If `docs/agents/task-tracker.md` already exists, ask before deleting it; never delete it silently.
- **A tool other than ClickUp**: say only ClickUp is supported for now and skip, as for **no**.
- **ClickUp**: build `docs/agents/task-tracker.md` from [task-tracker-clickup.md](./task-tracker-clickup.md). When the file already exists, start from it and keep the user's values; ask only about what changed.

With the ClickUp MCP tools available, discover instead of asking for IDs:

1. List the spaces and their lists (e.g. `clickup_get_workspace_hierarchy`), and record the workspace too. Ask which space and which default list this project uses, and whether its Tasks also live in other lists.
2. Read the statuses of the default list (e.g. `clickup_get_list`, which returns the configured statuses). Propose which real status fills each status role (the table in the template) and let the user correct it. A role with no matching status stays a gap. Repeat for each other list whose statuses differ, as its own table.
3. Read the custom fields of the list and its space (e.g. `clickup_get_custom_fields`), and ask which ones the skills should fill, and when.

Without the MCP tools, fill what the user can tell you in one answer and mark everything else as a gap, with `TODO(setup): <what goes here>` in place of the value. Never invent an ID or a status name.

Either way, ask the user for the two rules the tools can't discover: the Task description format (if they have none, leave it as a gap) and the owner repo for Specs that span repos (recommended: **the repo that owns the contract**; for a single-repo project, write "single repo: this one").

### 3. Confirm and edit

Show the user a draft of:

- What happens to `AGENTS.md` and `CLAUDE.md` (see step 4), including the full migration when `CLAUDE.md` has content of its own
- The `## Agent skills` block
- The contents of `docs/agents/issue-tracker.md`, `docs/agents/triage-labels.md`, and `docs/agents/domain.md`
- The contents of `docs/agents/task-tracker.md`, when Section D chose ClickUp, with its gaps visible
- The labels to create on the tracker (only the missing ones)

Let them edit before writing.

### 4. Write

**The agent file.** `AGENTS.md` is always the file that holds the configuration; `CLAUDE.md` is reduced to the single line `@AGENTS.md`, which makes Claude Code load `AGENTS.md`. Pick the case from what exploration found:

| Starting state | What to do |
| --- | --- |
| Neither file exists | Create `AGENTS.md` with the block, and `CLAUDE.md` with exactly `@AGENTS.md`. Don't ask which to create. |
| `CLAUDE.md` imports `AGENTS.md` | Edit only `AGENTS.md` (create it if missing). Leave the rest of `CLAUDE.md` as is, even if it has other lines; the one exception is an old `## Agent skills` block, below. |
| `CLAUDE.md` has content of its own and doesn't import `AGENTS.md` | Propose migrating that content into `AGENTS.md` (merge after any existing `AGENTS.md` content, keeping its headings), show the result, and write only after the user confirms. Then reduce `CLAUDE.md` to `@AGENTS.md`. If the user declines the migration, add the `@AGENTS.md` line at the top of `CLAUDE.md` and leave the rest of it as is. |
| Only `AGENTS.md` exists | Edit `AGENTS.md`, and create `CLAUDE.md` with exactly `@AGENTS.md`. |

When migrating, flag anything in `CLAUDE.md` that only Claude Code understands, such as `@path` imports of other files: other agents read them as literal text. Propose inlining the imported content or replacing the import with a plain "See `<path>`." line, and let the user pick.

**The block.** Look for an existing `## Agent skills` section in both files. If one exists in `AGENTS.md`, update its contents in place rather than appending a duplicate. If one sits in `CLAUDE.md` (an earlier run of this skill wrote it there), it always moves to `AGENTS.md`, in every case of the table above: show the move with the rest of the draft, then remove it from `CLAUDE.md`, so the block ends up in exactly one file. Don't overwrite user edits to the surrounding sections.

```markdown
## Agent skills

### Issue tracker

[one-line summary of where issues are tracked]. See `docs/agents/issue-tracker.md`.

### Triage labels

[one-line summary of the label vocabulary]. See `docs/agents/triage-labels.md`.

### Domain docs

[one-line summary of layout: "single-context" or "multi-context"]. See `docs/agents/domain.md`.

### Task tracker

[one-line summary: tool, space, and default list]. See `docs/agents/task-tracker.md`.
```

Include the `### Task tracker` sub-block only when `docs/agents/task-tracker.md` is written; remove it if the user dropped the task tracker on this run.

**The labels.** On GitHub or GitLab, create each configured label the tracker lacks (`gh label create` / `glab label create`). Leave the ones that already exist as they are. On a local or other tracker, create nothing: `triage-labels.md` still records the role strings, which the local tracker writes in its `Status:` lines.

**The docs files.** Write them using the seed templates in this skill folder as a starting point. When a file already exists, update it in place: keep the user's edits (overridden label strings, a flipped flag, extra notes) and change only what this run decided.

- [issue-tracker-github.md](./issue-tracker-github.md): GitHub issue tracker
- [issue-tracker-gitlab.md](./issue-tracker-gitlab.md): GitLab issue tracker
- [issue-tracker-local.md](./issue-tracker-local.md): local-markdown issue tracker
- [triage-labels.md](./triage-labels.md): label mapping
- [task-tracker-clickup.md](./task-tracker-clickup.md): ClickUp task tracker (only when Section D chose it)
- [domain.md](./domain.md): domain doc consumer rules, layout, existing docs, and external glossary. Fill "Existing docs" with the list confirmed in Section C, and "External glossary" with the repo and fetch command; drop each section when it has nothing to hold.

For "other" issue trackers, write `docs/agents/issue-tracker.md` from scratch using the user's description.

### 5. Done

Tell the user the setup is complete and which engineering skills will now read from these files. If `task-tracker.md` has gaps, list them so the user can fill them. Mention they can edit `docs/agents/*.md` directly later, and that re-running this skill updates the existing files and block instead of duplicating them.
