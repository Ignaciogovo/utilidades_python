# enviar_notificaciones

Contenedor one-shot que ejecuta `utils/enviar_notificaciones.py` para despachar
por correo los JSON pendientes generados por `error_system`. Está pensado para
lanzarse desde cron o un systemd timer.

## Configuración

Copia esto a `.env` en la raíz del proyecto y ajústalo:

```dotenv
EMISOR_CORREO=tu_correo@gmail.com
PASS_CORREO=tu_app_password_16_chars

SMTP_HOST=smtp.gmail.com
SMTP_PORT=587

EMAIL_GENERICO=alertas@midominio.com

CARPETA_ERRORES=./notificaciones/
ENVIADOS_DIR=./notificaciones/enviados/
RETENCION_HORAS=24

PROYECTO=mi_proyecto
RUTA_CONTROL=./logs/control.log
LOG_CONSOLE=1
```

## Build

El contexto de build es la raíz del repositorio porque el `Dockerfile` copia
`utils/`:

```bash
cd /ruta/al/repo/utilidades_python
docker build -f extensiones/enviar_notificaciones/Dockerfile -t enviar-notificaciones .
```

## Ejecución

```bash
docker run --rm \
  --env-file .env \
  -v $(pwd)/notificaciones:/app/notificaciones \
  enviar-notificaciones
```

## Cron (host, cada 5 minutos)

```cron
*/5 * * * * cd /ruta/al/repo && docker run --rm \
  --env-file .env \
  -v $(pwd)/notificaciones:/app/notificaciones \
  enviar-notificaciones >> /var/log/envio_notificaciones.log 2>&1
```

## Self-check

Valida la imagen sin tocar nada:

```bash
docker run --rm --entrypoint python enviar-notificaciones \
  -m utils.enviar_notificaciones
# Debería mostrar: "enviar_notificaciones v1.2.2 OK"
```

## Notas

- `RECEPTOR_CORREO` no es necesario: el daemon lo setea solo.
- Las carpetas `CARPETA_ERRORES`, `ENVIADOS_DIR` y `logs` se auto-crean.
- Con volumen bind-mount, el usuario del contenedor (root) debe poder escribir
  en la ruta montada.
- Sin pendientes en `CARPETA_ERRORES`, el daemon sale sin abrir SMTP.
- Un JSON solo pasa a `ENVIADOS_DIR` si se enviaron todos sus correos; si falló
  uno o no hay `to_email`/`EMAIL_GENERICO`, se queda en `CARPETA_ERRORES` y el
  siguiente cron lo reintenta.
- Con `LOG_CONSOLE=1` la salida del cron se ve en
  `/var/log/envio_notificaciones.log`.
