# Dated fallback image scan evidence

**Observed 8 December 2026 (UTC)**, with Trivy **0.77.0**, vulnerability DB schema **2**, updated **7 December 2026 at 13:03:22 UTC**. All three scans use the same [DB metadata](db-snapshot.json), Linux amd64 platform and vulnerability-only OS and Python scopes. Exact scan times, base manifests and scan-only config digests appear in each report.

| Inventory | Human-readable evidence | Machine-readable evidence |
|---|---|---|
| Baseline, official general-purpose Python 3.14.10 + pinned runtime | [baseline.txt](baseline.txt) | [baseline.json](baseline.json) |
| Hardened, official slim Python 3.14.10 + the same pinned runtime | [hardened.txt](hardened.txt) | [hardened.json](hardened.json) |
| Slim runtime with pip files removed in the scan view | [remediated.txt](remediated.txt) | [remediated.json](remediated.json) |

## Provenance and scope

Trivy observed these inventories in three scan-only OCI-derived tar archives. They were assembled from SHA-256-verified official Python image layers and a layer with the SecureNotes source and pinned Linux x86-64 Python wheels. The third archive masks pip and its installed metadata and entry points in the final filesystem view. No archive was started as a container. This evidence covers readable package inventories and the same advisory snapshot. It cannot establish runtime behaviour, real image build success, image size, Codespaces privacy, workload UID, host restrictions or persistence. The JSON files are compact projections of Trivy findings and retain every observed vulnerability record and required comparison field.

Run the same helper used for live evidence from the repository root:

~~~bash
python scripts/compare-scans.py fallback-scans/baseline.json fallback-scans/hardened.json fallback-scans/remediated.json
~~~

| Severity | Baseline | Hardened | Remediated |
|---|---:|---:|---:|
| Critical | 22 | 2 | 2 |
| High | 664 | 33 | 28 |
| Medium | 2,325 | 132 | 130 |
| Low | 1,624 | 113 | 112 |
| Unknown | 552 | 12 | 12 |

Counts are unique target/package/version/advisory/severity records. An advisory can appear against several installed packages. These dated data support analysis during slow image or scanner downloads. Label them **Fallback** in your worksheet and use your own live results when available. Start with the [worked remediation](worked-remediation.md).
