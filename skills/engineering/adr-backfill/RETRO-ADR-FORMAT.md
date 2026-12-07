# Retroactive ADR Format

A retroactive ADR is a base ADR plus four retroactive fields. The base format lives in the `domain-modeling` skill: load it and read its ADR format. When that skill isn't installed, use the minimal base at the end of this file.

## Retroactive fields

```md
---
status: accepted
date: {YYYY-MM-DD: the date of the commit that introduced the decision}
recorded: {YYYY-MM-DD: today}
---

# {Short title of the decision}

{1-3 sentences: the context, what was decided, and why.}

**Evidência:** {the sources: commit hash, PR or issue number, file path}
```

- **`date`** is when the decision was made. When history doesn't reach the decision (a squashed import, a copied codebase), use the earliest commit where it appears and say so in the evidence.
- **`recorded`** marks the ADR as retroactive: only retroactive ADRs carry it. In a format without frontmatter (adr-tools, MADR), carry the same mark as a line right below the title:

  ```md
  **Registrada em:** {YYYY-MM-DD} (retroativa)
  ```

- **`**Evidência:**`** lists every source the ADR rests on, so a reader can check it.
- **Unknown why.** When neither the evidence nor the user gives the why, end the sentences at what was decided and add this line before the evidence:

  ```md
  **Motivo:** não registrado.
  ```

Write the ADR in Brazilian Portuguese (PT-BR), keeping the headings and labels exactly as given. Code, commands, paths, identifiers, and frontmatter keys and values stay as they are.

## Minimal base

Only when the `domain-modeling` skill isn't installed: the template above is the whole ADR, plus two optional sections, each only when it adds genuine value:

- `## Opções consideradas`: rejected alternatives worth remembering.
- `## Consequências`: non-obvious downstream effects.
