# Informe de validación — 2026-12-31

- **Proyecto:** `utilidades_python`.
- **Estándar:** standard-project v0.2.1.
- **Fecha de validación:** 2026-12-31 (paso I: decisiones del propietario registradas y puerta previa a commit; árbol actual).
- **Commit base:** `3d8d5e70a3052ac4d9d1f621cc0ad5298ce913e8` (`main`), con los cambios de la migración en árbol de trabajo sin commit.
- **Resultado:** **L2 no declarado**. **L2 pendiente de commit, CI remota verde y evidencias de operación**, sin declarar todavía. Decisiones del propietario registradas el 2026-12-31: `L2-05` pasa a **Cumple** por decisión registrada (sin etiquetas; contrato de versión = cabecera `__version__` + `CHANGELOG.md`); `CORE-07`/`DCK-08` mantienen deuda de mínimo privilegio con expediente de `--user` y cierre ligado al P0 de `enviar_notificaciones`. No quedan requisitos en **No cumple**; los pendientes están en **Pendiente de evidencia**.
- **Alcance de este informe:** tabla requisito a requisito sobre el árbol actual (CORE, L2 y perfiles PY y DCK adoptados), clasificación de pendientes por vías, evidencia de la validación en entorno limpio con SAST incluido, archivos pendientes de commit y límites. El estado breve está en [`state.md`](state.md).

## 1. Tabla requisito a requisito (CORE, L2 y perfiles PY y DCK adoptados)

Estados: **Cumple**, **No cumple**, **No aplica** (con motivo), **Pendiente de evidencia**, **Cumple con exención EX-001** (solo la parte exenta). Sin agrupar reglas.

