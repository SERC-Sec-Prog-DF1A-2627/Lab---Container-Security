#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
mkdir -p .lab/trivy-cache evidence/live
trivy --cache-dir .lab/trivy-cache image --download-db-only --no-progress --timeout 5m --disable-telemetry
cp .lab/trivy-cache/db/metadata.json evidence/live/db-snapshot.json
trivy --cache-dir .lab/trivy-cache --version > evidence/live/scanner-version.txt
cat evidence/live/scanner-version.txt
