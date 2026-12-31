# Extensiones

`utils/` contiene utilidades Python reutilizables; `extensiones/` contiene aplicaciones que las complementan, en contenedor o directamente en el host. Cada extensión documenta su configuración y despliegue en su propio directorio; algunas usan archivos de `utils/`.

| Extensión | Versión | Qué hace | Documentación |
|---|---|---|---|
| `enviar_notificaciones/` | 1.1.3 | Despacha por correo los JSON generados por `utils/enviar_notificaciones.py`. | [README.md](enviar_notificaciones/README.md) |
| `log_viewer/` | 1.0.3 | Visor web de solo lectura para los logs de control, con `/healthz`. | [README.md](log_viewer/README.md) |
| `check_vulnerabilidades/` | 2.0.0 | Escanea imágenes Docker locales con Trivy en el host y genera notificaciones compatibles con `error_system`. Sin contenedor ni `docker.sock`. | [README.md](check_vulnerabilidades/README.md) |

Las extensiones pueden tener dependencias propias; no se instalan en `utils/`.

Las extensiones de contenedor versionan su `Dockerfile` y las de host su script principal, siempre con la cabecera `# extensiones-python:nombre` + `# __version__` (bump en cualquier cambio de comportamiento o archivos). Referencia rápida para IAs en [GUIA_IA.md](GUIA_IA.md). Para saber si una copia en otro proyecto está desactualizada (una extensión o `extensiones/` entera):

```bash
python extensiones/check_updates.py <extensiones_origen> <extensiones_destino>
```
