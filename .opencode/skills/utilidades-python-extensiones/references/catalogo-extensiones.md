<!-- GENERADO por scripts/skills_sync.py. No editar a mano. -->
# Catálogo de extensiones

| Extensión | Versión | Modo | Contexto de build | Copia `utils/` | Para qué sirve |
|---|---|---|---|---|---|
| `check_vulnerabilidades` | 2.0.0 | host | `host` | no | Escanea las imágenes locales de Docker con Trivy y convierte las vulnerabilidades encontradas en ficheros JSON compatibles con `utils/error_system.py`. La extensión no actualiza ni elimina imágenes. |
| `enviar_notificaciones` | 1.1.3 | contenedor | `raiz_repo` | sí | Contenedor one-shot que ejecuta `utils/enviar_notificaciones.py` para despachar por correo los JSON pendientes generados por `error_system`. Está pensado para lanzarse desde cron o un systemd timer. |
| `log_viewer` | 1.0.3 | contenedor | `extension` | no | Visor web retro y de solo lectura para los logs generados por `utils/error_system.py`. El encabezado permite alternar entre los temas `retro.css` (oscuro) y `classic.css` (claro original), sin JavaScript. |

## `check_vulnerabilidades`

- Archivo versionado: `extensiones/check_vulnerabilidades/scanner.py` (2.0.0)
- Modo: `host`
- Contexto de build: `host`
- Dependencias Python: ninguna
- Variables de entorno: `CARPETA_ERRORES`, `ESTADO_FILE`, `IGNORAR_SIN_CORREGIR`, `IMAGENES`, `INCLUIR_DANGLING`, `INCLUIR_DETENIDOS`, `LOG_HISTORICO_DIR`, `LOG_PREFIJO`, `PROYECTO`, `RUTA_CONTROL`, `SEVERIDADES`, `SOLO_EN_USO`

## `enviar_notificaciones`

- Archivo versionado: `extensiones/enviar_notificaciones/Dockerfile` (1.1.3)
- Modo: `contenedor`
- Contexto de build: `raiz_repo`
- Dependencias Python: ninguna
- Variables de entorno: `CARPETA_ERRORES`, `EMAIL_GENERICO`, `EMISOR_CORREO`, `ENVIADOS_DIR`, `LOG_CONSOLE`, `PASS_CORREO`, `PROYECTO`, `RETENCION_HORAS`, `RUTA_CONTROL`, `SMTP_HOST`, `SMTP_PORT`

## `log_viewer`

- Archivo versionado: `extensiones/log_viewer/Dockerfile` (1.0.3)
- Modo: `contenedor`
- Contexto de build: `extension`
- Dependencias Python: `Flask>=3.0,<4`, `gunicorn>=23,<24`
- Variables de entorno: `ADMIN_PASSWORD`, `ADMIN_USERNAME`, `COOKIE_SECURE`, `LOGS_PATH`, `LOG_VIEWER_BIND`, `LOG_VIEWER_PORT`, `SECRET_KEY`
