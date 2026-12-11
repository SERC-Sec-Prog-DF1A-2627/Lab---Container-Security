# Lab - Container Security

Guided practical exercises covering Docker containerisation, container hardening, vulnerability scanning, secure cloud deployment and security evaluation.

A Flask, Jinja and SQLite app is supplied complete. In this lab you will implement its deployment controls, compare advisory evidence and make a readiness decision for a private Codespaces lab. All exercise work is individual. Use fictional data and keep port 8000 **Private**.

## Start in Codespaces

1. Select **Code → Codespaces → Create codespace** in this assignment's repository. Wait for initialization to complete. The dev container installs Python 3.14 and the pinned Trivy release at build time, provisions Docker-in-Docker tooling and installs the Python dependencies in `.venv` at creation.
2. Open a Bash terminal at the root and run:

   ~~~bash
   source .venv/bin/activate
   bash scripts/preflight.sh
   ~~~

   If the virtual environment is missing, run `bash scripts/setup.sh`. The preflight shows Python, client and server versions, scanner version and disk. Use the creation log if any tool is missing. In class, use the prepared Codespace or fallback reports for slow downloads.
3. Follow [Exercise 01](exercises/01-explore-environment.md). Browser links come from the **Ports** tab. Confirm **Private** before opening the link. Ensure local Flask is stopped before starting an app container. The Codespace tooling has a daemon. Neither workload needs Docker privileges or a socket mount.

## Exercises

| Time | Exercise |
|---|---|
| 00–05 | Images, containers and deployment layers |
| 05–15 | [01 Explore the environment](exercises/01-explore-environment.md), 10 min |
| 15–35 | [02 Containerise Flask](exercises/02-containerise.md), 20 min |
| 35–65 | [03 Harden the image and runtime](exercises/03-container-hardening.md), 30 min |
| 65–85 | [04 Assess and triage vulnerabilities](exercises/04-vulnerability-scanning.md), 20 min |
| 85–105 | [05 Verify private deployment](exercises/05-secure-deployment.md), 20 min |
| 105–120 | [06 Evaluate readiness](exercises/06-security-evaluation.md), 15 min |

**CORE** is the timed work. **REFERENCE** explains adaptation and trade-offs. **EXTENSION** is optional.

## Catch up safely

From the repository root with the environment active, run `python scripts/checkpoint.py 04` for example. Enter `.lab/checkpoints/before-04`, generate fresh local keys if needed, and use the independent recovery instructions in your exercise. Files, volumes, tags and key files from your earlier attempt stay in place. The checkpoint restores source code and deployment configuration, not built images, running containers or saved scan data. Use new dedicated practice volumes as documented. To retry an exercise again use `--name second-try`. Copy only reviewed code back to your Git working tree so the original and your evidence remain available.

## Evidence and reference

- [Vulnerability assessment](worksheets/vulnerability-assessment.md) · [deployment verification](worksheets/deployment-verification.md) · [application and deployment review](worksheets/security-evaluation.md)
- [Dated, measured fallback scan evidence](fallback-scans/README.md) and [worked remediation](fallback-scans/worked-remediation.md)
- [Evidence handling and cleanup](evidence/README.md) · [cloud deployment mapping](evidence/production-mapping.md) · [dependencies and image identifiers](DEPENDENCIES.md)

If time runs short, save the measured results and complete the unfinished checks independently. A fallback result supports package analysis while your own deployment remains unverified. Keep all secrets and live lab data out of evidence and Git.
