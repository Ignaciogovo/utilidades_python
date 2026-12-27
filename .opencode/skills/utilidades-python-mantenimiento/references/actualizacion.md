# Actualización y mantenimiento

## Actualizar una utilidad en un proyecto

1. Compara versiones:

```bash
python utils/check_updates.py /ruta/utilidades_python/utils/ /ruta/mi_proyecto/utils/
```

2. Lee `CHANGELOG.md` y la sección de migración correspondiente en `TUTORIAL.md`.
3. Copia el archivo nuevo sobre el destino.
4. Revisa si cambiaron dependencias internas.
5. Ejecuta el self-check desde la raíz del proyecto:

```bash
python -m utils.<modulo>
```

6. Revisa que el proyecto siga usando solo APIs presentes en la versión instalada.

## Limitaciones de `check_updates`

- Compara solo el número de versión de la cabecera `# __version__`.
- Si dos archivos tienen la misma versión pero contenido distinto, no lo detecta.
- Ignora archivos sin `__version__` o con formato no numérico.
- No actualiza archivos; solo informa.
- En `utils/` excluye `check_updates.py` del listado.

## Sincronización de skills del repositorio

Las skills viven en `.opencode/skills/` y se sincronizan con el código y la documentación mediante `scripts/skills_sync.py`:

```bash
python scripts/skills_sync.py comprobar
python scripts/skills_sync.py actualizar
python scripts/skills_sync.py verificar
python scripts/skills_sync.py registrar
```

- `comprobar` compara el snapshot actual con `.opencode/skills/.sync/estado.json` y lista cambios por utilidad, extensión o documentación.
- `actualizar` regenera catálogos y referencias de API; no modifica `SKILL.md` ni referencias manuales.
- `verificar` valida frontmatter, IDs, enlaces, ejemplos Python, símbolos importados y archivos generados.
- `registrar` guarda versiones, commit, indicador `dirty`, fecha y hashes.

Si un archivo generado fue editado a mano, `actualizar` y `registrar` se niegan a sobrescribirlo salvo `--forzar`, que crea una copia en `.opencode/skills/.sync/backups/`.

## Añadir una utilidad

1. Crea `utils/<nombre>.py` con cabecera `# utilidades-python:<nombre>`, `# __version__` y self-check.
2. Añade el módulo a `utils/GUIA_IA.md`, `TUTORIAL.md`, `CHANGELOG.md` y `scripts/validar.sh`.
3. Decide su skill responsable y añádelo a `COBERTURA` en `scripts/skills_sync.py`.
4. Crea o actualiza la skill correspondiente con guía de uso y límites.
5. Ejecuta `comprobar`, `actualizar`, `verificar`, `registrar` y `./scripts/validar.sh`.

Si una utilidad nueva no tiene skill responsable, `verificar` falla y `comprobar` la marca como `sin_cobertura`.

## Añadir una extensión

1. Crea `extensiones/<nombre>/` con `Dockerfile` versionado, `README.md`, `compose.yaml` si aplica y self-check.
2. Añádela a `extensiones/README.md`, `extensiones/GUIA_IA.md` y `scripts/validar.sh` si su self-check es local.
3. Actualiza la skill `utilidades-python-extensiones`.
4. Ejecuta el flujo de sincronización de skills.

## Distribución de skills

Para usar las skills en otro proyecto OpenCode sin copiarlas:

```bash
python scripts/skills_sync.py instalar /ruta/al/proyecto --aplicar
```

Añade la ruta absoluta de `.opencode/skills` al array `skills` de `opencode.json`. Sin `--aplicar` solo muestra el fragmento. Si el archivo es JSONC con comentarios, no lo modifica.
