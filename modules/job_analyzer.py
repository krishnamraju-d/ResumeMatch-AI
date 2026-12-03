import re

from modules.jd_profile import build_jd_profile
from modules.keyword_extractor import term_in_text


def extract_experience(text):

    pattern = (
        r"\b\d+\s*(?:\+|-\s*\d+)?"
        r"\s*years?\b"
    )

    matches = re.findall(pattern, text, re.IGNORECASE)

    return list(dict.fromkeys(matches))


def extract_education(text):

    degrees = [
        "High School", "Associate", "Bachelor", "Master",
        "MBA", "PhD", "Doctorate", "RN", "BSN", "CPA"
    ]

    return [
        degree for degree in degrees
        if re.search(rf"\b{degree}", text, re.IGNORECASE)
    ]


def analyze_job_description(job_description):

    if not job_description.strip():
        raise ValueError("Job description cannot be empty.")

    profile = build_jd_profile(job_description)

    categorized = {}

    for label, key in [
        ("Required Skills", "must_have"),
        ("Preferred Skills", "nice_to_have"),
        ("Soft Skills", "soft_skills"),
        ("Phrases Worth Echoing", "key_phrases"),
        ("Main Responsibilities", "responsibilities"),
    ]:
        if profile.get(key):
            categorized[label] = list(profile[key])

    return {
        "profile": profile,
        "job_title": profile["job_title"],
        "industry": profile["industry"],
        "seniority": profile["seniority"],
        "categorized_skills": categorized,
        "keywords": list(profile["keywords"]),
        "total_keywords": len(profile["keywords"]),
        "experience": extract_experience(job_description),
        "education": extract_education(job_description),
        "word_count": len(job_description.split()),
        "source": profile["source"]
    }


def compare_resume_with_job(resume_text, job_description, extra_skills=None):

    profile = build_jd_profile(job_description)

    extra = {s.casefold() for s in (extra_skills or [])}

    matched, missing = [], []

    for term in profile["keywords"]:
        if term.casefold() in extra or term_in_text(resume_text, term):
            matched.append(term)
        else:
            missing.append(term)

    weights = profile["weights"]
    total_weight = sum(weights.values()) or 0
    matched_weight = sum(weights.get(t, 0) for t in matched)

    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "required_skills": list(profile["keywords"]),
        "must_have_missing": [t for t in missing if t in profile["must_have"]],
        "total_matched": len(matched),
        "total_missing": len(missing),
        "weighted_coverage": (
            round(matched_weight / total_weight * 100, 2)
            if total_weight else None
        )
    }
