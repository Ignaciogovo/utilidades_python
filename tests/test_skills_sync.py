import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
IGNORE = shutil.ignore_patterns(".git", "__pycache__", ".venv", "pruebas", "tests", ".pytest_cache", ".env")


def copiar_repo(destino: Path) -> Path:
    root = destino / "repo"
    shutil.copytree(REPO, root, ignore=IGNORE)
    return root


def ejecutar(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(root / "scripts" / "skills_sync.py"), *args],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )


class SkillsSyncTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = copiar_repo(Path(self._tmp.name))

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_comprobar_sin_cambios(self) -> None:
        result = ejecutar(self.root, "comprobar")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("al día", result.stdout)
        state = json.loads((self.root / ".opencode/skills/.sync/estado.json").read_text(encoding="utf-8"))
        self.assertNotIn("commit", state)
        self.assertNotIn("dirty", state)
        self.assertEqual(list((self.root / ".opencode/skills").glob("*/references/estado.json")), [])

    def test_detecta_utilidad_nueva_sin_cobertura(self) -> None:
        (self.root / "utils" / "nueva_util.py").write_text(
            '# utilidades-python:nueva_util\n# Descripción: prueba\n# __version__ = "1.0.0"\n',
            encoding="utf-8",
        )
        result = ejecutar(self.root, "comprobar")
        self.assertEqual(result.returncode, 1)
        self.assertIn("nueva_util", result.stdout)
        self.assertIn("sin_cobertura", result.stdout)

    def test_detecta_version_api_env_dependencias_y_codigo(self) -> None:
        path = self.root / "utils" / "time_utils.py"
        text = path.read_text(encoding="utf-8")
        text = text.replace('__version__ = "1.0.0"', '__version__ = "1.1.0"', 1)
        text = text.replace(
            "def es_fecha_valida(fecha) -> bool:",
            "def es_fecha_valida(fecha, estricta=False) -> bool:",
            1,
        )
        text += '\nimport os\n_ = os.getenv("TIME_EXTRA", "x")\n'
        path.write_text(text, encoding="utf-8")
        result = ejecutar(self.root, "comprobar")
        self.assertEqual(result.returncode, 1)
        for expected in ("[version]", "[api]", "[env]", "[codigo]", "utilidades-python-fechas"):
            self.assertIn(expected, result.stdout)

    def test_detecta_utilidad_eliminada(self) -> None:
        (self.root / "utils" / "csv_writer.py").unlink()
        result = ejecutar(self.root, "comprobar")
        self.assertEqual(result.returncode, 1)
        self.assertIn("eliminada", result.stdout)
        self.assertIn("csv_writer", result.stdout)
        self.assertIn("utilidades-python-archivos", result.stdout)

    def test_detecta_extension_nueva(self) -> None:
        folder = self.root / "extensiones" / "nueva_ext"
        folder.mkdir()
        (folder / "Dockerfile").write_text(
            "# extensiones-python:nueva_ext\n# __version__ = \"1.0.0\"\nFROM scratch\n",
            encoding="utf-8",
        )
        (folder / "README.md").write_text("# nueva_ext\n\nPrueba.\n", encoding="utf-8")
        result = ejecutar(self.root, "comprobar")
        self.assertEqual(result.returncode, 1)
        self.assertIn("extension_nueva", result.stdout)
        self.assertIn("utilidades-python-extensiones", result.stdout)

    def test_detecta_extension_host_sin_dockerfile(self) -> None:
        folder = self.root / "extensiones" / "host_ext"
        folder.mkdir()
        (folder / "scanner.py").write_text(
            "# extensiones-python:host_ext\n# __version__ = \"1.0.0\"\n",
            encoding="utf-8",
        )
        (folder / "README.md").write_text("# host_ext\n\nPrueba en host.\n", encoding="utf-8")
        result = ejecutar(self.root, "comprobar")
        self.assertEqual(result.returncode, 1)
        self.assertIn("extension_nueva", result.stdout)
        self.assertIn("utilidades-python-extensiones", result.stdout)

    def test_detecta_documentacion_relevante(self) -> None:
        path = self.root / "TUTORIAL.md"
        text = path.read_text(encoding="utf-8")
        marker = "## csv_writer.py"
        self.assertIn(marker, text)
        text = text.replace(marker, marker + "\n\nNota de prueba.", 1)
        path.write_text(text, encoding="utf-8")
        result = ejecutar(self.root, "comprobar")
        self.assertEqual(result.returncode, 1)
        self.assertIn("[documentacion]", result.stdout)
        self.assertIn("utilidades-python-archivos", result.stdout)

    def test_actualizar_no_toca_manual_y_protege_generado(self) -> None:
        manual = self.root / ".opencode" / "skills" / "utilidades-python-fechas" / "SKILL.md"
        original = manual.read_text(encoding="utf-8")
        manual.write_text(original + "\nCUSTOM\n", encoding="utf-8")
        result = ejecutar(self.root, "actualizar")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("CUSTOM", manual.read_text(encoding="utf-8"))

        generated = self.root / ".opencode" / "skills" / "utilidades-python-fechas" / "references" / "api-generada.md"
        generated.write_text(generated.read_text(encoding="utf-8") + "\nEDITADO\n", encoding="utf-8")
        result = ejecutar(self.root, "actualizar")
        self.assertEqual(result.returncode, 1)
        self.assertIn("modificado manualmente", result.stdout)
        result = ejecutar(self.root, "actualizar", "--forzar")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("EDITADO", generated.read_text(encoding="utf-8"))
        backups = list((self.root / ".opencode" / "skills" / ".sync" / "backups").rglob("api-generada.md"))
        self.assertTrue(backups)

    def test_ignora_archivos_runtime_ignorados(self) -> None:
        ext = self.root / "extensiones" / "check_vulnerabilidades"
        log = ext / "logs" / "control.log"
        log.parent.mkdir(parents=True, exist_ok=True)
        log.write_text("linea nueva\n", encoding="utf-8")
        notif = ext / "notificaciones" / "errores_x.json"
        notif.parent.mkdir(parents=True, exist_ok=True)
        notif.write_text("{}", encoding="utf-8")
        result = ejecutar(self.root, "comprobar")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_verificar_detecta_simbolo_inexistente(self) -> None:
        skill = self.root / ".opencode" / "skills" / "utilidades-python-fechas" / "SKILL.md"
        skill.write_text(
            skill.read_text(encoding="utf-8")
            + "\n```python\nfrom utils.time_utils import no_existe\n```\n",
            encoding="utf-8",
        )
        result = ejecutar(self.root, "verificar")
        self.assertEqual(result.returncode, 1)
        self.assertIn("no_existe", result.stdout)

    def test_registrar_actualiza_estado(self) -> None:
        path = self.root / "utils" / "text_writer.py"
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace('__version__ = "1.0.1"', '__version__ = "1.0.2"', 1), encoding="utf-8")
        self.assertEqual(ejecutar(self.root, "actualizar").returncode, 0)
        result = ejecutar(self.root, "registrar")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(ejecutar(self.root, "comprobar").returncode, 0)

    def test_instalar_json_preserva_config_y_es_idempotente(self) -> None:
        project = Path(self._tmp.name) / "proyecto"
        project.mkdir()
        config = project / "opencode.json"
        config.write_text(json.dumps({"model": "x", "skills": ["/otra"]}), encoding="utf-8")
        result = ejecutar(self.root, "instalar", str(project))
        self.assertEqual(result.returncode, 0)
        self.assertNotIn(str(self.root), config.read_text(encoding="utf-8"))
        result = ejecutar(self.root, "instalar", str(project), "--aplicar")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        data = json.loads(config.read_text(encoding="utf-8"))
        self.assertEqual(data["model"], "x")
        self.assertEqual(data["skills"], ["/otra", str((self.root / ".opencode" / "skills").resolve())])
        self.assertTrue((project / "opencode.json.bak").is_file())
        result = ejecutar(self.root, "instalar", str(project), "--aplicar")
        self.assertEqual(result.returncode, 0)
        self.assertIn("ya existe", result.stdout)

    def test_instalar_rechaza_jsonc(self) -> None:
        project = Path(self._tmp.name) / "proyecto_jsonc"
        project.mkdir()
        config = project / "opencode.json"
        config.write_text('{\n  // comentario\n  "model": "x"\n}\n', encoding="utf-8")
        before = config.read_text(encoding="utf-8")
        result = ejecutar(self.root, "instalar", str(project), "--aplicar")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(config.read_text(encoding="utf-8"), before)


if __name__ == "__main__":
    unittest.main()
