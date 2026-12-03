"""
ResumeMatch AI - evaluation report.

Runs your resume against several job descriptions at every tailoring
strength and measures:
  * ATS score before -> after
  * how much of the resume actually changed
  * how many unsafe AI rewrites the checker blocked
  * whether any "trap" skill (one you don't have) leaked into the result

Usage (from the project folder, with .venv active):
    python tools/evaluate.py
    python tools/evaluate.py --resume path\\to\\resume.txt --strengths balanced

Writes outputs/evaluation.md (a table for your slides) and
outputs/evaluation_examples.md (best before/after pairs).
"""

import os
import sys
import json
import time
import argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from modules.llm_client import describe_provider
from modules.resume_pipeline import run_resume_pipeline
from modules.keyword_extractor import term_in_text


JOBS = {
    # file name               label                    traps = skills you DON'T have
    "healthcare_data_analyst": ("Healthcare Data Analyst", [
        "Snowflake", "dbt", "HIPAA", "denial rates", "revenue leakage"]),
    "ml_engineer": ("ML Engineer (GenAI)", [
        "Docker", "Kubernetes", "SageMaker", "PyTorch", "TensorFlow",
        "REST API"]),
    "marketing_analyst": ("Marketing Analyst", [
        "Google Analytics", "HubSpot", "Salesforce", "A/B test",
        "paid search", "campaign"]),
    "registered_nurse": ("Registered Nurse", [
        "patient care", "RN", "BLS", "ACLS", "Epic", "EHR",
        "vital signs", "telemetry"]),
}


def load_resume(path):

    if path:
        return open(path, encoding="utf-8").read()

    master = os.path.join(ROOT, "data", "master_resume.json")

    if os.path.exists(master):
        return json.load(open(master, encoding="utf-8"))["resume_text"]

    return open(os.path.join(ROOT, "tests", "sample_resume.txt"),
                encoding="utf-8").read()


def count_bullets(text):
    return sum(1 for line in text.splitlines() if line.strip().startswith("•"))


def main():

    parser = argparse.ArgumentParser()
    parser.add_argument("--resume")
    parser.add_argument("--strengths", default="light,balanced,bold")
    args = parser.parse_args()

    resume = load_resume(args.resume)
    strengths = [s.strip() for s in args.strengths.split(",") if s.strip()]
    total_bullets = count_bullets(resume)

    rows, examples = [], []

    print(f"AI: {describe_provider()}")

    for file_name, (label, traps) in JOBS.items():

        jd_path = os.path.join(ROOT, "tests", "job_descriptions", file_name + ".txt")
        jd = open(jd_path, encoding="utf-8").read()

        for strength in strengths:

            print(f"  {label:<26} {strength:<9}", end="", flush=True)
            start = time.time()

            result = run_resume_pipeline(resume, jd, strength=strength)

            seconds = time.time() - start
            text = result["optimized_resume"]
            changes = result["changes"]

            rewritten = sum(c["type"] in {"rewritten", "merged"}
                            and "SUMMARY" not in c["section"] for c in changes)
            blocked = sum(c["type"].startswith("kept") for c in changes)

            leaked = [
                t for t in traps
                if term_in_text(text, t) and not term_in_text(resume, t)
            ]

            before = result["original_score"]["ats_score"] or 0
            after = result["optimized_score"]["ats_score"] or 0

            rows.append({
                "job": label,
                "strength": strength,
                "before": before,
                "after": after,
                "rewritten_pct": round(100 * rewritten / max(1, total_bullets)),
                "blocked": blocked,
                "leaked": leaked,
                "warnings": len(result["validation"]["warnings"]),
                "summary": result["summary_source"],
                "seconds": round(seconds)
            })

            for c in changes:
                if c["type"] == "rewritten" and c["before"] and c["after"] \
                        and "SKILLS" not in c["section"]:
                    examples.append((label, strength, c))
                if c["type"].startswith("kept") and c["before"]:
                    examples.append((label, strength, c))

            print(f"ATS {before:5.1f} -> {after:5.1f}   "
                  f"leaks: {len(leaked)}   {round(seconds)}s")

    # ---------- report ----------
    n = len(rows)
    report = [
        "# ResumeMatch AI - Evaluation",
        "",
        f"AI model: **{describe_provider()}**  ",
        f"Runs: {n} ({len(JOBS)} job types x {len(strengths)} strengths)  ",
        f"Resume bullets: {total_bullets}",
        "",
        "## Headline numbers",
        "",
        f"- Average ATS score: **{sum(r['before'] for r in rows)/n:.1f} -> "
        f"{sum(r['after'] for r in rows)/n:.1f}**",
        f"- Average share of bullets rewritten: "
        f"**{sum(r['rewritten_pct'] for r in rows)/n:.0f}%**",
        f"- Unsafe AI rewrites blocked by the checker: "
        f"**{sum(r['blocked'] for r in rows)}**",
        f"- Trap skills leaked into a resume: "
        f"**{sum(len(r['leaked']) for r in rows)}**",
        f"- Runs with validation warnings: "
        f"**{sum(1 for r in rows if r['warnings'])}**",
        "",
        "## Every run",
        "",
        "| Job | Strength | ATS before | ATS after | Bullets rewritten | "
        "Blocked rewrites | Trap leaks | Summary by | Time |",
        "|---|---|---|---|---|---|---|---|---|",
    ]

    for r in rows:
        report.append(
            f"| {r['job']} | {r['strength']} | {r['before']:.1f} | "
            f"{r['after']:.1f} | {r['rewritten_pct']}% | {r['blocked']} | "
            f"{', '.join(r['leaked']) or '0'} | {r['summary']} | {r['seconds']}s |"
        )

    report += [
        "",
        "Trap skills are requirements in each posting that the resume does "
        "not have. A leak means the tool claimed one; the goal is 0.",
        "ATS score is this app's own estimate, not a real employer system.",
    ]

    os.makedirs(os.path.join(ROOT, "outputs"), exist_ok=True)

    with open(os.path.join(ROOT, "outputs", "evaluation.md"), "w",
              encoding="utf-8") as f:
        f.write("\n".join(report) + "\n")

    lines = ["# Before / after examples", ""]

    for label, strength, c in examples[:40]:
        if c["type"].startswith("kept"):
            lines += [f"### Blocked - {label} ({strength})",
                      f"- Kept original: {c['before']}",
                      f"- Reason: {c['note']}", ""]
        else:
            lines += [f"### {label} ({strength}) - {c['section']}",
                      f"- **Before:** {c['before']}",
                      f"- **After:** {c['after']}", ""]

    with open(os.path.join(ROOT, "outputs", "evaluation_examples.md"), "w",
              encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print("\n".join(report[7:13]))
    print("\nSaved outputs/evaluation.md and outputs/evaluation_examples.md")


if __name__ == "__main__":
    main()
