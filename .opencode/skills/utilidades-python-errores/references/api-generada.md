<!-- GENERADO por scripts/skills_sync.py. No editar a mano. -->
# API generada — `utilidades-python-errores`

Contrato extraído del código actual. La semántica, límites y ejemplos viven en `SKILL.md` y las referencias manuales.

## `error_system` (2.4.0)

- Archivo: `utils/error_system.py`
- Self-check: `python -m utils.error_system`

### Símbolos públicos
- `SCHEMA_VERSION = '1.0'`
- `TIPOS_VALIDOS = ('aviso', 'stop', 'info')`
- `CAMPOS_OBLIGATORIOS = ('tipo', 'texto', 'timestamp', 'dia')`
- `envio_control(texto: str, nivel: str = 'INFO') -> None`
- `validar_error(error: dict) -> bool`
- `nuevo_error(tipo: str, texto: str, notificar_email: bool = False, notificar_log: bool = False, notificar_bbdd: bool = False, contexto: Optional[dict] = None, from_email: Optional[str] = None, to_email: Optional[str] = None) -> dict`
- `fdatos_keys_errores(lista_errores: list, de_key: str) -> list`
- `registrar_errores(sistema: dict, errores: list, origen: Optional[str] = None, carpeta: Optional[str] = None) -> Optional[str]`

### Variables de entorno
- `CARPETA_ERRORES` — default `'./notificaciones/'`
- `LOG_BACKUPS` — default `'4'`
- `LOG_CONSOLE` — default `'0'`
- `LOG_FMT` — default `'%(asctime)s | %(levelname)s | %(message)s'`
- `LOG_HISTORICO_DIR`
- `LOG_NIVEL` — default `'INFO'`
- `LOG_PREFIJO` — default `''`
- `LOG_ROTACION_DIAS` — default `'90'`
- `PROYECTO` — default `'desconocido'`
- `RUTA_CONTROL`

### Dependencias
- Internas: `json_writer`
- Externas: ninguna

## `enviar_notificaciones` (1.2.1)

- Archivo: `utils/enviar_notificaciones.py`
- Self-check: `python -m utils.enviar_notificaciones`

### Símbolos públicos
- `LOCK_NAME = '.enviar_notificaciones.lock'`
- `borrar_viejos(enviados_dir: str, retencion_h: int) -> int`
- `procesar() -> dict`

### Variables de entorno
- `CARPETA_ERRORES` — default `'./notificaciones/'`
- `EMAIL_GENERICO` — default `''`
- `EMISOR_CORREO`
- `ENVIADOS_DIR`
- `PASS_CORREO`
- `RECEPTOR_CORREO` — default `'noreply@localhost'`
- `RETENCION_HORAS` — default `'24'`
- `RUTA_CONTROL`

### Dependencias
- Internas: `enviar_correo`, `error_system`, `json_writer`
- Externas: ninguna
