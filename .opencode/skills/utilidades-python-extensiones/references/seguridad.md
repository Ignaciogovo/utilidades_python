# Seguridad de extensiones

- **Secretos:** `EMISOR_CORREO`, `PASS_CORREO`, `ADMIN_PASSWORD`, `SECRET_KEY` y similares viven en `.env`, nunca en el repositorio, la imagen ni la documentación. `.env` está ignorado por Git.
- **App password:** usa una contraseña de aplicación para SMTP, no la contraseña normal de la cuenta.
- **Socket Docker:** montar `/var/run/docker.sock` da control efectivo sobre Docker y equivale a privilegios de administrador del host. No lo expongas por TCP ni lo uses en equipos compartidos.
- **Logs:** `log_viewer` debe montar la carpeta de logs con `:ro`. El contenedor corre como usuario no root; ese usuario necesita permiso de lectura sobre los archivos y de atravesar la carpeta.
- **HTTP:** `COOKIE_SECURE=true` por defecto. `COOKIE_SECURE=false` solo para pruebas locales por HTTP. El puerto por defecto se publica en `127.0.0.1`; para HTTPS usa un proxy inverso.
- **Contraseñas del visor:** `ADMIN_PASSWORD` debe tener al menos 12 caracteres y `SECRET_KEY` al menos 32; genera la clave con `secrets.token_urlsafe(48)`.
- **Contenedores:** `log_viewer` y `check_vulnerabilidades` usan `read_only`, `tmpfs` y `cap_drop: ALL`; no los relajes sin motivo.
- **Docker build:** `enviar_notificaciones` y `check_vulnerabilidades` necesitan contexto en la raíz del repo porque copian `utils/`. No construyas desde la carpeta de la extensión si el Dockerfile espera `utils/`.
- **Escáner:** `check_vulnerabilidades` no actualiza ni elimina imágenes; genera avisos. El comando de limpieza que incluye el aviso no se ejecuta automáticamente.
