#!/usr/bin/env python3
"""Checagem das regras do repo. Uso: scripts/check.py [raiz-do-repo]"""
import json
import os
import sys
from pathlib import Path


def plugin_skills(root: Path) -> list[str]:
    manifest = json.loads((root / ".claude-plugin" / "plugin.json").read_text())
    return [s.removeprefix("./").rstrip("/") for s in manifest.get("skills", [])]


def check_readme(root: Path, skills: list[str]) -> list[str]:
    readme = (root / "README.md").read_text()
    return [f"{s}: skill fora do README (falta o link para {s}/SKILL.md)"
            for s in skills if f"{s}/SKILL.md" not in readme]


def frontmatter(skill_md: Path) -> dict[str, str]:
    lines = skill_md.read_text().splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    fields = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        key, sep, value = line.partition(":")
        if sep and not line.startswith((" ", "\t")):
            fields[key.strip()] = value.strip().strip('"')
    return fields


def check_skill_dirs(root: Path, skills: list[str]) -> list[str]:
    errors = []
    for s in skills:
        skill_md = root / s / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"{s}: listada no plugin.json, mas {s}/SKILL.md não existe")
            continue
        name = frontmatter(skill_md).get("name")
        folder = Path(s).name
        if name != folder:
            errors.append(f"{s}: name '{name}' diferente do nome da pasta '{folder}'")
    return errors


def implicit_invocation_blocked(skill_dir: Path) -> bool:
    yaml = skill_dir / "agents" / "openai.yaml"
    if not yaml.is_file():
        return False
    return any(line.strip().replace(" ", "") == "allow_implicit_invocation:false"
               for line in yaml.read_text().splitlines())


def check_user_only(root: Path, skills: list[str]) -> list[str]:
    errors = []
    for s in skills:
        skill_md = root / s / "SKILL.md"
        if not skill_md.is_file():
            continue
        user_only = frontmatter(skill_md).get("disable-model-invocation") == "true"
        blocked = implicit_invocation_blocked(root / s)
        if user_only and not blocked:
            errors.append(f"{s}: só usuário (disable-model-invocation: true), mas falta "
                          "'allow_implicit_invocation: false' em agents/openai.yaml")
        if blocked and not user_only:
            errors.append(f"{s}: agents/openai.yaml bloqueia invocação implícita, mas falta "
                          "'disable-model-invocation: true' no SKILL.md")
    return errors


def check_upstream(root: Path, skills: list[str]) -> list[str]:
    upstream = root / "UPSTREAM.md"
    rows = set()
    if upstream.is_file():
        for line in upstream.read_text().splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if line.lstrip().startswith("|") and cells:
                rows.add(cells[0])
    return [f"{s}: skill sem linha na tabela do UPSTREAM.md"
            for s in skills if Path(s).name not in rows]


TERMS_FILE = ".forbidden-terms"
SKIP_DIRS = {".git", "node_modules"}


def forbidden_terms(root: Path) -> list[str]:
    raw = os.environ.get("FORBIDDEN_TERMS") or None
    if raw is None and (root / TERMS_FILE).is_file():
        raw = (root / TERMS_FILE).read_text()
    if raw is None:
        return []
    terms = []
    for line in raw.replace(",", "\n").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            terms.append(line.lower())
    return terms


def repo_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for f in filenames:
            path = Path(dirpath) / f
            if path.relative_to(root).as_posix() != TERMS_FILE:
                yield path


def check_forbidden(root: Path, terms: list[str]) -> list[str]:
    errors = []
    for path in sorted(repo_files(root)):
        try:
            lines = path.read_text().splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        rel = path.relative_to(root).as_posix()
        for n, line in enumerate(lines, 1):
            low = line.lower()
            for i, term in enumerate(terms, 1):
                if term in low:
                    errors.append(f"{rel}:{n}: termo proibido (item {i} da lista)")
    return errors


def main(argv: list[str]) -> int:
    root = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent.parent
    skills = plugin_skills(root)
    terms = forbidden_terms(root)
    if not terms:
        print(f"aviso: lista de termos proibidos vazia; defina FORBIDDEN_TERMS ou crie {TERMS_FILE}. "
              "A checagem de termos foi pulada.")
    errors = (check_skill_dirs(root, skills) + check_readme(root, skills)
              + check_user_only(root, skills) + check_upstream(root, skills)
              + check_forbidden(root, terms))
    for e in errors:
        print(f"erro: {e}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