| ID | Estado | Evidencia / motivo |
|---|---|---|
| CORE-01 | Cumple | Revisión de árbol y `git ls-files` el 2026-12-31: sin `.env`, `__pycache__`, `.venv`, logs ni notificaciones versionados; `.gitignore` cubre secretos, entornos y cachés; los `.env` reales, `logs/`, `notificaciones/` y `__pycache__/` quedan ignorados. La copia limpia del paso H se construyó solo con archivos versionados y no ignorados, sin `.env`, `.venv` ni cachés. `.opencode/skills/.sync/estado.json` es estado de sincronización versionado. |
| CORE-02 | Cumple | `README.md` con propósito, requisitos, quickstart, estructura, comandos, enlaces y limitaciones; se corrigieron la versión de `log_viewer` (1.0.3) y la declaración de CI inexistente. Comandos de `docs/operacion.md` y `scripts/validar.sh` ejecutados en copia limpia el 2026-12-31 con **exit 0**; enlaces relativos de README, AGENTS, `docs/state.md`, `docs/validacion-20261231.md`, `docs/operacion.md` y `docs/adr/` comprobados sin roturas. |
| CORE-03 | Cumple | Configuración por variables de entorno; `.env.example` en `extensiones/log_viewer/` y `extensiones/check_vulnerabilidades/`; ejemplo ficticio en `extensiones/enviar_notificaciones/README.md`; `.env` reales ignorados y no versionados; `gitleaks dir` sobre copia de trabajo y `gitleaks git --log-opts=--all` sobre 87 commits: **no leaks found**; Dockerfiles y Compose revisados sin secretos; rotación documentada en `docs/operacion.md`. |
| CORE-04 | Cumple | `extensiones/log_viewer/requirements.txt` declara directas; `requirements.lock` fija directas y transitivas con hashes; instalación limpia con `pip install --require-hashes -r requirements.lock` OK; `pip-audit -r requirements.lock` → **No known vulnerabilities found**; imágenes base fijadas por tag concreto; `pyproject.toml` es solo configuración de herramientas, no empaquetado. |
| CORE-05 | Cumple con exención EX-001 | `ruff 0.17.8` con `pyproject.toml` (reglas `E4`, `E9`, `F`) → **All checks passed!** dentro de `./scripts/validar.sh`. El formateador no se adopta por **EX-001** (solo formateador; revisión 2027-12-31); queda deuda de 4 avisos `E7` en `utils/enviar_notificaciones.py`. |
| CORE-06 | Cumple | Suite `unittest` determinista en copia limpia: **25 tests OK** en `tests/` (incluidos 6 del modo host de `check_vulnerabilidades`) y **5 tests OK** en `extensiones/log_viewer/`; self-checks de las 8 utilidades, `extensiones/check_updates.py` y `scanner.py --self-check` OK; comandos documentados en `docs/operacion.md` y `AGENTS.md`. |
| CORE-07 | Pendiente de evidencia | Validación de entradas y errores revisada en `utils/` y `extensiones/`; tests de casos límite existen (flujo de errores, auth de `log_viewer`, modo host del escáner). `log_viewer` usa UID 10001 con `cap_drop: ALL`, `no-new-privileges` y `read_only`; `check_vulnerabilidades` ya no tiene imagen ni contenedor. Queda el mínimo privilegio de `enviar_notificaciones`: la imagen ejecuta por defecto como UID 0. Decisión del propietario (2026-12-31): expediente con `--user "$(id -u):$(id -g)"` documentado en README y cron como mecanismo actual; el cambio de la imagen a usuario no-root queda unido a la corrección del entrypoint P0 en un paso posterior. Criterio de cierre: entrypoint de producción separado del self-check con test, imagen no-root por defecto con test y evidencia de ejecución real en el servidor. Hasta entonces sigue en **Pendiente de evidencia**. |
| CORE-08 | Pendiente de evidencia | Licencia MIT (`LICENSE`) y estrategia de ramas documentada (`AGENTS.md`), pero al validar (antes del commit) el trabajo seguía fuera de Git: **45 entradas pendientes en `main` (27 modificados, 2 borrados y 16 rutas nuevas)**, sin commit ni PR. Autorización registrada para los 6 commits en `feature/migracion-standard-0.2.1` y una PR contra `main` sin reescribir historial. No hay tags (`git tag -l` vacío; sin tags por decisión `L2-05`). Paso exacto que lo cierra: commit, push, PR con CI verde, revisión humana del diff real y árbol limpio. |
| CORE-09 | Cumple | `AGENTS.md` prohíbe `git add`/`commit` sin autorización y condiciona push, ramas y merge; historial con PRs mergeados por el propietario; permisos efectivos revisados en `opencode.jsonc` del entorno (`git push` denegado, `rm -rf` y lectura de `.env` con confirmación); en esta validación no se ejecutó acción irreversible ni commit/push/tag/despliegue. |
| CORE-10 | Pendiente de evidencia | `AGENTS.md` actualizado con cláusula de seguridad: secretos fuera del contexto, contenido no confiable/prompt injection, mínimo privilegio y revisión humana del diff real; `AGENTS.md` es declarativo. Puerta de calidad ejecutada y secretos fuera del contexto (no se abrió ningún `.env`; `gitleaks` sin secretos reales). Paso exacto que lo cierra: revisión humana del diff real de este cierre por el propietario. |
| L2-01 | Cumple | Evidencia local del 2026-12-31 en copia limpia (`/tmp/opencode/pasoH-final-limpiO.E7eMFd`): `./scripts/validar.sh` → **exit 0** con lint, **SAST con bandit 1.9.4**, self-checks, tests, `gitleaks` (árbol e historial) y `pip-audit`; CI mínima en `.github/workflows/validacion.yml` con acciones y herramientas fijadas (incluida `bandit==1.9.4`), no ejecutada en GitHub porque no hay commit/push. Formateador cubierto por EX-001. |
| L2-02 | Cumple | Estrategia breve de pruebas por riesgo registrada en `docs/operacion.md` (sección «Estrategia de pruebas por riesgo»): cubre persistencia de `utils/`, flujo de notificaciones/reintentos, auth y exposición de `log_viewer`, escáner en host, skills y cadena de suministro; distingue lo automatizado (stubs, directorios temporales, Docker/Trivy simulados) de lo manual/pendiente (SMTP real, servidor, CI remota, despliegue). |
| L2-03 | Cumple | `docs/arquitectura.md` documenta contexto, componentes, integraciones y datos; `docs/adr/README.md` indexa seis ADR breves (escáner en host, `utils/` copiables, escritura atómica, uid/gid de `enviar_notificaciones`, skills canónicas y puerta de calidad con SAST), con contexto, opciones, decisión y consecuencias; la deuda está en `docs/state.md` con responsable y próximo paso. |
| L2-04 | Pendiente de evidencia | Estrategia de ramas documentada en `AGENTS.md`; historial con PRs; evidencia local de la puerta de calidad (`L2-01`) disponible y verde con SAST. El cierre sigue en `main` sin commit, sin PR y sin auto-revisión guiada registrada. Paso exacto que lo cierra: autorización, commit/push, PR (o auto-revisión guiada registrada del diff) y CI verde antes de integrar. |
| L2-05 | Cumple | **Decisión registrada del propietario (2026-12-31): sin etiquetas (tags) de Git.** El contrato de versión es la cabecera `# __version__` de cada módulo/extensión y `CHANGELOG.md`; documentado en `README.md` (Convención de versionado), `docs/state.md` y este informe. `git tag -l` vacío por decisión, no por carencia; no se crea ninguna etiqueta. SemVer simple en cabeceras y `CHANGELOG.md` vigentes. |
| L2-06 | Cumple | Rotación documentada en `docs/operacion.md`; `gitleaks` 8.30.1 y `pip-audit` 2.10.1 en `scripts/validar.sh` y CI; **SAST integrado**: `bandit` 1.9.4 fijado en `scripts/validar.sh` y `.github/workflows/validacion.yml`, alcance `utils/`, `extensiones/`, `scripts/` y `tests/`, configuración en `pyproject.toml`, sin `--exit-zero` ni umbral por severidad; salida real en limpio: **No issues identified** (3231 líneas, 0 low/medium/high). B104 de `log_viewer/app.py` y lows de asserts/subprocess/secretos ficticios tratados en configuración justificada (`docs/operacion.md`, «SAST con bandit»). Auth de `log_viewer` y validación de entradas revisadas. La CI remota se registra en `CORE-08`/`L2-04`. |
| L2-07 | Cumple | `log_viewer` 1.0.3: logs de Gunicorn/app a stdout/stderr sin secretos; `HEALTHCHECK` en el Dockerfile ejecutado en contenedor local con resultado **healthy** (`FailingStreak: 0`, `ExitCode: 0`) y `GET /healthz` → **200 `ok\n`**; rollback documentado en `docs/operacion.md`; sin datos no regenerables almacenados por el servicio (logs montados en solo lectura; backups no aplican). No se desplegó en el servidor del propietario ni se ejecutó allí redespliegue; esa evidencia de producción no consta y queda como evidencia de operación pendiente. |
| L2-08 | Pendiente de evidencia | `AGENTS.md` existe, incluye planificación y límites de autonomía, permisos efectivos revisados (`deny git push`, `ask rm -rf` y `ask` `.env`) y la cláusula de defensa frente a contenido no confiable/prompt injection y no cargar instrucciones de terceros sin revisión. Paso exacto que lo cierra: revisión humana del diff real y registro de la validación del propietario. |
| L2-09 | Pendiente de evidencia | README, `AGENTS.md`, `TUTORIAL.md`, `docs/arquitectura.md`, `docs/adr/`, `docs/operacion.md` (incluida estrategia de pruebas y rollback) y `docs/state.md` como fuente única existen y están alineados; la parte de agentes remite a `AGENTS.md` conforme a `L2-08`, que sigue pendiente de revisión humana del diff. Paso exacto que lo cierra: cerrar `L2-08` con la validación del propietario. |
| PY-01 | Cumple | `utils/` solo stdlib y declarado en `README.md`; `extensiones/log_viewer/requirements.txt` declara directas; `requirements.lock` fija directas y transitivas con hashes; no hay `.venv` versionado; instalación limpia con `--require-hashes` OK; `pyproject.toml` no empaqueta el proyecto. |
| PY-02 | Cumple | `docs/operacion.md` documenta Python 3.11+, venv para `log_viewer` y el lock; tests de `log_viewer` ejecutados en venv limpio (**5 OK**); `utils/` no depende de paquetes globales no declarados; `bandit 1.9.4` documentado como herramienta de la puerta. |
| PY-03 | Cumple con exención EX-001 | Linter Ruff configurado en `pyproject.toml` y ejecutado en verde por `scripts/validar.sh` el 2026-12-31; formateador exento mediante **EX-001** (revisión 2027-12-31). |
| PY-04 | Cumple | `python -m unittest discover -s tests -v` documentado y ejecutado (**25 OK**); tests de `log_viewer` (**5 OK**) en venv limpio; deterministas con stubs y directorios temporales, sin red ni reloj real. |
| PY-05 | Cumple | Estructura `utils/`, `extensiones/`, `scripts/`, `tests/`, `docs/` (con `docs/adr/`); entry points `python -m utils.<módulo>` y scripts de extensión; configuración por variables de entorno; `grep` sin `sys.path` hacks en código del repo; sin lógica de negocio en scripts de arranque. |
| PY-06 | Cumple | Revisión del código: sin `eval`/`exec`/`pickle`/`shell=True` en código del repo; `scanner.py` usa `subprocess.run` con lista de argumentos, binarios fijos y `timeout=600`; validación de entradas y tests de casos límite; sin secretos en logs. **SAST en la puerta de calidad**: `bandit 1.9.4` en `scripts/validar.sh` y CI, ejecutado en limpio sin hallazgos fuera de la línea base justificada. La ejecución remota de CI se registra en `CORE-08`/`L2-04`. |
| PY-07 | Cumple | Pruebas de integración con stubs/servicios desechables: `tests/test_flujo_errores.py` (directorios temporales, `_StubEmailWriter`, lock), `extensiones/log_viewer/test_app.py` (cliente Flask, login, healthz), `tests/test_check_vulnerabilidades.py` (Docker/Trivy simulados), self-checks con SMTP falso; ejecución 25 + 5 OK el 2026-12-31; estrategia por riesgo en `docs/operacion.md`. |
| PY-08 | Cumple | Lock completo con hashes; sin dependencias solo de desarrollo (documentado en `docs/operacion.md` junto con la actualización del lock); `pip-audit -r extensiones/log_viewer/requirements.lock` dentro de `./scripts/validar.sh` y CI. |
| PY-09 | No aplica | Requisito L3; el nivel adoptado es L2 y L3 no está activado. Se reevalúa si se reclasifica (por ejemplo `check_vulnerabilidades` al desplegarse). |
| PY-10 | Cumple | `log_viewer` es servicio Python con logging a stdout/stderr, configuración por entorno y manejo de errores; `GET /healthz` y `HEALTHCHECK` verificados en contenedor local **healthy**; rollback documentado en `docs/operacion.md`; sin redespliegue en servidor del propietario registrado. |
| DCK-01 | Cumple | Imágenes base fijadas por tag concreto: `python:3.11-slim` (`enviar_notificaciones`), `python:3.12-slim` (`log_viewer`); sin `latest`. `check_vulnerabilidades` 2.0.0 ya no tiene imagen: usa Trivy 0.76.1 verificado por SHA-256 en el host. Builds de las dos extensiones en contenedor verificados con **exit 0** en la validación del 2026-12-31 (sin cambios de Dockerfile en el paso H). |
| DCK-02 | Cumple | `.dockerignore` raíz presente; prueba aislada de contexto (Dockerfile sonda `COPY . /ctx` sobre copia con `.env` ficticio y `.git` real) con **0** entradas para `.git`, `.env`, `tests/`, `__pycache__`, `.venv`, `logs/` y `notificaciones/`; build raíz de `enviar_notificaciones` OK con ese contexto. El archivo sigue sin commit, lo que se registra en `CORE-08`. |
| DCK-03 | Cumple | Revisión de los dos `Dockerfile` y del `compose.yaml` activos (`enviar_notificaciones` y `log_viewer`): sin secretos en `ENV`/`ARG`/`COPY` ni en Compose; `check_vulnerabilidades` no tiene contenedor ni Compose. `gitleaks dir` y `gitleaks git` sin hallazgos; el contexto de build raíz verificado no incluye `.env` ni `.git`. |
| DCK-05 | Cumple | `log_viewer` 1.0.3 expone `GET /healthz`, declara `HEALTHCHECK` en `Dockerfile` y `compose.yaml` con `restart: unless-stopped`; contenedor local **healthy**, `/healthz` 200 `ok\n`; logs a stdout/stderr sin datos sensibles. |
| DCK-06 | No aplica | Requisito L3; L3 no está adoptado. Se reevalúa si se reclasifica al desplegar. |
| DCK-07 | No aplica | Sin despliegue en producción y sin datos no regenerables del repositorio; los volúmenes de las extensiones son datos operativos del usuario (logs, notificaciones, estado anti-repetición). Se reevalúa al desplegar. |
| DCK-08 | Pendiente de evidencia | `enviar_notificaciones` ejecuta por defecto como `uid=0(root)` (sin `USER`). Decisión del propietario (2026-12-31): expediente con `--user "$(id -u):$(id -g)"` documentado como mecanismo actual en su README, cron y ADR-0004; el cambio de la imagen a usuario no-root queda unido a la corrección del entrypoint P0 en un paso posterior. Criterio de cierre: entrypoint de producción separado del self-check con test, imagen no-root por defecto con test y evidencia de ejecución real en el servidor. `log_viewer` como `uid=10001(app)` con `cap_drop: ALL`, `no-new-privileges` y `read_only`; `check_vulnerabilidades` 2.0.0 ya no es imagen ni contenedor (modo host, fuera de esta regla). Regla determinista UID 0 + expediente sin evidencia de ejecución real → sigue **Pendiente de evidencia**. |
| DCK-09 | Cumple | Comprobación local de runtime el 2026-12-31: `log_viewer` publicado solo en `127.0.0.1:18080->8080/tcp`, contenedor **healthy**, `GET /healthz` 200; `docker inspect` sin `network_mode: host`; `enviar_notificaciones` no declara `ExposedPorts`; `check_vulnerabilidades` es proceso de host sin puertos. Sin despliegue productivo; se reevalúa al desplegar. |
| DCK-10.1 | Cumple | Revisión de los dos `Dockerfile` y del `compose.yaml` activos: sin `privileged: true`/`--privileged` ni equivalente; sin `network_mode: host`; `docker inspect` del contenedor `log_viewer` confirma `Privileged=false`; builds OK; no quedan contenedores de prueba en ejecución. `check_vulnerabilidades` no tiene contenedor. |
| DCK-10.2 | Cumple | Compose de `log_viewer`: `cap_drop: [ALL]`, `security_opt: no-new-privileges:true`, `read_only: true` y `tmpfs: /tmp`; sin capabilities añadidas, dispositivos ni namespaces del host; `docker inspect` confirma `CapDrop=["ALL"]`, `SecurityOpt=["no-new-privileges:true"]` y `ReadonlyRootfs=true`. `check_vulnerabilidades` no tiene Compose ni contenedor. |
| DCK-11 | Cumple | Ningún `Dockerfile`/`compose.yaml` usa `network_mode: host` ni `--network host`; el contenedor `log_viewer` se ejecutó en red `bridge` con bind de puerto en loopback; no se comparte namespace de red del host. |
| DCK-12.1 | No aplica | `check_vulnerabilidades` 2.0.0 se ejecuta en el host con el CLI de Docker y ya no tiene `Dockerfile` ni `compose.yaml`; ningún contenedor del repositorio monta `/var/run/docker.sock`. No hay carga de trabajo en contenedor con acceso al plano de control. Decisión y motivo en `docs/expediente-check-vulnerabilidades.md` y `docs/adr/0001-escaner-vulnerabilidades-host.md`. |
| DCK-12.2 | No aplica | No existe carga de trabajo en contenedor con acceso al plano de control de `check_vulnerabilidades`: el inventario se consulta con el CLI de Docker desde un proceso del host. No hay modalidad D que evaluar. |
| DCK-12.3.a | No aplica | No existe intermediario/proxy que medie el acceso al plano de control; el acceso es directo al socket (D). Si se introduce un socket-proxy se reevalúa con control de acceso efectivo por cliente/operación. |
| DCK-12.3.b | No aplica | No hay intermediario; no aplica hasta que exista. |
| DCK-12.3.c | No aplica | No hay intermediario; no aplica hasta que exista. |
| DCK-12.3.d | No aplica | No hay intermediario; no aplica hasta que exista. |
| DCK-12.3.e | No aplica | No hay intermediario; no aplica hasta que exista; si se introduce, inventariar versión de API y reevaluación. |

