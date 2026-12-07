# Glossário

Termos usados pelas skills e pela configuração que elas leem em cada projeto. Semeado a partir do `GLOSSARY.md` do mattpocock/skills.

## Linguagem

**Issue tracker**:
A ferramenta que hospeda as issues de código de um projeto (GitHub Issues, GitLab, uma convenção local em `.scratch/`). `to-spec`, `to-tickets` e `code-review` leem e escrevem nela. Configurado em `docs/agents/issue-tracker.md`.
_Evite_: backlog, backlog manager

**Task tracker**:
A ferramenta de gestão de produto, roadmap e prazos de um projeto (ex.: ClickUp), separada do **Issue tracker**. Opcional: configurado em `docs/agents/task-tracker.md`; sem esse arquivo, as skills ignoram o task tracker.
_Evite_: gerenciador de tarefas, board

**Task**:
Uma unidade de trabalho no **Task tracker**: o "o quê e quando". Uma **Spec** aponta para exatamente uma Task; uma Task de roadmap grande pode ter várias Specs.

**Papel de status**:
Um dos quatro papéis canônicos de status de uma **Task** (`a-fazer`, `em-andamento`, `em-revisao`, `concluido`). As skills falam sempre no papel, nunca no nome real do status; cada papel corresponde a um status real via `docs/agents/task-tracker.md`. Nenhuma skill aplica `concluido`.
_Evite_: status (sozinho, quando o que se quer dizer é o papel)

**Issue**:
Uma unidade rastreada no **Issue tracker**: bug, spec ou ticket.

**Spec**:
A **Issue** produzida pelo `to-spec`: problema, solução, histórias de usuário e decisões de implementação e de teste. É o pai dos **Tickets**.
_Evite_: PRD (nome antigo da mesma coisa)

**Ticket**:
Uma **Issue** filha de uma **Spec**, produzida pelo `to-tickets`: uma fatia vertical, implementável de ponta a ponta e verificável sozinha.
_Evite_: subtask (no **Task tracker**, subtask é outra coisa)

**Triage role**:
Um dos cinco papéis canônicos de triagem (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). Cada papel corresponde a uma label real via `docs/agents/triage-labels.md`.

## Relações

- Um **Issue tracker** guarda muitas **Issues**
- Uma **Spec** tem muitos **Tickets** e aponta para uma **Task**
- Uma **Issue** carrega no máximo um **Triage role** por vez
- Uma **Task** está em um **Papel de status** por vez

## Ambiguidades resolvidas

- "backlog" era usado tanto para a ferramenta quanto para o conjunto de trabalho. Resolvido: a ferramenta é o **Issue tracker** (ou o **Task tracker**); "backlog" não é termo de domínio.
- "ticket" no upstream evitava o termo; aqui **Ticket** é a fatia produzida pelo `to-tickets`, e "subtask" fica reservado ao **Task tracker**.
