#!/usr/bin/env python3
"""Checagem das regras do repo (veja a seção "Checagem" do AGENTS.md).

Uso: scripts/check.py [raiz-do-repo]

Só os arquivos rastreados pelo git são verificados. A lista de termos proibidos
vem da variável FORBIDDEN_TERMS ou do arquivo local .forbidden-terms (um termo
por linha, # para comentário); ela nunca é versionada.
"""
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

TERMS_FILE = ".forbidden-terms"
UPSTREAM_SECTION = "## Skills incluídas"
MASK = "***"

# Trechos que os templates de saída precisam manter em PT-BR (alteração 3 do
# UPSTREAM.md). Uma atualização vinda do upstream que traga de volta o texto em
# inglês quebra aqui. Arquivo que não existe é ignorado.
OUTPUT_TEMPLATES = {
    "skills/engineering/to-spec/SKILL.md": [
        "## Problema", "## Solução", "## Histórias de usuário",
        "Como <ator>, quero <funcionalidade>, para que <benefício>",
        "## Decisões de implementação", "## Decisões de teste", "## Fora do escopo", "## Notas",
    ],
    "skills/engineering/to-tickets/SKILL.md": [
        "**Pai:**", "**O que construir:**", "**Bloqueado por:**", "**Critérios de aceite:**",
        "## Pai", "## O que construir", "## Critérios de aceite", "## Bloqueado por",
    ],
    "skills/engineering/pr/SKILL.md": [
        "## Resumo", "## Evidência", "**Antes:**", "**Depois:**",
        "## Risco do merge", "**Porta:**", "**Raio de impacto:**",
    ],
    "skills/engineering/domain-modeling/ADR-FORMAT.md": ["## Opções consideradas", "## Consequências"],
    "skills/engineering/adr-backfill/RETRO-ADR-FORMAT.md": [
        "## Opções consideradas", "## Consequências", "**Evidência:**", "**Motivo:** não registrado",
        "**Registrada em:**",
    ],
    "skills/engineering/setup/issue-tracker-github.md": ["Bloqueado por: #<n>, #<n>", "Parte de #<pai>"],
    "skills/engineering/setup/issue-tracker-gitlab.md": ["Bloqueado por: #<n>, #<n>"],
}


@dataclass
class Skill:
    path: str                  # caminho relativo à raiz, ex.: skills/engineering/tdd
    exists: bool
    frontmatter: dict[str, str]
    implicit_invocation_blocked: bool

    @property
    def folder(self) -> str:
        return Path(self.path).name

    @property
    def user_only(self) -> bool:
        return self.frontmatter.get("disable-model-invocation") == "true"


def clean_value(value: str) -> str:
    """Tira comentário no fim da linha e aspas simples ou duplas."""
    value = re.sub(r"\s+#.*$", "", value).strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
        value = value[1:-1]
    return value


def read_frontmatter(skill_md: Path) -> dict[str, str]:
    lines = skill_md.read_text().splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    fields = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        key, sep, value = line.partition(":")
        if sep and not line.startswith((" ", "\t")):
            fields[key.strip()] = clean_value(value)
    return fields


def read_implicit_invocation_blocked(openai_yaml: Path) -> bool:
    """True quando policy.allow_implicit_invocation é false."""
    if not openai_yaml.is_file():
        return False
    in_policy = False
    for line in openai_yaml.read_text().splitlines():
        if line and not line.startswith((" ", "\t")):
            in_policy = line.split(":")[0].strip() == "policy"
            continue
        key, sep, value = line.strip().partition(":")
        if in_policy and sep and key == "allow_implicit_invocation":
            return clean_value(value) == "false"
    return False


def load_skill(root: Path, path: str) -> Skill:
    skill_md = root / path / "SKILL.md"
    if not skill_md.is_file():
        return Skill(path, False, {}, False)
    return Skill(path, True, read_frontmatter(skill_md),
                 read_implicit_invocation_blocked(root / path / "agents" / "openai.yaml"))


def manifest_paths(root: Path) -> list[str]:
    manifest = json.loads((root / ".claude-plugin" / "plugin.json").read_text())
    return [p.removeprefix("./").rstrip("/") for p in manifest.get("skills", [])]


def tracked_files(root: Path) -> list[str]:
    out = subprocess.run(["git", "-C", str(root), "ls-files", "-z"],
                         capture_output=True, text=True, check=True).stdout
    return [f for f in out.split("\0") if f]


def check_manifest(skills: list[Skill], files: list[str]) -> list[str]:
    errors = []
    for skill in skills:
        if not skill.exists:
            errors.append(f"{skill.path}: listada no plugin.json, mas {skill.path}/SKILL.md não existe")
        elif skill.frontmatter.get("name") != skill.folder:
            errors.append(f"{skill.path}: name '{skill.frontmatter.get('name')}' "
                          f"diferente do nome da pasta '{skill.folder}'")
    listed = {skill.path for skill in skills}
    for f in files:
        if f.startswith("skills/") and f.endswith("/SKILL.md") and f[:-len("/SKILL.md")] not in listed:
            errors.append(f"{f[:-len('/SKILL.md')]}: skill fora do plugin.json")
    return errors