### Resumen de la tabla y declaración de nivel

- **Cumple (28):** `CORE-01`, `CORE-02`, `CORE-03`, `CORE-04`, `CORE-06`, `CORE-09`, `L2-01`, `L2-02`, `L2-03`, `L2-05`, `L2-06`, `L2-07`, `PY-01`, `PY-02`, `PY-04`, `PY-05`, `PY-06`, `PY-07`, `PY-08`, `PY-10`, `DCK-01`, `DCK-02`, `DCK-03`, `DCK-05`, `DCK-09`, `DCK-10.1`, `DCK-10.2`, `DCK-11`.
- **Cumple con exención registrada (2):** `CORE-05` y `PY-03`, solo en la parte de formateador, por **EX-001** (2026-12-31; revisión 2027-12-31; aprobador: Ignacio). No hay otras exenciones.
- **No cumple (0):** ninguno.
- **Pendiente de evidencia (7):** `CORE-07`, `CORE-08`, `CORE-10`, `L2-04`, `L2-08`, `L2-09`, `DCK-08`.
- **No aplica (10):** `PY-09`, `DCK-06`, `DCK-07`, `DCK-12.1`, `DCK-12.2`, `DCK-12.3.a`, `DCK-12.3.b`, `DCK-12.3.c`, `DCK-12.3.d`, `DCK-12.3.e` (motivos en la tabla).
- **Gates:** Gate CORE **No superado** (`CORE-07`, `CORE-08`, `CORE-10` pendientes de evidencia); Gate L2 **No superado** (`L2-04`, `L2-08`, `L2-09` pendientes de evidencia; `L2-05` cerrado por decisión); Gate tecnologías PY/DCK **No superado** (`DCK-08` pendiente de evidencia); Gate L3 no aplica (L3 no adoptado).
- **Conclusión:** **L2 pendiente de commit, CI remota verde y evidencias de operación**, sin declarar todavía. Las dos decisiones del propietario del paso I están registradas: `L2-05` **Cumple** por decisión (sin tags) y `CORE-07`/`DCK-08` con expediente `--user` y deuda de imagen no-root unida al P0. Quedan pendientes de evidencia el commit/push/PR con CI verde, la revisión humana del diff y la evidencia de operación en el servidor. **EX-001** se mantiene registrada y no cubre estos pendientes.

