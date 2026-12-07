---
name: adr-backfill
description: "Experimental. Record the architecture decisions an in-progress repo already made as ADRs: dig through code and history, filter the candidates, ask only for the missing whys, write the ADRs."
disable-model-invocation: true
---

# ADR Backfill

Recover the decisions a repo already made and record them as ADRs, so agents working on it stop "fixing" what was deliberate. This is archaeology: the code shows *what* was decided, while the *why* has to be dug out of history or asked. Decisions made from now on belong to the `domain-modeling` skill, which records them as they happen.

**Every why you write traces to evidence you cite or to an answer the user gave.** When neither exists, the ADR says `**Motivo:** não registrado.` A plausible reason with no source is worse than none: agents will read it as fact.

The optional argument is a path or area that limits the dig. Without one, dig through the whole repo.

## 1. Locate

- Read `docs/agents/domain.md` if it exists: it says where ADRs live, multi-context layouts included. Without it, ADRs go in `docs/adr/` at the root.
- Find the ADRs the repo already has: `docs/adr/`, `doc/adr/` (adr-tools), `docs/decisions/` (MADR), or any other directory of numbered decision records. When they exist, their location, numbering and format win.
- Read every existing ADR. A decision they already cover is not a candidate, so running this skill again adds nothing twice.
- Read `docs/agents/issue-tracker.md` if it exists: its PRs and issues become an evidence source. Without it, evidence comes from git and files.

Done when you know where new ADRs go, which format they follow, and which decisions are already recorded.

## 2. Dig

Collect candidate decisions from four sources:

- **Code and manifests**: dependencies, infrastructure (containers, IaC, CI), directory shape, configuration. Look hardest at deliberate deviations from the obvious path: hand-written SQL beside an ORM, a homegrown queue, a layer every similar project has and this one lacks.
- **History**: the commit that introduced each decision (`git log -S`, `git log --follow`, `git blame`), commit messages, reverts and replacements.
- **Tracker**: the PRs and issues that discussed it.
- **Docs**: the README, docs in the repo, comments that explain a choice.

For each candidate, note the decision, its evidence (commit hash, PR or issue number, file), the date of the commit that introduced it, and the why when a source states it.

A decision replaced later in history (Redis swapped for Postgres) is one candidate: the current one. The replaced option goes under `## Opções consideradas` when the reason for the swap is known.

Done when every area in scope has been checked against all four sources.

## 3. Filter

Keep a candidate only when it meets all three criteria in the `domain-modeling` skill's ADR format: load the skill and read it, examples of what qualifies included. When that skill isn't installed, the criteria are: hard to reverse, surprising without context, the result of a real trade-off.

Everything else is discarded, with the criterion it failed.

The value is in a few ADRs someone actually reads. When more than 10 candidates pass, keep only those a newcomer would most likely "fix" by mistake, and tell the user you did. The ones that drop out join the discarded list.

Done when every candidate is either kept or discarded with a criterion, and at most 10 are kept or the user has been told why more remain.

## 4. Review the list

Show the user two lists:

- **Kept**: each candidate with its evidence, and whether the evidence already states the why.
- **Discarded**: each candidate with the criterion it failed.

Ask the user to approve the list or adjust it (rescue a discarded candidate, drop a kept one). Done when the user approves.

## 5. Ask for the missing whys

For the approved candidates whose evidence does not state the why, ask in a single round, in the `grilling` round format: numbered questions, each with a recommended answer. Base each recommendation on the evidence and label it as a guess the user must confirm. When the user doesn't know, the ADR says `**Motivo:** não registrado.`

Skip this step when the evidence states the why for every approved candidate.

Done when every approved candidate has a why from the evidence, a why from the user, or `**Motivo:** não registrado.`

## 6. Write

Write each approved ADR in [RETRO-ADR-FORMAT.md](RETRO-ADR-FORMAT.md), numbered from the highest existing number plus one. When step 1 found another format, write in that format and carry the retroactive fields as [RETRO-ADR-FORMAT.md](RETRO-ADR-FORMAT.md) describes for formats without frontmatter.

Finish with a summary: each file created, with its title. Leave the changes uncommitted for the user to review.