def check_readme(root: Path, skills: list[Skill]) -> list[str]:
    readme = (root / "README.md").read_text()
    return [f"{skill.path}: skill fora do README (falta o link para {skill.path}/SKILL.md)"
            for skill in skills if f"{skill.path}/SKILL.md" not in readme]


def check_user_only(skills: list[Skill]) -> list[str]:
    errors = []
    for skill in skills:
        if not skill.exists:
            continue
        if skill.user_only and not skill.implicit_invocation_blocked:
            errors.append(f"{skill.path}: só usuário (disable-model-invocation: true), mas falta "
                          "'policy.allow_implicit_invocation: false' em agents/openai.yaml")
        if skill.implicit_invocation_blocked and not skill.user_only:
            errors.append(f"{skill.path}: agents/openai.yaml bloqueia invocação implícita, mas falta "
                          "'disable-model-invocation: true' no SKILL.md")
    return errors


def upstream_rows(root: Path) -> set[str]:
    """Primeira célula de cada linha da tabela em "## Skills incluídas"."""
    upstream = root / "UPSTREAM.md"
    if not upstream.is_file():
        return set()
    rows, in_section = set(), False
    for line in upstream.read_text().splitlines():
        if line.startswith("## "):
            in_section = line.strip() == UPSTREAM_SECTION
        elif in_section and line.lstrip().startswith("|"):
            rows.add(line.strip().strip("|").split("|")[0].strip())
    return rows


def check_upstream(root: Path, skills: list[Skill]) -> list[str]:
    rows = upstream_rows(root)
    return [f"{skill.path}: skill sem linha na tabela '{UPSTREAM_SECTION}' do UPSTREAM.md"
            for skill in skills if skill.folder not in rows]


def check_output_templates(root: Path, files: list[str]) -> list[str]:
    errors = []
    for path, required in OUTPUT_TEMPLATES.items():
        if path not in files:
            continue
        text = (root / path).read_text(encoding="utf-8")
        errors += [f"{path}: template de saída sem '{s}' (as saídas ficam em PT-BR)"
                   for s in required if s not in text]
    return errors


def forbidden_terms(root: Path) -> list[str]:
    text = os.environ.get("FORBIDDEN_TERMS") or None
    if text is None and (root / TERMS_FILE).is_file():
        text = (root / TERMS_FILE).read_text()
    if text is None:
        return []
    return [line.strip().lower() for line in text.splitlines()
            if line.strip() and not line.strip().startswith("#")]


def mask(text: str, terms: list[str]) -> str:
    # Do mais longo para o mais curto: um termo contido em outro não pode
    # mascarar só parte do maior e deixar o resto à mostra.
    for term in sorted(terms, key=len, reverse=True):
        text = re.sub(re.escape(term), MASK, text, flags=re.IGNORECASE)
    return text


def check_forbidden(root: Path, files: list[str], terms: list[str]) -> list[str]:
    """Aponta caminho e linha sem nunca imprimir o termo."""
    errors = []
    for rel in files:
        shown = mask(rel, terms)
        for i, term in enumerate(terms, 1):
            if term in rel.lower():
                errors.append(f"{shown}: termo proibido no caminho (item {i} da lista)")
        try:
            lines = (root / rel).read_text().splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        for n, line in enumerate(lines, 1):
            lowered = line.lower()
            for i, term in enumerate(terms, 1):
                if term in lowered:
                    errors.append(f"{shown}:{n}: termo proibido (item {i} da lista)")
    return errors


def main(argv: list[str]) -> int:
    root = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent.parent
    files = tracked_files(root)
    errors = []
    if TERMS_FILE in files:
        errors.append(f"{TERMS_FILE} está versionado; a lista de termos proibidos nunca entra no git")
        files = [f for f in files if f != TERMS_FILE]
    skills = [load_skill(root, path) for path in manifest_paths(root)]
    terms = forbidden_terms(root)
    if not terms and os.environ.get("GITHUB_EVENT_NAME") == "push":
        # No push na main a checagem de termos é a rede de segurança dos PRs de
        # fork, que rodam sem o secret: sem lista ali, ninguém ficaria sabendo.
        errors.append("lista de termos proibidos vazia no push; confira o secret FORBIDDEN_TERMS")
    elif not terms:
        print(f"aviso: lista de termos proibidos vazia; defina FORBIDDEN_TERMS ou crie {TERMS_FILE}. "
              "A checagem de termos foi pulada.")
    errors += (check_manifest(skills, files) + check_readme(root, skills)
               + check_user_only(skills) + check_upstream(root, skills)
               + check_output_templates(root, files)
               + check_forbidden(root, files, terms))
    # Toda mensagem passa pela máscara: caminhos e nomes de skill também podem
    # trazer um termo, e o log do CI é público.
    for error in errors:
        print(f"erro: {mask(error, terms)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
