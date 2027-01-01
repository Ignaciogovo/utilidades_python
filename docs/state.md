# utilidades_python — Registro de nivel y estado

## Identificación y clasificación

- **Proyecto / componente:** `utilidades_python` (utilidades Python copiables y extensiones Docker/host).
- **Fecha y versión del estándar:** 2026-12-31; standard-project v0.2.1.
- **Nivel exigido por clasificación:** L2 para `utils/`, `enviar_notificaciones/`, `log_viewer/` y `check_vulnerabilidades/`. `check_vulnerabilidades/` ya no tiene disparador L3 por socket de Docker: se ejecuta en el host sin contenedor ni montaje de `/var/run/docker.sock`.
- **Nivel objetivo elegido:** L2.
- **Dimensiones y justificación** (auditoría de 2026-12-31):

| Componente | D1 | D2 | D3 | D4 | D5 | D6 | D7 | D8 | Nivel |
|---|---|---|---|---|---|---|---|---|---|
| `utils/` | bajo | bajo | media | bajo | bajo | bajo | media | media | L2 |
| `enviar_notificaciones/` | bajo | bajo | bajo | bajo | media | bajo | media | media | L2 |
| `log_viewer/` | bajo | bajo | bajo | bajo | media | media | media | media | L2 |
| `check_vulnerabilidades/` | bajo | bajo | bajo | media | media | bajo | media | media | L2 |

  Justificación breve: en `utils/`, D3 media por repo público y D7/D8 medias por mantenimiento personal con agentes; en `enviar_notificaciones/`, D5 media por credenciales SMTP; en `log_viewer/`, D5 media por auth/logs y D6 media por servicio continuo; en `check_vulnerabilidades/`, D4 media por Docker CLI/Trivy y D5 media por ejecución en el host con usuario del grupo `docker` (administración de confianza, sin disparador L3 por socket en contenedor).
- **Nivel base y refuerzos:** L2; sin refuerzos adicionales registrados.
- **Clasificación final y estado de cumplimiento:** **L2 no declarado**. **L2 pendiente de evidencias de operación** (migración fusionada en `main` y empujada el 2026-12-31), sin declarar todavía. Decisiones del propietario registradas el 2026-12-31: `L2-05` pasa a **Cumple** por decisión registrada (sin etiquetas; el contrato de versión es la cabecera de cada módulo/extensión y `CHANGELOG.md`); `CORE-07`/`DCK-08` mantienen deuda de mínimo privilegio con expediente de `--user` y cierre unido al P0 de `enviar_notificaciones`. No quedan requisitos en **No cumple**; están en **Pendiente de evidencia**: `CORE-07`, `CORE-08`, `CORE-10`, `L2-04`, `L2-08`, `L2-09` y `DCK-08`. `L3` no está adoptado (`PY-09`, `DCK-06` no aplican); `DCK-12.1`, `DCK-12.2` y `DCK-12.3.a-e` no aplican a `check_vulnerabilidades` en modo host. Tabla requisito a requisito, evidencia y detalle: [`validacion-20261231.md`](validacion-20261231.md).
- **Exenciones activas:** `EX-001` (única; solo formateador de `CORE-05` y `PY-03`; tabla abajo). No hay otras exenciones registradas.
- **Tecnologías activadas (perfiles adoptados):** PY y DCK, adoptados el 2026-12-31.
- **Decisiones registradas:** [`adr/README.md`](adr/README.md); expediente del escáner en [`expediente-check-vulnerabilidades.md`](expediente-check-vulnerabilidades.md).

## Estado actual

