# Exercise 02 · Containerise Flask

**CORE · 20 minutes**. Start at `before-02` or after Exercise 01. Prerequisites are an available Docker daemon, Python 3.14 environment and private Codespaces port access.

## 1. Introduction and objectives

Create a baseline image with the official general-purpose Python 3.14 base. Run it privately, identify the process UID and record the image size. Start scanning early.

## 2. Background and security concepts

The Docker client sends a build context to the builder. The context is the directory after the command, in this case the final dot. Excluding keys and database files from the context protects them before `COPY` is even evaluated. A copied dependency manifest can be cached separately from the application code. Tags provide readable names and the pinned digest lets you check the exact upstream image.

## 3. Understand existing code and configuration

The root `Dockerfile` has one scaffold comment. `.dockerignore` already denies everything and selectively allows static assets and required runtime files. `scripts/run-baseline.sh` creates a baseline volume, reads the ignored key file at run time and publishes port 8000 only on the Codespace loopback. Read the script once before running it.

### If you are catching up

From the student repository root with the virtual environment active, run the following. This creates a separate ignored practice folder and retains your repository, runtime keys and data. An existing practice folder can be kept by adding `--name second-try` and entering the corresponding directory.

~~~bash
python scripts/checkpoint.py 2
cd .lab/checkpoints/before-02
python scripts/new-keys.py
~~~

If a baseline container from an earlier attempt exists, stop and remove that lab container. Use a fresh baseline volume with `export SECURENOTES_BASELINE_VOLUME=securenotes-baseline-before-02`. For another retry change the suffix. Earlier fictional data remains in its own volume.

## 4. Identify the weakness

The baseline uses the general-purpose image, root user and Flask's development server with debug disabled. Record those settings as baseline findings to address. Keep this container on a **Private** port for this exercise.

## 5. CORE implementation walkthrough

1. Stop any running local server from Exercise 01. In `Dockerfile`, replace the TODO comment with the complete file below. Keep the digest on the same line as `FROM`.

~~~dockerfile
FROM python:3.14.10-bookworm@sha256:13a57226943464d23f343a209504f1c2771d497f23b3306c3eda85ec214ac9ca
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir --only-binary=:all: -r requirements.txt
COPY app.py config.py database.py security.py schema.sql ./
COPY templates/ templates/
COPY static/ static/
ENV FLASK_DEBUG=0
EXPOSE 8000
CMD ["python", "-m", "flask", "--app", "app:create_app", "run", "--no-debugger", "--no-reload", "--host", "0.0.0.0", "--port", "8000"]
~~~

   | Instruction | What it does |
   |---|---|
   | `FROM` | Selects Python 3.14.10 on Debian Bookworm and anchors the build to a manifest digest. |
   | `WORKDIR` | Sets the directory for following commands and the default start directory. |
   | `COPY requirements.txt .` | Copies one file before code, so editing a route need not invalidate the dependency layer. |
   | `RUN` | Installs pinned wheels during build. `--no-cache-dir` leaves pip download cache out of the layer. `--only-binary=:all:` requires wheels. |
   | Remaining `COPY` | Copies explicit application files and asset directories. Check the build-context allowlist. |
   | `ENV` | Keeps Flask debug off. No keys are declared in the Dockerfile. |
   | `EXPOSE` | Documents the internal port. Publishing is configured at run time. |
   | `CMD` | Starts Flask's development server without debugger or reloader, binding within this container to port 8000. |

2. From the repo root build and start it. If `docker build` fails, read the first failing instruction. Check the digest, whether the platform has a pinned wheel and whether the daemon can reach the registry.

   ~~~bash
   docker build --pull -t securenotes:baseline .
   python scripts/new-keys.py
   bash scripts/run-baseline.sh
   docker port securenotes-baseline
   curl -fsS http://127.0.0.1:8000/healthz
   ~~~

   `--pull` checks the referenced base and `-t` assigns a local name. The runtime launcher supplies the keys and the database path. Expect a container ID, `8000/tcp -> 127.0.0.1:8000` and `ok`. Startup can take a short time. If a new container exits, inspect its narrowly scoped startup text with `docker logs --tail 20 securenotes-baseline`.

3. Confirm port visibility is **Private**. Open the forwarded address through **Ports**. Register a fictional account and create a note or use **GET /healthz** if time is tight. Capture its status. Browser-facing HTTPS runs through the Codespaces proxy even though the loopback GET in the terminal used HTTP.

4. Inspect only the relevant metrics, from the repository root.

   ~~~bash
   docker image inspect --format 'Image {{.Id}} | Size {{.Size}} bytes' securenotes:baseline
   docker exec securenotes-baseline id -u
   docker image history --format '{{.CreatedBy}}' securenotes:baseline
   ~~~

   Expect running UID `0`. Record the image ID and number of bytes. The history should mention app files and packages only. The keys are outside the build context. Keep all environment and cookie values out of your records.

5. If the advisory cache from Exercise 01 is ready, launch this in a second terminal. The scan uses the image itself and remains available after the container stops.

   ~~~bash
   bash scripts/scan-image.sh baseline
   ~~~

   Before Exercise 03 release the port while keeping the volume and tagged image.

   ~~~bash
   docker stop securenotes-baseline
   docker rm securenotes-baseline
   ~~~

## 6. Verify

- `docker image ls securenotes` should show `baseline`. `docker exec ... id -u` prints `0` while the container runs. `curl` should print `ok`.
- A runtime port conflict usually means the Flask process or another app container still uses port 8000. Check the running process and stop the one from your lab.
- If `docker run` says the name exists, check `docker ps -a --filter name=securenotes-baseline`. Stop the earlier lab container if it is yours and remove only that stopped container to launch again.
- Check `.dockerignore` permits only expected build files. Both `.lab/keys.env` and live database files should be excluded by the broad first rule.

## 7. REFERENCE complete relevant configuration

The complete baseline Dockerfile is in step 1. See [run-baseline.sh](../scripts/run-baseline.sh) for the exact launch options. `--env-file` injects values at runtime. `--mount` persists the lab database beyond the lifetime of one container. The supplied launcher keeps the baseline volume separate.

## 8. REFERENCE reuse in other projects

Start with an approved base and choose the smallest compatible runtime. Use an allowlist of files and install dependencies before code for caching. Capture traceable tags and digests. An ENV declaration is image metadata, so keep secret values out of both ENV and build arguments.

## 9. REFERENCE mistakes, limitations and evaluation

A successful private smoke test checks app connectivity. The baseline still runs root and uses the development server. How would the possible impact of a runtime flaw change if the service had additional capabilities or a host filesystem mount?

## 10. Implementation checklist and further reading

- Build `securenotes:baseline`, confirm one loopback publication and UID 0, record image size and health status.
- Start the scan if the DB is available. Stop the baseline container before the hardening exercise.
- [Dockerfile reference](https://docs.docker.com/reference/dockerfile/) · [Docker build contexts and ignore files](https://docs.docker.com/build/concepts/context/#dockerignore-files)
