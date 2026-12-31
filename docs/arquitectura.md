# Arquitectura

## Visión general

`utilidades_python` tiene dos capas independientes:

- **`utils/`**: módulos Python reutilizables que se copian archivo a archivo
  en el `utils/` de otro proyecto. Solo usan la biblioteca estándar.
- **`extensiones/`**: aplicaciones y servicios que complementan a las
  utilidades, en contenedor o en el host. Cada extensión es una carpeta
  autocontenida con su documentación y su versión.

```mermaid
flowchart LR
    U["utils/ (módulos copiables)"]
    P["Proyecto destino"]
    ENV["extensiones/enviar_notificaciones"]
    CV["extensiones/check_vulnerabilidades"]
    LV["extensiones/log_viewer"]
    SMTP["SMTP"]
    DOCKER["Docker CLI (host)"]
    TRIVY["Trivy (host)"]
    FS["Ficheros: JSON y logs"]

    U --> P
    U --> ENV
    U --> CV
    ENV --> SMTP
    ENV --> FS
    CV --> DOCKER
    CV --> TRIVY
    CV --> FS
    LV --> FS
```

`enviar_notificaciones` copia `utils/` dentro de la imagen durante el build;
`check_vulnerabilidades` reutiliza `utils/` en el host con `PYTHONPATH`;
`log_viewer` es autocontenida. Las decisiones significativas están en
[`docs/adr/README.md`](adr/README.md).

## Componentes de `utils/`

| Módulo | Responsabilidad | Dependencias internas |
|---|---|---|
| `csv_writer.py` | Leer y escribir CSV con cabeceras y modos `w`/`a` | — |
| `text_writer.py` | Leer y escribir texto plano con append limpio | — |
| `json_writer.py` | Leer y escribir JSON creando carpetas padre | — |
| `time_utils.py` | Convertir y validar fechas `YYYYMMDD` / `YYYY-MM-DD` | — |
| `error_system.py` | Validar, fabricar y registrar errores en JSON; log de control con rotación | `json_writer` |
| `enviar_correo.py` | Enviar un correo por SMTP con STARTTLS | — |
| `enviar_notificaciones.py` | One-shot que despacha los JSON de error y los archiva | `enviar_correo`, `error_system`, `json_writer` |
| `check_updates.py` | Comparar versiones entre este repo y una copia destino | — |

Cada módulo expone su self-check con `python -m utils.<módulo>` y su versión
en la cabecera `# utilidades-python:nombre` + `# __version__`.

## Componentes de `extensiones/`

| Extensión | Tipo | Responsabilidad |
|---|---|---|
| `enviar_notificaciones/` | One-shot (cron/systemd) | Ejecuta `utils/enviar_notificaciones.py` dentro de una imagen Python |
| `log_viewer/` | Servicio web | Lee logs activos de `error_system` y los muestra con login y filtros |
| `check_vulnerabilidades/` | One-shot en host (cron/systemd) | Consulta imágenes locales con el CLI de Docker, las escanea con Trivy y genera JSON compatibles con `error_system`; sin contenedor ni `docker.sock` |
| `check_updates.py` | CLI | Compara versiones de extensiones entre origen y destino |

Las extensiones de contenedor versionan su `Dockerfile` y las de host su script
principal, con la cabecera `# extensiones-python:nombre` + `# __version__`. El
bump es obligatorio cuando cambia cualquier archivo de la extensión, incluidos
los `utils/` que use.

## Flujos principales

### Productor de errores → notificación por correo

```mermaid
sequenceDiagram
    participant App as Aplicación productora
    participant ES as utils/error_system.py
    participant FS as CARPETA_ERRORES
    participant EN as utils/enviar_notificaciones.py
    participant SMTP as Servidor SMTP
    participant ENV as ENVIADOS_DIR

    App->>ES: registrar_errores(...)
    ES->>FS: escribe errores_*.json
    EN->>FS: lee pendientes *errores_*.json
    EN->>SMTP: envía correos con notificacion.email=true
    alt todos los correos enviados
        EN->>ENV: mueve el JSON
    else fallo o sin destinatario
        EN-->>FS: deja el JSON para reintentar
    end
```

