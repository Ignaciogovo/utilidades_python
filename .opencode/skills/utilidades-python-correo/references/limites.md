# Límites de `enviar_correo`

- `EmailWriter.__init__` copia las variables de entorno a atributos. Cambiar el entorno después de crear el objeto no actualiza `remitente`, `password`, `receptores`, `asunto`, `texto`, `smtp_host` ni `smtp_port`.
- `SMTP_PORT` se convierte con `int()` al construir; un valor no numérico lanza `ValueError`.
- Solo se usa `smtplib.SMTP` + `ehlo()` + `starttls()` + `login()`. No hay soporte para SMTPS implícito en el puerto 465.
- `enviar()` construye un `EmailMessage` con `set_content(..., subtype="html" if html else "plain")`; no añade versión alternativa texto/HTML.
- `enviar()` no acepta destinatarios por llamada: usa `self.receptores`. Si necesitas cambiar destinatarios, reasigna la lista antes de llamar.
- No hay gestión de adjuntos, cola, reintentos ni idempotencia.
- `cerrar()` llama a `quit()` si hay servidor; un fallo de red en `quit()` puede propagar excepción.
- El self-check es offline: no envía correo real ni abre sockets.
