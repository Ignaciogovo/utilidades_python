# Guía para IAs — `extensiones/`

Referencia rápida de las extensiones de esta carpeta. Pensada para que una IA
las use en un proyecto que ya las tenga copiadas en su propio `extensiones/`
(o desplegadas por su cuenta).

A diferencia de `utils/` (ficheros `.py` que se copian uno a uno), una
extensión es una **carpeta completa**: una aplicación o servicio que complementa
a las utilidades, en contenedor o directamente en el host.

## Convenciones

- Cada subcarpeta de `extensiones/` es una extensión independiente.
- Se copia **la carpeta entera** de la extensión (o `extensiones/` completa),
  no archivo a archivo.
- Puede tener dependencias propias (`requirements.txt`); nunca se instalan en
  `utils/`.
- Las extensiones de contenedor tienen un **`Dockerfile`** y las de host su
  script principal, con la cabecera estándar
  `# extensiones-python:nombre` + `# __version__ = "X.Y.Z"`. Bump de versión
  cuando cambie cualquier cosa de la extensión (sus ficheros propios o los
  `utils/` que use). No quitar la cabecera.
- Configuración por env vars (`.env`); credenciales nunca en la imagen ni en
  el repo.
- Cada extensión documenta su despliegue en su propio directorio y tiene un
  self-check; córrelo antes de cerrar cualquier cambio en ella.

## Catálogo

| Extensión | Versión | Qué hace | Tipo |
|---|---|---|---|
| `enviar_notificaciones` | 1.1.3 | Contenedor one-shot que despacha por correo los JSON pendientes de `error_system` (envuelve `utils/enviar_notificaciones.py`) | one-shot (cron) |
| `log_viewer` | 1.0.2 | Visor web de solo lectura para los logs de control de `error_system`, con `/healthz` y `HEALTHCHECK` | servicio web |
| `check_vulnerabilidades` | 2.0.0 | Escáner one-shot de vulnerabilidades de imágenes Docker locales; genera JSON para `enviar_notificaciones` | one-shot en host (cron/systemd) |

## Despliegue mínimo por extensión

### `enviar_notificaciones`

Build con **contexto en la raíz del repo** (su Dockerfile hace `COPY utils/`,
así que necesita `utils/` junto a la carpeta de la extensión):

```bash
cd /ruta/al/repo
docker build -f extensiones/enviar_notificaciones/Dockerfile -t enviar-notificaciones .
```

Run one-shot (cron lo relanza cada N minutos):

```bash
docker run --rm --user "$(id -u):$(id -g)" --env-file .env -v $(pwd)/notificaciones:/app/notificaciones enviar-notificaciones
```

`--user` con el uid/gid del host evita archivos de root en el volumen; ese
usuario debe poder escribir en `notificaciones/` y en la ruta de
`RUTA_CONTROL` (por ejemplo, `./notificaciones/control.log` o montando `logs/`).

Self-check de la imagen (sin tocar nada):

```bash
docker run --rm --entrypoint python enviar-notificaciones -m utils.enviar_notificaciones
# → "enviar_notificaciones v1.2.2 OK"
```

Sin pendientes en `CARPETA_ERRORES` sale sin abrir SMTP. `RECEPTOR_CORREO`
no hace falta (el daemon lo setea solo). Las carpetas de errores, enviados y
logs se auto-crean. Un JSON solo se archiva en `enviados/` si se enviaron todos
sus correos; si falló uno o no había destinatario, se queda pendiente para el
siguiente cron.

### `log_viewer`

Autocontenida (build con contexto en su propia carpeta). Con Docker Compose:

```bash
cd extensiones/log_viewer
cp -n .env.example .env        # LOGS_PATH + credenciales
docker compose up -d --build
```

Sin Docker (tests + arranque local):

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m unittest discover -s .    # self-check
LOGS_DIR=/ruta/a/logs ADMIN_USERNAME=admin ADMIN_PASSWORD='frase-larga' \
  SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_urlsafe(48))') \
  COOKIE_SECURE=false .venv/bin/python app.py   # http://127.0.0.1:8080
```

Comportamiento: solo lee los archivos activos de la carpeta montada (no
subcarpetas, no `historico/`); un proyecto = un `control.log` o
`<prefijo>_control.log`; filtrado por proyecto/fechas/nivel/texto con
paginación; nunca modifica logs. Login con usuario/contraseña; `COOKIE_SECURE=false`
solo para HTTP local de pruebas. `GET /healthz` es público, sin sesión ni datos sensibles,
y alimenta el `HEALTHCHECK` de la imagen (Python `urllib`, sin `curl`/`wget`). El rollback
está en `docs/operacion.md`.

### `check_vulnerabilidades`

Se ejecuta en el **host**, sin contenedor ni montaje de `/var/run/docker.sock`.
Necesita Python, CLI de Docker, Trivy 0.76.1 instalado en el host y `utils/`
junto a `extensiones/`. Consulta el inventario con el CLI de Docker y reutiliza
`error_system` para crear los JSON que procesa `enviar_notificaciones`.

```bash
cd /opt/mi-proyecto
cp -n extensiones/check_vulnerabilidades/.env.example extensiones/check_vulnerabilidades/.env
set -a && . extensiones/check_vulnerabilidades/.env && set +a
PYTHONPATH=. python extensiones/check_vulnerabilidades/scanner.py
```

El usuario que ejecuta el escáner debe pertenecer al grupo `docker`, lo que
equivale a root en el host: es administración de confianza, no aislamiento.
Programación con cron/systemd, instalación verificada de Trivy, logs y rollback
en `extensiones/check_vulnerabilidades/README.md`.

Con `IMAGENES=TODAS` analiza una vez cada `ImageID` local con etiqueta. También
admite una lista separada por comas o patrones simples.

## Relación con `utils/`

- `enviar_notificaciones` copia `utils/` dentro de la imagen en el build: si
  copias esta extensión a otro sitio, necesitas también `utils/` al lado para
  construir (y esa copia se chequea con `utils/check_updates.py`).
- `check_vulnerabilidades` es de host y reutiliza `utils/` en tiempo de
  ejecución (`PYTHONPATH` apuntando a la raíz del proyecto); no tiene imagen.
- `log_viewer` es autocontenida, pero **lee el formato de log de
  `error_system` 2.4.0**: un fichero activo por proyecto, rotaciones fechadas
  en `historico/` fuera del escaneo. Un `LOG_PREFIJO` único por productor se
  ve como un proyecto distinto en el visor.

## Mantener copias actualizadas

```bash
# todas las extensiones
python extensiones/check_updates.py <ruta/extensiones/origen> <ruta/extensiones/destino>