## 2. Clasificación de los pendientes por vía y acción

| Requisito(s) | Vía | Situación | Paso exacto que cierra o decisión pendiente |
|---|---|---|---|
| `L2-02`, `L2-03` | a) Cerrable ahora | Hecho | Estrategia de pruebas por riesgo en `docs/operacion.md`; `docs/adr/` con índice y seis ADR breves. |
| `L2-06`, `PY-06` | a) Cerrable ahora | Hecho | `bandit` 1.9.4 en `scripts/validar.sh` y CI, configuración `pyproject.toml`, línea base justificada en `docs/operacion.md`; B104 y lows tratados explícitamente. |
| `CORE-10`, `L2-08` (parte documental) | a) Cerrable ahora | Hecho | Cláusula de secretos, contenido no confiable/prompt injection, mínimo privilegio y revisión humana en `AGENTS.md`. |
| `CORE-08`, `L2-04`, `CORE-10`, `L2-08`, `L2-09` (parte humana/CI) | b) Pendiente de commit/CI/revisión | Pendiente de evidencia | Autorización registrada → 6 commits en `feature/migracion-standard-0.2.1` → push → PR contra `main` con CI verde → revisión humana del diff real → árbol limpio. |
| `L2-07` y despliegue/operación | b) Evidencia de servidor | Pendiente de evidencia de operación | Evidencia de despliegue/redespliegue y healthcheck en el servidor del propietario cuando despliegue. No se instaló ni desplegó nada. |
| `L2-05` | c) Decisión del propietario | Decidido: **Cumple** | Decisión registrada (2026-12-31): sin tags de Git; el contrato de versión es la cabecera `# __version__` de cada módulo/extensión y `CHANGELOG.md`. Documentado en `README.md`, `docs/state.md` y este informe. |
| `CORE-07`, `DCK-08` | c) Decisión del propietario | Decidido con deuda; pendiente de evidencia | Decisión registrada (2026-12-31): `--user "$(id -u):$(id -g)"` documentado como mecanismo actual; cambio de imagen a no-root unido a la corrección del entrypoint P0 en paso posterior. Criterio de cierre: entrypoint de producción separado del self-check con test, imagen no-root por defecto con test y evidencia de ejecución real en el servidor. |

