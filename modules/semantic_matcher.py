
import re


SEMANTIC_RULES = {
    "Data Quality": [
        r"data validation",
        r"validat(?:ed|ing|ion).{0,40}(data|records|accuracy)",
        r"reduc(?:ed|e|ing) inconsistenc",
        r"data cleaning",
        r"data cleansing",
    ],
    "Process Improvement": [
        r"optimization opportunities",
        r"reduc(?:ed|ing) manual effort",
        r"streamlin(?:ed|ing)",
        r"improv(?:ed|e|ing) (?:efficiency|turnaround|workflow)",
    ],
    "Revenue Cycle": [
        r"claim.{0,60}(payment|revenue|underpayment|reimbursement)",
        r"(payment|revenue|underpayment|reimbursement).{0,60}claim",
    ],
    "Reporting": [
        r"reporting",
        r"\breports?\b",
    ],
    "Stakeholder Management": [
        r"stakeholders?",
    ],
    "Data Modeling": [
        r"design(?:ed|ing)?\s+.{0,40}data warehouse",
        r"database schema",
        r"dimensional model",
        r"star schema",
        r"snowflake schema",
    ],
    "Communication": [
        r"present(?:ed|ing)?\s+.{0,40}(findings|results|insights)",
        r"communicat(?:ed|ing|ion).{0,40}stakeholder",
        r"technical documentation",
    ],
    "Collaboration": [
        r"cross-functional teams",
        r"collaborat(?:ed|ing|ion)",
        r"worked with.{0,40}teams",
        r"partnered with",
    ],
    "Problem Solving": [
        r"identif(?:ied|ying).{0,60}bottlenecks",
        r"resolv(?:ed|ing).{0,40}issues",
        r"troubleshoot",
        r"root cause analysis",
        r"debugg(?:ed|ing)",
    ],
    "Time Management": [
        r"managed multiple.{0,30}(deadlines|projects)",
        r"met project deadlines",
        r"prioritized tasks",
    ],
    "CI/CD": [
        r"continuous integration",
        r"continuous deployment",
        r"continuous delivery",
        r"automated.{0,40}build.{0,40}deployment",
    ],
    "ETL": [
        r"extract.{0,40}transform.{0,40}load",
        r"data extraction.{0,40}transformation",
        r"incremental.{0,20}loading",
    ],
    "Data Pipeline": [
        r"automated data extraction",
        r"data ingestion workflow",
        r"data processing workflow",
    ],
    "Machine Learning": [
        r"trained.{0,40}classifier",
        r"predictive model",
        r"logistic regression",
        r"XGBoost",
    ],
    "Data Warehouse": [
        r"dimensional warehouse",
        r"analytical data repository",
        r"enterprise warehouse",
    ],
    "Data Visualization": [
        r"interactive dashboards?",
        r"visualiz(?:ed|ing|ation)",
        r"visual analytics",
    ],
    "Leadership": [
        r"led a team",
        r"managed a team",
        r"coordinated.{0,30}team",
    ],
}


def get_semantic_evidence(resume_text, skill):

    patterns = SEMANTIC_RULES.get(skill, [])

    if not patterns:
        return []

    evidence = []

    # Reconstruct wrapped lines for evidence detection.
    text = re.sub(
        r"\n(?=[a-z])",
        " ",
        resume_text
    )

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        for pattern in patterns:

            if re.search(pattern, line, re.IGNORECASE):

                if line not in evidence:
                    evidence.append(line)

                break

    return evidence


def analyze_semantic_skills(
    resume_text,
    missing_skills
):

    results = []

    for skill in missing_skills:

        evidence = get_semantic_evidence(
            resume_text,
            skill
        )

        results.append({
            "skill": skill,
            "status": (
                "Possible Supporting Evidence"
                if evidence
                else "No Supporting Evidence"
            ),
            "evidence": evidence,
            "requires_confirmation": True,
        })

    return results
