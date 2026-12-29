---
name: utilidades-python-implementacion
description: Implementa en un proyecto Python las utilidades de utilidades_python aprobadas en una guía de adopción, tanda a tanda, siguiendo la skill especializada de cada utilidad y verificando con tests y prueba real.
---

# Implementación de utilidades_python

## Cuándo usarla
Solo con una guía de adopción aprobada por Ignacio, tanda a tanda. Sin guía
aprobada, derivar a `utilidades-python-adopcion`.

## Reglas
- Una tanda cada vez; al terminar, parar y pedir validación antes de la
  siguiente. Ninguna tanda se da por completa sin su confirmación.
- La API real manda: consultar la skill especializada de cada utilidad
  (`utilidades-python-archivos`, `-errores`, `-correo`, `-fechas`,
  `-mantenimiento`, `-extensiones`) y sus referencias generadas antes de
  escribir código. No inventar firmas.
- Instalar o copiar las utilidades según `utilidades-python-mantenimiento`,
  con la versión que diga la guía.
- Cambios mínimos: sustituir el patrón reinventado por la utilidad sin
  refactorizar de paso lo que no toca la tanda.
- Secretos fuera del código: credenciales SMTP y similares por variables
  de entorno, nunca en commits.
- Git: sin commit ni push sin autorización expresa; solo /commit con
  archivos exactos.

## Flujo por tanda
1. Releer la tanda aprobada y los archivos afectados.
2. Plan breve: qué, por qué y archivos. Esperar confirmación si el plan
   se desvía de la guía.
3. Implementar siguiendo la skill especializada.
4. Verificar: tests del proyecto, self-check de la utilidad y prueba real
   del comportamiento cambiado.
5. Resumir qué cambió, qué se verificó y qué queda; esperar validación.