## 3. Validación en entorno limpio (paso H, 2026-12-31)

### 3.1 Entorno

- Copia limpia: `/tmp/opencode/pasoH-final-limpiO.E7eMFd`, construida desde `git ls-files -z --cached --others --exclude-standard` (solo archivos versionados y no ignorados) más `.git` para que `gitleaks git` pudiera revisar el historial; **sin** `.env`, `.venv` de origen, `__pycache__`, `.ruff_cache`, logs, notificaciones ni `pruebas/` del árbol de trabajo.
- Commit base: `3d8d5e70a3052ac4d9d1f621cc0ad5298ce913e8`; rama `main`; sin tags.
- Python del venv limpio: 3.14.11; `extensiones/log_viewer/.venv` creado de nuevo e instalado con `pip install --require-hashes -r extensiones/log_viewer/requirements.lock` (Flask 3.1.3, Gunicorn 23.0.0).
- Herramientas: Ruff 0.17.8, `bandit` 1.9.4, `gitleaks` 8.30.1, `pip-audit` 2.10.1; Docker client/server 29.10.2 disponible.
- Skills antes de la copia: `python scripts/skills_sync.py comprobar` → `Skills al día con el código y la documentación.`; `verificar` → `Skills verificadas correctamente.`; `registrar` → `Estado registrado: 8 utilidades, 3 extensiones`.

