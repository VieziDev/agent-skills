---
name: to-spec
description: "Turn the current conversation into a spec and publish it to the project issue tracker: no interview, just synthesis of what you've already discussed."
disable-model-invocation: true
---

This skill takes the current conversation context and codebase understanding and produces a spec. Do NOT interview the user; just synthesize what you already know.

The issue tracker and triage label vocabulary should have been provided to you. If not, tell the user to run the `setup` skill (`/viezi:setup` in Claude Code).

## Process

1. Explore the repo to understand the current state of the codebase, if you haven't already. Use the project's domain glossary vocabulary throughout the spec, and respect any ADRs in the area you're touching.

2. Sketch out the seams at which you're going to test the feature. Existing seams should be preferred to new ones. Use the highest seam possible. If new seams are needed, propose them at the highest point you can. The fewer seams across the codebase, the better - the ideal number is one.

Check with the user that these seams match their expectations.

3. Write the spec using the template below, then publish it to the project issue tracker. Apply the `ready-for-agent` triage label - no need for additional triage.

Write the spec in Brazilian Portuguese (PT-BR): keep the template's headings and labels exactly as given, and replace the guidance in the template with the spec's content, written in PT-BR. Code, commands, paths and identifiers stay as they are.

<spec-template>

## Problema

The problem that the user is facing, from the user's perspective.

## Solução

The solution to the problem, from the user's perspective.

## Histórias de usuário

A LONG, numbered list of user stories. Each user story should be in the format of:

1. Como <ator>, quero <funcionalidade>, para que <benefício>

<user-story-example>
1. Como cliente do banco no celular, quero ver o saldo das minhas contas, para que eu decida melhor como gastar
</user-story-example>

This list of user stories should be extremely extensive and cover all aspects of the feature.

## Decisões de implementação

A list of implementation decisions that were made. This can include:

- The modules that will be built/modified
- The interfaces of those modules that will be modified
- Technical clarifications from the developer
- Architectural decisions
- Schema changes
- API contracts
- Specific interactions

Do NOT include specific file paths or code snippets. They may end up being outdated very quickly.

Exception: if a prototype produced a snippet that encodes a decision more precisely than prose can (state machine, reducer, schema, type shape), inline it within the relevant decision and note briefly that it came from a prototype. Trim to the decision-rich parts, not a working demo, just the important bits.

## Decisões de teste

A list of testing decisions that were made. Include:

- A description of what makes a good test (only test external behavior, not implementation details)
- Which modules will be tested
- Prior art for the tests (i.e. similar types of tests in the codebase)

## Fora do escopo

A description of the things that are out of scope for this spec.

## Notas

Any further notes about the feature.

</spec-template>
