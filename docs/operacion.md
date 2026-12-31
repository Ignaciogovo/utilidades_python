# Operación y mantenimiento

## Requisitos

- Python 3.11 o superior para ejecutar `utils/` y los self-checks.
- Docker y Docker Compose para las extensiones en contenedor; CLI de Docker
  para el inventario de `check_vulnerabilidades`.
- Para `log_viewer` sin Docker: Flask y Gunicorn fijados en
  `extensiones/log_viewer/requirements.lock` (las directas están en
  `extensiones/log_viewer/requirements.txt`).
- Para la puerta de seguridad: `gitleaks` 8.30.1, `pip-audit` 2.10.1 y
  `bandit` 1.9.4 en el `PATH`; `ruff` 0.17.8 o `uvx` para el lint (ver
  [Puerta de seguridad y cadena de suministro](#puerta-de-seguridad-y-cadena-de-suministro)
  y [SAST con bandit](#sast-con-bandit)).
- Para `check_vulnerabilidades`: ejecución en el host con Python, CLI de Docker,
  usuario en el grupo `docker` y Trivy 0.76.1 verificado por SHA-256. Sin
  contenedor ni montaje de `/var/run/docker.sock`.

## Validación del repositorio

Desde la raíz:

```bash
./scripts/validar.sh
```

El script ejecuta el lint de errores, el análisis estático de seguridad (SAST)
con `bandit`, los self-checks de todas las utilidades, el de
`extensiones/check_updates.py`, el de `check_vulnerabilidades`, los tests de
skills y la verificación de skills (`scripts/skills_sync.py verificar`), los
tests de `log_viewer`, el escaneo de secretos con `gitleaks` (copia de trabajo
e historial Git alcanzable) y el escaneo de dependencias con `pip-audit` sobre
`extensiones/log_viewer/requirements.lock`. Si Flask, `gitleaks`, `pip-audit` o
`bandit` no están disponibles, falla con error y no devuelve verde. La
verificación de skills no depende de Flask.

La misma puerta se ejecuta en GitHub Actions con
`.github/workflows/validacion.yml` (permisos `contents: read`, acciones fijadas
por commit y herramientas fijadas).

Lint de errores con Ruff (configuración en `pyproject.toml`; es solo
configuración de herramientas, no empaquetado):

```bash
ruff check utils extensiones scripts tests
```

Si `ruff` no está instalado, la misma comprobación puede ejecutarse con
`uvx ruff check utils extensiones scripts tests` (requiere `uv`). El alcance
inicial incluye `utils/`, `extensiones/`, `scripts/` y `tests/`, incluidos los
self-checks embebidos en los módulos. Quedan fuera `pruebas/` (restos locales
no versionados), `.opencode/` (skills), `.venv/` y artefactos locales. Las
reglas activas son de error (`E4`, `E9`, `F`); el formateador y las reglas de
estilo `E7` no se adoptan en esta línea base: motivo, deuda y criterio de
cierre en [`state.md`](state.md).

Comandos individuales:

```bash
python -m utils.csv_writer
python -m utils.text_writer
python -m utils.json_writer
python -m utils.error_system
python -m utils.time_utils
python -m utils.enviar_correo
python -m utils.enviar_notificaciones
python -m utils.check_updates
python extensiones/check_updates.py
PYTHONPATH=. python extensiones/check_vulnerabilidades/scanner.py --self-check
```

Tests del repositorio:

```bash
python -m unittest discover -s tests -v
```

Tests de `log_viewer` (requieren Flask):

```bash
cd extensiones/log_viewer
python3 -m venv .venv
.venv/bin/pip install --require-hashes -r requirements.lock
.venv/bin/python -m unittest discover -s . -v
```

## Puerta de seguridad y cadena de suministro

`./scripts/validar.sh` incluye tres escaneos reales; no se sustituyen por
búsquedas propias:

- **Secretos:** `gitleaks git . --config .gitleaks.toml --log-opts=--all`
  sobre el historial alcanzable y `gitleaks dir` sobre una copia temporal de
  los archivos versionados y no ignorados (incluye cambios sin commit y excluye
  `.env` locales). `.gitleaks.toml` extiende la configuración por defecto y
  solo permite el falso positivo conocido de hashes SHA-256 en
  `.opencode/skills/.sync/estado.json`; no se usa como allowlist para otros
  archivos ni para secretos reales.
- **Dependencias:** `pip-audit -r extensiones/log_viewer/requirements.lock`
  sobre el lock completo (directas y transitivas con hashes).
- **SAST:** `bandit -c pyproject.toml -r utils extensiones scripts tests -f txt`
  sobre el mismo alcance que el lint (ver [SAST con bandit](#sast-con-bandit)).

Versiones fijadas de las herramientas: `gitleaks` 8.30.1 (binario Linux x64
con SHA-256 `551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb`),
`pip-audit` 2.10.1, `bandit` 1.9.4, `ruff` 0.17.8 y `uv` 0.14.0 para regenerar
el lock. El CI descarga `gitleaks` del release de GitHub y verifica el
SHA-256; instala `pip-audit`, `bandit`, `ruff` y el lock desde PyPI. En local,
`gitleaks`, `pip-audit` y `bandit` deben estar instalados en el `PATH` en esas
versiones.

Red necesaria: `gitleaks` y `bandit` funcionan sin red una vez instalados;
`pip-audit` consulta avisos de PyPI y requiere red, igual que instalar el lock
en un venv limpio. El CI necesita red para GitHub Actions, el release de
`gitleaks` y PyPI. No se requieren credenciales ni secretos del proyecto.

### SAST con bandit

`./scripts/validar.sh` y `.github/workflows/validacion.yml` ejecutan `bandit`
1.9.4 sobre `utils/`, `extensiones/`, `scripts/` y `tests/`, incluidos los
self-checks embebidos. La configuración vive en `pyproject.toml`
(`[tool.bandit]`). No se usa `--exit-zero` ni un umbral por severidad: cualquier
hallazgo no justificado hace fallar la puerta. La línea base está justificada,
no silenciada:

- `B101` (assert): los 154 asserts están solo en self-checks y tests; no se usan
  para validar entradas ni como control de flujo en producción.
- `B104` (bind a todas las interfaces): hallazgo medio conocido en
  `extensiones/log_viewer/app.py:150`, en `app.run` para arranque manual de
  desarrollo. En contenedor se ejecuta Gunicorn y `compose.yaml` publica por
  defecto solo en `127.0.0.1`; si se añade otro bind a todas las interfaces,
  revisar esta exclusión.
- `B105`/`B106` (contraseñas literales): valores ficticios de self-checks y
  tests; los secretos reales viven en entorno y `gitleaks` revisa árbol e
  historial.
- `B404`/`B603` (`subprocess`): `scanner.py` y tests invocan binarios fijos
  (`docker`, `trivy`, `git`) con lista de argumentos, sin `shell=True` y con
  timeouts; el resto de reglas de `subprocess` siguen activas.

No hay otros hallazgos abiertos ni deuda de SAST pendiente. En local, `bandit`
debe estar en el `PATH` en la versión fijada; en CI se instala con
`bandit==1.9.4`.

## Estrategia de pruebas por riesgo

Las pruebas son deterministas, sin red ni reloj real: usan directorios
temporales, stubs y dobles de servicio. Se ejecutan en `./scripts/validar.sh`.

| Riesgo | Cobertura | Cómo se prueba |
|---|---|---|
| Persistencia y formato de `utils/` | CSV/texto/JSON/fechas, escritura atómica de JSON, errores y logs con rotación | Self-checks de cada módulo con directorios temporales; el de `json_writer` comprueba que un fallo de serialización no destruye el JSON previo |
| Flujo de notificaciones y reintentos | JSON corruptos, envíos parciales/fallidos, lock, retención y archivo en `enviados/` | `tests/test_flujo_errores.py` con `EmailWriter` sustituido y SMTP simulado; self-check de `enviar_notificaciones` |
| Auth y exposición de `log_viewer` | Login, CSRF, logout, cabeceras, `/healthz` público sin sesión, lector de logs | `extensiones/log_viewer/test_app.py` y `test_log_reader.py` con cliente de pruebas Flask; healthcheck real en contenedor local registrado en la validación |
| Escáner en host | Inventario Docker/Trivy, timeouts, notificación nueva/repetida, estado ante fallos y poda | `tests/test_check_vulnerabilidades.py` con Docker y Trivy simulados; escaneo real en sandbox registrado en la validación del paso G |
| Skills y actualización | Catálogos, API, ejemplos, hashes y `check_updates` | `tests/test_skills_sync.py`, `skills_sync.py verificar` y self-checks de `check_updates` |
| Cadena de suministro y secretos | Dependencias fijadas, secretos y patrones peligrosos | `pip-audit`, `gitleaks` y `bandit` en la puerta local y en CI |

No se automatizan el envío SMTP real, el escaneo con Docker/Trivy en el host
del propietario, la CI remota ni el despliegue en servidor: se registran como
evidencia manual o pendiente en [`validacion-20261231.md`](validacion-20261231.md).

### Lock y actualización de dependencias de `log_viewer`

`extensiones/log_viewer/requirements.txt` declara solo las dependencias
directas (`Flask>=3.0,<4` y `gunicorn>=23,<24`). El archivo
`extensiones/log_viewer/requirements.lock` es el lock completo, con todas las
directas y transitivas fijadas y con hashes; la imagen y los tests lo instalan
con `pip install --require-hashes -r requirements.lock`. No hay dependencias
solo de desarrollo: los tests usan `unittest` de la biblioteca estándar y
necesitan únicamente las dependencias de producción del lock.

Para actualizar:

```bash
cd extensiones/log_viewer
uv pip compile --python-version 3.12 --generate-hashes requirements.txt -o requirements.lock
python3 -m venv .venv
.venv/bin/pip install --require-hashes -r requirements.lock
.venv/bin/python -m unittest discover -s . -v
cd ../..
./scripts/validar.sh
```

Requiere red para PyPI y `uv` 0.14.0. Revisa el diff del lock, ejecuta la
puerta completa y, si cambia la imagen, actualiza `# __version__` del
`Dockerfile` de `log_viewer` y su entrada en `CHANGELOG.md`.

## Rotación de secretos

Nunca se versionan valores reales; viven solo en `.env` del host o en el gestor
de secretos del entorno. Si un secreto se filtra o sospechas que se conoce,
rótalo antes de continuar y revisa el historial y los logs de la extensión.

- **SMTP (`EMISOR_CORREO`, `PASS_CORREO`, `SMTP_HOST`, `SMTP_PORT`):** revoca o
  regenera la contraseña de aplicación en el proveedor, actualiza las variables
  del host/cron y reinicia o espera la siguiente pasada de
  `enviar_notificaciones`; prueba un envío a un destinatario de control. No
  guardes la nueva contraseña en el repositorio ni en la imagen.
- **`log_viewer` (`ADMIN_PASSWORD`, `SECRET_KEY`):** genera una contraseña
  nueva (mínimo 12 caracteres) y un `SECRET_KEY` nuevo con
  `python3 -c 'import secrets; print(secrets.token_urlsafe(48))'`, actualiza
  el `.env` del host sin sobrescribir el resto y recrea el contenedor
  (`docker compose up -d --force-recreate`). Cambiar `SECRET_KEY` invalida las
  sesiones abiertas; verifica `GET /healthz` y un login nuevo. Mantén
  `COOKIE_SECURE=true` detrás de HTTPS.
- **Comprobación:** confirma que `.env` sigue ignorado por Git y ejecuta
  `./scripts/validar.sh` (incluye `gitleaks` sobre copia de trabajo e
  historial) antes de cerrar la rotación.

## Instalar y actualizar utilidades

1. Copia los archivos necesarios desde `utils/` al `utils/` del proyecto
   destino. Recuerda las dependencias internas:
   - `error_system` necesita `json_writer`.
   - `enviar_notificaciones` necesita `enviar_correo`, `error_system` y
     `json_writer`.
2. Ejecuta el self-check del módulo copiado: `python -m utils.<módulo>`.
3. Para detectar copias desactualizadas:

   ```bash
   python utils/check_updates.py /ruta/a/utilidades_python/utils/ /ruta/a/mi_proyecto/utils/
   ```

4. Tras actualizar una utilidad, revisa las notas de migración en
   [`../TUTORIAL.md`](../TUTORIAL.md) y vuelve a ejecutar su self-check.

Para extensiones, copia la carpeta completa y usa
`python extensiones/check_updates.py <origen> <destino>`; el mismo comando
sirve para una extensión concreta o para `extensiones/` entera.

## Despliegue de extensiones

Cada extensión tiene instrucciones propias:

- [`../extensiones/enviar_notificaciones/README.md`](../extensiones/enviar_notificaciones/README.md)
  — imagen one-shot; build con contexto en la raíz del repo y ejecución por
  cron/systemd.
- [`../extensiones/log_viewer/README.md`](../extensiones/log_viewer/README.md)
  — `docker compose up -d --build` con `LOGS_PATH` y credenciales en `.env`.
- [`../extensiones/check_vulnerabilidades/README.md`](../extensiones/check_vulnerabilidades/README.md)
  — ejecución en el host con `PYTHONPATH` al proyecto, cron/systemd, Trivy
  0.76.1 fijado y sin `docker.sock`. El contenedor anterior quedó retirado.

Antes de desplegar:

- Copia la plantilla `.env.example` a `.env` sin sobrescribir una existente.
- Define credenciales y rutas absolutas del host.
- No versiones `.env` ni incluyas secretos en imágenes o documentación.
- Monta los logs en solo lectura en `log_viewer`.
- El usuario del grupo `docker` que ejecuta `check_vulnerabilidades` en el host
  equivale a root en el host: es administración de confianza, no aislamiento.
  Ningún contenedor del repositorio monta `/var/run/docker.sock`.

## Salud y rollback de log_viewer

`log_viewer` expone `GET /healthz` sin autenticación ni sesión (respuesta mínima `ok`) y su imagen declara `HEALTHCHECK` con `urllib` de Python, porque `python:3.12-slim` no trae `curl` ni `wget`. Docker Compose hereda ese healthcheck de la imagen.

Para saber qué imagen ejecuta el contenedor del servidor y su estado de salud:

```bash
cd extensiones/log_viewer
docker compose ps
docker compose config --images
docker inspect --format '{{.Config.Image}} {{.Image}} {{.State.Health.Status}}' "$(docker compose ps -q log-viewer)"
```

Antes de actualizar, etiqueta la imagen actual para poder volver a ella:

```bash
IMAGE=$(docker compose config --images | head -n1)
docker tag "$IMAGE" log-viewer:rollback
docker image inspect log-viewer:rollback --format '{{.Id}}'
```

`IMAGE` es la referencia que usa Compose (por defecto `<directorio>-log-viewer`, por ejemplo `log_viewer-log-viewer`). Tras el despliegue nuevo (`docker compose up -d --build`), si el contenedor no llega a `healthy` o falla:

```bash
docker tag log-viewer:rollback "$IMAGE"
docker compose up -d --no-build --force-recreate log-viewer
docker compose ps
```

La etiqueta `log-viewer:rollback` apunta a la imagen anterior hasta que se valide el despliegue; no la borres con `docker image prune` antes. Vuelve a calcular `IMAGE` si cambias de carpeta o de nombre de proyecto.

## Diagnóstico y problemas habituales

| Síntoma | Comprobación |
|---|---|
| Un self-check falla | Ejecuta el módulo directamente para ver el error y revisa que sus dependencias estén copiadas |
| No se envían correos | Verifica `EMISOR_CORREO`, `PASS_CORREO`, `SMTP_HOST`/`SMTP_PORT`, `EMAIL_GENERICO` o `to_email`; sin credenciales el daemon no mueve pendientes |
| Un JSON sigue en `CARPETA_ERRORES` | Es normal si falló algún envío o faltaba destinatario; se reintenta en la siguiente pasada |
| No aparecen logs en `log_viewer` | Comprueba `LOGS_PATH`, que el archivo se llame `control.log` o `<prefijo>_control.log`, y los permisos de lectura del usuario del contenedor |
| Rotaciones antiguas aparecen en el visor | Muévelas a `historico/` (ver `extensiones/log_viewer/README.md`) |
| `check_vulnerabilidades` devuelve 2 | Revisa el CLI de Docker, el binario Trivy 0.76.1, `PYTHONPATH`, los permisos de las rutas del `.env` y el log de control |
| `check_updates` marca `SIN_VERSION` | El archivo destino no tiene la cabecera `__version__` esperada o no se copió completo |

Los logs de control se configuran con `RUTA_CONTROL`, `LOG_NIVEL`,
`LOG_ROTACION_DIAS`, `LOG_BACKUPS`, `LOG_FMT` y `LOG_CONSOLE`. Con
`LOG_CONSOLE=1` la salida también va a stderr, útil para cron.

## Mantenimiento

- **Cambiar una utilidad**: actualiza su `# __version__` (SemVer simple),
  ejecuta su self-check y actualiza `utils/GUIA_IA.md`, `TUTORIAL.md` y
  `CHANGELOG.md` si cambia el comportamiento o la API.
- **Cambiar una extensión**: actualiza el `# __version__` de su `Dockerfile` o,
  en extensiones de host, de su script principal; ejecuta su self-check y
  actualiza su README y catálogos.
- **Añadir una utilidad o extensión**: sigue la estructura y convenciones
  existentes, añádela a los catálogos y a `scripts/validar.sh` si tiene
  self-check.
- **Antes de cerrar un cambio**: ejecuta `./scripts/validar.sh` y revisa que no
  se hayan añadido `.env`, logs, notificaciones, estado ni `__pycache__`.
- **Git**: no se hace `git add`/`git commit` sin autorización expresa; los
  commits son pequeños y alineados a un todo.
