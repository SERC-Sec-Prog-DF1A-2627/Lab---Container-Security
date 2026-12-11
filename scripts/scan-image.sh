#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
case "${1:-}" in
  baseline|hardened|remediated) tag="$1" ;;
  *) echo 'Choose baseline, hardened or remediated.' >&2; exit 2 ;;
esac
cmp -s .lab/trivy-cache/db/metadata.json evidence/live/db-snapshot.json || {
  echo 'Prepare one database snapshot, then run all comparison scans with it.' >&2
  exit 2
}
image="securenotes:$tag"
output="evidence/live/$tag"
{
  date -u +'%Y-%m-%dT%H:%M:%SZ'
  docker image inspect --format 'Image {{.Id}} | {{.Os}}/{{.Architecture}} | Registry digests {{json .RepoDigests}} | Size {{.Size}} bytes' "$image"
  cat evidence/live/scanner-version.txt
} > "$output.meta.txt"
trivy --cache-dir .lab/trivy-cache image --image-src docker --cache-backend memory \
  --scanners vuln --pkg-types os,library --severity UNKNOWN,LOW,MEDIUM,HIGH,CRITICAL \
  --offline-scan --skip-db-update --skip-java-db-update --no-progress \
  --disable-telemetry --exit-code 0 --timeout 5m --format json --output "$output.json" "$image"
trivy convert --scanners vuln --format table --output "$output.txt" "$output.json"
printf 'Reports written to %s.json and %s.txt\n' "$output" "$output"
