---
name: Utilidades Python
description: Punto de entrada para reutilizar las utilidades Python y extensiones Docker de este repositorio antes de implementar soluciones equivalentes. Usar cuando un proyecto Python necesite CSV, JSON, texto, errores, logs, correo, notificaciones, fechas o mantenimiento de copias.
---

# Utilidades Python

Usa esta skill antes de escribir código para resolver algo que ya cubren las utilidades del repositorio. No es un paquete `pip`: cada utilidad se copia archivo a archivo dentro de `utils/` del proyecto destino.

## Flujo de trabajo

1. Identifica la necesidad concreta del proyecto.
2. Lee `references/catalogo.md` para ver utilidades, versiones, dependencias y skill responsable.
3. Comprueba si el proyecto ya tiene `utils/<nombre>.py`.
4. Si existe, lee su `# __version__` y compárala con la del catálogo. No uses APIs que no estén en la versión instalada.
5. Si falta o está desactualizada, sigue `utilidades-python-mantenimiento` para copiar los archivos y sus dependencias.
6. Carga la skill especializada correspondiente antes de escribir la integración.
7. Configura solo las variables de entorno necesarias, sin incluir secretos en el código.
8. Ejecuta el self-check de cada utilidad instalada o actualizada.
9. Informa al usuario de qué utilidades has reutilizado y de las que has copiado.

## Enrutamiento

| Necesidad | Skill |
|---|---|
| CSV, JSON o texto plano | `utilidades-python-archivos` |
| Errores, logs de control, trazas, notificaciones por correo | `utilidades-python-errores` |
| Enviar un correo SMTP directo | `utilidades-python-correo` |
| Fechas `YYYYMMDD` / `YYYY-MM-DD` | `utilidades-python-fechas` |
| Copiar, actualizar, versionar o verificar utilidades | `utilidades-python-mantenimiento` |
| Docker, Compose, visor de logs, escáner de vulnerabilidades | `utilidades-python-extensiones` |

## Reglas

- No instales `utils/` con `pip` ni lo publiques como paquete.
- No reinventes una utilidad existente si cubre el caso.
- No copies una utilidad sin copiar sus dependencias internas.
- No uses una API de una versión distinta a la instalada en el proyecto.
- No ejecutes self-checks que necesiten red o credenciales reales; los self-checks de `utils/` son offline.
- Si el proyecto no es Python o la utilidad no encaja, dilo y no la fuerces.
