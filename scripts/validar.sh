#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PYTHON="${PYTHON:-python3}"
if ! command -v "$PYTHON" >/dev/null 2>&1; then
    PYTHON=python
fi

if command -v ruff >/dev/null 2>&1; then
    ruff check utils extensiones scripts tests
elif command -v uvx >/dev/null 2>&1; then
    uvx ruff check utils extensiones scripts tests
else
    echo "ERROR: instala ruff o uv para ejecutar el lint." >&2
    exit 1
fi

if ! command -v bandit >/dev/null 2>&1; then
    echo "ERROR: instala bandit 1.9.4 (ver docs/operacion.md)." >&2
    exit 1
fi
bandit -c pyproject.toml -r utils extensiones scripts tests -f txt

for modulo in \
    csv_writer \
    text_writer \
    json_writer \
    error_system \
    time_utils \
    enviar_correo \
    enviar_notificaciones \
    check_updates
do
    "$PYTHON" -m "utils.$modulo"
done

"$PYTHON" extensiones/check_updates.py
PYTHONPATH="$ROOT" "$PYTHON" extensiones/check_vulnerabilidades/scanner.py --self-check

"$PYTHON" scripts/skills_sync.py verificar
"$PYTHON" -m unittest discover -s tests -v

if ! "$PYTHON" -c 'import flask' >/dev/null 2>&1; then
    echo "ERROR: Flask no instalado; no se pueden ejecutar los tests de extensiones/log_viewer. Instálalo con extensiones/log_viewer/requirements.txt o ejecuta con PYTHON=<venv>." >&2
    exit 1
fi

(cd extensiones/log_viewer && "$PYTHON" -m unittest discover -s . -v)

if ! command -v gitleaks >/dev/null 2>&1; then
    echo "ERROR: instala gitleaks 8.30.1 (ver docs/operacion.md)." >&2
    exit 1
fi
GITLEAKS_TMP="$(mktemp -d)"
trap 'rm -rf "$GITLEAKS_TMP"' EXIT
while IFS= read -r -d '' archivo; do
    if [ -f "$archivo" ]; then
        mkdir -p "$GITLEAKS_TMP/$(dirname "$archivo")"
        cp -p "$archivo" "$GITLEAKS_TMP/$archivo"
    fi
done < <(git ls-files -z --cached --others --exclude-standard)
gitleaks dir "$GITLEAKS_TMP" --config .gitleaks.toml --redact --no-banner
rm -rf "$GITLEAKS_TMP"
trap - EXIT
gitleaks git . --config .gitleaks.toml --log-opts='--all' --redact --no-banner

if ! command -v pip-audit >/dev/null 2>&1; then
    echo "ERROR: instala pip-audit 2.10.1 (ver docs/operacion.md)." >&2
    exit 1
fi
pip-audit -r extensiones/log_viewer/requirements.lock
