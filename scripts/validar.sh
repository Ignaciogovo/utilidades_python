#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PYTHON="${PYTHON:-python3}"
if ! command -v "$PYTHON" >/dev/null 2>&1; then
    PYTHON=python
fi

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

if "$PYTHON" -c 'import flask' >/dev/null 2>&1; then
    (cd extensiones/log_viewer && "$PYTHON" -m unittest discover -s . -v)
else
    echo "AVISO: Flask no instalado; se omiten los tests de extensiones/log_viewer." >&2
fi
