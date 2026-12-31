# Skills para agentes

Las skills enseñan a los agentes OpenCode a descubrir, reutilizar e integrar las utilidades y extensiones de este repositorio sin reinventar código. No son un paquete `pip` y no sustituyen a la documentación: la complementan con instrucciones operativas y límites reales.

## Arquitectura

La fuente canónica vive en `.opencode/skills/`:

```text
.opencode/skills/
├── utilidades-python/                  # entrada y enrutamiento
├── utilidades-python-archivos/         # csv_writer, json_writer, text_writer
├── utilidades-python-errores/          # error_system, enviar_notificaciones
├── utilidades-python-correo/           # enviar_correo
├── utilidades-python-fechas/           # time_utils
├── utilidades-python-mantenimiento/    # copia, versiones, self-checks, check_updates
├── utilidades-python-extensiones/      # Docker, Compose y despliegue
└── .sync/                              # estado de sincronización (oculto para OpenCode)
```

Cada skill es un directorio con `SKILL.md`. OpenCode deriva el ID de la ruta: por ejemplo, `.opencode/skills/utilidades-python-archivos/SKILL.md` tiene ID `utilidades-python-archivos`. El `name` del frontmatter es solo la etiqueta visible. Si dos proyectos o configuraciones definen el mismo ID, OpenCode aplica precedencia y puede cargar la definición equivocada; por eso los IDs son únicos y en minúsculas con guiones.

Cada utilidad tiene una única skill responsable. Las relaciones cruzadas se enlazan, no se duplican.

| Skill | Responsabilidad | No cubre |
|---|---|---|
| `utilidades-python` | Detectar necesidad, consultar catálogo, comprobar instalación y derivar | APIs concretas |
| `utilidades-python-archivos` | Persistencia CSV, JSON y texto | Concurrencia o escrituras atómicas |
| `utilidades-python-errores` | Schema, registro, logs, rotación y pipeline de notificaciones | Transporte SMTP de bajo nivel |
| `utilidades-python-correo` | Envío SMTP directo y credenciales | Cola de errores |
| `utilidades-python-fechas` | Conversión y validación de fechas | Zonas horarias o horas |
| `utilidades-python-mantenimiento` | Instalar, actualizar, versionar, self-checks y sincronizar skills | Lógica funcional de utilidades |
| `utilidades-python-extensiones` | Contenedor, host, Compose, volúmenes, variables y seguridad | Semántica de las utilidades |

## Contenido de una skill

- `SKILL.md`: guía corta de decisión, flujo y límites principales.
- `references/api-generada.md`: firmas, símbolos, env vars y dependencias extraídas del código. **No editar a mano.**
- `references/catalogo.md` y `references/catalogo-extensiones.md`: catálogos generados. **No editar a mano.**
- `references/*.md` manual: límites, seguridad, pipeline y ejemplos ampliados.

OpenCode carga `SKILL.md` al invocar la skill y deja el resto de archivos bajo demanda. Las descripciones del frontmatter son lo que permite descubrirlas; deben mencionar el dominio y las utilidades clave.

## Uso desde otro proyecto

La forma recomendada es apuntar OpenCode a la fuente canónica mediante el array `skills`, sin copiar archivos:

```jsonc
{
  "skills": ["/ruta/a/utilidades_python/.opencode/skills"]
}
```

El instalador hace dry-run por defecto y solo modifica con `--aplicar`:

```bash
python scripts/skills_sync.py instalar /ruta/al/proyecto
python scripts/skills_sync.py instalar /ruta/al/proyecto --aplicar
```

- Añade la ruta absoluta a `opencode.json` del proyecto, preservando el resto de claves.
- Hace copia de seguridad `opencode.json.bak` antes de escribir.
- Si el archivo es JSONC con comentarios, no lo reescribe: muestra el fragmento para añadirlo a mano.
- Es idempotente: si la entrada ya existe, no cambia nada.
- No toca la configuración global del usuario. Para uso global, añade manualmente la misma ruta a `~/.config/opencode/opencode.json`.

Como las skills se leen de esta fuente, cualquier actualización del repositorio se ve sin copiar ni sincronizar nada. Si el repositorio cambia de ruta, hay que actualizar la entrada.

## Actualización de las skills