- `error_system.registrar_errores()` escribe un JSON por llamada con schema v1
  (v1.1 añade `from_email`/`to_email` opcionales por error).
- `enviar_notificaciones.procesar()` borra primero los JSON de `ENVIADOS_DIR`
  con más de `RETENCION_HORAS`, procesa los pendientes y archiva cada fichero
  solo si todos sus correos se enviaron.
- Sin pendientes no abre SMTP; sin credenciales no mueve nada.

### Escaneo de vulnerabilidades

```mermaid
flowchart LR
    CV["check_vulnerabilidades/scanner.py (host)"]
    D["Docker CLI"]
    T["Trivy (host)"]
    S["Estado anti-repetición"]
    J["JSON en CARPETA_ERRORES"]
    EN["enviar_notificaciones"]

    CV --> D
    CV --> T
    CV --> S
    CV --> J
    J --> EN
```

- Consulta contenedores/imágenes con el CLI de Docker en el host, con timeouts.
- Ejecuta el binario de Trivy del host y agrupa los hallazgos por imagen.
- Guarda en `ESTADO_FILE` las claves ya notificadas y poda las de imágenes o
  hallazgos desaparecidos; conserva las de imágenes cuyo escaneo falló.
- Genera un resumen JSON por imagen con vulnerabilidades nuevas; sin
  vulnerabilidades no escribe notificación.
- Códigos de salida: `0` sin vulnerabilidades, `1` con vulnerabilidades,
  `2` fallo de Docker o del análisis.

### Visor de logs

- `log_viewer/log_reader.py` descubre en la carpeta montada solo los archivos
  activos `control.log` o `<prefijo>_control.log`; ignora subcarpetas como
  `historico/`.
- `log_viewer/app.py` sirve la interfaz Flask con login, filtros por proyecto,
  fechas, nivel y texto, y paginación. No modifica los logs.
- El contenedor corre como usuario no-root y monta los logs en solo lectura.

## Configuración y persistencia

- Toda la configuración se pasa por variables de entorno (`.env` por
  extensión o entorno del proyecto destino). Las credenciales nunca se
  versionan; `.env` está en `.gitignore`.
- `utils/error_system.py` concentra la configuración de errores y logs:
  `CARPETA_ERRORES`, `PROYECTO`, `LOG_PREFIJO`, `RUTA_CONTROL`,
  `LOG_HISTORICO_DIR`, `LOG_NIVEL`, `LOG_ROTACION_DIAS`, `LOG_BACKUPS`,
  `LOG_FMT` y `LOG_CONSOLE`.
- `utils/enviar_notificaciones.py` usa `CARPETA_ERRORES`, `ENVIADOS_DIR`,
  `RETENCION_HORAS`, `EMAIL_GENERICO` y las credenciales SMTP de
  `enviar_correo`.
- La lista completa de variables por utilidad está en
  [`../utils/GUIA_IA.md`](../utils/GUIA_IA.md); la de extensiones, en
  [`../extensiones/GUIA_IA.md`](../extensiones/GUIA_IA.md).

## Integraciones externas

- **SMTP** (Gmail por defecto, configurable con `SMTP_HOST`/`SMTP_PORT`) para
  `enviar_correo` y `enviar_notificaciones`.
- **CLI de Docker** y **Trivy 0.76.1** en el host para
  `check_vulnerabilidades`; ningún contenedor monta `/var/run/docker.sock`.
- **Sistema de archivos** para JSON de errores, logs de control, rotaciones
  históricas y estado anti-repetición.
- **Docker Compose** para `log_viewer`; `enviar_notificaciones` se documenta con
  `docker run` porque es one-shot y `check_vulnerabilidades` con cron/systemd del
  host.
