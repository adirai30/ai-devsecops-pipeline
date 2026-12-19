"""
AI security analyzer.

Reads a Trivy JSON report, asks Gemini to explain the HIGH and CRITICAL
findings and suggest fixes, and writes a Markdown report.

If the API key is missing or the API call fails after retries, the script
writes the raw findings instead and exits with code 0, so the pipeline keeps going.
"""
import json
import os
import sys
import time

import requests

MODEL = "gemini-flash-latest"
API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
MAX_FINDINGS = 40
SEVERITIES = {"HIGH", "CRITICAL"}
MAX_ATTEMPTS = 3
TIMEOUT_SECONDS = 120


def load_findings(report_path):
    with open(report_path, encoding="utf-8") as f:
        report = json.load(f)

    findings = []
    for result in report.get("Results", []):
        for vuln in result.get("Vulnerabilities", []) or []:
            if vuln.get("Severity") in SEVERITIES:
                findings.append({
                    "target": result.get("Target", ""),
                    "id": vuln.get("VulnerabilityID", ""),
                    "package": vuln.get("PkgName", ""),
                    "installed": vuln.get("InstalledVersion", ""),
                    "fixed": vuln.get("FixedVersion", "") or "no fix yet",
                    "severity": vuln.get("Severity", ""),
                    "title": vuln.get("Title", ""),
                })
    findings.sort(key=lambda f: (f["severity"] != "CRITICAL", f["package"]))
    return findings


def raw_table(findings):
    if not findings:
        return "No HIGH or CRITICAL findings.\n"
    lines = ["| Severity | CVE | Package | Installed | Fixed in | Title |",
             "|---|---|---|---|---|---|"]
    for f in findings[:MAX_FINDINGS]:
        lines.append(f"| {f['severity']} | {f['id']} | {f['package']} | "
                     f"{f['installed']} | {f['fixed']} | {f['title']} |")
    if len(findings) > MAX_FINDINGS:
        lines.append(f"\n...and {len(findings) - MAX_FINDINGS} more.")
    return "\n".join(lines) + "\n"


def ask_gemini(findings, api_key):
    prompt = (
        "You are a DevSecOps assistant. Below are container image vulnerabilities "
        "found by Trivy. For each group of related findings, explain in plain "
        "language what the risk is, whether it is likely to matter for a small "
        "Java web service, and the recommended fix (usually upgrading a package). "
        "Keep the answer under 400 words, in Markdown, with a short summary first. "
        "Do not invent CVE IDs or versions that are not in the data.\n\n"
        + json.dumps(findings[:MAX_FINDINGS], indent=2)
    )
    last_error = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = requests.post(
                API_URL,
                headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
                json={"contents": [{"parts": [{"text": prompt}]}]},
                timeout=TIMEOUT_SECONDS,
            )
            response.raise_for_status()
            return response.json()["candidates"][0]["content"]["parts"][0]["text"]
        except requests.RequestException as exc:
            last_error = exc
            print(f"Gemini attempt {attempt} failed: {exc}")
            if attempt < MAX_ATTEMPTS:
                time.sleep(5 * attempt)
    raise last_error


def main():
    report_path = sys.argv[1] if len(sys.argv) > 1 else "trivy-report.json"
    output_path = sys.argv[2] if len(sys.argv) > 2 else "ai-report.md"

    findings = load_findings(report_path)
    lines = ["# Security Analysis Report", "",
             f"Findings at HIGH or CRITICAL: **{len(findings)}**", ""]

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        lines += ["_AI analysis skipped: no API key configured._", "",
                  "## Raw findings", "", raw_table(findings)]
    else:
        try:
            lines += ["## AI analysis", "", ask_gemini(findings, api_key), "",
                      "## Raw findings", "", raw_table(findings)]
        except Exception as exc:  # keep the pipeline running on any failure
            print(f"AI analysis failed, writing raw findings: {exc}")
            lines += ["_AI analysis unavailable for this build. Raw findings below._",
                      "", "## Raw findings", "", raw_table(findings)]

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Wrote {output_path} with {len(findings)} findings.")


if __name__ == "__main__":
    main()