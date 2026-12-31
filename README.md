# utilidades-python

Librería raíz de utilidades Python reutilizables, pensada para copiarse archivo
a archivo en distintos proyectos personales, junto con extensiones que las
complementan (en contenedor o en el host).

## Qué problema resuelve

Evita reescribir lógica común en cada proyecto: lectura/escritura de CSV, JSON
y texto, fechas, sistema unificado de errores y logs, envío de correo,
notificaciones one-shot y comprobación de versiones. Las extensiones añaden un
visor web de logs y un escáner de vulnerabilidades de imágenes Docker.

## Características principales

- Utilidades Python autocontenidas (solo stdlib) que se copian archivo a archivo.
- Self-check ejecutable en cada utilidad: `python -m utils.<módulo>`.
- Versionado SemVer en la cabecera de cada módulo y comparador de copias.
- Extensiones independientes, en contenedor o en host, con su propia versión.
- Documentación separada por audiencia: overview, tutorial, arquitectura,
  operación y guías rápidas para agentes de IA.

## Tecnologías

- Python 3.11+ (stdlib en `utils/`).
- Flask + Gunicorn en `log_viewer`.
- Docker y Docker Compose para las extensiones en contenedor.
- CLI de Docker, Trivy y usuario en el grupo `docker` para `check_vulnerabilidades` en el host.
- SMTP (Gmail por defecto, configurable) en correo y notificaciones.

## Requisitos

- Python 3.11 o superior.
- Docker y Docker Compose para las extensiones en contenedor y para el CLI de Docker del escáner.
- Trivy 0.76.1 y pertenencia al grupo `docker` si ejecutas `check_vulnerabilidades`.
- Flask/Gunicorn solo para ejecutar `log_viewer` sin Docker.

## Quickstart

