# agent-skills

Skills de engenharia para agentes de código, curadas a partir de [mattpocock/skills](https://github.com/mattpocock/skills). Este repo é ao mesmo tempo o marketplace e o plugin `viezi` do Claude Code, e uma fonte de skills no padrão Agent Skills para outros agentes (Codex, Cursor, Gemini CLI etc.).

Este repo usa as próprias skills: trabalho novo segue o fluxo descrito em **Fluxo de trabalho** abaixo.

## Regras

- **Nada específico de projeto ou empresa nas skills.** A skill descreve o mecanismo; a configuração de cada projeto (issue tracker, task tracker, status, listas, docs de domínio) fica em `docs/agents/` do repo que consome as skills. Se uma skill precisa de um dado de projeto, ela lê esse arquivo, e se o arquivo não existir ela segue sem ele.
- **Portável entre agentes.** Toda skill segue o padrão Agent Skills (`skills/<bucket>/<nome>/SKILL.md`). Pode usar recurso exclusivo do Claude Code ou um MCP, mas precisa degradar bem sem ele (por exemplo: sem o MCP do ClickUp, imprimir o link e o status que a pessoa deve aplicar à mão).
- **Idioma.** O corpo das skills fica em inglês (facilita comparar com o upstream). Templates de saída que a skill produz (spec, ticket, PR) ficam em PT-BR. Docs do repo, issues, PRs e descrições de commit ficam em PT-BR.
- **Estrutura espelha o upstream.** Os buckets `skills/engineering/` e `skills/productivity/` mantêm os mesmos caminhos do mattpocock/skills, para que a comparação com o upstream seja direta.
- **Toda skill publicada** aparece no array `skills` de `.claude-plugin/plugin.json` e na lista do `README.md`. Depois de mexer em qualquer manifesto, rode `claude plugin validate .` e confira que passa. O aviso de que o `CLAUDE.md` da raiz não é carregado como contexto do plugin é esperado: ele existe para quem desenvolve este repo, não para quem instala o plugin.
- **Toda skill publicada tem uma linha** na tabela "Skills incluídas" do `UPSTREAM.md`, com o estado em relação ao upstream (sem alteração, alterada, ou não vem do upstream). Toda alteração em skill vinda do upstream é descrita na seção de alterações (o que mudou e por quê).
- **Skill invocada só pelo usuário** leva `disable-model-invocation: true` no frontmatter e `policy.allow_implicit_invocation: false` em `agents/openai.yaml`.

## Versão e release

- Commits seguem Conventional Commits: o tipo em inglês (`feat`, `fix`, `docs`, `refactor`, `chore`...), a descrição em PT-BR.
- O release-please mantém um PR de release aberto a cada merge na `main`. Mergear esse PR gera a tag `vX.Y.Z`, a release no GitHub, o `CHANGELOG.md` e atualiza o `version` do `plugin.json`.
- **Nunca edite a versão à mão.** Para forçar uma versão, use o rodapé `Release-As: X.Y.Z` no commit.
- Projetos que consomem o plugin fixam uma tag (`ref`) no `.claude/settings.json` deles. Uma mudança só chega neles quando o projeto sobe o `ref` por PR.

## Desenvolvimento local

- Claude Code: `claude plugin marketplace add ~/Projects/agent-skills` e `claude plugin install viezi@viezi`. Depois de editar uma skill, `/plugin marketplace update viezi`.
- Outros agentes: `scripts/link-skills.sh` cria symlinks das skills em `~/.claude/skills` e `~/.agents/skills`.

## Checagem

O CI (`.github/workflows/check.yml`) roda em todo PR e em todo push na `main`, e quebra quando uma das regras verificáveis abaixo é violada. Idioma, Conventional Commits e as demais regras deste arquivo continuam valendo, mas dependem de revisão. Antes de abrir um PR, rode localmente:

```
python3 -m unittest discover -s tests
python3 scripts/check.py
claude plugin validate .
```

- `scripts/check.py` olha só os arquivos rastreados pelo git e confere:
  - toda skill do `plugin.json` existe, tem `name` igual à pasta, está no README e tem linha no `UPSTREAM.md`;
  - todo `SKILL.md` em `skills/` está no `plugin.json`;
  - as marcações de skill "só usuário" batem entre o `SKILL.md` e o `policy` do `agents/openai.yaml`;
  - os templates de saída de `to-spec`, `to-tickets` e `pr`, os de issue tracker do `setup` e os de ADR da `domain-modeling` e da `adr-backfill`, mantêm os títulos e rótulos em PT-BR (lista em `OUTPUT_TEMPLATES`, no próprio script), para uma atualização vinda do upstream não trazer o inglês de volta;
  - nenhum termo da lista proibida aparece no conteúdo nem nos caminhos dos arquivos.
- A checagem não sabe se uma skill foi alterada em relação ao upstream: manter o estado certo no `UPSTREAM.md` depende de revisão.
- **A lista proibida nunca é versionada**, porque o repo é público e ela traria justamente os nomes a esconder. No CI ela vem do secret `FORBIDDEN_TERMS`; localmente, do arquivo `.forbidden-terms` na raiz (ignorado pelo git). Um termo por linha, `#` para comentário. Sem lista, a checagem de termos é pulada com um aviso, menos no push na `main`, onde lista vazia é erro. Se o `.forbidden-terms` estiver versionado, a checagem também dá erro.
- PRs vindos de fork não recebem secrets, então neles a checagem de termos é pulada; ela roda de novo no push na `main`, depois do merge.
- Ao apontar um termo, a checagem mostra só o arquivo, a linha e a posição do termo na lista. Toda mensagem de erro passa por uma máscara que troca os termos por `***`, para nenhum termo aparecer no log público do CI.

## Fluxo de trabalho

`grilling` / `grill-with-docs` → `to-spec` → `to-tickets` → `implement` (com `tdd`) → `pr` → `code-review`.

## Agent skills

### Issue tracker

Issues no GitHub, em `VieziDev/agent-skills`. Veja `docs/agents/issue-tracker.md`.

### Triage labels

As cinco labels padrão, sem alteração. Veja `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` e `docs/adr/` na raiz. Veja `docs/agents/domain.md`.
