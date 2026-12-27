# Changelog

Historial de cambios del repositorio. Las entradas más recientes van arriba.

### json_writer 1.0.1 — escritura atómica

- `utils/json_writer.py` **v1.0.1**: escritura atómica (temporal + `os.replace`), interfaz intacta.

### enviar_correo 1.0.3 — verificación STARTTLS

- `utils/enviar_correo.py` **v1.0.3**: verifica certificado y hostname en STARTTLS con contexto SSL por defecto, sin cambios de API. `utils/enviar_notificaciones.py` **v1.2.2** y extensión `enviar_notificaciones` **1.1.2** acompañan el cambio.

### enviar_notificaciones 1.2.1 — despacho seguro

- `utils/enviar_notificaciones.py` **v1.2.1**: asunto en una sola línea (primeras 50 letras del texto); no borra pendientes si `ENVIADOS_DIR` coincide con `CARPETA_ERRORES`; borra en `enviados/` solo `*errores_*.json`; ignora payloads que no sean objetos; lock de fichero para evitar pasadas simultáneas.
- `utils/enviar_correo.py` **v1.0.2**: el asunto elimina saltos de línea antes de construir el mensaje.
- Extensión `enviar_notificaciones` **1.1.1**: bump del `Dockerfile` porque cambian las utilidades copiadas.
- `scripts/skills_sync.py`: ignora los directorios de runtime declarados en el `.gitignore` de cada extensión (logs, notificaciones, estado).
- Tests de regresión en `tests/test_flujo_errores.py` y `tests/test_skills_sync.py`.

### Sistema de skills para agentes

- Nuevas skills en `.opencode/skills/` para descubrir y reutilizar utilidades y extensiones: entrada, archivos, errores, correo, fechas, mantenimiento y extensiones Docker.
- `scripts/skills_sync.py`: catálogo y API generados desde el código, detección de cambios por hashes/AST, verificación de ejemplos y símbolos, instalación por configuración `skills` de OpenCode y snapshot con commit/estado `dirty`.
- `docs/skills.md`: arquitectura, distribución, actualización y mantenimiento del sistema.
- `scripts/validar.sh` incorpora la verificación de skills y sus tests.
- Correcciones documentales: `SMTP_PORT` solo usa STARTTLS, `from_email` no lo consume el daemon y se actualiza el comportamiento de reintentos de `enviar_notificaciones`.

### Normalización de documentación y estructura

- README.md queda como puerta de entrada; el changelog se mueve a este archivo.
- Nueva documentación de arquitectura y operación en `docs/`.
- `extensiones/enviar_notificaciones/doc.txt` renombrado a `README.md`.
- Añadidos `LICENSE` (MIT) y `scripts/validar.sh`.

### enviar_notificaciones 1.2.0 — reintento de envíos fallidos

- `utils/enviar_notificaciones.py` **v1.2.0**: un fichero JSON solo se mueve a
  `ENVIADOS_DIR` si **todos** sus correos se enviaron. Si falla alguno, se queda
  en `CARPETA_ERRORES` y la siguiente ejecución de cron/systemd lo reintenta
  completo (pueden duplicarse los correos ya enviados, pero no se pierde el aviso).
  Tampoco se archiva un error sin `to_email` ni `EMAIL_GENERICO`. Self-check
  ampliado con ambos casos.
- `utils/enviar_correo.py` **v1.0.1**: `smtplib.SMTP(..., timeout=30)` para no
  acumular procesos colgados cuando el servidor no responde. Sin cambios de API.
- Extensión `enviar_notificaciones` **1.1.0**: bump del `Dockerfile` porque la
  imagen copia `utils/` y las dos utilidades de arriba cambiaron; catálogos
  actualizados. El contenedor sigue siendo one-shot.

### extensiones 1.0.0 — guía para IAs + check_updates de extensiones

- Las dos extensiones versionan su `Dockerfile` con la cabecera `# extensiones-python:nombre` + `# __version__ = "1.0.0"`; bump en cualquier cambio que entre en la imagen (ficheros propios o `utils/` que copie el build).
- `extensiones/check_updates.py` v1.0.0 (nuevo): compara versiones de extensiones entre este repo y una copia destino — una extensión concreta (sus dos carpetas) o `extensiones/` entera. Mismos estados y exit codes que `utils/check_updates.py`; sin args corre self-check.
- `extensiones/GUIA_IA.md` (nuevo): referencia rápida para IAs — convenciones, catálogo, despliegue mínimo por extensión, relación con `utils/` y diccionario de env vars.

### extensiones 1.0.1 — actualización de paquetes de imagen

- Ambas imágenes actualizan los paquetes Debian durante el build y eliminan `pip` del runtime, que no se necesita para ejecutar las extensiones.
- Versiones de los Dockerfiles y catálogos actualizadas a `1.0.1`.

### check_vulnerabilidades 1.0.1 — escáner de imágenes Docker

