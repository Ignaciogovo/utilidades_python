---
name: utilidades-python-adopcion
description: Analiza un proyecto Python y propone dónde usar utilidades_python (archivos, errores/logs, correo, fechas, mantenimiento y extensiones), generando una guía de adopción por tandas. Solo lectura: no modifica el proyecto.
---

# Adopción de utilidades_python: análisis y propuesta

## Cuándo usarla
Cuando Ignacio pida analizar un proyecto para aprovechar `utilidades_python`,
detectar código reinventado (logging propio, escritura CSV/JSON/texto,
envío de correo, fechas, notificaciones) o preparar una guía de adopción.

## Reglas
- Solo lectura. No modificar, instalar ni copiar nada en el proyecto.
- Consultar primero la skill `utilidades-python` y su catálogo para conocer
  las utilidades y versiones reales; no proponer de memoria.
- Cada propuesta se apoya en evidencia del proyecto: archivo y patrón
  encontrado. Sin evidencia, no hay propuesta.
- Respetar los límites declarados por cada skill especializada (p. ej.
  archivos no cubre concurrencia ni escrituras atómicas; fechas no cubre
  zonas horarias). Si el proyecto necesita eso, decir que no encaja.
- No proponer sustituir código que ya funciona bien solo por uniformidad:
  el beneficio debe ser concreto (menos código, logs consistentes,
  notificaciones, mantenimiento).

## Flujo
1. Inventario: lenguaje, estructura, dependencias, entrypoints, tests,
   Docker/Compose y dónde vive hoy cada responsabilidad (logs, archivos,
   correo, fechas, errores).
2. Cruce con el catálogo de `utilidades-python`: para cada utilidad,
   clasificar el proyecto en `ya la usa`, `encaja`, `no encaja` o
   `sin evidencia`.
3. Propuesta por utilidad que encaja: qué código actual sustituiría o
   complementaría, beneficio, riesgo, esfuerzo estimado y skill
   especializada que manda en la implementación.
4. Generar la guía de adopción (ver references/guia-adopcion.md) ordenada
   en tandas aprobables una a una: primero errores/logs, después archivos,
   correo y fechas, y extensiones al final.
5. Presentar la guía y esperar la aprobación de Ignacio por tanda. La
   implementación la hace `utilidades-python-implementacion`.
