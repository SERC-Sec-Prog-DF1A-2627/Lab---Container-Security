# Exercise 05 · Verify a private HTTPS deployment

**CORE · 20 minutes**. Begin at `before-05` with the completed runtime configuration. Use the hardened tag, or the remediated tag if it passed checks. Use your own Codespace, runtime key file and dedicated named volume.

## 1. Introduction and objectives

Verify private HTTPS forwarding, the workload's restrictions, browser session and CSRF behaviour and note persistence across container recreation. Keep the exercise inside the controlled Codespaces environment.

## 2. Background and security concepts

~~~mermaid
flowchart TD
  A["Browser on private HTTPS URL"] -->|"TLS and account access"| B["Codespaces proxy"]
  B -->|"Forwarded HTTP"| C["Codespace loopback port 8000"]
  C -->|"Docker publication"| D["Gunicorn on container port 8000"]
  D --> E["SQLite data volume"]
~~~

Gunicorn binds to the workload's internal interface. Docker publishes that port on the Codespace loopback. Codespaces decides who may reach the browser endpoint and terminates HTTPS. The workload uses a configured external HTTPS origin for cookie policy and browser origin checking. The internal HTTP request passes through Gunicorn without trusting arbitrary forwarded headers.

## 3. Understand existing code and configuration

- `scripts/run-hardened.sh https` computes the expected browser origin from the Codespace name and forwarding domain. If needed pass the exact private URL origin in `SECURENOTES_ORIGIN` without a path or trailing slash.
- `config.runtime_config()` makes an exact trusted Host allowlist including loopback and the expected hostname. `app.py` sets the cookie Secure flag in this profile and checks same-origin `Origin` or, when absent, `Referer` on unsafe methods.
- Flask-WTF still verifies session-bound form tokens. Gunicorn's empty `--forwarded-allow-ips` and `--forwarder-headers` avoid assigning external trust based on unspecified proxy hops. HTTPS-only checks in Flask-WTF depend on Flask's view of the scheme. The lab keeps its default check and separately enforces the configured origin for the HTTP hop.
- A stable key file and volume preserve encrypted data. The session key is scoped to this SQLite dataset before signing. A new dataset cannot reuse a cookie from the baseline or local app.

### If you are catching up

From the student repository root with the virtual environment active, run the following. This creates a separate ignored practice folder and retains your repository, runtime keys and data. An existing practice folder can be kept by adding `--name second-try` and entering the corresponding directory.

~~~bash
python scripts/checkpoint.py 5
cd .lab/checkpoints/before-05
python scripts/new-keys.py
~~~

No running service is restored with the source. Stop any process or lab container using 8000. Run `docker build --pull -f Dockerfile.hardened -t securenotes:hardened .`, then `export SECURENOTES_VOLUME=securenotes-hardened-before-05` and `bash scripts/run-hardened.sh https`. Use the same volume when recreating. For a second practice folder choose a new volume suffix.

## 4. Identify the weakness

A proxy URL that loads in a browser proves reachability. It leaves unanswered whether the port is private, whether POST origin checks and tokens are enforced and whether data state survives a deployment change.

## 5. CORE implementation walkthrough

1. Start or keep the hardened container. In **Ports**, verify that 8000 is the application port and the visibility column says **Private**. Stop any conflicting Flask or baseline instance. Run:

   ~~~bash
   docker port securenotes-hardened
   bash scripts/runtime-check.sh
   ~~~

   Expect one loopback mapping, UID/GID 10001, configured resource limits, no effective capabilities, no-new-privileges, write denial under `/app`, a writable SQLite directory and `ok`. Record the checks in the [deployment worksheet](../worksheets/deployment-verification.md).

2. Open the private forwarded URL via the **Ports** tab. Verify the browser's URL begins with `https://` and DevTools **Security** reports a secure connection. The port service may require your GitHub sign-in. The application login is separate. Register and sign in with a fictional user, then create a note with a title you can recognise after restart. Edit the note and confirm the new content.

3. Inspect the session cookie's **flags** in DevTools **Application → Cookies**. Expect `Secure`, `HttpOnly` and `SameSite=Lax`. Take written observations without recording any cookie value.

