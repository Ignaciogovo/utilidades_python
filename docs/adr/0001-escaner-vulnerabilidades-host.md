# ADR-0001 — `check_vulnerabilidades` en host sin socket de Docker

- **Fecha:** 2026-12-31
- **Estado:** aceptada
- **Referencias:** [`../expediente-check-vulnerabilidades.md`](../expediente-check-vulnerabilidades.md), perfil Docker `DCK-12`.

## Contexto

El escáner necesitaba consultar imágenes y contenedores locales y analizarlas
con Trivy. La versión anterior lo ejecutaba en un contenedor montando
`/var/run/docker.sock`, lo que concede control amplio del host (modalidad D de
`DCK-12`, no conforme y no eximible).

## Opciones consideradas

- **A:** contenedor con `/var/run/docker.sock` montado: descartada, modalidad D.
- **B:** proxy de socket con control por operación: más infraestructura y
  superficie que mantener para un one-shot personal.
- **C:** ejecución en el host con CLI de Docker y Trivy fijado: sin contenedor
  ni socket montado; requiere usuario en el grupo `docker` (equivalente a root
  en el host, administración de confianza).

## Decisión

Se adopta C: `extensiones/check_vulnerabilidades/` se ejecuta en el host con
Python, el CLI de Docker y Trivy 0.76.1 verificado por SHA-256. Se retiran su
`Dockerfile` y su `compose.yaml`.

## Consecuencias

- `DCK-12.1` y `DCK-12.2` pasan a **No aplica** para este componente; sin
  disparador L3 por socket.
- El riesgo del grupo `docker` queda documentado como administración de
  confianza del host, no aislamiento.
- Trivy y su checksum se actualizan manualmente; el costo se documenta en el
  README y el expediente.
