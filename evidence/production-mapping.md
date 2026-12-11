# From a private Codespaces lab to a managed deployment

Codespaces supplies an authenticated developer environment and private browser endpoint. Your application's own registration, session and ownership still apply. A managed cloud deployment adds decisions at every layer.

| Lab observation | Managed deployment design and evidence |
|---|---|
| Local image ID and upstream base digest | Use a private registry, immutable release identity, approved provenance, patched bases, CI scanning and recorded exception decisions. |
| Private forwarded ingress and HTTPS | Limit ingress to approved identities and networks. Manage certificates and protocols at the service edge. Specify exactly which trusted proxy supplies host, scheme and client metadata. |
| One non-root workload with constrained writes | Apply runtime restrictions in deployment policy. Use workload identity with least-privilege IAM. Segment services and restrict unnecessary egress. |
| Key values read at start | Inject secrets using the managed service identity. Review who can read the secret, record rotation and test recovery. |
| SQLite named volume | Choose managed persistent storage or a database appropriate for concurrency and restore requirements. Encrypt backups, restrict access and prove restore in a separate environment. |
| Container logs and a dated scan | Stream selected logs centrally, restrict access, document retention and create an alert/runbook for actionable events. Pair CI findings with code review and deployment checks. |
| Private evidence worksheet | Define release scope, data classification, incident ownership and decision criteria. Verify assumptions again in the target environment. |

**Shared responsibility.** The provider operates its managed infrastructure as described by the service contract. The deploying organisation still owns app code, identity and access policies, data protection, secret rotation, configuration, monitoring and remediation decisions.

## EXTENSION approved cloud sandbox only

Use this extension only when the lecturer provides an approved, already provisioned sandbox, scope, ingress rules and cost controls. Upload an approved image to the sandbox's private registry. Choose the target's restricted identity, network, persistence and secret mechanisms. Apply the same app and runtime verification using fictional data. Record the differences from the local checks and clean up the approved workload according to the sandbox instructions. No provider account is required for the core exercise.
