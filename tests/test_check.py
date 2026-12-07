import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check.py"


def write(root: Path, rel: str, text: str) -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


def make_repo(root: Path) -> None:
    """Repo mínimo válido: uma skill de modelo, uma só do usuário."""
    write(root, ".claude-plugin/plugin.json", json.dumps({
        "name": "x",
        "skills": ["./skills/eng/alpha", "./skills/eng/beta"],
    }))
    write(root, "skills/eng/alpha/SKILL.md", "---\nname: alpha\ndescription: a\n---\nbody\n")
    write(root, "skills/eng/alpha/agents/openai.yaml", "interface:\n  display_name: \"Alpha\"\n")
    write(root, "skills/eng/beta/SKILL.md",
          "---\nname: beta\ndescription: b\ndisable-model-invocation: true\n---\nbody\n")
    write(root, "skills/eng/beta/agents/openai.yaml",
          "interface:\n  display_name: \"Beta\"\npolicy:\n  allow_implicit_invocation: false\n")
    write(root, "README.md",
          "- [alpha](skills/eng/alpha/SKILL.md)\n- [beta](skills/eng/beta/SKILL.md)\n")
    write(root, "UPSTREAM.md", "## Skills incluídas\n\n| Skill | Caminho | Estado |\n| --- | --- | --- |\n"
          "| alpha | x | sem alteração |\n| beta | x | alterada |\n")


def add_skill(root: Path, path: str, body: str) -> None:
    """Publica uma skill no repo de teste: SKILL.md, plugin.json, README e UPSTREAM.md."""
    name = Path(path).name
    write(root, f"{path}/SKILL.md", f"---\nname: {name}\ndescription: x\n---\n{body}")
    manifest = json.loads((root / ".claude-plugin/plugin.json").read_text())
    manifest["skills"].append(f"./{path}")
    write(root, ".claude-plugin/plugin.json", json.dumps(manifest))
    write(root, "README.md", (root / "README.md").read_text() + f"- [{name}]({path}/SKILL.md)\n")
    write(root, "UPSTREAM.md", (root / "UPSTREAM.md").read_text() + f"| {name} | x | alterada |\n")


SPEC_PT = ("## Problema\n## Solução\n## Histórias de usuário\n"
           "1. Como <ator>, quero <funcionalidade>, para que <benefício>\n"
           "## Decisões de implementação\n## Decisões de teste\n## Fora do escopo\n## Notas\n")


TICKETS_PT = ("**Pai:** x\n**O que construir:** x\n**Bloqueado por:** x\n**Critérios de aceite:**\n"
              "## Pai\n## O que construir\n## Critérios de aceite\n## Bloqueado por\n")


PR_PT = ("## Resumo\n## Evidência\n- **Antes:** x\n  **Depois:** x\n## Risco do merge\n"
         "**Porta:** x\n**Raio de impacto:** x\n")


ADR_PT = "## Opções consideradas\n## Consequências\n"


RETRO_ADR_PT = ADR_PT + "**Evidência:** x\n**Motivo:** não registrado.\n**Registrada em:** x\n"


def git_add_all(root: Path) -> None:
    if not (root / ".git").exists():
        subprocess.run(["git", "init", "-q", str(root)], check=True)
    subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)


def run(root: Path, terms: str | None = "acme-corp\n", event: str | None = None):
    git_add_all(root)
    env = {k: v for k, v in os.environ.items() if k not in ("FORBIDDEN_TERMS", "GITHUB_EVENT_NAME")}
    if terms is not None:
        env["FORBIDDEN_TERMS"] = terms
    if event is not None:
        env["GITHUB_EVENT_NAME"] = event
    return subprocess.run([sys.executable, str(SCRIPT), str(root)],
                          capture_output=True, text=True, env=env)


class CheckTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        make_repo(self.root)

    def tearDown(self):
        self._tmp.cleanup()

    def test_repo_valido_passa(self):
        r = run(self.root)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_skill_fora_do_readme_falha(self):
        write(self.root, "README.md", "- [alpha](skills/eng/alpha/SKILL.md)\n")
        r = run(self.root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("beta", r.stdout)
        self.assertIn("README", r.stdout)

    def test_name_diferente_da_pasta_falha(self):
        write(self.root, "skills/eng/alpha/SKILL.md", "---\nname: alfa\ndescription: a\n---\n")
        r = run(self.root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("alfa", r.stdout)

    def test_skill_do_manifesto_sem_pasta_falha(self):
        write(self.root, ".claude-plugin/plugin.json", json.dumps({
            "name": "x",
            "skills": ["./skills/eng/alpha", "./skills/eng/beta", "./skills/eng/gama"],
        }))
        write(self.root, "README.md", (self.root / "README.md").read_text()
              + "- [gama](skills/eng/gama/SKILL.md)\n")
        r = run(self.root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("gama", r.stdout)

    def test_so_usuario_sem_marcacao_no_openai_yaml_falha(self):
        write(self.root, "skills/eng/beta/agents/openai.yaml", "interface:\n  display_name: \"Beta\"\n")
        r = run(self.root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("beta", r.stdout)
        self.assertIn("allow_implicit_invocation", r.stdout)

    def test_openai_yaml_restrito_sem_marcacao_no_skill_md_falha(self):
        write(self.root, "skills/eng/alpha/agents/openai.yaml",
              "policy:\n  allow_implicit_invocation: false\n")
        r = run(self.root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("alpha", r.stdout)
        self.assertIn("disable-model-invocation", r.stdout)

    def test_skill_fora_do_upstream_md_falha(self):
        write(self.root, "UPSTREAM.md", "## Skills incluídas\n\n| alpha | x | sem alteração |\n")
        r = run(self.root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("beta", r.stdout)
        self.assertIn("UPSTREAM.md", r.stdout)

    def test_termo_proibido_falha_sem_vazar_o_termo(self):
        write(self.root, "docs/notas.md", "linha 1\nlinha 2\nfeito para a ACME-Corp\n")
        r = run(self.root, terms="acme-corp\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("docs/notas.md:3", r.stdout)
        self.assertNotIn("acme", (r.stdout + r.stderr).lower())

    def test_sem_lista_de_termos_avisa_e_passa(self):
        write(self.root, "docs/notas.md", "feito para a ACME-Corp\n")
        r = run(self.root, terms=None)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("aviso", (r.stdout + r.stderr).lower())

    def test_sem_lista_de_termos_no_push_falha(self):
        r = run(self.root, terms=None, event="push")
        self.assertEqual(r.returncode, 1)
        self.assertIn("FORBIDDEN_TERMS", r.stdout)

    def test_sem_lista_de_termos_em_pr_avisa_e_passa(self):
        r = run(self.root, terms=None, event="pull_request")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("aviso", (r.stdout + r.stderr).lower())

    def test_lista_de_termos_em_arquivo_local(self):
        write(self.root, ".gitignore", ".forbidden-terms\n")
        write(self.root, ".forbidden-terms", "# comentário\nacme-corp\n")
        write(self.root, "docs/notas.md", "feito para a ACME-Corp\n")
        r = run(self.root, terms=None)
        self.assertEqual(r.returncode, 1)
        self.assertIn("docs/notas.md:1", r.stdout)
        self.assertNotIn("versionado", r.stdout)

    def test_lista_de_termos_versionada_falha_sem_vazar_o_termo(self):
        write(self.root, ".forbidden-terms", "acme-corp\n")
        r = run(self.root, terms=None)
        self.assertEqual(r.returncode, 1)
        self.assertIn(".forbidden-terms", r.stdout)
        self.assertIn("versionado", r.stdout)
        self.assertNotIn("acme", (r.stdout + r.stderr).lower())

    def test_termo_no_nome_de_skill_aparece_mascarado_em_todo_erro(self):
        write(self.root, "skills/eng/acme-corp-x/SKILL.md", "---\nname: acme-corp-y\ndescription: g\n---\n")
        write(self.root, ".claude-plugin/plugin.json", json.dumps({
            "name": "x",
            "skills": ["./skills/eng/alpha", "./skills/eng/beta", "./skills/eng/acme-corp-x"],
        }))
        r = run(self.root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("skills/eng/***-x", r.stdout)
        self.assertIn("README", r.stdout)
        self.assertIn("UPSTREAM.md", r.stdout)
        self.assertNotIn("acme", (r.stdout + r.stderr).lower())

    def test_termo_contido_em_outro_e_mascarado_por_inteiro(self):
        write(self.root, "docs/acme-secreto/notas.md", "nada aqui\n")
        r = run(self.root, terms="acme\nacme-secreto\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("docs/***/notas.md", r.stdout)
        self.assertNotIn("secreto", (r.stdout + r.stderr).lower())

    def test_arquivo_fora_do_git_nao_e_verificado(self):
        write(self.root, ".gitignore", "rascunho/\n")
        write(self.root, "rascunho/notas.md", "feito para a ACME-Corp\n")
        r = run(self.root)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_termo_no_caminho_falha_e_aparece_mascarado(self):
        write(self.root, "docs/acme-corp/notas.md", "nada aqui\nnem aqui\nACME-Corp\n")
        r = run(self.root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("docs/***/notas.md", r.stdout)
        self.assertIn("docs/***/notas.md:3", r.stdout)
        self.assertNotIn("acme", (r.stdout + r.stderr).lower())

    def test_skill_fora_do_manifesto_falha(self):
        write(self.root, "skills/eng/gama/SKILL.md", "---\nname: gama\ndescription: g\n---\n")
        r = run(self.root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("gama", r.stdout)
        self.assertIn("plugin.json", r.stdout)

    def test_aspas_simples_e_comentarios_sao_aceitos(self):
        write(self.root, "skills/eng/beta/SKILL.md",
              "---\nname: 'beta'\ndescription: b\ndisable-model-invocation: true # só usuário\n---\n")
        write(self.root, "skills/eng/beta/agents/openai.yaml",
              "policy:\n  allow_implicit_invocation: \"false\" # só usuário\n")
        r = run(self.root)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_marcacao_fora_de_policy_nao_conta(self):
        write(self.root, "skills/eng/beta/agents/openai.yaml",
              "interface:\n  allow_implicit_invocation: false\n")
        r = run(self.root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("beta", r.stdout)

    def test_lista_e_um_termo_por_linha(self):
        write(self.root, "docs/notas.md", "acme\n")
        r = run(self.root, terms="acme, corp\n")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_template_de_spec_com_titulo_em_ingles_falha(self):
        add_skill(self.root, "skills/engineering/to-spec",
                  SPEC_PT.replace("## Problema", "## Problem Statement"))
        r = run(self.root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("skills/engineering/to-spec/SKILL.md", r.stdout)
        self.assertIn("## Problema", r.stdout)

    def test_template_de_ticket_com_titulo_em_ingles_falha(self):
        add_skill(self.root, "skills/engineering/to-tickets",
                  TICKETS_PT.replace("## Bloqueado por", "## Blocked by"))
        r = run(self.root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("skills/engineering/to-tickets/SKILL.md", r.stdout)
        self.assertIn("## Bloqueado por", r.stdout)

    def test_template_de_pr_com_titulo_em_ingles_falha(self):
        add_skill(self.root, "skills/engineering/pr", PR_PT.replace("## Risco do merge", "## Merge Danger"))
        r = run(self.root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("skills/engineering/pr/SKILL.md", r.stdout)
        self.assertIn("## Risco do merge", r.stdout)

    def test_fallback_de_bloqueio_em_ingles_no_setup_falha(self):
        write(self.root, "skills/engineering/setup/issue-tracker-github.md",
              "fall back to a `Blocked by: #<n>, #<n>` line; put `Parte de #<pai>` at the top\n")
        r = run(self.root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("skills/engineering/setup/issue-tracker-github.md", r.stdout)
        self.assertIn("Bloqueado por: #<n>, #<n>", r.stdout)

    def test_template_de_adr_com_titulo_em_ingles_falha(self):
        write(self.root, "skills/engineering/domain-modeling/ADR-FORMAT.md",
              ADR_PT.replace("## Opções consideradas", "## Considered Options"))
        r = run(self.root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("skills/engineering/domain-modeling/ADR-FORMAT.md", r.stdout)
        self.assertIn("## Opções consideradas", r.stdout)

    def test_template_de_adr_retroativa_com_rotulo_em_ingles_falha(self):
        write(self.root, "skills/engineering/adr-backfill/RETRO-ADR-FORMAT.md",
              RETRO_ADR_PT.replace("**Evidência:**", "**Evidence:**"))
        r = run(self.root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("skills/engineering/adr-backfill/RETRO-ADR-FORMAT.md", r.stdout)
        self.assertIn("**Evidência:**", r.stdout)

    def test_marca_de_adr_retroativa_sem_frontmatter_em_ingles_falha(self):
        write(self.root, "skills/engineering/adr-backfill/RETRO-ADR-FORMAT.md",
              RETRO_ADR_PT.replace("**Registrada em:**", "**Recorded:**"))
        r = run(self.root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("**Registrada em:**", r.stdout)

    def test_upstream_so_conta_a_tabela_de_skills(self):
        write(self.root, "UPSTREAM.md",
              "## Skills incluídas\n\n| Skill | Caminho | Estado |\n| --- | --- | --- |\n"
              "| alpha | x | sem alteração |\n\n## Outra tabela\n\n| beta | qualquer |\n")
        r = run(self.root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("beta", r.stdout)


if __name__ == "__main__":
    unittest.main()
