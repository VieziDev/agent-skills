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
    write(root, "UPSTREAM.md", "| alpha | x | sem alteração |\n| beta | x | alterada |\n")


def run(root: Path, terms: str | None = "acme-corp\n"):
    env = {k: v for k, v in os.environ.items() if k != "FORBIDDEN_TERMS"}
    if terms is not None:
        env["FORBIDDEN_TERMS"] = terms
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
        write(self.root, "UPSTREAM.md", "| alpha | x | sem alteração |\n")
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

    def test_lista_de_termos_em_arquivo_local(self):
        write(self.root, ".forbidden-terms", "# comentário\nacme-corp\n")
        write(self.root, "docs/notas.md", "feito para a ACME-Corp\n")
        r = run(self.root, terms=None)
        self.assertEqual(r.returncode, 1)
        self.assertIn("docs/notas.md:1", r.stdout)


if __name__ == "__main__":
    unittest.main()
