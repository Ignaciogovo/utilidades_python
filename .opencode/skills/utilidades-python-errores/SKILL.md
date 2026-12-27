---
name: Utilidades Python - Errores
description: Registrar errores y trazas con error_system y despachar notificaciones JSON por correo con enviar_notificaciones. Usar cuando el proyecto necesite errores estructurados, log de control con rotación, schema JSON o reintentos de notificación.
---

# Errores, trazas y notificaciones

## Elección

- Usa `error_system` para fabricar, validar y registrar errores en JSON y para escribir trazas de control con rotación.
- Usa `enviar_notificaciones` para despachar por correo los JSON pendientes desde cron o systemd.
- No uses `error_system` para enviar correos ni para escribir en base de datos: solo produce JSON y logs.
- Para un correo suelto sin pipeline de errores, usa `utilidades-python-correo`.

## Dependencias

Copia siempre los archivos necesarios juntos:

- `error_system` necesita `json_writer`.
- `enviar_notificaciones` necesita `enviar_correo`, `error_system` y `json_writer`.

## Productor

```python
from utils.error_system import (
    nuevo_error,
    validar_error,
    registrar_errores,
    envio_control,
)

envio_control("inicio del proceso")
err = nuevo_error(
    tipo="aviso",
    texto="fallo al escribir el CSV",
    notificar_email=True,
    notificar_log=True,
    contexto={"fichero": "reporte.csv"},
    to_email="ops@ejemplo.com",
)
if not validar_error(err):
    raise ValueError("error mal formado")
ruta = registrar_errores(
    sistema={"email": True, "log": True, "bbdd": False},
    errores=[err],
    origen="mi_proyecto",
)
```

- `tipo` válido: `aviso`, `stop` o `info`.
- `registrar_errores` filtra los errores que no tengan ningún canal activo en `sistema`, escribe un JSON por llamada y devuelve la ruta o `None`.
- Un error inválido se ignora en silencio durante el registro; valídalo antes si necesitas detectarlo.
- `envio_control(texto, nivel="INFO")` escribe en el log de control. Configura `RUTA_CONTROL`, `LOG_PREFIJO`, `LOG_NIVEL`, `LOG_ROTACION_DIAS`, `LOG_BACKUPS`, `LOG_FMT`, `LOG_CONSOLE` y `LOG_HISTORICO_DIR`.
- `CARPETA_ERRORES` y `PROYECTO` se leen del entorno si no pasas `carpeta` u `origen`.

## Despacho

```bash
python -m utils.enviar_notificaciones
```

```python
from utils.enviar_notificaciones import procesar

resultado = procesar()  # {"borrados": int, "enviados": int, "fallidos": int}
```

- Sin pendientes no abre SMTP.
- Sin `EMISOR_CORREO` o `PASS_CORREO` no mueve pendientes.
- Envía los errores con `notificacion.email=True`; el destinatario sale de `to_email` o, si falta, de `EMAIL_GENERICO`.
- Archiva el JSON en `ENVIADOS_DIR` solo si todos sus correos se enviaron; si falla alguno o falta destinatario, se queda en `CARPETA_ERRORES`.
- `RETENCION_HORAS` controla cuándo se borran los JSON archivados.

## Límites importantes

Consulta `references/pipeline.md`. En resumen:

- `from_email` se guarda en el JSON, pero `enviar_notificaciones` no lo usa: el remitente SMTP es siempre `EMISOR_CORREO`.
- Un fallo parcial reintenta el archivo completo y puede duplicar correos ya enviados.
- Hay un lock de fichero en `CARPETA_ERRORES`; una segunda ejecución simultánea sale sin procesar ni duplicar envíos.
- Un JSON corrupto o ilegible puede terminar archivado sin haberse procesado.
- Un fallo de conexión SMTP puede propagar excepción fuera de `procesar()`.