1. **[Instala las utilidades que necesites](TUTORIAL.md#instalar-una-utilidad-en-tu-proyecto)**
   — copia archivo a archivo al `utils/` de tu proyecto (no es un paquete pip).
   Ojo a [las dependencias](TUTORIAL.md#dependencias-entre-utilidades):
   `error_system` necesita `json_writer`, y `enviar_notificaciones` necesita
   `enviar_correo`, `error_system` y `json_writer`.
2. **[Configura las variables de entorno](TUTORIAL.md#diccionario-de-variables-de-entorno)**
   — carpeta de errores, log de control, credenciales SMTP, etc.
3. **[Escribe tu `main.py`](TUTORIAL.md#ejemplo-real-scraper-con-notificación)**
   — importa como `from utils.<utilidad> import ...`.
4. **[Mantén tus copias actualizadas](TUTORIAL.md#comprobar-si-tus-copias-están-actualizadas)**
   — `python utils/check_updates.py` detecta versiones desactualizadas.

> **Receta típica:** `csv_writer` + `json_writer` + `error_system` cubren
> scraper + estado + errores + trazas. Añade `enviar_correo` si quieres
> despachar alertas por email.

## Estructura del repositorio

```text
.
├── README.md              # esta puerta de entrada
├── AGENTS.md              # contexto y reglas para agentes de IA
├── TUTORIAL.md            # guía detallada por utilidad
├── CHANGELOG.md           # historial de cambios
├── LICENSE                # licencia MIT
├── docs/                  # arquitectura, operación y skills
├── scripts/               # validación y sincronización de skills
├── .opencode/skills/      # skills para agentes OpenCode
├── utils/                 # utilidades Python copiables
└── extensiones/           # aplicaciones y servicios (contenedor o host)
```

## Documentación

- [`TUTORIAL.md`](TUTORIAL.md) — instalación, API completa, ejemplos reales y
  errores comunes por utilidad.
- [`docs/arquitectura.md`](docs/arquitectura.md) — componentes, dependencias y
  flujos de ejecución.
- [`docs/adr/README.md`](docs/adr/README.md) — decisiones significativas
  registradas como ADR.
- [`docs/operacion.md`](docs/operacion.md) — validación, estrategia de pruebas,
  despliegue, diagnóstico y mantenimiento.
- [`docs/state.md`](docs/state.md) — registro único de estado, nivel y deuda
  del proyecto.
- [`docs/skills.md`](docs/skills.md) — arquitectura, uso, distribución y
  actualización de las skills para agentes.
- [`CHANGELOG.md`](CHANGELOG.md) — historial de cambios.
- [`utils/GUIA_IA.md`](utils/GUIA_IA.md) — referencia rápida de la API de
  `utils/` para agentes de IA.
- [`extensiones/README.md`](extensiones/README.md) y
  [`extensiones/GUIA_IA.md`](extensiones/GUIA_IA.md) — catálogo y referencia de
  extensiones.

## Utilidades disponibles

| Archivo | Versión | Para qué sirve | Cuándo copiarlo |
|---|---|---|---|
| `utils/csv_writer.py` | 1.0.0 | Leer/escribir CSV con control de cabeceras y modos (`w`/`a`) | Siempre que escribas CSVs a fichero |
| `utils/text_writer.py` | 1.0.1 | Leer/escribir ficheros de texto plano con append limpio (sin `\n` espurio en archivo nuevo) | Cuando necesites logs o `.txt` simples |
| `utils/json_writer.py` | 1.0.1 | Leer/escribir JSON creando carpetas padre y con append dict/list | Cuando persistas estado o config en JSON |
| `utils/error_system.py` | 2.4.0 | Sistema unificado de errores y logs: validación, fabricación, registro a JSON, trazas con rotación a histórico, consulta por clave | Cuando quieras registrar errores y/o dejar trazas de control |
| `utils/time_utils.py` | 1.0.0 | Conversión entre `date` y strings `YYYYMMDD` (compacto) / `YYYY-MM-DD` (extendido) y validación | Cuando manejes fechas en formato compacto |
| `utils/enviar_correo.py` | 1.0.3 | Envío de correo vía SMTP (Gmail por defecto) con soporte texto/HTML, lee de env vars | Cuando necesites enviar correo desde un script o un daemon |
| `utils/enviar_notificaciones.py` | 1.2.2 | Daemon one-shot que despacha los JSON de `error_system` por correo y archiva solo los enviados del todo | Cuando ya produzcas notificaciones JSON y quieras un orquestador que las envíe |
| `utils/check_updates.py` | 1.0.0 | Compara versiones entre este repo y un proyecto destino | Cuando tengas 2+ proyectos con copias de las utilidades |

Todos los `.py` tienen un **self-check ejecutable**: `python -m utils.nombre_archivo`
(sin args corre el self-check; con `<origen> <destino>` corre `check_updates`).

## Extensiones disponibles

| Extensión | Versión | Qué hace |
|---|---|---|
| `enviar_notificaciones/` | 1.1.3 | Despacha por correo los JSON generados por `utils/enviar_notificaciones.py` |
| `log_viewer/` | 1.0.3 | Visor web de solo lectura para los logs de control, con `/healthz` |
| `check_vulnerabilidades/` | 2.0.0 | Escanea imágenes Docker locales con Trivy en el host y genera notificaciones compatibles con `error_system` |

Cada extensión documenta su configuración y despliegue en su propio `README.md`.
Detalles en [`extensiones/README.md`](extensiones/README.md).

## Schema JSON v1 de errores

Formato que produce `registrar_errores()` y que consume el daemon externo:

```json
{
  "schema_version": "1.0",
  "timestamp_creacion": "2026-07-10T09:30:00",
  "origen": "nombre_proyecto_o_proceso",
  "errores": [
    {
      "tipo": "aviso | stop | info",
      "texto": "descripción legible del error",
      "timestamp": "2026-07-10T09:25:00",
      "dia": "2026-07-10",
      "notificacion": {
        "email": true,
        "log": true,
        "bbdd": false
      },
      "contexto": { "cualquier_campo_extra": "..." }
    }
  ]
}
```

El campo `contexto` es el punto de extensión: cada proyecto añade aquí sus
datos específicos sin romper el schema. El schema v1.1 añade `from_email` y
`to_email` opcionales por error.

Cada llamada a `registrar_errores()` produce **un fichero por timestamp**:
`errores_YYYYMMDD_HHMMSS_ffffff.json` dentro de `CARPETA_ERRORES` (default
`./notificaciones/`). El daemon los procesa y los archiva o borra según
corresponda.

## Convención de versionado

SemVer simple:

- `MAJOR` (1.0.0 → 2.0.0) — cambia la API pública, no es drop-in.
- `MINOR` (1.0.0 → 1.1.0) — añade método o función compatible con la API existente.
- `PATCH` (1.0.0 → 1.0.1) — fix de bug sin cambios de API.

`check_updates.py` usa comparación numérica de tuplas:
`tuple(int(x) for x in v.split("."))`. No valida SemVer estricto, solo el
formato `X.Y.Z`.

El contrato de versión del proyecto es la cabecera `# __version__` de cada
módulo o extensión y `CHANGELOG.md`. **No se crean etiquetas (tags) de Git**;
la trazabilidad se apoya en el historial y el `CHANGELOG.md` (decisión
registrada en `docs/state.md`).

## Estado y limitaciones conocidas

- **No escribe en BBDD**: el registro en BBDD es responsabilidad del daemon
  externo que consuma los JSON.
- **No es un paquete pip**: se copia archivo a archivo a `utils/` del proyecto
  destino, no se instala.
- **No usa pytest**: cada utilidad tiene un self-check ejecutable; hay tests con
  `unittest` en `tests/` y en `extensiones/log_viewer/`.
- **CI**: `.github/workflows/validacion.yml` ejecuta la misma puerta que
  `scripts/validar.sh` con acciones y herramientas fijadas; su ejecución
  remota requiere push y queda pendiente de evidencia en esta validación.
- **`enviar_correo` envía un único correo** (low-level, sin cola);
  `enviar_notificaciones` es el orquestador one-shot que lee los JSON
  pendientes, los despacha, los archiva y los borra tras `RETENCION_HORAS`.
- **`log_viewer` carga el archivo activo en memoria** para paginar; para logs
  muy grandes conviene reducir `LOG_ROTACION_DIAS` o cambiar el lector a
  lectura por bloques.
- **`check_vulnerabilidades` se ejecuta en el host** sin contenedor ni
  `/var/run/docker.sock`; usa el CLI de Docker y Trivy. El usuario del grupo
  `docker` equivale a root en el host: es administración de confianza, no
  aislamiento.

## Licencia

MIT. Ver [`LICENSE`](LICENSE).
