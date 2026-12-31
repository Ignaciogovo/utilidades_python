# ADR-0004 — `enviar_notificaciones` con uid/gid del host en ejecución

- **Fecha:** 2026-12-31 (decisión vigente; registro documental al cerrar `L2-03`)
- **Estado:** aceptada
- **Referencias:** [`../../extensiones/enviar_notificaciones/README.md`](../../extensiones/enviar_notificaciones/README.md), `CHANGELOG.md` (1.1.3), `DCK-08`.

## Contexto

La extensión `enviar_notificaciones` es un contenedor one-shot que escribe JSON,
log y lock en volúmenes montados del host. La imagen no crea usuario propio y
su entrypoint por defecto es `root`; ejecutar con el usuario del host evita que
los archivos creados queden con dueño `root`.

## Opciones consideradas

- **A:** crear un usuario fijo en la imagen y declarar `USER`: más simple en
  la imagen, pero los archivos del volumen quedarían con un uid fijo que puede
  no coincidir con el usuario de cron del host.
- **B:** recomendar `--user "$(id -u):$(id -g)"` en `docker run` y cron: los
  archivos quedan con el usuario del host y se puede cambiar sin reconstruir;
  la imagen sigue siendo `root` por defecto si se omite `--user`.

## Decisión

Se adopta B y se documenta en el README de la extensión y en los ejemplos de
cron. El `Dockerfile` no declara `USER`; la ejecución de referencia pasa el
uid/gid del host.

## Consecuencias

- Los archivos de los volúmenes pertenecen al usuario del host cuando se usa la
  invocación documentada.
- El mínimo privilegio de la imagen (`DCK-08` / `CORE-07`) no se declara
  cumplido: la imagen por defecto sigue ejecutando como UID 0. Decisión del
  propietario (2026-12-31): `--user "$(id -u):$(id -g)"` es el mecanismo actual
  documentado; el cambio de la imagen a usuario no-root queda unido a la
  corrección del entrypoint P0 en un paso posterior. Criterio de cierre:
  entrypoint de producción separado del self-check con test, imagen no-root por
  defecto con test y evidencia de ejecución real.
- El entrypoint de la imagen sigue ejecutando el self-check en vez de despachar
  notificaciones (P0 registrado en `docs/state.md`).
