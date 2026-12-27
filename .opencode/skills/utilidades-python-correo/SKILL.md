---
name: Utilidades Python - Correo
description: Enviar correo SMTP con EmailWriter y variables de entorno. Usar para envíos directos de texto o HTML, configuración de Gmail/STARTTLS y dudas sobre credenciales o destinatarios. Para la cola de errores usar utilidades-python-errores.
---

# Correo SMTP directo

Usa `enviar_correo` cuando el proyecto necesite mandar un correo concreto. Si el objetivo es despachar los JSON de `error_system`, usa `utilidades-python-errores` y `enviar_notificaciones`.

## API

```python
from utils.enviar_correo import EmailWriter

with EmailWriter() as m:
    m.conectar()
    m.enviar("Asunto", "Cuerpo en texto plano")
    m.enviar("Asunto HTML", "<h1>Hola</h1>", html=True)
```

- `EmailWriter()` lee las variables de entorno al construirse.
- `conectar()` exige `EMISOR_CORREO`, `PASS_CORREO` y `RECEPTOR_CORREO`; si faltan lanza `ValueError`.
- `enviar(asunto=None, cuerpo=None, html=False)` usa `ASUNTO` y `TEXTO` si no pasas argumentos; sin `conectar()` lanza `RuntimeError`.
- `cerrar()` cierra la conexión; el context manager lo hace al salir.
- `receptores` es una lista mutable de direcciones. El daemon la reasigna antes de cada envío.

## Variables de entorno

- `EMISOR_CORREO`, `PASS_CORREO`, `RECEPTOR_CORREO` (CSV): obligatorias para `conectar()`.
- `ASUNTO` (default `UPS ALERTA`), `TEXTO` (default vacío).
- `SMTP_HOST` (default `smtp.gmail.com`), `SMTP_PORT` (default `587`).

## Seguridad y límites

- Solo soporta SMTP con `STARTTLS` en el puerto configurado; no implementa SMTPS implícito en 465.
- El timeout de conexión es de 30 segundos.
- No hay cola, reintentos, adjuntos ni alternativa en texto plano para HTML.
- No registres `PASS_CORREO` en logs ni la incluyas en el repositorio. Usa una app password y variables de entorno.
- Un fallo de `conectar()` puede dejar el objeto sin conexión; el context manager llama a `cerrar()` al salir.

Más detalle en `references/limites.md`.
