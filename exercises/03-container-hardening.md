# Exercise 03 · Harden the image and container runtime

**CORE · 30 minutes**. Start at `before-03`. Prerequisites are a working daemon and the baseline image or Exercise 02 reference commands. Stop the baseline before using port 8000.

## 1. Introduction and objectives

Create a slim image that runs Gunicorn under a dedicated UID and apply least-privilege runtime flags. Check the application directory stays read-only while SQLite can write to its data directory.

## 2. Background and security concepts

A smaller runtime can reduce the number of components to maintain. The same vulnerability may survive in packages present in both images. A non-root workload user limits permissions within the container. Capabilities grant discrete kernel powers. Dropping capabilities and setting no-new-privileges restrict how a process can gain additional powers. The daemon and its hosts remain separately privileged components.

~~~mermaid
flowchart TD
  A["Gunicorn as UID 10001"] --> B["Read app in /app"]
  A --> C["Write SQLite in /data/notes"]
  A --> D["Write temporary files in /tmp"]
  C --> E["Persistent named volume"]
  D --> F["Temporary in-memory mount"]
~~~

The same SQLite directory holds the database and sidecar files, such as the rollback journal or WAL. Mounting just a database file would leave sidecar writes on the read-only root.

## 3. Understand existing code and configuration

`Dockerfile.hardened` is a scaffold. `scripts/run-hardened.sh` already defines a private HTTPS profile, a local loopback test profile, a dedicated volume and runtime key injection. Its empty flags array prevents accidental launch before it is completed. `requirements.txt` pins runtime packages. Tests are installed in the development environment only.

### If you are catching up

From the student repository root with the virtual environment active, run the following. This creates a separate ignored practice folder and retains your repository, runtime keys and data. An existing practice folder can be kept by adding `--name second-try` and entering the corresponding directory.

~~~bash
python scripts/checkpoint.py 3
cd .lab/checkpoints/before-03
python scripts/new-keys.py
~~~

The baseline Dockerfile is complete here. If you want a fresh baseline image for comparison, run `docker build --pull -t securenotes:baseline .`. Stop any local server or existing baseline container before launch. Use a new practice volume with `export SECURENOTES_VOLUME=securenotes-hardened-before-03`. Choose another suffix if you used this practice volume with a different key file.

## 4. Identify the weakness

The baseline is root and the filesystem can be changed from within the app. Without memory, CPU and process limits, one workload can compete for the development host's resources. Flask's debug-off server is a development server. A WSGI server is the normal application entry point in this exercise.

## 5. CORE implementation walkthrough

1. Replace the comment in `Dockerfile.hardened` with the following complete file.

~~~dockerfile
FROM python:3.14.10-slim-bookworm@sha256:e60ad028afdcdd14772a3d46decf0eaf616720f9102aeb4397a2045ff6718c3d
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 FLASK_DEBUG=0 TMPDIR=/tmp
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir --only-binary=:all: -r requirements.txt \
    && groupadd --gid 10001 notes \
    && useradd --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin notes \
    && install -d -m 0700 -o 10001 -g 10001 /data/notes \
    && install -m 0600 -o 10001 -g 10001 /dev/null /data/notes/.volume-ready
COPY app.py config.py database.py security.py schema.sql ./
COPY templates/ templates/
COPY static/ static/
USER 10001:10001
EXPOSE 8000
CMD ["gunicorn", "--bind=0.0.0.0:8000", "--workers=1", "--worker-tmp-dir=/tmp", "--forwarded-allow-ips=", "--forwarder-headers=", "app:create_app()"]
~~~

   Read each group as a security decision.

   - The slim Debian base keeps Python and runtime libraries. The general-purpose compiler and developer packages are unnecessary during run time. Wheel-only installation blocks an unexpected toolchain build.
   - `PYTHONDONTWRITEBYTECODE=1` keeps Python from trying to write compiled files next to source. `PYTHONUNBUFFERED=1` makes process logs timely. `TMPDIR=/tmp` directs temporary writes to the mount. `FLASK_DEBUG=0` keeps debug off.
   - `groupadd` and `useradd` create matching numeric IDs. `install -d` gives that user a mode-0700 directory. The marker makes `/data/notes` a real subtree carried into a fresh volume. A new Docker named volume copies the image's files at the mount point by default. This lab depends on the owner and mode on the copied child directory, so there is no app-root start-up or world-writable repair.
   - `USER` sets the workload identity. Gunicorn serves Flask through WSGI, uses one worker and writes its heartbeat temporary file under `/tmp`. A single worker limits concurrent Argon2 memory use for this lab. Empty allowed forwarding and forwarded mapping settings avoid trusting request-supplied proxy headers.
   - `0.0.0.0:8000` binds inside the container. It does not publish a host or external port.

2. Replace `.dockerignore` with the following annotated allowlist. Compare it with the starter. Keep the default-deny rule first, and name the files needed by the image.

