---
name: Utilidades Python - Extensiones
description: Descubrir, configurar y desplegar las extensiones enviar_notificaciones, log_viewer y check_vulnerabilidades. Usar para contenedores, ejecución en host, variables de entorno, volúmenes, seguridad y relación con utils/.
---

# Extensiones

Las extensiones son aplicaciones independientes que complementan a `utils/`. Se copia la carpeta completa de cada extensión, no archivos sueltos. Consulta `references/catalogo-extensiones.md` para versiones, modos de ejecución, contextos de build y variables detectadas.

## Catálogo

| Extensión | Tipo | Responsabilidad |
|---|---|---|
| `enviar_notificaciones` | One-shot (contenedor) | Ejecuta `utils/enviar_notificaciones.py` dentro de una imagen Python |
| `log_viewer` | Servicio web (contenedor) | Visor de solo lectura de logs activos de `error_system` con login y filtros |
| `check_vulnerabilidades` | One-shot (host) | Escanea imágenes Docker locales con Trivy y genera JSON compatibles con `error_system`; sin contenedor ni `docker.sock` |

## Reglas de despliegue

- `enviar_notificaciones` copia `utils/` en el build: el contexto debe ser la raíz del repositorio y `utils/` debe estar presente.
- `log_viewer` es autocontenida: el contexto es su propia carpeta.
- `check_vulnerabilidades` se ejecuta directamente en el host con Python, CLI de Docker y Trivy 0.76.1; necesita `utils/` en la raíz del proyecto y `PYTHONPATH` apuntando a ella.
- Usa `.env` para configuración; nunca lo versiones ni lo metas en la imagen. Copia `.env.example` sin sobrescribir uno existente.
- Monta los logs en solo lectura en `log_viewer`.
- El usuario que ejecuta `check_vulnerabilidades` debe pertenecer al grupo `docker`, lo que equivale a root en el host: es administración de confianza, no aislamiento. No hay contenedor ni montaje de `/var/run/docker.sock`; no expongas el daemon por TCP.
- `log_viewer` solo lee `control.log` o `<prefijo>_control.log` en la carpeta montada; no lee `historico/` ni subcarpetas.
- `log_viewer` expone `GET /healthz` público y mínimo (sin sesión ni datos sensibles) para el `HEALTHCHECK` de la imagen; Compose lo hereda. El rollback está en `docs/operacion.md`.
- Los one-shot están pensados para cron o systemd; no los conviertas en bucles permanentes.

## Integración con utilidades

- `enviar_notificaciones` ejecuta `utils/enviar_notificaciones.py`; la semántica de errores y reintentos está en `utilidades-python-errores`.
- `check_vulnerabilidades` escribe JSON con `error_system`; después `enviar_notificaciones` puede despacharlos.
- `log_viewer` depende del formato de log de `error_system` 2.4.0.

## Self-checks

- `enviar_notificaciones`: `docker run --rm --entrypoint python enviar-notificaciones -m utils.enviar_notificaciones`.
- `log_viewer`: `python -m unittest discover -s .` dentro de su carpeta, con Flask instalado.
- `check_vulnerabilidades`: `PYTHONPATH=. python extensiones/check_vulnerabilidades/scanner.py --self-check` y `python -m unittest tests.test_check_vulnerabilidades -v`.

## Seguridad

Lee `references/seguridad.md` antes de desplegar en un servidor real.
