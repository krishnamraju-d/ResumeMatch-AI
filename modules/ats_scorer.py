import re

from modules.job_analyzer import compare_resume_with_job
from modules.jd_profile import build_jd_profile
from modules.keyword_extractor import term_in_text


SECTIONS = {
    "Experience": r"experience|employment|work history|internship|clinical",
    "Education": r"education|academic",
    "Skills": r"skills|competencies|expertise",
    "Professional Summary": r"summary|profile|objective",
    "Projects / Certifications": r"projects|certif|licen",
}


def check_resume_sections(resume_text):

    found, missing = [], []

    headings = "\n".join(
        line for line in resume_text.splitlines()
        if line.strip() and len(line.strip()) < 45
    ).lower()

    for section, pattern in SECTIONS.items():
        (found if re.search(pattern, headings) else missing).append(section)

    return {
        "found_sections": found,
        "missing_sections": missing,
        "section_score": round(len(found) / len(SECTIONS) * 100, 2)
    }


def phrase_alignment(resume_text, job_description):
    """How many of the job's own key phrases the resume echoes."""

    phrases = build_jd_profile(job_description).get("key_phrases", [])

    if not phrases:
        return None

    hits = sum(1 for p in phrases if term_in_text(resume_text, p))

    return round(hits / len(phrases) * 100, 2)


def calculate_ats_score(resume_text, job_description, extra_skills=None):

    comparison = compare_resume_with_job(
        resume_text, job_description, extra_skills
    )

    keyword_score = comparison["weighted_coverage"]
    sections = check_resume_sections(resume_text)
    phrases = phrase_alignment(resume_text, job_description)

    if keyword_score is None:
        final_score = None
        rating = "Insufficient recognized keywords"
    else:
        if phrases is None:
            final_score = keyword_score * 0.80 + sections["section_score"] * 0.20
        else:
            final_score = (
                keyword_score * 0.70
                + phrases * 0.10
                + sections["section_score"] * 0.20
            )

        final_score = round(final_score, 2)

        if final_score >= 90:
            rating = "Excellent Match"
        elif final_score >= 75:
            rating = "Strong Match"
        elif final_score >= 60:
            rating = "Moderate Match"
        else:
            rating = "Needs Improvement"

    return {
        "ats_score": final_score,
        "rating": rating,
        "keyword_score": keyword_score,
        "phrase_score": phrases,
        "section_score": sections["section_score"],
        "matched_skills": comparison["matched_skills"],
        "missing_skills": comparison["missing_skills"],
        "must_have_missing": comparison["must_have_missing"],
        "found_sections": sections["found_sections"],
        "missing_sections": sections["missing_sections"],
        "total_required": len(comparison["required_skills"]),
        "total_matched": comparison["total_matched"]
    }
