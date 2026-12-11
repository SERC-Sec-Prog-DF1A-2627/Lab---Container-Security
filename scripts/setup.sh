#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
python -c 'import sys; assert sys.version_info[:2] == (3, 14), "Select Python 3.14"'
python -m venv .venv
.venv/bin/python -m pip install --disable-pip-version-check --only-binary=:all: -r requirements-dev.txt
.venv/bin/python -m pip check
