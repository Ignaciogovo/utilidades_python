# Check vulnerabilidades (modo host)

Escanea las imágenes locales de Docker con Trivy y convierte las
vulnerabilidades encontradas en ficheros JSON compatibles con
`utils/error_system.py`. La extensión no actualiza ni elimina imágenes.

Se ejecuta directamente en el host como tarea programada del usuario
administrador. No usa contenedor ni monta `/var/run/docker.sock`.

## Requisitos

- Python 3.11 o superior.
- CLI de Docker accesible en el `PATH` y usuario con permiso para consultar el
  daemon (pertenencia al grupo `docker`).
- Trivy **0.76.1** instalado en el host, preferiblemente en
  `/usr/local/bin/trivy`.
- `utils/` junto a `extensiones/` en el proyecto destino: `scanner.py` importa
  `utils.error_system` y `utils.json_writer`.

## Instalación

Copia la extensión y las utilidades manteniendo la estructura:

```bash
sudo mkdir -p /opt/mi-proyecto/extensiones
sudo cp -r utils /opt/mi-proyecto/
sudo cp -r extensiones/check_vulnerabilidades /opt/mi-proyecto/extensiones/
sudo chown -R "$USER":"$USER" /opt/mi-proyecto
cd /opt/mi-proyecto/extensiones/check_vulnerabilidades
cp -n .env.example .env
```

Edita `.env` con rutas del host. Lo mínimo:

```dotenv
CARPETA_ERRORES=/srv/notificaciones
RUTA_CONTROL=/srv/logs/control.log
LOG_HISTORICO_DIR=/srv/logs/historico
ESTADO_FILE=/srv/docker-vulnerabilidades/estado.json
```

`CARPETA_ERRORES` debe ser la misma carpeta que consume
`enviar_notificaciones`. `ESTADO_FILE` conserva el historial para no repetir
correos. El usuario que ejecuta el escáner necesita escritura en esas rutas.

### Instalar Trivy 0.76.1

Solo Linux x86_64; para otra arquitectura usa el artefacto y checksum
correspondientes del release oficial. Verifica siempre la suma antes de
instalar:

```bash
TRIVY_VERSION=0.76.1
TRIVY_SHA256=c7cbe3137fb8a48a17574bede3dd6beb16742d1e9772929940fc90082c39d9c0
curl -fsSLO "https://github.com/aquasecurity/trivy/releases/download/v${TRIVY_VERSION}/trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz"
printf '%s  %s\n' "$TRIVY_SHA256" "trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz" | sha256sum -c -
sudo tar -xzf "trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz" -C /usr/local/bin trivy
rm "trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz"
trivy --version
```

La salida de `trivy --version` debe indicar `Version: 0.76.1`.

## Uso

Desde la raíz del proyecto que contiene `utils/` y `extensiones/`:

```bash
cd /opt/mi-proyecto
set -a
. extensiones/check_vulnerabilidades/.env
set +a
PYTHONPATH=. /usr/bin/python3 extensiones/check_vulnerabilidades/scanner.py
```

Por defecto analiza solo las imágenes usadas por contenedores activos
(`SOLO_EN_USO=1`). Para hacer un inventario completo de imágenes locales:

```dotenv
SOLO_EN_USO=0
```

Para limitarlo:

```dotenv
IMAGENES=ghcr.io/immich-app/immich-server:release,tailscale/tailscale:latest
```

También se aceptan patrones simples, por ejemplo `*immich*`.

Las imágenes se deduplican por `ImageID`, por lo que una misma imagen con
varias etiquetas solo se analiza una vez. Las imágenes sin etiqueta (`<none>`)
se excluyen; usa `INCLUIR_DANGLING=1` para incluirlas. `INCLUIR_DETENIDOS=1`
añade contenedores detenidos al modo `SOLO_EN_USO`.

El inventario se consulta con el CLI de Docker (`docker image ls`,
`docker image inspect`, `docker container ls` y `docker container inspect`),
con timeout de 30 s por llamada. Trivy se ejecuta con timeout de 600 s. Si falta
un binario o se agota un timeout, el escaneo devuelve código `2` y lo notifica
sin corromper el estado.

## Programación

### Cron del usuario

Edita `crontab -e` con el usuario que pertenece al grupo `docker`
(comprueba con `id -nG`). Ejemplo:

```cron
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
17 4 * * * cd /opt/mi-proyecto && set -a && . extensiones/check_vulnerabilidades/.env && set +a && PYTHONPATH=. /usr/bin/python3 extensiones/check_vulnerabilidades/scanner.py
```

### systemd timer

Ejemplo de `/etc/systemd/system/check-vulnerabilidades.service`:

