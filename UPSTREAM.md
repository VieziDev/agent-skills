# Upstream

Origem: [mattpocock/skills](https://github.com/mattpocock/skills), versão **1.3.1** (plugin `mattpocock-skills` do marketplace `claude-plugins-official`), copiada em 2026-12-01. Licença MIT; o aviso original está em `LICENSE`.

Este repo é um **subconjunto curado**, não um fork: só entram as skills que uso, e os caminhos (`skills/<bucket>/<nome>/`) espelham o upstream para facilitar a comparação.

## Como atualizar a partir do upstream

1. Clone ou atualize o upstream num diretório à parte.
2. Para cada skill da tabela abaixo, `diff -ru <upstream>/skills/<bucket>/<nome> skills/<bucket>/<nome>`.
3. Traga à mão o que interessar, preservando as alterações listadas aqui.
4. Atualize a versão de origem no topo deste arquivo.

## Skills incluídas

| Skill | Caminho no upstream | Estado |
| --- | --- | --- |
| grill-with-docs | skills/engineering/grill-with-docs | sem alteração |
| domain-modeling | skills/engineering/domain-modeling | alterada (4) |
| adr-backfill | — | não vem do upstream (experimental) |
| to-spec | skills/engineering/to-spec | alterada (1, 3) |
| to-tickets | skills/engineering/to-tickets | alterada (1, 3) |
| implement | skills/engineering/implement | sem alteração |
| tdd | skills/engineering/tdd | sem alteração |
| codebase-design | skills/engineering/codebase-design | sem alteração |
| pr | skills/engineering/pr | alterada (3) |
| code-review | skills/engineering/code-review | alterada (1) |
| diagnosing-bugs | skills/engineering/diagnosing-bugs | sem alteração |
| setup | skills/engineering/setup-matt-pocock-skills | renomeada e alterada (2, 3) |
| grilling | skills/productivity/grilling | sem alteração |
| grill-me | skills/productivity/grill-me | sem alteração |
| handoff | skills/productivity/handoff | sem alteração |
| writing-for-agents | skills/productivity/writing-for-agents | sem alteração |

Ficaram de fora: ask-matt, triage, wayfinder, improve-codebase-architecture, implement-spec, prototype, research, retro, wizard, teach, to-questionnaire, wait-what e os buckets misc, in-progress e deprecated.

## Alterações

1. **Referência ao setup**: `/setup-matt-pocock-skills` virou "the `setup` skill (`/viezi:setup` in Claude Code)" em to-spec, to-tickets e code-review.
2. **setup**:
   - pasta e `name` renomeados para `setup`; `display_name` em `agents/openai.yaml` virou "Setup";
   - seção "Wayfinding operations" removida dos templates de issue tracker (a skill wayfinder não está incluída);
   - a operação de bloqueio (dependência nativa), que estava dentro dessa seção, foi movida para "Conventions" nos templates do GitHub e do GitLab, porque o `to-tickets` usa;
   - `domain.md`: a menção a `/improve-codebase-architecture` foi removida;
   - **`AGENTS.md` canônico**: a ordem de escolha do arquivo foi invertida. O bloco `## Agent skills` vai sempre para o `AGENTS.md`, e o `CLAUDE.md` fica só com `@AGENTS.md`. Sem nenhum dos dois, a skill cria os dois sem perguntar; com um `CLAUDE.md` que já importa o `AGENTS.md`, só o `AGENTS.md` muda; com um `CLAUDE.md` de conteúdo próprio, ela propõe migrar o conteúdo para o `AGENTS.md`, mostra e só escreve depois da confirmação, apontando o que só o Claude Code entende (imports `@path`). Motivo: uso outros agentes além do Claude Code, e o `AGENTS.md` é o arquivo que todos leem. O título da skill perdeu o "Matt Pocock's Skills";
   - **labels sempre**: a seção de labels de triagem deixou de depender da skill `triage` (que não está no plugin) e roda sempre, porque o `to-spec` e o `to-tickets` aplicam `ready-for-agent` de qualquer jeito. No GitHub e no GitLab, a skill cria só as labels que faltam (listando com página grande, `--limit 200` / `--per-page 100`, para não perder nenhuma na paginação); o `triage-labels.md` e o sub-bloco `### Triage labels` passam a ser escritos sempre;
   - **docs existentes**: a exploração procura docs de arquitetura e de contrato (OpenAPI, `*.proto`, JSON Schema, GraphQL, AsyncAPI), e o `domain.md` ganhou as seções "Existing docs" e "External glossary", esta com o comando para buscar remotamente o glossário de outro repo. Motivo: os agentes leem o que já existe antes de explorar, e nem todo mundo tem os repos clonados lado a lado;
   - **convenção de PR**: os templates do GitHub e do GitLab ganharam a seção de convenção de PR/MR (título em Conventional Commits, corpo com `Closes #<ticket>`), para o `pr` ler de lá (a leitura entra no `pr` num ticket à parte);
   - **task tracker**: nova seção D e novo template `task-tracker-clickup.md`, que não vêm do upstream. O `setup` pergunta se o projeto tem um **Task tracker**; com ClickUp, gera `docs/agents/task-tracker.md` com espaço e lista padrão, o mapa de papéis de status (`a-fazer`, `em-andamento`, `em-revisao`, `concluido`) para os nomes reais, campos customizados, formato da descrição, regra de ligação **Task** ↔ **Issue** e regra de repo dono, e acrescenta o sub-bloco `### Task tracker`. Com o MCP do ClickUp, descobre listas, status e campos por ele; sem MCP, deixa lacunas marcadas com `TODO(setup)`; sem task tracker, não gera nada. Motivo: as skills do fluxo e as de ClickUp leem o projeto desse arquivo, sem dado de workspace embutido;
   - **rodar de novo atualiza**: a skill procura o bloco nos dois arquivos (uma rodada antiga deixava no `CLAUDE.md`, e ele migra), remove-o do `CLAUDE.md` mesmo quando este já importa o `AGENTS.md`, atualiza os arquivos de `docs/agents/` sem perder as edições do usuário e não recria labels.
3. **Saídas em PT-BR** em to-spec, to-tickets, pr e setup: o que essas skills produzem (spec, ticket, corpo de PR) é lido por quem usa o repo em português. As instruções continuam em inglês. Fora dos templates, mudaram só os trechos que citam os rótulos de saída, para baterem com os templates: os subtítulos da seção "Sections" do pr, o texto sobre a porta do pr (que agora cita "de mão única" e "de mão dupla") e os rótulos dos passos 4 e 5 do to-tickets.
   - to-spec: títulos da spec em PT-BR (Problema, Solução, Histórias de usuário, Decisões de implementação, Decisões de teste, Fora do escopo, Notas) e histórias no formato "Como <ator>, quero <funcionalidade>, para que <benefício>";
   - to-tickets: títulos do ticket em PT-BR, na issue e no arquivo local (Pai, O que construir, Critérios de aceite, Bloqueado por), e "Nenhum (pode começar já)" para ticket sem bloqueio; o template do arquivo local ganhou os campos Pai e Critérios de aceite, que o upstream não tem; no arquivo local, o rótulo `Status` ficou como está, porque o valor é uma label de triagem;
   - pr: títulos do corpo em PT-BR (Resumo, Evidência, Risco do merge, com Antes/Depois, Porta e Raio de impacto);
   - setup: nos templates de issue tracker do GitHub e do GitLab, a linha de bloqueio usada quando não há dependência nativa virou `Bloqueado por: #<n>, #<n>`, e no do GitHub a linha usada quando não há sub-issue virou `Parte de #<pai>`, para baterem com o ticket do to-tickets;
   - em to-spec, to-tickets e pr, uma mesma instrução pede o conteúdo em PT-BR, mantendo títulos e rótulos exatamente como no template e código, comandos e caminhos como estão. O setup não ganhou essa instrução: ele só escreve a configuração do repo, não uma saída para leitura.
4. **ADRs em PT-BR** na domain-modeling: no `ADR-FORMAT.md`, as seções opcionais viraram os títulos `## Opções consideradas` e `## Consequências`, e a mesma instrução da alteração 3 pede a ADR em PT-BR. As chaves e os valores do frontmatter ficaram em inglês, por serem metadado; o bullet de Status passou a citar a chave (`status: proposed | accepted | ...`), para deixar isso explícito. O motivo: a skill `adr-backfill`, que não vem do upstream, escreve ADRs no mesmo `docs/adr/`, e sem isso a pasta ficaria com dois idiomas.