- **Estado actual:** decisiones del propietario registradas el 2026-12-31 (paso I); migración fusionada en `main` (`05dc33b`) y empujada el 2026-12-31. **L2 no declarado** hasta evidencias de operación. Sin esas evidencias no se declara completa la migración.
- **En curso:** evidencias de operación en el servidor del propietario; sin etiquetas (decisión registrada) y sin desplegar `enviar_notificaciones` hasta corregir su P0.
- **Decisiones del propietario registradas (2026-12-31):**
  - **`L2-05` — Cumple por decisión registrada:** sin etiquetas (tags) de Git. El contrato de versión es la cabecera `# __version__` de cada módulo/extensión y `CHANGELOG.md`; documentado en `README.md` (Convención de versionado), este estado y [`validacion-20261231.md`](validacion-20261231.md). No se crea ninguna etiqueta.
  - **`CORE-07`/`DCK-08` — expediente y deuda con criterio de cierre:** `enviar_notificaciones` mantiene `--user "$(id -u):$(id -g)"` documentado en su README y cron como mecanismo actual. El cambio de la imagen a usuario no-root queda unido a la corrección del entrypoint P0 en un paso posterior. Criterio de cierre: entrypoint de producción separado del self-check con test, imagen no-root por defecto con test y evidencia de ejecución real en el servidor. Hasta entonces ambos requisitos siguen en **Pendiente de evidencia**.
  - **PR:** una sola PR de migración desde `main` local, incluyendo los 2 commits previos `6de3dd2` y `3d8d5e7`, sin reescribir historial. Resultado: fusionada en local por el propietario y empujada a `main` el 2026-12-31 (`05dc33b`).
- **Pendientes / evidencia pendiente:**
  - Registrar la CI remota y la revisión humana del diff ya fusionado, si el propietario quiere dejarlas como evidencia (`CORE-08`, `L2-04`, `CORE-10`, `L2-08`, `L2-09`).
  - Evidencia de operación: despliegue/redespliegue y healthcheck en el servidor del propietario cuando corresponda (`L2-07` y despliegue).
  - Expediente [`expediente-check-vulnerabilidades.md`](expediente-check-vulnerabilidades.md) actualizado y aprobado: ejecución en host sin socket; no queda pendiente de decisión.
- **Regla de despliegue de `check_vulnerabilidades/`:** ejecución en host con Python, CLI de Docker, Trivy 0.76.1 fijado y usuario en el grupo `docker`; sin contenedor ni `/var/run/docker.sock`. El usuario del grupo `docker` equivale a root en el host: administración de confianza, no aislamiento.
- **Deuda técnica y brechas de cumplimiento:**
  - **Pendiente de evidencia registrada (`CORE-08`, `L2-04`, `CORE-10`, `L2-08`, `L2-09`):** la migración ya está fusionada y empujada (`05dc33b`, 2026-12-31); falta registrar CI remota y revisión humana si se quieren como evidencia. Responsable: propietario.
  - **Pendiente de evidencia (`CORE-07`, `DCK-08`):** `enviar_notificaciones` sigue con UID 0 por defecto y `--user "$(id -u):$(id -g)"` documentado como mecanismo actual; cambio a imagen no-root unido a la corrección del entrypoint P0 en paso posterior. Criterio de cierre: entrypoint de producción separado del self-check con test, imagen no-root por defecto con test y evidencia de ejecución real. `log_viewer` usa `app` (UID 10001), `cap_drop: ALL`, `no-new-privileges` y `read_only`; `check_vulnerabilidades` es proceso de host sin imagen. Responsable: propietario.
  - **Cerrado por decisión (`L2-05`):** sin tags; el contrato de versión es la cabecera `__version__` de cada módulo/extensión y `CHANGELOG.md`. Documentado en `README.md`, este estado y el informe. Responsable: propietario.
  - **Cerrado en paso H:** SAST `bandit` 1.9.4 en `scripts/validar.sh` y CI, alcance y línea base justificada en `pyproject.toml`/`docs/operacion.md`; estrategia de pruebas por riesgo en `docs/operacion.md`; ADR en `docs/adr/`; cláusula de seguridad de agentes en `AGENTS.md`.
  - **P0 — `enviar_notificaciones`:** el entrypoint de la imagen ejecuta el self-check y no despacha notificaciones (confirmado en la imagen construida); antes de desplegar, entrypoint de producción separado del self-check con test del entrypoint real, junto con el cambio de la imagen a usuario no-root (`CORE-07`/`DCK-08`).
  - **Deuda técnica adicional:** 4 avisos `E7` en `utils/enviar_notificaciones.py`; `DCK-07` se reevalúa al desplegar. Timeouts de Docker/Trivy y poda de `estado.json` en `check_vulnerabilidades`: **cerradas** en 2.0.0.
  - **`log_viewer`:** `L2-07`, `DCK-05`, `DCK-09` y `PY-10` se sostienen con healthcheck/contenedor local **healthy** y rollback documentado; no consta redespliegue en el servidor del propietario.