4. Confirm browser form behaviour and authorisation. Use the normal login and note form on HTTPS. Run the supplied test cases from the repo root.

   ~~~bash
   python -m pytest -q -k 'private_https_profile or csrf or owner_scoped'
   curl -s -o /dev/null -w 'Uncredentialled POST status %{http_code}\n' \
     -X POST http://127.0.0.1:8000/login
   ~~~

   The pytest command simulates deliberate missing, invalid and wrong-owner cases and checks the configured origin. The loopback POST should return 400 because it lacks the token. In a separate browser profile, sign in as a second fictional user and compare the note list and access to the first user's own-lab note URL. Expect a generic 404 for that URL. Use a fresh browser context for each identity and never capture session or form tokens.

5. Recreate the deployment with the same image, key file and volume. If you selected the remediated tag or an alternate volume, export the same `SECURENOTES_IMAGE` or `SECURENOTES_VOLUME` first in this terminal. The scoped inspect reports the tag without printing the environment.

   ~~~bash
   docker inspect --format 'Image {{.Config.Image}}' securenotes-hardened
   docker stop securenotes-hardened
   docker rm securenotes-hardened
   bash scripts/run-hardened.sh https
   bash scripts/runtime-check.sh
   ~~~

   Refresh your own note. If the session expired, log in again. The changed note must still be readable. A new container ID with the same volume and working original note demonstrates persistence and key reuse.

6. Stop the lab workload after evidence collection.

   ~~~bash
   docker stop securenotes-hardened
   ~~~

   Removing the stopped container with `docker rm securenotes-hardened` keeps its data volume. Removing a volume deletes that volume's lab database. Preserve it unless you deliberately choose to discard that fictional data. Remove port forwarding in the **Ports** tab when finished and stop your Codespace after completing the exercises.

## 6. Verify

- **400 or redirect on an ordinary form.** Check the port's external hostname and the origin in the launcher. Use the private HTTPS link directly and reload stale forms after restarting or logging in. Keep `WTF_CSRF_ENABLED` on. Do not accept every forwarded host or disable origin checking to resolve a mismatch.
- **Host mismatch.** Inspect the browser URL and your configured origin. The allowlist accepts only loopback and the configured hostname. In a different proxy topology establish exactly what verified hop supplies before changing this design. Document an unverified deployment if the authorised environment cannot establish that.
- **Volume errors.** Use the scoped mount output from the runtime check. A fresh volume can recover permissions for new fictional data, but it cannot demonstrate persistence of earlier notes. Restore the selected old volume and stable keys when testing recreation.
- **Debug or internal details.** Verify Flask debug is off in the test and check only scoped startup log lines. Browser errors should be generic.

## 7. REFERENCE complete relevant configuration

See [the hardened launcher](../scripts/run-hardened.sh), [host and key configuration](../config.py), [origin and session settings](../app.py) and [runtime verification](../scripts/runtime-check.sh). The relevant implementation is complete at this checkpoint. The live private URL and deployment controls are what you configure and verify.

## 8. REFERENCE reuse in other projects

Map the lab to a production design with the [deployment mapping](../evidence/production-mapping.md). In managed hosting, define TLS termination and trusted proxy settings explicitly, use a private registry and workload identity, restrict ingress and egress, inject managed secrets, prepare back-ups and monitor access and patching.

## 9. REFERENCE mistakes, limitations and evaluation

A private forwarded port is useful for development and tests. It leaves production IAM, TLS policy, backup/restore, incident response and scale untested. Which responsibility stays with your organisation when the cloud provider operates the registry and ingress controller?

## 10. Implementation checklist and further reading

- Record private visibility, HTTPS, limited host binding, Secure/HttpOnly/SameSite, denied and allowed access, and after-recreation persistence.
- Preserve lab data while stopping or removing the container. Record any distinct unverified controls.
- [Codespaces port forwarding](https://docs.github.com/en/codespaces/developing-in-a-codespace/forwarding-ports-in-your-codespace) · [Gunicorn proxy settings](https://gunicorn.org/reference/settings/#forwarded-allow-ips) · [Flask behind a proxy](https://flask.palletsprojects.com/en/stable/deploying/proxy_fix/)
