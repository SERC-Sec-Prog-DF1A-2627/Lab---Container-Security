# Exercise 06 · Make an evidence-based readiness decision

**CORE · 15 minutes**. Begin at `before-06`. Bring your evidence from Exercises 01–05 or use the existing checkpoints, labelled scan evidence and supplied tests. You can evaluate missing deployment evidence as **Not verified**.

## 1. Introduction and objectives

Review six selected OWASP ASVS 5.0.0 application requirements, use a separate container checklist, prioritise three residual risks and issue a scoped readiness decision.

## 2. Background and security concepts

A requirement states an expected property. Evidence connects it to an observed result or reviewed configuration. A limitation sets the confidence boundary. ASVS assesses application security verification. Image provenance, Linux process restrictions, workload limits and volume permissions require separate container verification. A few selected rows cannot establish ASVS compliance.

| Status | Use |
|---|---|
| Pass | Evidence covers this selected requirement for the stated app scope and environment. |
| Fail | Observed behaviour violates the requirement. |
| Partial | Some aspects are supported and others are missing or fail. |
| Not verified | Evidence is absent or insufficient. |
| N/A | The requirement genuinely does not apply, with a recorded rationale. |

## 3. Understand existing code and evidence

The [worksheet](../worksheets/security-evaluation.md) maps exact versioned ASVS IDs to short paraphrases, with code or test pointers. Use your [vulnerability assessment](../worksheets/vulnerability-assessment.md), [deployment worksheet](../worksheets/deployment-verification.md) and pytest summary. The supplied fallback reports measure scan-only inventories. Use them for advisory analysis and record your live app verification status separately.

### If you are catching up

From the student repository root with the virtual environment active, run the following. This creates a separate ignored practice folder and retains your repository, runtime keys and data. An existing practice folder can be kept by adding `--name second-try` and entering the corresponding directory.

~~~bash
python scripts/checkpoint.py 6
cd .lab/checkpoints/before-06
python scripts/new-keys.py
~~~

The configuration is complete in this checkpoint. If you have only local test and fallback evidence, complete the review and mark unperformed live deployment checks as **Not verified**. If you have your own saved observations, use them with their provenance.

## 4. Identify the weakness

“Secure because the tests passed” hides scope. The same result can justify passing one requirement and marking another as unverified. Identify what the underlying observation can support before deciding any status.

## 5. CORE implementation walkthrough

1. Copy the [blank evaluation worksheet](../worksheets/security-evaluation.md) or make a personal version in `evidence/live`. State whether you assessed a local test client, private Codespaces workload or fallback report. Record image ID and date where available.

2. In about six minutes, review the six **CORE** application rows. For each enter status, evidence and one limitation. Use the requirement ID, then point to an exact function, test name, dated scan artefact or manual observation. If you have no results yet, run this short selection from the repo root with the virtual environment active.

   ~~~bash
   python -m pytest -q -k 'sql_value_binding or password_records or owner_scoped or csrf_valid_token or test_logging or session_login'
   ~~~

   Example of a single evidence relationship. To support data-specific authorisation, pair an owner-scoped predicate in `database.find_note` with an allowed read by the owner and a denied read by the second user from `test_owner_scoped_routes`. State that the check covers note routes and only the two roles observed. Use your own actual results.

3. In about four minutes fill in the separate container checklist using `runtime-check.sh` output and Exercise 05 observations. Mark missing daemon, TLS or volume verification honestly. A low count in a Trivy report cannot prove that the runtime user is non-root.

4. In about five minutes record three residual risks. For each select low, medium or high **likelihood** and **impact**, rank its **priority**, propose a mitigation and explain what would change in the risk. Choose **Ready**, **Conditional** or **Not ready** for the specified training environment. State what evidence would resolve your largest blocker or condition. For example, a confirmed failed write under the mounted data path is a blocker for a functional deployment.

## 6. Verify

- Each ASVS row has a versioned ID, scoped evidence and limitation. For any **N/A** row include a rationale. Keep container checks separate.
- Three prioritised risks each describe a plausible consequence, likely conditions and a feasible control. Tie at least one to observed or missing evidence.
- Identify which checks support your decision and which remain incomplete. Save only redacted evidence and explicitly label any fallback report.

## 7. REFERENCE complete relevant implementation

The [blank evaluation worksheet](../worksheets/security-evaluation.md) provides the full matrix, container list and readiness fields. Each row uses a paraphrase of the cited release. The optional extended rows support deeper study. The lecturer has a worked exemplar with illustrative statuses. Use your own observations for the student assessment.

## 8. REFERENCE reuse in other projects

Choose requirements based on the application's assets, attack surfaces and release scope. Use independent sources of evidence when possible: reviewed source, a targeted automated check and an environment observation. Keep conditions traceable to mitigations and assign verification follow-ups.

## 9. REFERENCE mistakes, limitations and evaluation

A scan and a small ASVS sample cover different layers. Evidence can expire after changes to base image, ingress, key or database. How would your readiness decision change if the app had to store real employee notes and meet a recovery time objective?

## 10. Implementation checklist and further reading

- Complete the core application rows, separate deployment checklist, three priority risks and decision.
- Verify official requirement text and cite the version.
- [OWASP ASVS release and downloads](https://asvs.owasp.org/downloads/) · [ASVS 5.0.0 English requirements](https://github.com/OWASP/ASVS/blob/v5.0.0/5.0/docs_en/OWASP_Application_Security_Verification_Standard_5.0.0_en.csv) · [OWASP Docker Security](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html)
