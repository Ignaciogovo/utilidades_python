<!-- GENERADO por scripts/skills_sync.py. No editar a mano. -->
# Catálogo de utilidades

| Utilidad | Versión | Skill responsable | Dependencias internas | Para qué sirve |
|---|---|---|---|---|
| `check_updates` | 1.0.0 | `utilidades-python-mantenimiento` | — | Compara versiones de utilidades entre el repo origen y un proyecto destino |
| `csv_writer` | 1.0.0 | `utilidades-python-archivos` | — | Escritura/lectura simple de CSV con control de cabeceras y modos |
| `enviar_correo` | 1.0.2 | `utilidades-python-correo` | — | Envío de correo vía SMTP (Gmail por defecto) con soporte texto/HTML |
| `enviar_notificaciones` | 1.2.1 | `utilidades-python-errores` | enviar_correo, error_system, json_writer | Daemon one-shot que despacha JSONs de error_system por correo y los archivos en `enviados/`, borrándolos tras N horas. |
| `error_system` | 2.4.0 | `utilidades-python-errores` | json_writer | Sistema unificado de gestión de errores y logs (validación + registro + consulta + trazas de control) |
| `json_writer` | 1.0.1 | `utilidades-python-archivos` | — | Escritura/lectura simple de JSON con creación automática de carpetas |
| `text_writer` | 1.0.1 | `utilidades-python-archivos` | — | Escritura/append simple de ficheros de texto plano |
| `time_utils` | 1.0.0 | `utilidades-python-fechas` | — | Utilidades de conversión y validación de fechas (formato compacto YYYYMMDD y extendido YYYY-MM-DD) |

## Herramientas de mantenimiento

| Herramienta | Skill responsable |
|---|---|
| `extensiones/check_updates.py` | `utilidades-python-mantenimiento` |
| `scripts/validar.sh` | `utilidades-python-mantenimiento` |

## Extensiones Docker

| Extensión | Versión | Skill responsable |
|---|---|---|
| `check_vulnerabilidades` | 1.0.1 | `utilidades-python-extensiones` |
| `enviar_notificaciones` | 1.1.1 | `utilidades-python-extensiones` |
| `log_viewer` | 1.0.1 | `utilidades-python-extensiones` |
