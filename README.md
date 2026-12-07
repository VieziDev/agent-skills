# agent-skills

Skills de engenharia para agentes de código, curadas a partir de [mattpocock/skills](https://github.com/mattpocock/skills) e adaptadas ao meu jeito de trabalhar: spec e tickets no GitHub, gestão de produto num task tracker separado (ex.: ClickUp), saídas em PT-BR.

As skills são genéricas. O que é específico de cada projeto (onde ficam as issues, qual task tracker, quais status, quais docs de domínio) fica em `docs/agents/` do próprio projeto, gerado pela skill `setup`.

## Instalação

### Claude Code, num projeto (recomendado para times)

No `.claude/settings.json` do projeto, fixando uma tag:

```json
{
  "extraKnownMarketplaces": {
    "viezi": {
      "source": { "source": "github", "repo": "VieziDev/agent-skills", "ref": "v0.1.0" }
    }
  },
  "enabledPlugins": { "viezi@viezi": true }
}
```

Para subir de versão, troque o `ref` num PR do projeto. A atualização automática de marketplaces de terceiros vem desligada; depois do merge, cada pessoa roda `/plugin marketplace update viezi`.

### Claude Code, só para você

```
/plugin marketplace add VieziDev/agent-skills
/plugin install viezi@viezi
```

### Outros agentes (Codex, Cursor, Gemini CLI...)

```
npx skills add VieziDev/agent-skills
```

Ou, a partir de um clone, `scripts/link-skills.sh` cria symlinks em `~/.claude/skills` e `~/.agents/skills`.

### Configurar um projeto

Depois de instalar, rode a skill `setup` no projeto (`/viezi:setup` no Claude Code). Ela cria `docs/agents/` e o bloco `## Agent skills` no `AGENTS.md`.

## Fluxo

`grilling` / `grill-with-docs` → `to-spec` → `to-tickets` → `implement` (com `tdd`) → `pr` → `code-review`

## Skills

### Invocadas pelo usuário

- [setup](skills/engineering/setup/SKILL.md): configura o projeto para as skills (`AGENTS.md` canônico, issue tracker e convenção de PR, labels de triagem, docs de domínio, task tracker opcional).
- [grill-me](skills/productivity/grill-me/SKILL.md): atalho para `grilling`.
- [grill-with-docs](skills/engineering/grill-with-docs/SKILL.md): entrevista que afia um plano e já registra glossário e ADRs.
- [to-spec](skills/engineering/to-spec/SKILL.md): transforma a conversa numa spec publicada no issue tracker.
- [to-tickets](skills/engineering/to-tickets/SKILL.md): quebra uma spec em tickets verticais com bloqueios explícitos.
- [implement](skills/engineering/implement/SKILL.md): implementa uma spec ou um conjunto de tickets.
- [adr-backfill](skills/engineering/adr-backfill/SKILL.md) **(experimental)**: registra como ADRs as decisões que um repo em andamento já tomou, sem inventar o porquê. Validada até a revisão da lista num repo real; a escrita das ADRs ainda não foi verificada.
- [handoff](skills/productivity/handoff/SKILL.md): compacta a conversa num documento para outro agente continuar.

### Invocadas pelo modelo (ou pelo usuário)

- [grilling](skills/productivity/grilling/SKILL.md): entrevista implacável sobre um plano ou decisão.
- [domain-modeling](skills/engineering/domain-modeling/SKILL.md): constrói e afia o modelo de domínio (glossário, ADRs).
- [tdd](skills/engineering/tdd/SKILL.md): desenvolvimento guiado por testes, red-green-refactor.
- [codebase-design](skills/engineering/codebase-design/SKILL.md): vocabulário para desenhar módulos profundos.
- [pr](skills/engineering/pr/SKILL.md): escreve o corpo de um PR.
- [code-review](skills/engineering/code-review/SKILL.md): revisa mudanças contra padrões e contra a spec.
- [diagnosing-bugs](skills/engineering/diagnosing-bugs/SKILL.md): ciclo de diagnóstico para bugs difíceis e regressões de desempenho.
- [writing-for-agents](skills/productivity/writing-for-agents/SKILL.md): como escrever skills, AGENTS.md e CLAUDE.md.

## Origem e licença

Derivado de [mattpocock/skills](https://github.com/mattpocock/skills) 1.3.1, sob licença MIT (veja `LICENSE`). O que mudou em relação ao upstream está em [UPSTREAM.md](UPSTREAM.md).
