# Expediente: ejecución en host de `check_vulnerabilidades`

- **Fecha:** 2026-12-31
- **Componente:** `extensiones/check_vulnerabilidades/`
- **Versión:** 2.0.0 (modo host)
- **Estado:** decisión tomada y aprobada; contenedor retirado del árbol activo.
- **Referencia:** paso G de la migración a standard-project v0.2.1 y expediente
  anterior de user/socket de Docker.

## Decisión

Se ejecuta el escáner **directamente en el host** como tarea programada del
usuario administrador, usando el CLI de Docker y el binario de Trivy instalados
en el host. **No se usa proxy de socket.** Se retiran
`extensiones/check_vulnerabilidades/Dockerfile` y
`extensiones/check_vulnerabilidades/compose.yaml`; ningún contenedor del
repositorio monta `/var/run/docker.sock`.

Esta decisión sustituye la regla anterior del expediente y de `docs/state.md`:

> Regla anterior: no desplegar el escáner mientras montara el socket; reclasificar
> a L3 y aprobar proxy de socket de solo lectura u otra alternativa.

La regla vigente es: el escáner se despliega en el host con una cuenta de
administración del servidor, sin contenedor y sin socket montado. La
clasificación del componente no tiene disparador L3 por socket de Docker.

## Por qué el contenedor anterior queda retirado

- `compose.yaml` montaba `/var/run/docker.sock:/var/run/docker.sock` directo
  (modalidad D de DCK-12: acceso amplio al plano de control desde la carga de
  trabajo, no conforme y no eximible).
- Aunque `scanner.py` solo consultaba `/version`, `/images/json` y
  `/containers/json`, el socket concede control amplio: crear contenedores
  privilegiados o montar el rootfs del host.
- Poner `USER` o añadir el usuario al grupo del socket no reduce el poder
  efectivo; conservar una copia “histórica” desplegable en el árbol activo
  mantendría el ejemplo copiable con `docker.sock`. El historial de Git
  conserva la versión anterior sin dejarla en el árbol activo.

## Ejecución en host

- **Inventario:** `docker image ls --all --quiet --no-trunc` + `docker image
  inspect` y `docker container ls --quiet` + `docker container inspect`, con
  timeout de 30 s por llamada.
- **Análisis:** binario `trivy` del host, versión **0.76.1** fijada, checksum
  SHA-256 Linux x86_64
  `c7cbe3137fb8a48a17574bede3dd6beb16742d1e9772929940fc90082c39d9c0`,
  timeout de 600 s.
- **Notificaciones:** mismo schema JSON de `error_system` y misma carpeta
  `CARPETA_ERRORES` que consume `enviar_notificaciones`.
- **Estado anti-repetición:** mismo formato `{clave: timestamp ISO}` en
  `ESTADO_FILE`, con poda atómica de hallazgos e imágenes desaparecidas. Si
  falla Trivy en una imagen se conservan sus claves; si falla el inventario de
  Docker no se modifica el estado.
- **Programación:** cron o systemd timer del usuario con pertenencia al grupo
  `docker`; ejemplos, rutas, variables y logs en
  `extensiones/check_vulnerabilidades/README.md`.

## DCK-12 y clasificación

- **DCK-12.1:** **No aplica** a `check_vulnerabilidades`. No existe contenedor
  ni archivo Compose/Dockerfile de este componente que monte
  `/var/run/docker.sock`; el acceso al daemon se hace desde un proceso del host
  con el CLI de Docker, fuera del alcance de la regla de plano de control desde
  cargas de trabajo en contenedor.
- **DCK-12.2:** **No aplica** por el mismo motivo: no hay carga de trabajo en
  contenedor con acceso al plano de control; no hay modalidad D que evaluar.
- **DCK-12.3.a–e:** **No aplica**: no hay intermediario/proxy de socket.
- **Clasificación:** sin disparador L3 por socket de Docker. El componente se
  mantiene en L2; la pertenencia al grupo `docker` se documenta como riesgo de
  administración de confianza del host, no como aislamiento.

## Seguridad honesta

El usuario que ejecuta el escáner en el host pertenece al grupo `docker`. Eso
equivale a **root en el host**: permite crear contenedores privilegiados y
montar el sistema de archivos del host. En modo host no hay `read_only`,
`cap_drop` ni `no-new-privileges` de contenedor.

Aun así, el riesgo es menor que con el socket montado en un contenedor porque
el acceso queda en una cuenta de administración de confianza del host que
ejecuta una tarea programada, no en una carga de trabajo aislada que pueda
comprometerse y herede acceso al plano de control. No es una frontera de
seguridad ni se presenta como aislamiento. No se expone el daemon por TCP y se
limitan los permisos de escritura a notificaciones, logs y estado.

## Deuda técnica de este expediente

- **Timeouts:** cerrada. Docker CLI usa `timeout=30` en todas las llamadas y
  Trivy `timeout=600`; los agotamientos se notifican y devuelven código 2.
- **Poda de `estado.json`:** cerrada. Se eliminan claves de imágenes
  desaparecidas y de hallazgos que ya no aparecen tras un escaneo correcto,
  conservando las de imágenes cuyo análisis falló. La escritura sigue siendo
  atómica.
- **Trivy en el host:** la actualización de versión y checksum es manual y queda
  documentada en el README; no hay gestor de paquetes que la automatice.