### 3.2 Puerta completa en el entorno limpio

Comando ejecutado:

```bash
PYTHON=/tmp/opencode/pasoH-final-limpiO.E7eMFd/extensiones/log_viewer/.venv/bin/python \
  PATH="/tmp/opencode/bin:$PATH" ./scripts/validar.sh
```

Resultado real: **exit 0**. Salida completa en `/tmp/opencode/pasoH-final-validar.log`; extracto literal:

```text
All checks passed!
[main]	INFO	profile exclude tests: B105,B106,B603,B404,B101,B104
...
Test results:
	No issues identified.

Code scanned:
	Total lines of code: 3231
...
csv_writer v1.0.0 OK
text_writer v1.0.1 OK
json_writer v1.0.1 OK
error_system v2.4.0 OK
time_utils v1.0.0 OK
enviar_correo v1.0.3 OK
enviar_notificaciones v1.2.2 OK
check_updates v1.0.0 OK
check_updates (extensiones) v1.1.0 OK
check_vulnerabilidades OK
Skills verificadas correctamente.
Ran 25 tests in 15.054s
OK
Ran 5 tests in 0.528s
OK
7:01PM INF no leaks found
7:01PM INF 87 commits scanned.
7:01PM INF no leaks found
No known vulnerabilities found
```

Los mensajes `ERROR: modos mezclados...` de la salida son parte del self-check de `extensiones/check_updates.py` (casos negativos previstos) y no cambian el exit 0.

### 3.3 Skills y documentación

- `python scripts/skills_sync.py comprobar` → `Skills al día con el código y la documentación.` (exit 0) tras registrar el estado con los cambios de `scripts/validar.sh`, `docs/operacion.md`, `README.md`, `CHANGELOG.md`, `docs/arquitectura.md` y `extensiones/README.md`.
- 9 `SKILL.md` en `.opencode/skills/`: sin cambios de cobertura; la ruta canónica sigue registrada en la configuración de OpenCode.
- `docs/adr/README.md` y 6 ADR nuevos; enlaces relativos comprobados.

### 3.4 Lo no ejecutado en esta pasada (no se cuenta como cumplimiento)

- No se ejecutó la CI remota de GitHub Actions porque no hay commit/push autorizados; el workflow existe con `bandit==1.9.4` y replica la puerta local, pero su ejecución en GitHub queda pendiente de evidencia.
- No se desplegó nada en el servidor del propietario ni se creó ninguna etiqueta; en esta validación previa al commit no se realizó commit, push, merge ni etiqueta.
- No se reconstruyeron las imágenes Docker en esta pasada porque ningún `Dockerfile` ni `compose.yaml` cambió respecto a la evidencia del paso 5b/G (que sí registró builds y healthcheck); el escaneo real con Docker/Trivy en sandbox es evidencia del paso G.
- No se abrió ningún `.env` real ni se instaló nada en el servidor del propietario. `bandit 1.9.4` se instaló en un venv temporal del sandbox (`/tmp/opencode/bandit-venv`) para ejecutar la puerta.

## 4. Brechas, deuda y exenciones

### 4.1 Pendientes abiertos

| Prioridad | Requisito(s) | Acción / siguiente paso |
|---|---|---|
| Alta | `CORE-08`, `L2-04`, `CORE-10`, `L2-08`, `L2-09` | Autorización del propietario, commit agrupado, push, PR con CI verde, revisión humana del diff real y registro; árbol limpio. |
| Alta (deuda decidida) | `CORE-07`, `DCK-08` | Decisión registrada: `--user "$(id -u):$(id -g)"` como mecanismo actual; cambio de `enviar_notificaciones` a imagen no-root unido a la corrección del entrypoint P0 en paso posterior. Criterio de cierre: entrypoint de producción separado del self-check con test, imagen no-root por defecto con test y evidencia de ejecución real en el servidor. |
| Cerrado por decisión | `L2-05` | Sin tags de Git; contrato de versión = cabecera `__version__` de cada módulo/extensión y `CHANGELOG.md` (documentado en `README.md`, `docs/state.md` y este informe). |
| Evidencia de operación | `L2-07` y despliegue | Registro de despliegue/redespliegue y healthcheck en el servidor del propietario cuando se despliegue. |

### 4.2 Deuda técnica no bloqueante o de otro alcance

- **P0 — `enviar_notificaciones`: el entrypoint de la imagen ejecuta el self-check y no despacha notificaciones:** confirmado en imagen construida (`docker run --rm utilidades-py-notif:5b` imprime el self-check). Criterio de cierre: entrypoint de producción separado del self-check, con test del entrypoint real. Responsable: propietario.
- **Timeouts y poda de estado en `check_vulnerabilidades`:** cerradas en 2.0.0 (Docker CLI 30 s por llamada, Trivy 600 s, poda atómica de `estado.json` conservando claves de imágenes con fallo).
- **Estilo E7 previo:** 4 avisos `E701`/`E702` en el self-check embebido de `utils/enviar_notificaciones.py`; deuda registrada, no se reformateó.
- **`DCK-07`:** sin despliegue en producción ni datos no regenerables del repositorio; reevaluar al desplegar.
- **`L2-07`:** healthcheck y rollback verificados en local; no consta redespliegue en el servidor del propietario.

