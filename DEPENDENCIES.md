# Tested versions and update policy

The local reference suite uses CPython **3.14.10**, matching the official Docker Python variants. `requirements.txt` pins the complete Linux runtime dependency set, including Flask 3.1.3, Flask-WTF 1.3.0, Jinja 3.1.6, argon2-cffi 25.1.0, cryptography 51.0.1 and Gunicorn 27.0.1. `requirements-dev.txt` adds pytest 9.2.0. SQLite comes from the interpreter and OS build. Check `python -c 'import sqlite3; print(sqlite3.sqlite_version)'` in the environment you are reporting.

| Build | Pinned multi-platform digest |
|---|---|
| `python:3.14.10-bookworm` | `sha256:13a57226943464d23f343a209504f1c2771d497f23b3306c3eda85ec214ac9ca` |
| `python:3.14.10-slim-bookworm` | `sha256:e60ad028afdcdd14772a3d46decf0eaf616720f9102aeb4397a2045ff6718c3d` |

The container exercise pins Trivy 0.77.0 and checks its release asset hash. The Codespaces tool features are versioned. The Docker-in-Docker feature installs the distro's current Moby build. Record the server version in your own preflight. No workload layer depends on that tooling version to import the app.

Before reusing the lab, review base and dependency advisories, refresh pins intentionally, build on the intended architecture, run the tests and the container/HTTPS checks and regenerate comparison reports under one scanner database snapshot. A newer tag alone does not prove a vulnerability was fixed.

- [Python 3.14](https://docs.python.org/3.14/) · [Official Python image](https://hub.docker.com/_/python) · [Trivy release](https://github.com/aquasecurity/trivy/releases/tag/v0.77.0)
