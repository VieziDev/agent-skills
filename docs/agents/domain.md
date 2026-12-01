# Docs de domínio

Como as skills de engenharia devem consumir a documentação de domínio deste repo ao explorar o código.

## Antes de explorar, leia

- **`GLOSSARY.md`** na raiz.
- **`docs/adr/`**: as ADRs que tocam a área em que você vai trabalhar.
- **`UPSTREAM.md`**: antes de alterar uma skill, para saber o que já diverge do mattpocock/skills.

Se algum desses arquivos não existir, siga em silêncio. O `GLOSSARY.md` e as ADRs são criados sob demanda pela skill `domain-modeling` (via `grill-with-docs`), quando um termo ou uma decisão é de fato resolvido.

## Layout

Single-context: um `GLOSSARY.md` e um `docs/adr/` na raiz.

## Use o vocabulário do glossário

Quando sua saída nomear um conceito do domínio (título de issue, proposta, nome de teste), use o termo como está no `GLOSSARY.md`. Não troque por sinônimos que o glossário evita. Se o conceito não está no glossário, ou você está inventando linguagem que o projeto não usa (reconsidere), ou há uma lacuna real (anote para o `domain-modeling`).

## Conflito com ADR

Se sua saída contradiz uma ADR existente, diga explicitamente em vez de passar por cima:

> _Contradiz a ADR-0003 (...), mas vale reabrir porque..._
