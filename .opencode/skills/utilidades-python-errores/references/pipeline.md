# Pipeline de errores y límites reales

## Schema y filtrado

`error_system.registrar_errores` escribe un JSON por llamada con `schema_version`, `timestamp_creacion`, `origen` y `errores`. Cada error lleva `tipo`, `texto`, `timestamp`, `dia`, `notificacion` y `contexto`; `from_email` y `to_email` son opcionales.

El filtro efectivo es: el error debe tener al menos un canal marcado a `True` que también esté activo en el diccionario `sistema`. Los errores que no cumplen se descartan sin aviso. `validar_error` solo comprueba presencia de campos obligatorios y que `tipo` sea válido; no valida tipos de `timestamp` ni `contexto`.

## `envio_control`

- Usa `logging` de stdlib con `TimedRotatingFileHandler`.
- El logger se configura en la primera llamada. Cambiar `RUTA_CONTROL`, `LOG_PREFIJO` o la rotación después de esa primera llamada no recrea los handlers; `LOG_NIVEL` sí se reaplica en cada llamada.
- Las rotaciones van a `LOG_HISTORICO_DIR` o a `historico/` junto a `RUTA_CONTROL`.
- `LOG_ROTACION_DIAS` debe ser >= 1 y `LOG_BACKUPS` >= 0; valores inválidos lanzan `ValueError`.

## `enviar_notificaciones.procesar`

1. Borra JSON de `ENVIADOS_DIR` con `mtime` mayor que `RETENCION_HORAS`.
2. Busca `*errores_*.json` en `CARPETA_ERRORES`.
3. Si no hay pendientes, devuelve el resumen sin abrir SMTP.
4. Si faltan `EMISOR_CORREO` o `PASS_CORREO`, registra error y no mueve nada.
5. Abre `EmailWriter` y envía los errores con `notificacion.email=True`.
6. Archiva cada JSON solo si no aumentó el contador de fallidos durante ese archivo.

## Límites conocidos

- **`from_email`:** se conserva en el JSON, pero el daemon no lo lee. El remitente efectivo es `EMISOR_CORREO`.
- **Duplicados:** si un archivo tiene varios correos y falla uno, la siguiente pasada reenvía también los que ya habían salido.
- **Concurrencia:** hay un lock de fichero `.enviar_notificaciones.lock` en `CARPETA_ERRORES`; si otra pasada lo tiene, la segunda sale sin procesar.
- **JSON corrupto:** un error de lectura en `_iterar_envios` no incrementa `fallidos`; el archivo puede moverse a `ENVIADOS_DIR` sin procesarse. Un JSON que no sea objeto se ignora y también se archiva.
- **Conexión SMTP:** `conectar()` se llama fuera del `try` por envío; un fallo de conexión puede lanzar excepción y abortar la pasada.
- **Sin destinatario:** si no hay `to_email` ni `EMAIL_GENERICO`, se registra WARNING, se incrementa `fallidos` y el JSON permanece pendiente.
- **`RECEPTOR_CORREO`:** no hace falta para el daemon; si está vacío se rellena con `noreply@localhost` y se sobrescribe con los destinatarios reales antes de cada envío.
- **Correo HTML:** el daemon envía texto plano; `EmailWriter` permite HTML solo en uso directo.
