import re

from modules.keyword_extractor import (
    extract_keywords,
    flatten_keywords,
    term_in_text
)


def get_skills(text, vocabulary=()):

    found = set(flatten_keywords(extract_keywords(text)))
    found |= {term for term in vocabulary if term_in_text(text, term)}
    return found


def extract_numbers(text):

    return {
        number.replace(",", "")
        for number in re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?", text)
    }


def has_certifications(text):

    return bool(
        re.search(r"(?im)^\s*(?:licen[sc]es?\s*(?:&|and)\s*)?certifications?\s*:?\s*$", text)
    )


def validate_resume(original_resume, optimized_resume, confirmed_skills=None,
                    job_description=None, inferred_skills=None):
    """
    Checks the whole tailored resume against the original.

    confirmed_skills: skills the user said they have (allowed).
    inferred_skills:  general skills the engine linked to specific bullets
                      (allowed, but listed for review).
    """

    vocabulary = []

    if job_description:
        from modules.jd_profile import build_jd_profile
        vocabulary = build_jd_profile(job_description)["keywords"]

    confirmed = set(confirmed_skills or [])
    inferred = set(inferred_skills or [])

    original_skills = get_skills(original_resume, vocabulary)
    optimized_skills = get_skills(optimized_resume, vocabulary)

    allowed = {s.casefold() for s in original_skills | confirmed | inferred}

    unsupported_skills = sorted(
        s for s in optimized_skills if s.casefold() not in allowed
    )

    inferred_used = sorted(
        s for s in optimized_skills
        if s in inferred and s not in original_skills
    )

    unsupported_numbers = sorted(
        extract_numbers(optimized_resume) - extract_numbers(original_resume)
    )

    certification_warning = (
        has_certifications(optimized_resume)
        and not has_certifications(original_resume)
    )

    warnings = []

    if unsupported_skills:
        warnings.append(
            "Unsupported skills detected: " + ", ".join(unsupported_skills)
        )

    if unsupported_numbers:
        warnings.append(
            "Unsupported numerical claims: " + ", ".join(unsupported_numbers)
        )

    if certification_warning:
        warnings.append("A new certification section was added.")

    if not optimized_resume.strip():
        warnings.append("The optimized resume is empty.")

    return {
        "passed": not warnings,
        "unsupported_skills": unsupported_skills,
        "unsupported_numbers": unsupported_numbers,
        "certification_warning": certification_warning,
        "confirmed_skills": sorted(confirmed),
        "inferred_skills_used": inferred_used,
        "warnings": warnings
    }
