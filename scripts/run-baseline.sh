#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
test -f .lab/keys.env || { echo 'Run python scripts/new-keys.py.' >&2; exit 1; }
origin=""
if [[ -n "${CODESPACE_NAME:-}" && -n "${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-}" ]]; then
  origin="https://${CODESPACE_NAME}-8000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}"
fi
volume="${SECURENOTES_BASELINE_VOLUME:-securenotes-baseline-data}"
if [[ "$volume" != securenotes-baseline-* ]]; then
  echo 'Use a separate volume whose name starts with securenotes-baseline-.' >&2
  exit 2
fi
docker volume create "$volume" >/dev/null
docker run -d --name securenotes-baseline \
  --publish 127.0.0.1:8000:8000 \
  --env-file .lab/keys.env \
  --env SECURENOTES_ORIGIN="$origin" \
  --env SECURENOTES_DB=/data/notes.sqlite3 \
  --mount "type=volume,source=$volume,target=/data" \
  securenotes:baseline
