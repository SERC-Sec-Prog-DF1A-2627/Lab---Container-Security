# Worked remediation using the measured fallback inventories

**Environment.** Linux amd64 scan-only representations of the pinned Python 3.14.10 slim image and the app's pinned dependencies. Compare [hardened](hardened.txt) and [remediated](remediated.txt) under the same snapshot from 8 December 2026.

| Field | Worked observation |
|---|---|
| Finding | Trivy reports CVE-2026-114613 against `msgpack` 1.1.2, High, with 1.2.3 recorded as fixed in the scanner DB. |
| Where it sits | The version is brought in by the base image's pip-vendored inventory. SecureNotes and Gunicorn do not declare msgpack as a runtime package. |
| Exposure | The service launches Gunicorn and serves form and SQLite workflows. Pip is a build tool here. The finding has lower direct application reachability, although retaining a needless component leaves potential exposure through later maintenance or code changes. |
| Decision | Remove pip from the resulting runtime filesystem after installing dependencies. Keep one Dockerfile change. Rebuild to update packages in future releases. |
| Measured comparison | The Trivy record is present in the slim scan-only report and absent in the corresponding inventory with pip files hidden. Python vulnerability records in this comparison go from eight to zero. Debian findings remain, including two Critical records. |
| Required deployment evidence | Build the changed Dockerfile under a new tag, rerun Trivy with the same DB, start Gunicorn, and verify the health, CRUD, CSRF, ownership and volume checks. The fallback inventory comparison establishes only the inventory effect. |

The [Exercise 04 walkthrough](../exercises/04-vulnerability-scanning.md) gives the exact runtime-removal Dockerfile change. Deleting a file in a later layer hides it from the final filesystem and can still leave its bytes in an upstream layer. Record the remaining OS findings as open. Inspect distribution advisories, package versions and use before prioritising them. If an approved fixed version is absent, keep the advisory under review with a scoped mitigation and review date.
