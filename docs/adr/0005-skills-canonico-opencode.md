# ADR-0005 — Skills canónicas en `.opencode/skills` con sincronización local

- **Fecha:** 2026-12-31 (decisión vigente; registro documental al cerrar `L2-03`)
- **Estado:** aceptada
- **Referencias:** [`../../docs/skills.md`](../skills.md), [`../../scripts/skills_sync.py`](../../scripts/skills_sync.py).

## Contexto

Los agentes OpenCode necesitan instrucciones operativas para reutilizar y
mantener utilidades y extensiones. Copiar guías en cada proyecto destino las
desactualiza; además, la documentación y la API pueden divergir del código.

## Opciones consideradas

- **A:** copiar skills a cada proyecto: portable, pero duplica y envejece.
- **B:** mantener la fuente canónica en `.opencode/skills/` y apuntar OpenCode a
  esa ruta con el array `skills`; un script local genera catálogos y API desde
  el código, verifica ejemplos y guarda hashes: una sola fuente, requiere
  ejecutar `skills_sync.py` al cambiar código o documentación.

## Decisión

Se adopta B: `.opencode/skills/` es la fuente canónica; `scripts/skills_sync.py`
gestiona `comprobar`, `actualizar`, `verificar`, `registrar` e `instalar`.
El estado de sincronización se versiona en `.opencode/skills/.sync/estado.json`
y no depende de Git.

## Consecuencias

- Las skills se actualizan sin copiar archivos a otros proyectos; si cambia la
  ruta del repositorio hay que actualizar la configuración que apunta a ella.
- Todo cambio de código o documentación escaneada obliga a revisar y registrar
  el estado; `./scripts/validar.sh` ejecuta `skills_sync.py verificar`.
- Los archivos generados no se editan a mano.
