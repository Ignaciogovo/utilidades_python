# ADR-0006 — Puerta de calidad con lint, tests, secretos, dependencias y SAST

- **Fecha:** 2026-12-31
- **Estado:** aceptada
- **Referencias:** [`../../scripts/validar.sh`](../../scripts/validar.sh), [`../../docs/operacion.md`](../operacion.md), [`../../pyproject.toml`](../../pyproject.toml), `.github/workflows/validacion.yml`.

## Contexto

La puerta debía cubrir las reglas `L2-01`, `L2-06` y `PY-06` en local y CI:
lint, tests deterministas, escaneo de secretos, dependencias y análisis
estático de seguridad, con herramientas fijadas y sin falsos verdes.

## Opciones consideradas

- **A:** solo lint y tests: insuficiente para SAST y cadena de suministro.
- **B:** SAST con `bandit` fijado sobre todo el código Python, configuración
  versionada y línea base justificada; sin `--exit-zero` ni umbral por
  severidad; `gitleaks` y `pip-audit` para secretos y dependencias.
- **C:** añadir Semgrep/CodeQL: mayor coste de configuración y ejecución para
  un proyecto personal de este tamaño.

## Decisión

Se adopta B: `scripts/validar.sh` ejecuta `ruff check`, `bandit 1.9.4`,
self-checks, tests, `skills_sync.py verificar`, `gitleaks` (árbol e historial)
y `pip-audit` sobre el lock; el workflow de GitHub Actions replica la misma
puerta con versiones fijadas. La configuración de `bandit` está en
`pyproject.toml`; las exclusiones (`B101`, `B104`, `B105`, `B106`, `B404`,
`B603`) tienen justificación escrita en `docs/operacion.md`.

## Consecuencias

- Cualquier hallazgo nuevo de `bandit` fuera de la línea base justificada hace
  fallar la puerta local y la CI.
- `B104` en `log_viewer/app.py` y los asserts de self-checks/tests quedan
  tratados explícitamente, no silenciados sin explicación.
- La CI remota solo cuenta como evidencia cuando se ejecute tras commit/push;
  hasta entonces la evidencia es local.
