import fcntl
import glob
import os
import tempfile
import unittest
from unittest import mock

from utils import enviar_notificaciones
from utils.enviar_notificaciones import procesar
from utils.error_system import _reset_logger, nuevo_error, registrar_errores
from utils.json_writer import JsonFileWriter


class _StubEmailWriter:
    fallar = False
    envios: list = []

    def __init__(self):
        self.receptores = []
        self.on = False

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.on = False

    def conectar(self):
        self.on = True

    def enviar(self, asunto=None, cuerpo=None, html=False):
        if self.fallar:
            raise RuntimeError("smtp caído")
        self.envios.append((list(self.receptores), asunto, cuerpo))


class FlujoErroresTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = self._tmp.name
        self.saved = {
            k: os.environ.get(k)
            for k in (
                "CARPETA_ERRORES",
                "ENVIADOS_DIR",
                "RETENCION_HORAS",
                "EMAIL_GENERICO",
                "EMISOR_CORREO",
                "PASS_CORREO",
                "RECEPTOR_CORREO",
                "PROYECTO",
                "RUTA_CONTROL",
                "LOG_NIVEL",
            )
        }
        os.environ["CARPETA_ERRORES"] = os.path.join(self.tmp, "pendientes") + os.sep
        os.environ["ENVIADOS_DIR"] = os.path.join(self.tmp, "enviados")
        os.environ["RETENCION_HORAS"] = "24"
        os.environ["EMAIL_GENERICO"] = "generico@x.com"
        os.environ["EMISOR_CORREO"] = "self@check.test"
        os.environ["PASS_CORREO"] = "secret"
        os.environ["PROYECTO"] = "flujo_test"
        os.environ["RUTA_CONTROL"] = os.path.join(self.tmp, "control.log")
        os.environ.pop("RECEPTOR_CORREO", None)
        os.makedirs(os.environ["CARPETA_ERRORES"], exist_ok=True)
        _reset_logger()
        _StubEmailWriter.fallar = False
        _StubEmailWriter.envios = []

    def tearDown(self) -> None:
        _reset_logger()
        for key, value in self.saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        self._tmp.cleanup()

    def _crear_pendiente(self) -> str:
        error = nuevo_error(
            "aviso",
            "prueba de flujo",
            notificar_email=True,
            contexto={"origen": "test"},
            to_email="dest@x.com",
        )
        ruta = registrar_errores(
            {"email": True, "log": False, "bbdd": False},
            [error],
            origen="flujo_test",
        )
        self.assertIsNotNone(ruta)
        return ruta

    def test_flujo_completo_archiva_al_enviar(self) -> None:
        ruta = self._crear_pendiente()
        with mock.patch.object(enviar_notificaciones, "EmailWriter", _StubEmailWriter):
            resultado = procesar()
        self.assertEqual(resultado, {"borrados": 0, "enviados": 1, "fallidos": 0})
        self.assertFalse(os.path.exists(ruta))
        self.assertEqual(len(glob.glob(os.path.join(os.environ["ENVIADOS_DIR"], "*.json"))), 1)
        self.assertEqual(_StubEmailWriter.envios[0][0], ["dest@x.com"])

    def test_fallo_deja_pendiente_para_reintentar(self) -> None:
        ruta = self._crear_pendiente()
        _StubEmailWriter.fallar = True
        with mock.patch.object(enviar_notificaciones, "EmailWriter", _StubEmailWriter):
            resultado = procesar()
        self.assertEqual(resultado["enviados"], 0)
        self.assertEqual(resultado["fallidos"], 1)
        self.assertTrue(os.path.isfile(ruta))

    def test_json_corrupto_se_archiva_sin_procesar(self) -> None:
        ruta = os.path.join(os.environ["CARPETA_ERRORES"], "errores_corrupto.json")
        with open(ruta, "w", encoding="utf-8") as handle:
            handle.write("{ no es json")
        with mock.patch.object(enviar_notificaciones, "EmailWriter", _StubEmailWriter):
            resultado = procesar()
        self.assertEqual(resultado["enviados"], 0)
        self.assertFalse(os.path.exists(ruta))
        self.assertTrue(os.path.isfile(os.path.join(os.environ["ENVIADOS_DIR"], "errores_corrupto.json")))

    def test_asunto_sin_saltos_de_linea(self) -> None:
        error = nuevo_error(
            "stop",
            "fallo al conectar\nTraceback: linea 2",
            notificar_email=True,
            to_email="dest@x.com",
        )
        ruta = registrar_errores(
            {"email": True, "log": False, "bbdd": False},
            [error],
            origen="flujo_test",
        )
        self.assertIsNotNone(ruta)
        with mock.patch.object(enviar_notificaciones, "EmailWriter", _StubEmailWriter):
            resultado = procesar()
        self.assertEqual(resultado["enviados"], 1)
        asunto = _StubEmailWriter.envios[0][1]
        self.assertEqual(asunto, "[flujo_test] STOP: fallo al conectar")
        self.assertNotIn("\n", asunto)
        self.assertNotIn("\r", asunto)
        self.assertFalse(os.path.exists(ruta))

    def test_enviados_igual_a_carpeta_no_borra_pendientes(self) -> None:
        ruta = self._crear_pendiente()
        old = os.path.getmtime(ruta) - 48 * 3600
        os.utime(ruta, (old, old))
        os.environ["ENVIADOS_DIR"] = os.environ["CARPETA_ERRORES"]
        with mock.patch.object(enviar_notificaciones, "EmailWriter", _StubEmailWriter):
            resultado = procesar()
        self.assertEqual(resultado, {"borrados": 0, "enviados": 0, "fallidos": 0})
        self.assertTrue(os.path.isfile(ruta))

    def test_borrar_viejos_solo_toca_errores(self) -> None:
        os.makedirs(os.environ["ENVIADOS_DIR"], exist_ok=True)
        viejo = os.path.join(os.environ["ENVIADOS_DIR"], "errores_viejo.json")
        otro = os.path.join(os.environ["ENVIADOS_DIR"], "otro.json")
        for ruta in (viejo, otro):
            with open(ruta, "w", encoding="utf-8") as handle:
                handle.write("{}")
        old = os.path.getmtime(viejo) - 48 * 3600
        for ruta in (viejo, otro):
            os.utime(ruta, (old, old))
        self.assertEqual(enviar_notificaciones.borrar_viejos(os.environ["ENVIADOS_DIR"], 24), 1)
        self.assertFalse(os.path.exists(viejo))
        self.assertTrue(os.path.exists(otro))

    def test_payload_que_no_es_objeto_no_rompe_la_pasada(self) -> None:
        ruta_lista = os.path.join(os.environ["CARPETA_ERRORES"], "errores_lista.json")
        with open(ruta_lista, "w", encoding="utf-8") as handle:
            handle.write('[{"a": 1}]')
        ruta_valida = self._crear_pendiente()
        with mock.patch.object(enviar_notificaciones, "EmailWriter", _StubEmailWriter):
            resultado = procesar()
        self.assertEqual(resultado["enviados"], 1)
        self.assertTrue(os.path.isfile(os.path.join(os.environ["ENVIADOS_DIR"], "errores_lista.json")))
        self.assertFalse(os.path.exists(ruta_valida))

    def test_lock_evita_pasadas_simultaneas(self) -> None:
        ruta = self._crear_pendiente()
        lock_path = os.path.join(os.environ["CARPETA_ERRORES"], enviar_notificaciones.LOCK_NAME)
        with open(lock_path, "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with mock.patch.object(enviar_notificaciones, "EmailWriter", _StubEmailWriter):
                resultado = procesar()
        self.assertEqual(resultado, {"borrados": 0, "enviados": 0, "fallidos": 0})
        self.assertTrue(os.path.isfile(ruta))
        self.assertEqual(_StubEmailWriter.envios, [])


if __name__ == "__main__":
    unittest.main()
