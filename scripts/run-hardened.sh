#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
test -f .lab/keys.env || { echo 'Run python scripts/new-keys.py.' >&2; exit 1; }

# In Codespaces the browser-facing HTTPS origin is known before launch.
profile="${1:-https}"
case "$profile" in
  https)
    origin="${SECURENOTES_ORIGIN:-}"
    if [[ -z "$origin" ]]; then
      : "${CODESPACE_NAME:?Open a Codespace or supply the exact private HTTPS origin}"
      : "${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:?Codespaces forwarding domain is required}"
      origin="https://${CODESPACE_NAME}-8000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}"
    fi
    ;;
  local) origin="" ;;  # HTTP smoke checks on loopback only.
  *) echo 'Usage: bash scripts/run-hardened.sh [https|local]' >&2; exit 2 ;;
esac

image="${SECURENOTES_IMAGE:-securenotes:hardened}"
volume="${SECURENOTES_VOLUME:-securenotes-hardened-data}"
if [[ "$volume" == securenotes-baseline-* ]]; then
  echo 'Select a separate hardened volume.' >&2
  exit 2
fi
docker volume create "$volume" >/dev/null

# Restrict what the process can do and how much of the host it can consume.
# TODO B2-03: add runtime permissions, write restrictions and resource flags.
runtime_flags=()
if (( ${#runtime_flags[@]} == 0 )); then
  echo 'Complete Exercise 03 before launching the hardened container.' >&2
  exit 2
fi

# An empty volume receives /data/notes and its ownership from the image.
# A named volume retains SQLite data and sidecars when the container is recreated.
docker run -d --name securenotes-hardened \
  "${runtime_flags[@]}" \
  --publish 127.0.0.1:8000:8000 \
  --env-file .lab/keys.env \
  --env SECURENOTES_ORIGIN="$origin" \
  --env SECURENOTES_DB=/data/notes/notes.sqlite3 \
  --mount "type=volume,source=$volume,target=/data" \
  "$image"