~~~dockerignore
# Ignore everything first. Order matters because the last matching rule wins.
**
# Explicit allowlist for pinned dependencies and the five application source files.
!requirements.txt
!app.py
!config.py
!database.py
!security.py
!schema.sql
# Re-include these directories and their contents.
!templates/
!templates/**
!static/
!static/**
~~~

   The **last** matching rule determines inclusion. Re-include the asset directories so their contents can be sent. A specific allowlist makes it easier to review when you add features.

3. Open `scripts/run-hardened.sh`. Replace the TODO, empty array and the guard that reports an incomplete exercise, ending at its `fi`, with this array.

~~~bash
runtime_flags=(
  --cap-drop ALL
  --security-opt no-new-privileges=true
  --read-only
  --tmpfs /tmp:rw,nosuid,nodev,noexec,size=32m,mode=1777
  --cpus 1.0
  --memory 384m
  --pids-limit 64
)
~~~

   | Flag | Purpose and check |
   |---|---|
   | `--cap-drop ALL` | Remove ambient kernel powers for the workload. Check effective capability bits are zero. |
   | `--security-opt no-new-privileges=true` | Prevent gaining privilege through a child exec of a setuid binary or file capabilities. Check `NoNewPrivs`. |
   | `--read-only` | Treat the image root as read-only. The runtime check tries creating a marker under `/app` and expects denial. |
   | `--tmpfs /tmp:rw,nosuid,nodev,noexec,size=32m,mode=1777` | Allow temporary data and Gunicorn heartbeat writes. The mode grants scratch access with the sticky bit. The other flags limit execution, device nodes and set-ID effects. |
   | `--cpus 1.0`, `--memory 384m`, `--pids-limit 64` | Limit CPU allocation, memory and process/thread count. The memory budget gives one lab worker headroom over one Argon2 verification. Measure it under load before reuse. |

   `"${runtime_flags[@]}"` supplies each array item as a separate command argument. The named volume is the other writable part of the deployment. The launcher publishes only on `127.0.0.1:8000`. It deliberately avoids a privileged workload or Docker socket mount.

4. Build the hardened image and start it in your Codespace. In a local Docker environment with loopback only, use the `local` argument for a smoke test.

   ~~~bash
   bash -n scripts/run-hardened.sh
   docker build --pull -f Dockerfile.hardened -t securenotes:hardened .
   bash scripts/run-hardened.sh https
   curl -fsS http://127.0.0.1:8000/healthz
   bash scripts/runtime-check.sh
   ~~~

   If the first health request races start-up, retry once the worker is listening. Keep the hardened container for Exercise 05. Record the image ID and size using the same scoped inspect from Exercise 02, with `securenotes:hardened` as the tag.

## 6. Verify

- `bash scripts/runtime-check.sh` checks the configured port, cgroup restrictions, zero effective capabilities, UID and GID 10001, source write denial, no Docker socket and a working SQLite probe and rollback journal. It also checks `/tmp`. Expected last output is `ok`.
- If Gunicorn exits, check `docker logs --tail 20 securenotes-hardened` for a clear key, DB or worker start error. Avoid dumping inspect environment values. If the volume was created by another configuration, select a new distinct volume with `export SECURENOTES_VOLUME=securenotes-hardened-retry` after stopping and removing the failed lab container. Rebuild if the marker is missing from the image. Keep old data. Avoid altering permissions broadly or running application code as root.
- If it reports an OOM kill, compare configured memory, number of workers and concurrent password verification. Record the observed error before adjusting the lab resource settings with your lecturer if needed.

## 7. REFERENCE complete relevant configuration

The Dockerfile and build allowlist above are literal complete files. The annotated [runtime launcher](../scripts/run-hardened.sh) and [runtime check](../scripts/runtime-check.sh) are part of the repo. In `before-04` the array is already filled, so you can compare a completed copy.

## 8. REFERENCE reuse in other projects

Select runtime limits for your concurrency and memory-heavy operations. Design mounts for data, caches and temporary files as distinct write paths. Use an init job or documented storage provisioning under managed hosting to set ownership. Keep code read-only and give the workload only the privileges it needs.

## 9. REFERENCE mistakes, limitations and evaluation

Read-only root reduces where modifications can be made. It does not prevent the service from damaging files it can legitimately write. Which support would you add so a failed update or loss of the volume can be recovered without restoring stale credentials?

## 10. Implementation checklist and further reading

- Build and tag the slim image, review context exclusions, apply all runtime flags.
- Observe non-root identity, restricted source and successful SQLite journal creation. Record image ID and size.
- [Docker run reference](https://docs.docker.com/reference/cli/docker/container/run/) · [Docker volume initialisation](https://docs.docker.com/engine/storage/volumes/#mounting-a-volume-over-existing-data) · [OWASP Docker Security](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html)
