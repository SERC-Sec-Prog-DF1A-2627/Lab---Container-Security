#!/usr/bin/env bash
set -euo pipefail
python --version
python -c 'import sys; assert sys.version_info[:2] == (3, 14)'
docker version --format 'Docker client {{.Client.Version}} | Docker server {{.Server.Version}}'
docker info --format 'Driver {{.Driver}} | Architecture {{.Architecture}}'
trivy --version
df -h .
docker system df