El estado de sincronización está en `.opencode/skills/.sync/estado.json`. Guarda hashes del código, API extraída con `ast`, variables de entorno, dependencias, documentación por secciones, extensiones y archivos generados. La detección usa hashes, por lo que no depende de Git ni de si hay cambios sin commit.

```bash
python scripts/skills_sync.py comprobar
python scripts/skills_sync.py actualizar
python scripts/skills_sync.py verificar
python scripts/skills_sync.py registrar
```

1. `comprobar` compara el código y la documentación actuales con el estado y lista cambios por utilidad, extensión o documento, con las skills afectadas. Sale con `1` si hay cambios.
2. `actualizar` regenera catálogo y referencias de API. No toca `SKILL.md` ni referencias manuales.
3. La persona o el agente revisa las skills afectadas y actualiza la guía manual si hace falta.
4. `verificar` valida frontmatter, IDs, enlaces, ejemplos Python, imports contra la API real y archivos generados.
5. `registrar` guarda el nuevo snapshot, fecha y hashes de los archivos generados.

Se detectan utilidades nuevas o eliminadas, cambios de versión, de firma, de símbolos públicos, de variables de entorno, de dependencias, de documentación y de extensiones. Una utilidad nueva sin skill responsable se marca como `sin_cobertura` y hace fallar `verificar`.

Si un archivo generado fue editado a mano, `actualizar` se niega a sobrescribirlo. Con `--forzar` crea una copia en `.opencode/skills/.sync/backups/` antes de regenerar. `registrar` exige que la verificación pase.

El sistema es completamente local y funciona sin conexión. No consulta GitHub ni ejecuta comprobaciones automáticas al iniciar una tarea.

## Añadir una utilidad

1. Crear `utils/<nombre>.py` con cabecera `# utilidades-python:<nombre>`, `# __version__` y self-check.
2. Actualizar `utils/GUIA_IA.md`, `TUTORIAL.md`, `CHANGELOG.md` y `scripts/validar.sh`.
3. Añadir el módulo a la skill responsable y a `COBERTURA` en `scripts/skills_sync.py`.
4. Crear o ampliar la skill con cuándo usarla, cuándo no, ejemplos y límites.
5. Ejecutar `comprobar`, `actualizar`, `verificar`, `registrar` y `./scripts/validar.sh`.

## Añadir una extensión

1. Crear `extensiones/<nombre>/` con `README.md`, self-check y versión en el `Dockerfile` (contenedor) o en el script principal (host); Compose si aplica y es de contenedor.
2. Añadirla a `extensiones/README.md`, `extensiones/GUIA_IA.md` y `scripts/validar.sh` si su self-check es local.
3. Actualizar `utilidades-python-extensiones`.
4. Ejecutar el flujo de sincronización y la validación completa.

## Validación

```bash
./scripts/validar.sh
```

El script ejecuta los self-checks de `utils/`, los de las herramientas de extensiones y `python scripts/skills_sync.py verificar`, además del lint, SAST, tests, `gitleaks` y `pip-audit`. Exige Flask y las herramientas de seguridad en el entorno; falla si faltan. La verificación de skills no depende de Flask.

## Resolución de problemas

- **Una skill no aparece en OpenCode:** comprobar que el archivo es `SKILL.md` dentro de un directorio, que el ID es correcto y que el frontmatter tiene `description`.
- **`verificar` falla por un archivo generado:** ejecutar `actualizar` y revisar los cambios.
- **`comprobar` marca `sin_cobertura`:** asignar la utilidad a una skill y a `COBERTURA`.
- **`instalar --aplicar` no modifica la configuración:** el archivo es JSONC con comentarios; añadir la entrada a mano.
- **Una skill importa un símbolo inexistente:** el ejemplo usa una API que no está en el código actual; corregir el ejemplo o la versión documentada.
- **Dos skills con el mismo ID:** revisar las rutas de configuración; OpenCode cargará la de mayor precedencia.

## Limitaciones conocidas

- La extracción con `ast` no entiende semántica, intención ni comportamiento dinámico. Las referencias manuales siguen siendo necesarias.
- Los ejemplos se compilan y se valida que los símbolos importados existan, pero no todos se ejecutan; los self-checks y los tests cubren la lógica de las utilidades.
- El sistema no copia skills a otros proyectos; depende de que la ruta canónica sea accesible.
- Las pruebas de build de Docker no forman parte de la validación local obligatoria.
