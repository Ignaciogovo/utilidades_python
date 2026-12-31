import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from extensiones.check_vulnerabilidades import scanner


IMAGEN_A = {
    "Id": "sha256:aaa",
    "RepoTags": ["demo:latest"],
    "RepoDigests": [],
}
IMAGEN_B = {
    "Id": "sha256:bbb",
    "RepoTags": ["otra:1"],
    "RepoDigests": [],
}


def informe(*vulnerabilidades: dict) -> str:
    return json.dumps({"Results": [{"Target": "demo", "Vulnerabilities": list(vulnerabilidades)}]})


HALLAZGO = {
    "VulnerabilityID": "CVE-2026-0001",
    "PkgName": "libdemo",
    "InstalledVersion": "1.0",
    "Severity": "HIGH",
}


class CheckVulnerabilidadesTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.estado = self.tmp / "estado.json"
        self.errores: list[dict] = []
        self.control: list[tuple[str, str]] = []
        self.llamadas: list[list[str]] = []
        self.imagenes = [IMAGEN_A]
        self.contenedores = [{"Image": IMAGEN_A["Id"]}]
        self.trivy: dict[str, object] = {IMAGEN_A["Id"]: informe(HALLAZGO)}
        self.docker_error: tuple[int, str] | None = None
        self.docker_timeout = False

        self.env = mock.patch.dict(os.environ, {
            "ESTADO_FILE": str(self.estado),
            "PROYECTO": "test_vulnerabilidades",
            "INCLUIR_DETENIDOS": "0",
            "SOLO_EN_USO": "1",
            "IMAGENES": "TODAS",
            "INCLUIR_DANGLING": "0",
        }, clear=True)
        self.env.start()
        self.addCleanup(self.env.stop)
        self.addCleanup(self._tmp.cleanup)
        self.patches = [
            mock.patch.object(scanner, "registrar_errores", side_effect=self._registrar),
            mock.patch.object(scanner, "envio_control", side_effect=lambda texto, nivel="INFO": self.control.append((nivel, texto))),
            mock.patch.object(scanner.subprocess, "run", side_effect=self._run),
        ]
        for patcher in self.patches:
            patcher.start()
            self.addCleanup(patcher.stop)

    def _registrar(self, canales: dict, errores: list[dict], origen: str) -> None:
        self.errores.extend(errores)

    def _completado(self, cmd: list[str], rc: int, stdout: str = "", stderr: str = "") -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(cmd, rc, stdout, stderr)

    def _run(self, cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        self.llamadas.append(cmd)
        if cmd[0] == "docker":
            self.assertEqual(kwargs.get("timeout"), scanner.DOCKER_TIMEOUT)
            if self.docker_timeout:
                raise subprocess.TimeoutExpired(cmd, scanner.DOCKER_TIMEOUT)
            if self.docker_error:
                rc, stderr = self.docker_error
                return self._completado(cmd, rc, stderr=stderr)
            if cmd[1:3] == ["image", "ls"]:
                ids = [imagen["Id"] for imagen in self.imagenes]
                return self._completado(cmd, 0, stdout="\n".join(ids + ids[:1]))
            if cmd[1:3] == ["image", "inspect"]:
                ids = cmd[3:]
                self.assertEqual(len(ids), len(set(ids)))
                return self._completado(cmd, 0, stdout=json.dumps(self.imagenes))
            if cmd[1:3] == ["container", "ls"]:
                return self._completado(cmd, 0, stdout="\n".join(f"c{i}" for i in range(len(self.contenedores))))
            if cmd[1:3] == ["container", "inspect"]:
                return self._completado(cmd, 0, stdout=json.dumps(self.contenedores))
        self.assertEqual(kwargs.get("timeout"), scanner.TRIVY_TIMEOUT)
        image_id = cmd[-1]
        resultado = self.trivy.get(image_id, informe())
        if isinstance(resultado, Exception):
            raise resultado
        if isinstance(resultado, tuple):
            rc, stdout, stderr = resultado
            return self._completado(cmd, rc, stdout=stdout, stderr=stderr)
        return self._completado(cmd, 0, stdout=str(resultado))

    def test_inventario_por_cli_con_timeout(self) -> None:
        self.imagenes = [IMAGEN_A, IMAGEN_B]
        self.contenedores = [{"Image": IMAGEN_A["Id"]}]
        self.assertEqual(scanner.docker_images(), [IMAGEN_A, IMAGEN_B])
        self.assertEqual(scanner.docker_containers(), [{"ImageID": IMAGEN_A["Id"]}])
        seleccionadas = scanner.seleccionar_imagenes()
        self.assertEqual([imagen["Id"] for imagen in seleccionadas], [IMAGEN_A["Id"]])
        self.assertTrue(any(cmd[:3] == ["docker", "image", "inspect"] for cmd in self.llamadas))

    def test_hallazgo_nuevo_notifica_y_repetido_no(self) -> None:
        self.assertEqual(scanner.main(), 1)
        self.assertEqual(len(self.errores), 1)
        error = self.errores[0]
        self.assertEqual(error["contexto"]["total"], 1)
        self.assertEqual(error["contexto"]["nuevas"], 1)
        self.assertTrue(error["notificacion"]["email"])
        estado = json.loads(self.estado.read_text(encoding="utf-8"))
        self.assertEqual(len(estado), 1)

        self.errores.clear()
        self.assertEqual(scanner.main(), 1)
        self.assertEqual(self.errores, [])
        self.assertTrue(any("ya notificadas" in texto for _, texto in self.control))
        self.assertEqual(json.loads(self.estado.read_text(encoding="utf-8")), estado)

    def test_fallo_trivy_preserva_estado(self) -> None:
        self.imagenes = [IMAGEN_A, IMAGEN_B]
        self.contenedores = [{"Image": IMAGEN_A["Id"]}, {"Image": IMAGEN_B["Id"]}]
        clave_a = f"{IMAGEN_A['Id']}|CVE-OLD|lib|1.0"
        self.estado.write_text(json.dumps({clave_a: "2026-01-01T00:00:00"}), encoding="utf-8")
        self.trivy = {
            IMAGEN_A["Id"]: (1, "", "trivy explotó"),
            IMAGEN_B["Id"]: informe(HALLAZGO),
        }
        self.assertEqual(scanner.main(), 2)
        estado = json.loads(self.estado.read_text(encoding="utf-8"))
        self.assertIn(clave_a, estado)
        self.assertIn(f"{IMAGEN_B['Id']}|CVE-2026-0001|libdemo|1.0", estado)
        self.assertEqual(len(self.errores), 2)
        self.assertTrue(any("No se pudo analizar" in error["texto"] for error in self.errores))

    def test_fallo_cli_docker_no_modifica_estado(self) -> None:
        original = json.dumps({"sha256:aaa|CVE-OLD|lib|1.0": "2026-01-01T00:00:00"}, indent=2)
        self.estado.write_text(original, encoding="utf-8")
        self.docker_error = (1, "daemon caido")
        self.assertEqual(scanner.main(), 2)
        self.assertEqual(self.estado.read_text(encoding="utf-8"), original)
        self.assertEqual(len(self.errores), 1)
        self.assertIn("daemon caido", self.errores[0]["texto"])

    def test_timeout_docker_no_modifica_estado(self) -> None:
        original = json.dumps({"sha256:aaa|CVE-OLD|lib|1.0": "2026-01-01T00:00:00"}, indent=2)
        self.estado.write_text(original, encoding="utf-8")
        self.docker_timeout = True
        self.assertEqual(scanner.main(), 2)
        self.assertEqual(self.estado.read_text(encoding="utf-8"), original)
        self.assertIn("timeout", self.errores[0]["texto"])

    def test_poda_elimina_hallazgo_e_imagen_desaparecida(self) -> None:
        self.estado.write_text(json.dumps({
            f"{IMAGEN_A['Id']}|CVE-VIEJO|lib|1.0": "2026-01-01T00:00:00",
            "sha256:gone|CVE-GONE|lib|1.0": "2026-01-01T00:00:00",
        }), encoding="utf-8")
        self.trivy = {IMAGEN_A["Id"]: informe()}
        self.assertEqual(scanner.main(), 0)
        self.assertEqual(json.loads(self.estado.read_text(encoding="utf-8")), {})
        self.assertEqual(self.errores, [])


if __name__ == "__main__":
    unittest.main()