# una sola (carpetas concretas de la extensión en ambos lados)
python extensiones/check_updates.py extensiones/log_viewer/ <ruta/destino>/log_viewer/
```

Estados y exit codes iguales que `utils/check_updates.py`: `OK` /
`DESACTUALIZADO` / `MAS_NUEVO_EN_DESTINO` / `FALTA_EN_DESTINO` /
`SIN_VERSION`; `0` todo OK, `1` hay problemas, `2` error de args/rutas o
modos mezclados (un lado extensión y otro carpeta `extensiones/`). Sin
argumentos corre el self-check.

## Env vars

| Variable | Usada por | Default | Notas |
|---|---|---|---|
| `EMISOR_CORREO` | `enviar_notificaciones` | — | Remitente SMTP (obligatorio) |
| `PASS_CORREO` | `enviar_notificaciones` | — | App password (obligatorio) |
| `SMTP_HOST` / `SMTP_PORT` | `enviar_notificaciones` | `smtp.gmail.com` / `587` | STARTTLS |
| `EMAIL_GENERICO` | `enviar_notificaciones` | — | `To` por defecto si el error no trae `to_email` |
| `CARPETA_ERRORES` | `enviar_notificaciones` | `./notificaciones/` | JSON pendientes (montar en volumen) |
| `ENVIADOS_DIR` | `enviar_notificaciones` | `<CARPETA_ERRORES>/enviados` | Destino tras procesar un JSON |
| `RETENCION_HORAS` | `enviar_notificaciones` | `24` | Horas en `enviados/` antes de borrar |
| `PROYECTO` | `enviar_notificaciones` | `desconocido` | Campo `origen` en trazas |
| `RUTA_CONTROL` | `enviar_notificaciones` | `./logs/control.log` | Log de control dentro del contenedor |
| `LOGS_PATH` | `log_viewer` (compose) | — | Ruta **absoluta** del host a la carpeta de logs; se monta `:ro` en `/logs` |
| `LOGS_DIR` | `log_viewer` | `/logs` | Carpeta de logs que lee la app (ya apuntada por compose) |
| `LOG_VIEWER_BIND` / `LOG_VIEWER_PORT` | `log_viewer` (compose) | `127.0.0.1` / `8080` | Bind del puerto publicado |
| `ADMIN_USERNAME` | `log_viewer` | — | Usuario del login (obligatorio) |
| `ADMIN_PASSWORD` | `log_viewer` | — | Mínimo 12 caracteres (obligatorio) |
| `SECRET_KEY` | `log_viewer` | — | Mínimo 32 caracteres; genera con `secrets.token_urlsafe(48)` |
| `COOKIE_SECURE` | `log_viewer` | `true` | `false` solo para pruebas por HTTP local |
| `IMAGENES` | `check_vulnerabilidades` | `TODAS` | Imágenes locales, lista separada por comas o patrones |
| `CARPETA_ERRORES` | `check_vulnerabilidades` | `./notificaciones/` | Carpeta de los JSON de notificación |
| `RUTA_CONTROL` | `check_vulnerabilidades` | `./logs/control.log` | Log del escáner |
| `LOG_HISTORICO_DIR` | `check_vulnerabilidades` | junto a `RUTA_CONTROL` | Carpeta de rotaciones del log |
| `LOG_PREFIJO` | `check_vulnerabilidades` | — | Prefijo del log y de los JSON |
| `ESTADO_FILE` | `check_vulnerabilidades` | `./estado/estado.json` | Estado anti-repetición (se poda cada pasada) |
| `SEVERIDADES` | `check_vulnerabilidades` | `HIGH,CRITICAL` | Severidades que pasa a Trivy |
| `IGNORAR_SIN_CORREGIR` | `check_vulnerabilidades` | `1` | Excluye vulnerabilidades sin parche conocido |
| `INCLUIR_DANGLING` | `check_vulnerabilidades` | `0` | Incluye imágenes sin etiqueta (`<none>`) |
| `SOLO_EN_USO` | `check_vulnerabilidades` | `1` | Solo imágenes usadas por contenedores |
| `INCLUIR_DETENIDOS` | `check_vulnerabilidades` | `0` | Incluye contenedores detenidos al buscar imágenes |

## Reglas de oro

- **Copia la carpeta de la extensión entera**, no ficheros sueltos.
- **`.env` nunca se commitea** ni entra en la imagen.
- **Los logs se montan en solo lectura** (`:ro`).
- **Las dependencias de una extensión no se instalan en `utils/`.**
- **Bump del `# __version__`** en el `Dockerfile` o, en extensiones de host,
  en su script principal; `check_updates` lo lee.
- **Self-check antes de cerrar** un cambio en una extensión.

Esta guía es autocontenida: asume que solo tienes esta carpeta
(`extensiones/`) y las extensiones que lista el catálogo. Para detalle de
despliegue mira el `README.md` de cada extensión.
