---
name: Utilidades Python - Mantenimiento
description: Instalar, actualizar, versionar y verificar copias de las utilidades Python. Usar al copiar archivos a utils/, comprobar versiones con check_updates, ejecutar self-checks o mantener el sistema de skills del repositorio.
---

# Mantenimiento de utilidades

## Instalar en un proyecto destino

1. Copia solo los archivos necesarios desde `utils/` al `utils/` del proyecto destino.
2. Copia también las dependencias internas:
   - `error_system` → `json_writer`.
   - `enviar_notificaciones` → `enviar_correo`, `error_system`, `json_writer`.
3. No instales como paquete `pip` ni copies `utils/__init__.py` si el proyecto ya tiene el suyo.
4. Ejecuta el self-check de cada módulo copiado desde la raíz del proyecto:

```bash
python -m utils.csv_writer
python -m utils.error_system
python -m utils.enviar_notificaciones
```

Sustituye el nombre por el módulo correspondiente. Los self-checks de `utils/` son offline.

## Comprobar y actualizar copias

```bash
python utils/check_updates.py <origen_utils> <destino_utils>
```

- Estados: `OK`, `DESACTUALIZADO`, `FALTA_EN_DESTINO`, `MAS_NUEVO_EN_DESTINO`, `SIN_VERSION`.
- Exit codes: `0` sin problemas, `1` hay desactualizados/faltan/sin versión, `2` error de argumentos o rutas.
- Solo compara versiones; no detecta cambios de contenido con la misma versión.
- No incluye `check_updates.py` a sí mismo en la comparación.
- `MAS_NUEVO_EN_DESTINO` no cuenta como problema.

Para actualizar: revisa el `CHANGELOG.md` y las notas de migración de `TUTORIAL.md`, copia el archivo nuevo, conserva la configuración local y ejecuta el self-check.

## Extensiones

Las extensiones se copian como carpeta completa. Usa `python extensiones/check_updates.py <origen> <destino>` para comparar versiones de una extensión o de `extensiones/` entera.

## Mantenimiento del repositorio

- Validación completa: `./scripts/validar.sh`.
- Sincronización de skills: `python scripts/skills_sync.py comprobar|actualizar|verificar|registrar`.
- Al añadir una utilidad: cabecera y versión, self-check, `utils/GUIA_IA.md`, `TUTORIAL.md`, `CHANGELOG.md`, `scripts/validar.sh`, alta en `COBERTURA` de `scripts/skills_sync.py`, skill correspondiente y `registrar`.

Detalle del flujo en `references/actualizacion.md`.
