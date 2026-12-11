#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
test -f .lab/keys.env || { echo 'Run python scripts/new-keys.py first.' >&2; exit 1; }
set -a
source .lab/keys.env
set +a
if [[ -z "${SECURENOTES_ORIGIN:-}" && -n "${CODESPACE_NAME:-}" && -n "${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-}" ]]; then
  export SECURENOTES_ORIGIN="https://${CODESPACE_NAME}-8000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}"
fi
export FLASK_DEBUG=0
exec python -m flask --app app:create_app run --no-debugger --no-reload --host 127.0.0.1 --port 8000