- **Último cierre:** 2026-12-31 — paso I: decisiones del propietario registradas (`L2-05` sin tags; `CORE-07`/`DCK-08` con expediente `--user` y deuda ligada al P0), puerta completa en verde, migración fusionada en `main` (`05dc33b`) y empujada. **L2 no declarado** hasta evidencias de operación.
- **Próximo paso:** evidencia de operación en el servidor; después, P0 de `enviar_notificaciones` + imagen no-root.
- **Última revisión:** 2027-01-01 (revisión semanal: solo puesta al día factual de este estado).
- **Última validación resumida:** 2026-12-31 — árbol real con venv de `log_viewer` (`PYTHON=<venv>/bin/python PATH=/tmp/opencode/bin:$PATH ./scripts/validar.sh`) → **exit 0** (ruff, **bandit 1.9.4 sin hallazgos**, 8 self-checks, `check_updates` 1.1.0, `scanner --self-check`, skills, **25 tests OK**, 5 tests de `log_viewer`, `gitleaks` árbol e historial 87 commits sin hallazgos, `pip-audit` sin vulnerabilidades conocidas). Skills: `comprobar` al día, `verificar` OK. No se ejecutó CI remota, servidor, fusión ni etiqueta. Detalle y salida en [`validacion-20261231.md`](validacion-20261231.md).

## Foto del conjunto (2026-12-31)

- **Commit base:** `3d8d5e70a3052ac4d9d1f621cc0ad5298ce913e8` en `main`; árbol de trabajo con 45 entradas pendientes de commit (27 modificados, 2 borrados y 16 rutas nuevas). `origin/main` está 2 commits por detrás (ver informe). Sin tags.
- **Estándar:** standard-project v0.2.1.
- **Módulos `utils/`:** `csv_writer.py` 1.0.0; `text_writer.py` 1.0.1; `json_writer.py` 1.0.1; `error_system.py` 2.4.0; `time_utils.py` 1.0.0; `enviar_correo.py` 1.0.3; `enviar_notificaciones.py` 1.2.2; `check_updates.py` 1.0.0.
- **Extensiones:** `enviar_notificaciones` 1.1.3 (`python:3.11-slim`); `log_viewer` 1.0.3 (`python:3.12-slim`, lock con hashes, `Flask>=3.0,<4`, `gunicorn>=23,<24`); `check_vulnerabilidades` 2.0.0 (modo host, sin contenedor, Trivy 0.76.1 y CLI de Docker); `extensiones/check_updates.py` 1.1.0.
- **Skills:** 9 skills en `.opencode/skills/`; estado en `.opencode/skills/.sync/estado.json`; ruta registrada en la configuración de OpenCode.

## Exenciones activas

| ID | Regla | Motivo | Alcance | Alternativa / mitigación | Fecha y revisión | Aprobador | Revisión técnica (proyectos con equipo) |
|---|---|---|---|---|---|---|---|
| EX-001 | CORE-05 y PY-03 (solo formateador) | Adoptar `ruff format` ahora reescribiría en masa archivos que los consumidores copian archivo a archivo, con diffs y ruido de versión sin mejora funcional; se prioriza el linter de errores. | Todo el código Python del alcance de lint (`utils/`, `extensiones/`, `scripts/`, `tests/`). | `ruff check` con reglas de error `E4`, `E9`, `F` en `./scripts/validar.sh`; los cambios nuevos deben pasar el lint. | 2026-12-31; revisar 2027-12-31 o antes si cambia el número de consumidores o su tolerancia a cambios. | Ignacio (propietario). | No aplica (proyecto personal L2). |
