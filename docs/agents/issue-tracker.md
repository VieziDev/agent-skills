# Issue tracker: GitHub

As issues e specs deste repo ficam nas GitHub Issues de `VieziDev/agent-skills`. Use o `gh` para todas as operações; ele infere o repo pelo `git remote`.

## Operações

- **Criar issue**: `gh issue create --title "..." --body "..."`. Use heredoc para corpo com várias linhas.
- **Ler issue**: `gh issue view <n> --json number,title,body,labels,comments`.
- **Listar issues**: `gh issue list --state open --json number,title,body,labels,comments` com os filtros `--label` e `--state` adequados.
- **Sub-issue**: `gh issue create --parent <pai> ...`, ou `gh issue edit <pai> --add-sub-issue <filho>` depois.
- **Bloqueio**: dependência nativa do GitHub: `gh api --method POST repos/VieziDev/agent-skills/issues/<filho>/dependencies/blocked_by -F issue_id=<id-do-bloqueador>`, onde o id é o **database id** (`gh api repos/VieziDev/agent-skills/issues/<n> --jq .id`). Sem dependências disponíveis, use a linha `Bloqueado por: #<n>, #<n>` no topo do corpo.
- **Comentar**: `gh issue comment <n> --body "..."`.
- **Labels**: `gh issue edit <n> --add-label "..."` / `--remove-label "..."`.
- **Fechar**: `gh issue close <n> --comment "..."`.

## PRs como superfície de pedidos

**PRs as a request surface: no.**

## Convenção de PR

- Título em Conventional Commits: tipo em inglês, descrição em PT-BR (ex.: `feat(to-spec): template de saída em PT-BR`). O título vira o commit de squash e alimenta o release-please.
- O corpo fecha o ticket com `Closes #<n>`.

## Quando uma skill diz "publicar no issue tracker"

Crie uma issue no GitHub.

## Quando uma skill diz "buscar o ticket"

Leia a issue como em **Ler issue**.
