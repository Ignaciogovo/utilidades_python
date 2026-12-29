<!-- GENERADO por scripts/skills_sync.py. No editar a mano. -->
# Catálogo de extensiones

| Extensión | Versión | Contexto de build | Copia `utils/` | Para qué sirve |
|---|---|---|---|---|
| `check_vulnerabilidades` | 1.0.1 | `raiz_repo` | sí | Escanea las imágenes locales de Docker con Trivy y convierte las vulnerabilidades encontradas en ficheros JSON compatibles con `utils/error_system.py`. La extensión no actualiza ni elimina imágenes. |
| `enviar_notificaciones` | 1.1.2 | `raiz_repo` | sí | Contenedor one-shot que ejecuta `utils/enviar_notificaciones.py` para despachar por correo los JSON pendientes generados por `error_system`. Está pensado para lanzarse desde cron o un systemd timer. |
| `log_viewer` | 1.0.1 | `extension` | no | Visor web retro y de solo lectura para los logs generados por `utils/error_system.py`. El encabezado permite alternar entre los temas `retro.css` (oscuro) y `classic.css` (claro original), sin JavaScript. |

## `check_vulnerabilidades`

- Dockerfile: `extensiones/check_vulnerabilidades/Dockerfile` (1.0.1)
- Contexto de build: `raiz_repo`
- Dependencias Python: ninguna
- Variables de entorno: `CARPETA_ERRORES`, `ESTADO_FILE`, `IGNORAR_SIN_CORREGIR`, `IMAGENES`, `INCLUIR_DANGLING`, `INCLUIR_DETENIDOS`, `LOG_HISTORICO_DIR`, `LOG_PREFIJO`, `PROYECTO`, `RUTA_CONTROL`, `RUTA_ESTADO_HOST`, `RUTA_LOGS_HOST`, `RUTA_NOTIFICACIONES_HOST`, `SEVERIDADES`, `SOLO_EN_USO`

## `enviar_notificaciones`

- Dockerfile: `extensiones/enviar_notificaciones/Dockerfile` (1.1.2)
- Contexto de build: `raiz_repo`
- Dependencias Python: ninguna
- Variables de entorno: `CARPETA_ERRORES`, `EMAIL_GENERICO`, `EMISOR_CORREO`, `ENVIADOS_DIR`, `LOG_CONSOLE`, `PASS_CORREO`, `PROYECTO`, `RETENCION_HORAS`, `RUTA_CONTROL`, `SMTP_HOST`, `SMTP_PORT`

## `log_viewer`

- Dockerfile: `extensiones/log_viewer/Dockerfile` (1.0.1)
- Contexto de build: `extension`
- Dependencias Python: `Flask>=3.0,<4`, `gunicorn>=23,<24`
- Variables de entorno: `ADMIN_PASSWORD`, `ADMIN_USERNAME`, `COOKIE_SECURE`, `LOGS_PATH`, `LOG_VIEWER_BIND`, `LOG_VIEWER_PORT`, `SECRET_KEY`
