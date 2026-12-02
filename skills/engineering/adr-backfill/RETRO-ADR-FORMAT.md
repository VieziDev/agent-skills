# Retroactive ADR Format

The base ADR format (from the `domain-modeling` skill) plus the fields only a retroactive ADR carries. Files are named `NNNN-slug.md`, numbered sequentially.

## Template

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

Write the ADR in Brazilian Portuguese (PT-BR), keeping the headings and labels exactly as given. Code, commands, paths, identifiers, and frontmatter keys and values stay as they are.

## Fields

- **`date`** is when the decision was made, not when it was recorded. When history doesn't reach the decision (a squashed import, a copied codebase), use the earliest commit where it appears and say so in the evidence.
- **`recorded`** marks the ADR as retroactive: only retroactive ADRs carry it.
- **`**Evidência:**`** lists every source the ADR rests on, so a reader can check it.
- **Unknown why.** When neither the evidence nor the user gives the why, end the sentences at what was decided and add this line before the evidence:

  ```md
  **Motivo:** não registrado.
  ```

## Optional sections

Only when they add genuine value:

- `## Opções consideradas`: rejected alternatives worth remembering, including an option replaced earlier in history when the reason for the swap is known.
- `## Consequências`: non-obvious downstream effects.
