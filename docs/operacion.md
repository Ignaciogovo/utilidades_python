# Operación y mantenimiento

## Requisitos

- Python 3.11 o superior para ejecutar `utils/` y los self-checks.
- Docker y Docker Compose para las extensiones.
- Para `log_viewer` sin Docker: Flask y Gunicorn
  (`extensiones/log_viewer/requirements.txt`).
- Para `check_vulnerabilidades`: acceso al socket de Docker y Trivy (la imagen
  ya lo incluye).

## Validación del repositorio

Desde la raíz:

```bash
./scripts/validar.sh
```

El script ejecuta los self-checks de todas las utilidades, el de
`extensiones/check_updates.py`, el de `check_vulnerabilidades`, los tests de
skills y la verificación de skills (`scripts/skills_sync.py verificar`). Si
Flask está instalado, ejecuta también los tests de `log_viewer`; si no, avisa
y los omite. La verificación de skills no depende de Flask.

Comandos individuales:

```bash
python -m utils.csv_writer
python -m utils.text_writer
python -m utils.json_writer
python -m utils.error_system
python -m utils.time_utils
python -m utils.enviar_correo
python -m utils.enviar_notificaciones
python -m utils.check_updates
python extensiones/check_updates.py
PYTHONPATH=. python extensiones/check_vulnerabilidades/scanner.py --self-check
```

Tests del repositorio:

```bash
python -m unittest discover -s tests -v
```

Tests de `log_viewer` (requieren Flask):

```bash
cd extensiones/log_viewer
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m unittest discover -s . -v
```

## Instalar y actualizar utilidades

1. Copia los archivos necesarios desde `utils/` al `utils/` del proyecto
   destino. Recuerda las dependencias internas:
   - `error_system` necesita `json_writer`.
   - `enviar_notificaciones` necesita `enviar_correo`, `error_system` y
     `json_writer`.
2. Ejecuta el self-check del módulo copiado: `python -m utils.<módulo>`.
3. Para detectar copias desactualizadas:

   ```bash
   python utils/check_updates.py /ruta/a/utilidades_python/utils/ /ruta/a/mi_proyecto/utils/
   ```

4. Tras actualizar una utilidad, revisa las notas de migración en
   [`../TUTORIAL.md`](../TUTORIAL.md) y vuelve a ejecutar su self-check.

Para extensiones, copia la carpeta completa y usa
`python extensiones/check_updates.py <origen> <destino>`; el mismo comando
sirve para una extensión concreta o para `extensiones/` entera.

## Despliegue de extensiones

Cada extensión tiene instrucciones propias:

- [`../extensiones/enviar_notificaciones/README.md`](../extensiones/enviar_notificaciones/README.md)
  — imagen one-shot; build con contexto en la raíz del repo y ejecución por
  cron/systemd.
- [`../extensiones/log_viewer/README.md`](../extensiones/log_viewer/README.md)
  — `docker compose up -d --build` con `LOGS_PATH` y credenciales en `.env`.
- [`../extensiones/check_vulnerabilidades/README.md`](../extensiones/check_vulnerabilidades/README.md)
  — build con contexto en la raíz, montajes de notificaciones/logs/estado y
  ejecución con `docker compose run --rm check-vulnerabilidades`.

Antes de desplegar:

- Copia la plantilla `.env.example` a `.env` sin sobrescribir una existente.
- Define credenciales y rutas absolutas del host.
- No versiones `.env` ni incluyas secretos en imágenes o documentación.
- Monta los logs en solo lectura en `log_viewer`.
- Recuerda que el socket de Docker equivale a acceso de administrador del host:
  usa `check_vulnerabilidades` solo en un servidor de confianza.

## Diagnóstico y problemas habituales

| Síntoma | Comprobación |
|---|---|
| Un self-check falla | Ejecuta el módulo directamente para ver el error y revisa que sus dependencias estén copiadas |
| No se envían correos | Verifica `EMISOR_CORREO`, `PASS_CORREO`, `SMTP_HOST`/`SMTP_PORT`, `EMAIL_GENERICO` o `to_email`; sin credenciales el daemon no mueve pendientes |
| Un JSON sigue en `CARPETA_ERRORES` | Es normal si falló algún envío o faltaba destinatario; se reintenta en la siguiente pasada |
| No aparecen logs en `log_viewer` | Comprueba `LOGS_PATH`, que el archivo se llame `control.log` o `<prefijo>_control.log`, y los permisos de lectura del usuario del contenedor |
| Rotaciones antiguas aparecen en el visor | Muévelas a `historico/` (ver `extensiones/log_viewer/README.md`) |
| `check_vulnerabilidades` devuelve 2 | Revisa el acceso a `/var/run/docker.sock`, las rutas montadas y el log de control |
| `check_updates` marca `SIN_VERSION` | El archivo destino no tiene la cabecera `__version__` esperada o no se copió completo |

Los logs de control se configuran con `RUTA_CONTROL`, `LOG_NIVEL`,
`LOG_ROTACION_DIAS`, `LOG_BACKUPS`, `LOG_FMT` y `LOG_CONSOLE`. Con
`LOG_CONSOLE=1` la salida también va a stderr, útil para cron.

## Mantenimiento

- **Cambiar una utilidad**: actualiza su `# __version__` (SemVer simple),
  ejecuta su self-check y actualiza `utils/GUIA_IA.md`, `TUTORIAL.md` y
  `CHANGELOG.md` si cambia el comportamiento o la API.
- **Cambiar una extensión**: actualiza el `# __version__` de su `Dockerfile`
  si el cambio entra en la imagen (incluidos los `utils/` copiados), ejecuta su
  self-check y actualiza su README y catálogos.
- **Añadir una utilidad o extensión**: sigue la estructura y convenciones
  existentes, añádela a los catálogos y a `scripts/validar.sh` si tiene
  self-check.
- **Antes de cerrar un cambio**: ejecuta `./scripts/validar.sh` y revisa que no
  se hayan añadido `.env`, logs, notificaciones, estado ni `__pycache__`.
- **Git**: no se hace `git add`/`git commit` sin autorización expresa; los
  commits son pequeños y alineados a un todo.