```ini
[Unit]
Description=Escaneo de vulnerabilidades de imagenes Docker
After=docker.service
Requires=docker.service

[Service]
Type=oneshot
User=ignaciogovo
WorkingDirectory=/opt/mi-proyecto
Environment=PYTHONPATH=/opt/mi-proyecto
EnvironmentFile=/opt/mi-proyecto/extensiones/check_vulnerabilidades/.env
ExecStart=/usr/bin/python3 /opt/mi-proyecto/extensiones/check_vulnerabilidades/scanner.py
```

Ejemplo de `/etc/systemd/system/check-vulnerabilidades.timer`:

```ini
[Unit]
Description=Ejecutar el escaneo de vulnerabilidades cada dia

[Timer]
OnCalendar=*-*-* 04:17:00
Persistent=true
Unit=check-vulnerabilidades.service

[Install]
WantedBy=timers.target
```

Activación, cuando se decida desplegar:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now check-vulnerabilidades.timer
```

El usuario del servicio debe pertenecer al grupo `docker`. En systemd la
pertenencia se toma de `/etc/group`; si se añade el grupo después, reinicia la
sesión o el servicio.

## Logs

- `error_system` escribe en `RUTA_CONTROL` (por ejemplo
  `/srv/logs/control.log`) y rota a `LOG_HISTORICO_DIR`.
- Con systemd, los mensajes de stdout/stderr y los fallos del servicio quedan en
  el journal: `journalctl -u check-vulnerabilidades.service`.
- Con cron, el correo local del usuario recibe cualquier salida no silenciada.

## Notificaciones y estado

Cada imagen con vulnerabilidades nuevas genera un único resumen con el total y
el desglose por severidad. Incluye también un comando `docker image rm <id>`
para limpiar una imagen antigua, pero no se ejecuta automáticamente. El schema
JSON y la carpeta `CARPETA_ERRORES` son los mismos que usa
`enviar_notificaciones`.

El estado persistente evita repetir el correo mientras no cambien el `ImageID`,
el CVE, el paquete o la versión instalada. Se poda tras cada ejecución:

- un hallazgo que desaparece de una imagen escaneada correctamente se elimina;
- las claves de una imagen que ya no existe en Docker se eliminan;
- si Trivy falla en una imagen, se conservan sus claves para no renotificar
  cuando se recupere;
- si falla el inventario de Docker, no se modifica el estado.

La escritura del estado es atómica (fichero temporal + reemplazo). Para forzar
avisos otra vez, elimina el fichero indicado por `ESTADO_FILE`. Sin
vulnerabilidades no se crea ningún fichero de notificación.

Los códigos de salida son:

- `0`: sin vulnerabilidades en el criterio configurado.
- `1`: se encontraron vulnerabilidades.
- `2`: falló el acceso a Docker, Trivy o el análisis.

## Self-check

```bash
cd /opt/mi-proyecto
PYTHONPATH=. python extensiones/check_vulnerabilidades/scanner.py --self-check
```

Los tests del modo host usan Docker y Trivy simulados y se ejecutan con la
suite del repositorio:

```bash
python -m unittest tests.test_check_vulnerabilidades -v
```

## Seguridad

Pertenecer al grupo `docker` equivale a **root en el host**: permite crear
contenedores privilegiados y montar el sistema de archivos del host. En modo
host no hay aislamiento de contenedor (`read_only`, `cap_drop` o
`no-new-privileges` no aplican). El riesgo es menor que montar el socket dentro
de un contenedor porque el acceso queda en una cuenta de administración de
confianza del host ejecutando una tarea programada, no dentro de una carga de
trabajo que pueda comprometerse y herede acceso al plano de control. Sigue
siendo administración de confianza, no una frontera de seguridad.

No expongas el daemon de Docker por TCP. Ejecuta el escáner con un usuario
dedicado o el usuario administrador del servidor, con permisos mínimos sobre
las carpetas de notificaciones, logs y estado.

## Rollback

1. Desactiva la programación: `sudo systemctl disable --now
   check-vulnerabilidades.timer` o elimina la línea de cron.
2. Restaura la copia anterior de `scanner.py` y `.env` si se guardó un respaldo
   antes de actualizar. El formato de `estado.json` es compatible entre
   versiones del modo host.
3. Ejecuta el self-check y una pasada manual para comprobar inventario y
   notificaciones.

No vuelvas al contenedor 1.0.1: montaba `/var/run/docker.sock` y quedó retirado
del árbol activo.

## Desinstalar

1. Desactiva y elimina el timer/servicio o la línea de cron.
2. Borra la carpeta copiada `/opt/mi-proyecto/extensiones/check_vulnerabilidades`
   y, si ya no se usa, `/opt/mi-proyecto/utils`.
3. Conserva o borra `ESTADO_FILE` según quieras mantener el historial;
   las notificaciones de `CARPETA_ERRORES` pueden compartirse con
   `enviar_notificaciones`, así que no borres esa carpeta sin revisarla.
4. Si ningún otro proceso usa Trivy, elimina `/usr/local/bin/trivy`.
