# SecureNotes security evaluation

Student reference ________  Date ________  Environment and scope ________  
Image ID or local checkpoint ________  Evidence origin ________

Statuses are **Pass**, **Fail**, **Partial**, **Not verified**, or **N/A** with rationale. Review selected requirements against the official [OWASP ASVS 5.0.0 English source](https://github.com/OWASP/ASVS/blob/v5.0.0/5.0/docs_en/OWASP_Application_Security_Verification_Standard_5.0.0_en.csv). The summaries are paraphrases and the exercise samples a small subset.

## CORE six application checks

| ASVS 5.0.0 requirement | Requirement summary and evidence pointer | Status | Observed evidence or location | Limitation or rationale |
|---|---|---|---|---|
| v5.0.0-1.2.4 (L1) | Protect database queries against injection. Check SQLite bindings in `database.py` and the ordinary-text round-trip. |  |  |  |
| v5.0.0-3.5.1 (L1) | Validate the app's origin for sensitive requests where CORS preflight is not relied upon. Check Flask-WTF and the deployed origin profile. |  |  |  |
| v5.0.0-7.2.1 (L1) | Verify session tokens at a trusted backend. Check Flask's signing configuration and session tests. |  |  |  |
| v5.0.0-8.2.2 (L1) | Restrict item-level access to consumers with permission. Compare two users and read/write scope. |  |  |  |
| v5.0.0-11.4.2 (L2) | Use an approved costed password derivation process configured with appropriate parameters. Check Argon2id records and resource budget. |  |  |  |
| v5.0.0-16.3.4 (L2) | Log unexpected errors and failures of security controls. Check a simulated failure and what is absent from its record. |  |  |  |

## EXTENSION additional application checks

| ASVS 5.0.0 requirement | Requirement summary and suggested evidence | Status | Evidence | Limitation |
|---|---|---|---|---|
| v5.0.0-2.2.1 (L1) | Validate data against functional expectations. Inspect field rules and HTTP 400 cases. |  |  |  |
| v5.0.0-3.3.1 (L1) | Set Secure and use the required cookie-name prefix. Capture flags and name only. |  |  |  |
| v5.0.0-7.2.4 (L1) | Issue a new session token on authentication and terminate the current token. Explain the limits of stateless cookies. |  |  |  |
| v5.0.0-11.3.3 (L2) | Protect encrypted data from unauthorised modification, preferably with authenticated encryption. Review the Fernet verification path. |  |  |  |
| v5.0.0-12.1.1 (L1) | Enable recommended TLS versions and prefer the latest. A single browser connection provides partial protocol evidence. |  |  |  |
| v5.0.0-14.2.4 (L2) | Match data handling controls to documented protection levels, including retention, encryption and logging. Review classification and process gaps. |  |  |  |
| v5.0.0-16.2.5 (L2) | Apply protection rules when logging sensitive data. Check logging tests and review broader log routes. |  |  |  |

## Separate container and deployment review

Use [Docker run reference](https://docs.docker.com/reference/cli/docker/container/run/), [Docker volume documentation](https://docs.docker.com/engine/storage/volumes/) and [OWASP Docker Security](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html).

| Control | Evidence command or observation | Status and limitation |
|---|---|---|
| Traceable image, minimal compatible packages and scanned inventory | Dockerfile digest, actual image ID and Trivy report |  |
| Non-root, cap-drop, no-new-privileges and no workload socket | `runtime-check.sh` |  |
| Read-only app and correct data/temporary write paths | Scoped mounts and SQLite journal probe |  |
| Resource restrictions and functional Gunicorn startup | Scoped inspect and health check |  |
| Private host publication and browser TLS | `docker port` and Ports tab |  |
| Runtime secrets and persistent dataset | Build context plus named-volume recreation |  |

## Three prioritised residual risks

Use low, medium or high for likelihood and impact. Rank priorities and explain the reasoning.

| Priority | Risk and scenario | Likelihood and why | Impact and why | Proposed mitigation and verification |
|---|---|---|---|---|
| 1 |  |  |  |  |
| 2 |  |  |  |  |
| 3 |  |  |  |  |

**Decision for the specified environment** Ready / Conditional / Not ready ________  
**Evidence supporting the decision** ________  
**Unresolved conditions or blockers and the check that resolves each** ________
