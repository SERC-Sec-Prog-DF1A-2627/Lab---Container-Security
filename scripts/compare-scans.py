"""Summarise records in Trivy vulnerability JSON reports, one report per column."""

import argparse
from collections import Counter
import json
from pathlib import Path

SEVERITIES = ("CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", nargs="+", type=Path)
    args = parser.parse_args()
    counts = []
    for path in args.report:
        report = json.loads(path.read_text(encoding="utf-8"))
        if not report.get("Results"):
            parser.error(f"{path} has no result targets. Verify that the scan completed.")
        findings = (
            (result.get("Target"), entry["VulnerabilityID"], entry["PkgName"],
             entry["InstalledVersion"], entry["Severity"])
            for result in report["Results"]
            for entry in (result.get("Vulnerabilities") or [])
        )
        counts.append(Counter(record[-1] for record in set(findings)))
    print("Severity", *(path.stem for path in args.report), sep="\t")
    for severity in SEVERITIES:
        print(severity, *(count[severity] for count in counts), sep="\t")


if __name__ == "__main__":
    main()