- Nueva extensión one-shot basada en Trivy: analiza imágenes locales, reutiliza `error_system` y genera JSON para `enviar_notificaciones`.
- Por defecto analiza solo imágenes usadas por contenedores activos y conserva estado para no repetir avisos sin cambios.

### error_system 2.4.0 — rotaciones en histórico

- Mantiene un único log activo por proyecto y mueve las rotaciones fechadas a `historico/` (o `LOG_HISTORICO_DIR`).
- `LOG_ROTACION_DIAS` controla el intervalo y su nuevo default es 90; `LOG_BACKUPS` limita las rotaciones archivadas (4 por defecto).
- El visor solo lee el archivo activo; el histórico queda fuera de la carpeta vigilada.

### error_system 2.3.0 — `LOG_PREFIJO`

- `utils/error_system.py` **v2.3.0** (no breaking):
  - Nuevo env var `LOG_PREFIJO` (opcional). Si se setea, se antepone al nombre de
    ficheros log y JSON: `LOG_PREFIJO=mi_app` → log `mi_app_control.log`,
    JSON `mi_app_errores_YYYYMMDD_HHMMSS_ffffff.json`. Sin prefijo: `control.log`,
    `errores_...json` (comportamiento anterior).
  - `RUTA_CONTROL` default ahora interpola `LOG_PREFIJO`: `./logs/{LOG_PREFIJO}_control.log`
    (o `./logs/control.log` si no se setea). Si la tenías seteada explícitamente, tu
    valor sigue ganando.
  - `enviar_notificaciones` (v1.1.0+) usa glob `*errores_*.json` → detecta JSONs
    con o sin prefijo.
- Docs (TUTORIAL, GUIA_IA, README): `LOG_PREFIJO` en diccionario de env vars,
  nota de migración 2.2.1→2.3.0, defaults actualizados.

### enviar_notificaciones 1.1.0 — simplificación + fix `RECEPTOR_CORREO`

- `utils/enviar_notificaciones.py` **v1.1.0**:
  - **Fix bug**: con credenciales reales en `.env` (`EMISOR_CORREO`+`PASS_CORREO`) pero **sin `RECEPTOR_CORREO`** — cosa natural, los destinatarios llegan por error — el daemon revienta porque `EmailWriter.conectar()` exige `RECEPTOR_CORREO` no vacío. El self-check con stub no lo detectaba (falso positivo). Ahora: `os.environ.setdefault("RECEPTOR_CORREO", "noreply@localhost")` antes de `EmailWriter()` — los `To` reales se sobrescriben por llamada.
  - **Nuevo test en self-check**: `unittest.mock.patch("smtplib.SMTP")` con SMTP real mockeado y `RECEPTOR_CORREO=""` en env. Sin el setdefault, este test fallaría; con él, pasa. Codifica el bug para que no regrese.
  - **Reescritura por simplicidad** (352 → 247 líneas): 4 helpers privados inlineados a 2 nombrados (`borrar_viejos`, `_iterar_envios`), type hints decorativos fuera, 3 returns en `_procesar_fichero` → 1 generador, 4 niveles de log → 2, dict de resumen de 5 campos → 3 (`borrados`, `enviados`, `fallidos`). Sin cambios de API pública (`procesar()` sigue devolviendo un dict).

### 2.2.1 — `_nombre_fichero_errores` con microsegundos

- `utils/error_system.py` **v2.2.1** (no breaking):
  - `_nombre_fichero_errores()` ahora usa `%Y%m%d_%H%M%S_%f` en vez de `%Y%m%d_%H%M%S`.
    Antes, dos `registrar_errores()` en el mismo segundo pisaban el mismo fichero
    (mismo timestamp → mismo filename). Con microsegundos (`%f`, 6 dígitos) colisión
    prácticamente imposible en práctica.
  - Los JSONs existentes legacy (`errores_20260710_120000.json`) siguen siendo
    legibles por `enviar_notificaciones` (el glob es `*errores_*.json`).
  - No se toca el schema ni la API.

### 2.2.0 — `enviar_notificaciones` + `error_system` v2.2.0

- `utils/enviar_notificaciones.py` **v1.0.0** (nuevo): daemon one-shot para cron
  o systemd timer. Lee `*errores_*.json` de `CARPETA_ERRORES`, envía los del
  canal `email` (To viene del `to_email` del error, schema v1.1, o de
  `EMAIL_GENERICO`), mueve el fichero a `ENVIADOS_DIR` y lo borra cuando han
  pasado `RETENCION_HORAS` (default 24h). Reutiliza SMTP de `enviar_correo` y
  traza en el log de control de `error_system`. Self-check sin red (stub de
  `EmailWriter`).
