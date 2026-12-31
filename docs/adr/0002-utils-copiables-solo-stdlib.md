# ADR-0002 — `utils/` copiables archivo a archivo y solo stdlib

- **Fecha:** 2026-12-31 (decisión vigente; registro documental al cerrar `L2-03`)
- **Estado:** aceptada
- **Referencias:** [`../../README.md`](../../README.md), [`../../AGENTS.md`](../../AGENTS.md), [`../../utils/GUIA_IA.md`](../../utils/GUIA_IA.md).

## Contexto

Las utilidades se reutilizan en varios proyectos personales pequeños, algunos
sin gestión de paquetes ni deseo de depender de un paquete compartido. Debían
poder copiarse sin instalar nada y seguir funcionando aisladas.

## Opciones consideradas

- **A:** publicar un paquete instalable con versionado único: cómodo, pero
  añade empaquetado, publicación y una dependencia externa en cada consumidor.
- **B:** archivos `.py` autocontenidos en `utils/`, solo stdlib, copiados
  archivo a archivo y versionados en su cabecera: portable y sin instalación;
  exige documentar dependencias internas y comparar copias con `check_updates`.

## Decisión

Se adopta B: cada módulo de `utils/` usa solo la biblioteca estándar, lee su
configuración de variables de entorno salvo `check_updates`, conserva un
self-check ejecutable y su `# __version__`; las dependencias internas se
declaran en README/GUIA y se comprueban con `check_updates`.

## Consecuencias

- No hay paquete pip ni versión única del proyecto; cada módulo y extensión
  versiona por separado.
- Cambiar un archivo compartido exige revisar consumidores y copias; `ruff
  format` masivo se descartó en `EX-001` por el ruido que genera.
- Las extensiones que copian `utils/` suben su versión cuando cambian esos
  archivos.
