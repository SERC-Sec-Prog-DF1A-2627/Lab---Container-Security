# Exercise 01 · Explore the environment

**CORE · 10 minutes**. Begin at `before-01` with the complete, secured SecureNotes application. Use your own Block 2 Codespace. Start with [Codespace setup](../README.md#start-in-codespaces).

## 1. Introduction and objectives

Verify Python, the Docker daemon and Trivy. Follow the code path for one note, then run regression checks before making deployment changes.

## 2. Background and security concepts

| Term | Meaning |
|---|---|
| Image | Versioned filesystem layers and metadata used to start a workload. A tag is a name that may move. A digest identifies content. |
| Dockerfile | The build recipe. Its steps copy files, install packages and declare startup settings. |
| Base image | The file and package layers the build starts from. The base brings its own dependencies and maintenance lifecycle. |
| Container | A running or stopped instance of an image, with runtime settings such as user, ports, mounts and limits. |
| Port | A numbered network endpoint. Binding inside the container, publishing on the host and forwarding through Codespaces are separate operations. |
| Volume | Docker-managed persistent storage mounted at an application path. Its data can outlive the container. |
| Scanner database | Advisory and package metadata used by Trivy to associate an installed version with known findings. |

~~~mermaid
flowchart TD
  A["Dockerfile and app files"] -->|"Build"| B["Tagged image"]
  B -->|"Run"| C["Container"]
  C --> D["Docker data volume"]
  E["Private browser port"] --> C
~~~

An image contains application code and dependencies. The runtime attaches the database volume and supplies separate keys. Rebuilding an image and recreating a container address different parts of the system.

## 3. Understand the existing system

- `app.py` has registration, login, logout and note CRUD. `create_app()` reads runtime configuration, initialises the SQLite file and registers each route.
- `security.py` contains Argon2id, signed-session setup, Fernet and field checks. `database.py` binds values and limits note operations by owner. Jinja autoescapes HTML text in `templates/`.
- `.devcontainer/Dockerfile` installs pinned Trivy. `.devcontainer/devcontainer.json` requests the Docker-in-Docker feature in the **development** environment. The app containers built later run without that feature or a Docker socket.
- The two app Dockerfiles contain TODOs. `scripts/preflight.sh` checks the environment. `scripts/new-keys.py` creates a private ignored environment file for disposable keys.

### If you are catching up

From the student repository root with the virtual environment active, run the following. This creates a separate ignored practice folder and retains your repository, runtime keys and data. An existing practice folder can be kept by adding `--name second-try` and entering the corresponding directory.

~~~bash
python scripts/checkpoint.py 1
cd .lab/checkpoints/before-01
python scripts/new-keys.py
~~~

## 4. Identify the weakness

A secured Flask app can still be deployed with excess privilege, broad network reach or vulnerable dependencies. Identify which protections you can verify in the app and which depend on the deployment.

## 5. CORE implementation walkthrough

1. In the terminal from the repository root, activate the prepared environment.

   ~~~bash
   source .venv/bin/activate
   bash scripts/preflight.sh
   python -m pip check
   ~~~

   Expect Python 3.14.x, a Docker client **and** server, Trivy 0.77.0, and disk usage from the shell and Docker. Verify you have several GB free for the scanner database, pulled images and layers. Leave enough quota to finish and stop the Codespace afterwards.

2. Read `app.py` at the `notes()` route. Find the title and content form field names in `templates/_fields.html`, the owner ID from the signed session, and `database.insert_note()`. In `schema.sql` identify the foreign key that links notes to users.

3. Verify the app without using port 8000 first. Open a terminal and run:

   ~~~bash
   python -m pytest -q -k 'smoke_crud or csrf_valid_token_still_checks_owner or private_https_profile'
   python scripts/new-keys.py
   bash scripts/run-local.sh
   ~~~

   Expect 3 passes. The test suite generates temporary databases and keys. The key script generates stable local lab keys for the later live app and container. The Flask server occupies this terminal.

4. From another terminal run `curl -fsS http://127.0.0.1:8000/healthz`. Expect `ok`. If you want a browser check, open **Ports → 8000** only after confirming **Private**. Register with fictional data and create a note. The local SQLite dataset is separate from Docker volumes. Stop the local server with **Ctrl+C** before Exercise 02.

5. If the lecturer has not already warmed the scanner database in this Codespace, start this in a second terminal. Continue to Exercise 02 while it runs.

   ~~~bash
   bash scripts/prepare-scan.sh
   ~~~

   The script downloads one database snapshot into `.lab/trivy-cache` and saves metadata and scanner version in `evidence/live`. If the metadata file already exists from a preparation run, retain it for both comparison scans. Exercise 04 has fallback evidence if the download is delayed or blocked.

## 6. Verify

- `docker info` must show a server. If it fails, wait for Codespace creation to finish, use **Codespaces → Rebuild Container** if provisioning was interrupted and recheck. The **Creation Log** shows feature install or package download errors. Avoid starting a second Docker daemon yourself.
- Use `docker manifest inspect python:3.14.10-bookworm` to check registry/tag access without launching an app. A load issue can also be a quota, DNS, registry rate limit or prebuild issue.
- If `trivy --version` is absent, inspect the creation log for the pinned archive or checksum error. For DB troubles check `df -h .`, retry preparation when connectivity returns or use the supplied comparison. Do not treat an empty download as a clean scan.
- Ensure the app server is stopped before the container task. A failed GET on port 8000 now confirms that nothing is listening there. If it answers, check the local server terminal or `docker ps`.

## 7. REFERENCE complete relevant configuration

The [development configuration](../.devcontainer/devcontainer.json) builds the [tool image](../.devcontainer/Dockerfile) from the pinned Python 3.14 base and adds the Docker feature. The [preflight script](../scripts/preflight.sh) is the complete environment check. `app.py`, `security.py` and `database.py` are complete and remain the application code in the later exercises.

## 8. REFERENCE reuse in other projects

Write environment checks that test the daemon and package registry separately. Record the versions and architecture and pre-cache large data before a time-boxed exercise. Check that test databases and keys are isolated from working data.

## 9. REFERENCE mistakes, limitations and evaluation

The Docker daemon can be available even if a registry or the advisory database is unavailable. The Flask test client validates application behaviour in a local process. Which evidence would you need to know whether a deployed browser actually receives the same result?

## 10. Implementation checklist and further reading

- Confirm Python, Docker server, Trivy and free space.
- Record three test passes or investigate the first failure. Stop the local server.
- [Docker image concepts](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-an-image/) · [Trivy databases](https://trivy.dev/docs/latest/guide/configuration/db/)