### 4.3 Exenciones activas

| ID | Regla | Motivo | Alcance | Alternativa / mitigación | Fecha y revisión | Aprobador |
|---|---|---|---|---|---|---|
| EX-001 | CORE-05 y PY-03 (solo formateador) | Adoptar `ruff format` ahora reescribiría en masa archivos que los consumidores copian archivo a archivo, con diffs y ruido de versión sin mejora funcional; se prioriza el linter de errores. | Todo el código Python del alcance de lint (`utils/`, `extensiones/`, `scripts/`, `tests/`). | `ruff check` con reglas de error `E4`, `E9`, `F` en `./scripts/validar.sh`; los cambios nuevos deben pasar el lint. | 2026-12-31; revisar 2027-12-31 o antes si cambia el número de consumidores o su tolerancia a cambios. | Ignacio (propietario). |

No hay otras exenciones registradas.

### 4.4 Límites de esta validación

- Validación técnica y documental sobre el árbol de trabajo, no certificación externa ni auditoría profesional.
- No se inspeccionó el servidor de producción ni se ejecutaron despliegues; las conclusiones de runtime son de contenedores locales desechables y de la validación del paso G.
- La revisión humana del diff y la aceptación final corresponden al propietario; sin ella la migración no se declara completa.

## 5. Paso G — `check_vulnerabilidades` en modo host (antecedente)

- **Decisión:** aprobada por el propietario; `Dockerfile` y `compose.yaml` retirados del árbol activo, sin proxy de socket. Ejecución en host con CLI de Docker y Trivy 0.76.1; DCK-12.1 y DCK-12.2 pasan a **No aplica** a este componente. Registrada en [`expediente-check-vulnerabilidades.md`](expediente-check-vulnerabilidades.md) y [`adr/0001-escaner-vulnerabilidades-host.md`](adr/0001-escaner-vulnerabilidades-host.md).
- **Tests del modo host:** `python -m unittest tests.test_check_vulnerabilidades -v` → **6 tests OK** con Docker y Trivy simulados (integrados en los 25 tests de `tests/` del paso H).
- **Escaneo real en sandbox:** Docker client/server 29.10.2; Trivy 0.76.1 temporal verificado por SHA-256; imagen local `utilidades-py-logviewer:5b`; salida del escáner **exit 0**, log de control `1 imágenes`, `0 vulnerabilidades`; sin notificación. No se instaló Trivy en el servidor del propietario.
- **Pendiente de evidencia:** ejecución real en el servidor del propietario; no se hizo commit, push ni merge.

## 6. Archivos pendientes de commit y propuesta

Estado de Git al cerrar el paso H: **45 entradas** (27 modificados, 2 borrados y 16 rutas nuevas), sin commit ni push. Lista exacta agrupada en la propuesta de commits:

1. **`refactor(extensiones): check_vulnerabilidades en host sin socket`** — retirar contenedor/socket, modo host con CLI de Docker/Trivy, versión 2.0.0 y detección de extensión de host (paso G):
   - `D extensiones/check_vulnerabilidades/Dockerfile`
   - `D extensiones/check_vulnerabilidades/compose.yaml`
   - `M extensiones/check_vulnerabilidades/.env.example`
   - `M extensiones/check_vulnerabilidades/README.md`
   - `M extensiones/check_vulnerabilidades/scanner.py`
   - `M extensiones/check_updates.py`
   - `M scripts/skills_sync.py`
   - `M tests/test_skills_sync.py`
   - `A docs/expediente-check-vulnerabilidades.md`
   - `A tests/test_check_vulnerabilidades.py`
2. **`feat(log_viewer): healthz, healthcheck y lock con hashes`** — `/healthz` público, `HEALTHCHECK`, dependencias fijadas:
   - `M extensiones/log_viewer/Dockerfile`
   - `M extensiones/log_viewer/README.md`
   - `M extensiones/log_viewer/app.py`
   - `M extensiones/log_viewer/test_app.py`
   - `A extensiones/log_viewer/requirements.lock`
3. **`fix(enviar_notificaciones): uid/gid del host en ejecución`** — documentación y versión 1.1.3:
   - `M extensiones/enviar_notificaciones/Dockerfile`
   - `M extensiones/enviar_notificaciones/README.md`
4. **`ci(calidad): puerta con lint, SAST, secretos y dependencias`** — `ruff`, `bandit`, `gitleaks`, `pip-audit`, lock y contexto de build:
   - `A .dockerignore`
   - `A .github/workflows/validacion.yml`
   - `A .gitleaks.toml`
   - `A pyproject.toml`
   - `M scripts/validar.sh`