- `utils/error_system.py` **v2.2.0** (no breaking):
  - `registrar_errores(origen=None)` ahora cae a env var `PROYECTO` (o
    `"desconocido"`) si te lo saltas. Antes era siempre literal `"desconocido"`.
    Pasar `origen` explícito sigue ganando.
  - `nuevo_error(...)` gana `from_email` y `to_email` opcionales (CSV) — schema
    v1.1. Solo se añaden al dict del error si se pasan. `validar_error` no las
    exige (backward compatible con JSONs legacy).
- Docs (TUTORIAL, GUIA_IA, README): section nueva de `enviar_notificaciones`,
  `PROYECTO`/`EMAIL_GENERICO`/`ENVIADOS_DIR`/`RETENCION_HORAS` en el diccionario
  de env vars, dependencias actualizadas (`enviar_notificaciones` depende de
  `enviar_correo` + `json_writer` + `error_system`).

### 2.1.0 — defaults de rutas más prácticos en `error_system`

- `utils/error_system.py` **v2.1.0** (no breaking):
  - `RUTA_CONTROL` default `./control.log` → `./logs/control.log`. Los ficheros rotated por `TimedRotatingFileHandler` caen en la misma carpeta `./logs/` (se crea sola).
  - `CARPETA_ERRORES` default `./errores/` → `./notificaciones/`. El nombre de la env var no cambia (retrocompatible: si ya la seteabas, tu valor sigue ganando).
  - `enviar_correo`, `csv_writer`, `text_writer`, `json_writer`, `time_utils`, `check_updates` — sin cambios.

### 2.0.0 — `error_system` con logger profesional

- `utils/error_system.py` **v2.0.0** (breaking):
  - `envio_control` ahora usa stdlib `logging` + `TimedRotatingFileHandler`. Cada línea lleva timestamp y nivel (`2026-07-16 09:30:00,123 | INFO | msg`), en lugar de texto plano.
  - Rotación temporal automática: `LOG_ROTACION_DIAS` (default 15) + `LOG_BACKUPS` (default 4) ≈ 2 meses de retención.
  - Niveles: `envio_control("msg", nivel="DEBUG|INFO|WARNING|ERROR|CRITICAL")`. Filtrado por `LOG_NIVEL` (default `INFO`).
  - Configuración centralizada por env vars: `RUTA_CONTROL` (default `./control.log`), `LOG_NIVEL`, `LOG_ROTACION_DIAS`, `LOG_BACKUPS`, `LOG_FMT`, `LOG_CONSOLE`.
  - **Breaking**: el fichero pasa de `control.txt` (plano) a `control.log` (con timestamp/nivel). Programas que parseaban el `.txt` crudo deben adaptar el parser; la llamada `envio_control("texto")` sigue funcionando sin cambios.
  - Quitada la dependencia interna de `TextFileWriter` para el log (se sigue usando stdlib `logging`).
- `README.md` — adelgazado a overview + quickstart + schema + changelog. El detalle pasa a TUTORIAL.
- `README.md` / `TUTORIAL.md` / `utils/GUIA_IA.md` / `AGENTS.md` — actualizados con la nueva API de log y env vars.

### 1.1.0 — refactor a `utils/` + `enviar_correo`

- **Refactor**: todas las utilidades se mueven a `utils/`. El comando de `check_updates` pasa a ser `python utils/check_updates.py`. Los self-checks se invocan con `python -m utils.nombre`.
- `enviar_correo.py` v1.0.0 — `EmailWriter` (envío SMTP con STARTTLS, texto/HTML, context manager, configuración por env vars, self-check sin envío real). Adaptación al patrón utility del antiguo `envio_correo_docker/enviar_correo.py`.
- `error_system.py` — imports ajustados a relativos (`.json_writer`, `.text_writer`).
- `envio_correo_docker/Dockerfile` — actualizado para apuntar a `utils/enviar_correo.py`.
- `README.md` / `TUTORIAL.md` — rutas, índice y secciones actualizadas a la nueva estructura.

### 1.0.0 — inicial

- `utils/csv_writer.py` v1.0.0 — `CSVWriter` (write/add_row/clear/is_empty/read_all) + `exportar_csv` (wrapper de un solo uso)
- `utils/text_writer.py` v1.0.0 — `TextFileWriter` (write/add_line/clear/read_all)
- `utils/text_writer.py` v1.0.1 — fix: `add_line` ya no añade `\n` espurio cuando el archivo no existe
- `utils/json_writer.py` v1.0.0 — `JsonFileWriter` (write/read/append con creación de carpetas)
- `utils/error_system.py` v1.0.0 — sistema unificado: `validar_error`, `nuevo_error`, `fdatos_keys_errores`, `registrar_errores`, `envio_control`
- `utils/time_utils.py` v1.0.0 — `convert_str_en_fecha`, `convert_fecha_en_str`, `es_fecha_valida`
- `utils/check_updates.py` v1.0.0 — comparador origen/destino con self-check y CLI
- `README.md` — overview, tabla, 8 pasos, API resumida, schema, changelog
- `TUTORIAL.md` — guía detallada por utilidad: instalación, API completa, ejemplos reales, errores comunes
