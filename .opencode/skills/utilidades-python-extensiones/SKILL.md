---
name: Utilidades Python - Extensiones Docker
description: Descubrir, configurar y desplegar las extensiones Docker enviar_notificaciones, log_viewer y check_vulnerabilidades. Usar para contextos de build, Compose, variables de entorno, volúmenes, seguridad y relación con utils/.
---

# Extensiones Docker

Las extensiones son aplicaciones independientes que complementan a `utils/`. Se copia la carpeta completa de cada extensión, no archivos sueltos. Consulta `references/catalogo-extensiones.md` para versiones, contextos de build y variables detectadas.

## Catálogo

| Extensión | Tipo | Responsabilidad |
|---|---|---|
| `enviar_notificaciones` | One-shot | Ejecuta `utils/enviar_notificaciones.py` dentro de una imagen Python |
| `log_viewer` | Servicio web | Visor de solo lectura de logs activos de `error_system` con login y filtros |
| `check_vulnerabilidades` | One-shot | Escanea imágenes Docker locales con Trivy y genera JSON compatibles con `error_system` |

## Reglas de despliegue

- `enviar_notificaciones` y `check_vulnerabilidades` copian `utils/` en el build: el contexto debe ser la raíz del repositorio y `utils/` debe estar presente.
- `log_viewer` es autocontenida: el contexto es su propia carpeta.
- Usa `.env` para configuración; nunca lo versiones ni lo metas en la imagen. Copia `.env.example` sin sobrescribir uno existente.
- Monta los logs en solo lectura en `log_viewer`.
- `check_vulnerabilidades` necesita `/var/run/docker.sock`; equivale a acceso de administrador del host. Úsalo solo en servidor de confianza y no expongas el socket por TCP.
- `log_viewer` solo lee `control.log` o `<prefijo>_control.log` en la carpeta montada; no lee `historico/` ni subcarpetas.
- Los one-shot están pensados para cron o systemd; no los conviertas en bucles permanentes.

## Integración con utilidades

- `enviar_notificaciones` ejecuta `utils/enviar_notificaciones.py`; la semántica de errores y reintentos está en `utilidades-python-errores`.
- `check_vulnerabilidades` escribe JSON con `error_system`; después `enviar_notificaciones` puede despacharlos.
- `log_viewer` depende del formato de log de `error_system` 2.4.0.

## Self-checks

- `enviar_notificaciones`: `docker run --rm --entrypoint python enviar-notificaciones -m utils.enviar_notificaciones`.
- `log_viewer`: `python -m unittest discover -s .` dentro de su carpeta, con Flask instalado.
- `check_vulnerabilidades`: `docker run --rm --entrypoint python check-vulnerabilidades scanner.py --self-check` o `PYTHONPATH=. python extensiones/check_vulnerabilidades/scanner.py --self-check`.

## Seguridad

Lee `references/seguridad.md` antes de desplegar en un servidor real.
