# ADR-0003 — Escritura atómica en `json_writer`

- **Fecha:** 2026-12-31 (decisión vigente; registro documental al cerrar `L2-03`)
- **Estado:** aceptada
- **Referencias:** [`../../utils/json_writer.py`](../../utils/json_writer.py), `CHANGELOG.md` (json_writer 1.0.1).

## Contexto

`json_writer` persiste estado y configuración. Una escritura directa que falla
a mitad (serialización, proceso interrumpido) podía dejar el JSON truncado y
perder el estado anterior.

## Opciones consideradas

- **A:** escribir directamente sobre el destino: mínimo código, pero un fallo
  deja el archivo corrupto.
- **B:** escribir en un temporal de la misma carpeta, `fsync` y `os.replace`:
  conserva el archivo anterior si falla y el renombrado es atómico en el mismo
  sistema de archivos; añade gestión de permisos y limpieza del temporal.

## Decisión

Se adopta B en `JsonFileWriter.write()`: temporal con `tempfile.mkstemp` en la
carpeta destino, `fsync`, conservación del modo del archivo anterior cuando
existe y `os.replace`; el temporal se elimina si algo falla.

## Consecuencias

- Un error de serialización o interrupción no destruye el JSON previo; el
  self-check cubre el caso de objeto no serializable.
- La interfaz pública no cambia; el coste es un archivo temporal por escritura.
- La atomicidad es por archivo, no transaccional entre varios JSON.