5. **`docs(migracion): ADR, AGENTS seguro y documentación alineada`** — decisiones, estrategia de pruebas/SAST, cláusula de agentes y correcciones documentales:
   - `M AGENTS.md`
   - `M CHANGELOG.md`
   - `M README.md`
   - `M docs/arquitectura.md`
   - `M docs/operacion.md`
   - `M docs/skills.md`
   - `A docs/adr/README.md`
   - `A docs/adr/0001-escaner-vulnerabilidades-host.md`
   - `A docs/adr/0002-utils-copiables-solo-stdlib.md`
   - `A docs/adr/0003-escritura-atomica-json-writer.md`
   - `A docs/adr/0004-enviar-notificaciones-uid-gid.md`
   - `A docs/adr/0005-skills-canonico-opencode.md`
   - `A docs/adr/0006-puerta-calidad-sast.md`
6. **`docs(estado): validación del paso H y catálogos/skills`** — estado canónico, informe y estado de sincronización:
   - `A docs/state.md`
   - `A docs/validacion-20261231.md`
   - `M extensiones/GUIA_IA.md`
   - `M extensiones/README.md`
   - `M .opencode/skills/.sync/estado.json`
   - `M .opencode/skills/utilidades-python-extensiones/SKILL.md`
   - `M .opencode/skills/utilidades-python-extensiones/references/catalogo-extensiones.md`
   - `M .opencode/skills/utilidades-python-extensiones/references/seguridad.md`
   - `M .opencode/skills/utilidades-python-mantenimiento/references/api-generada.md`
   - `M .opencode/skills/utilidades-python/references/catalogo.md`

### Commits locales por delante de `origin/main`

`origin/main` está 2 commits por detrás de `main` local; ambos son anteriores al trabajo sin commit y son ancestros de `HEAD`:

- `6de3dd2 refactor(skills): eliminar dependencia de git en skills_sync`: quita la dependencia de Git del snapshot de skills (hashes/catálogos), elimina los `references/estado.json` por skill y ajusta tests/docs; base directa del `skills_sync.py` actual.
- `3d8d5e7 docs: limpiar .gitignore, tests de flujo y guías`: limpia ignores obsoletos, elimina dos tests de `tests/test_flujo_errores.py` y ajusta README/GUIA_IA/operacion.

**Recomendación:** si se quiere una PR de migración limpia, abrir primero una PR pequeña con estos dos commits como base (ya están en `main` local, sin reescritura) y después la PR de la migración; si no importa mezclarlos, pueden ir en la misma PR porque son cambios pequeños de limpieza y `6de3dd2` es base del sistema de skills que la migración actualiza. No se recomienda reescribir historial para separarlos. No se ha hecho commit, push ni tag.

## 7. Paso I — decisiones registradas y puerta previa a commit (2026-12-31)

### 7.1 Decisiones del propietario

- **`L2-05` — Cumple por decisión registrada:** sin tags de Git. El contrato de versión es la cabecera `# __version__` de cada módulo/extensión y `CHANGELOG.md`. Documentado en `README.md` (Convención de versionado), `docs/state.md` y este informe. No se crea ninguna etiqueta.
- **`CORE-07`/`DCK-08` — expediente y deuda con criterio de cierre:** `--user "$(id -u):$(id -g)"` documentado en `extensiones/enviar_notificaciones/README.md`, cron y ADR-0004 como mecanismo actual. El cambio de la imagen a usuario no-root queda unido a la corrección del entrypoint P0 en un paso posterior. Criterio de cierre: entrypoint de producción separado del self-check con test, imagen no-root por defecto con test y evidencia de ejecución real en el servidor. Ambos siguen en **Pendiente de evidencia**.
- **PR:** una sola PR de migración desde `main` local, incluyendo los 2 commits previos `6de3dd2` y `3d8d5e7`, sin reescribir historial.
- **Declaración de nivel:** **L2 no declarado**; sigue pendiente de CI remota verde y evidencias de operación.

### 7.2 Puerta completa en el árbol real

Comando ejecutado sobre el árbol real con el intérprete del venv de `log_viewer`:

```bash
PYTHON=<venv>/bin/python PATH="/tmp/opencode/bin:$PATH" ./scripts/validar.sh
```

Resultado real: **exit 0**. Extracto literal:

```text
All checks passed!
	No issues identified.
	Total lines of code: 3231
csv_writer v1.0.0 OK
text_writer v1.0.1 OK
json_writer v1.0.1 OK
error_system v2.4.0 OK
time_utils v1.0.0 OK
enviar_correo v1.0.3 OK
enviar_notificaciones v1.2.2 OK
check_updates v1.0.0 OK
check_updates (extensiones) v1.1.0 OK
check_vulnerabilidades OK
Skills verificadas correctamente.
Ran 25 tests in 16.630s
OK
Ran 5 tests in 0.664s
OK
no leaks found
87 commits scanned.
no leaks found
No known vulnerabilities found
```

- `skills_sync.py comprobar` → `Skills al día con el código y la documentación.`; `verificar` → `Skills verificadas correctamente.`; `registrar` → `Estado registrado: 8 utilidades, 3 extensiones`.
- El primer intento de la puerta falló en `tests/test_skills_sync.py` porque el cambio de `README.md` dejaba el snapshot de skills desactualizado; se ejecutó `actualizar`/`verificar`/`registrar` (solo cambia el estado de sincronización, dentro de los archivos aprobados) y la puerta volvió a verde. No se commiteó en rojo.
