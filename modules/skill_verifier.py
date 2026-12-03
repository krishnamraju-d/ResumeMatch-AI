from modules.jd_profile import build_jd_profile
from modules.keyword_extractor import term_in_text
from modules.semantic_matcher import get_semantic_evidence


def analyze_skill_gaps(resume_text, job_description, confirmed_skills=None):

    profile = build_jd_profile(job_description)
    job_skills = list(profile["keywords"])

    confirmed = {
        s for s in (confirmed_skills or []) if s in job_skills
    }

    in_resume = [t for t in job_skills if term_in_text(resume_text, t)]

    matched = [t for t in job_skills if t in in_resume or t in confirmed]
    missing = [t for t in job_skills if t not in matched]

    total = len(job_skills)

    coverage = round(len(matched) / total * 100, 2) if total else None

    suggestions = []

    for skill in missing:
        evidence = get_semantic_evidence(resume_text, skill)
        if evidence:
            suggestions.append({
                "skill": skill,
                "evidence": evidence,
                "requires_confirmation": True
            })

    return {
        "required_skills": job_skills,
        "must_have": list(profile["must_have"]),
        "original_skills": in_resume,
        "confirmed_skills": sorted(confirmed),
        "matched_skills": matched,
        "missing_skills": missing,
        "missing_must_have": [t for t in missing if t in profile["must_have"]],
        "total_required": total,
        "total_matched": len(matched),
        "total_missing": len(missing),
        "coverage": coverage,
        "target_met": bool(total and not missing),
        "semantic_suggestions": suggestions,
        "total_semantic_suggestions": len(suggestions),
    }


def find_skill_evidence(resume_text, skill):

    evidence = []

    for line in resume_text.splitlines():
        line = line.strip()
        if line and term_in_text(line, skill) and line not in evidence:
            evidence.append(line)

    return evidence


def build_skill_report(resume_text, job_description, confirmed_skills=None):

    confirmed = set(confirmed_skills or [])
    profile = build_jd_profile(job_description)

    report = []

    for skill in profile["keywords"]:

        direct = find_skill_evidence(resume_text, skill)

        if direct:
            status, evidence = "Matched", direct
        elif skill in confirmed:
            status, evidence = "Matched", ["Skill confirmed by the user."]
        else:
            status = "Needs Verification"
            evidence = [
                "Possible related evidence (confirmation required): " + item
                for item in get_semantic_evidence(resume_text, skill)
            ]

        report.append({
            "skill": skill,
            "status": status,
            "required": skill in profile["must_have"],
            "evidence": evidence
        })

    return report
