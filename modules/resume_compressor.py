
import re

from modules.jd_profile import build_jd_profile
from modules.keyword_extractor import term_in_text
from modules.resume_model import is_section_heading, section_kind

from modules.resume_generator import (
    generate_pdf,
    get_pdf_page_count,
    generate_best_fit_pdf
)


BULLET_PREFIXES = ("•", "- ", "* ")

def calculate_relevance(
    text,
    job_description
):

    weights = build_jd_profile(job_description)["weights"]

    score = sum(
        weight * 3
        for term, weight in weights.items()
        if term_in_text(text, term)
    )

    # Give priority to measurable achievements.
    if re.search(r"\d", text):

        score += 5

    return score


def find_removable_bullets(
    resume_text,
    job_description
):

    lines = resume_text.splitlines()

    groups = []

    current_group = []

    current_section = ""

    for index, line in enumerate(lines):

        stripped = line.strip()

        if not stripped:
            continue

        if is_section_heading(stripped):

            if current_group:

                groups.append(current_group)

                current_group = []

            current_section = (
                stripped.rstrip(":").upper()
            )

            continue

        if stripped.startswith(BULLET_PREFIXES):

            if section_kind(current_section) in {
                "experience",
                "projects"
            }:

                current_group.append({
                    "index": index,
                    "text": stripped,
                    "section": current_section,
                    "score": calculate_relevance(
                        stripped,
                        job_description
                    )
                })

        else:

            if current_group:

                groups.append(current_group)

                current_group = []

    if current_group:

        groups.append(current_group)

    candidates = []

    for group in groups:

        # Preserve at least two bullets per group.
        minimum_bullets = 2

        if len(group) <= minimum_bullets:

            continue

        ranked = sorted(
            group,
            key=lambda item: item["score"]
        )

        removable_count = (
            len(group) - minimum_bullets
        )

        for item in ranked[:removable_count]:

            # Protect measurable achievements.
            if re.search(r"\d", item["text"]):

                continue

            candidates.append(item)

    return sorted(
        candidates,
        key=lambda item: item["score"]
    )


def compress_resume(
    resume_text,
    job_description,
    target_pages=1,
    template_name="Compact"
):

    if not resume_text.strip():

        raise ValueError("Resume cannot be empty.")

    if target_pages < 1:

        raise ValueError(
            "Target pages must be at least one."
        )

    lines = resume_text.splitlines()

    removed_bullets = []

    removed_indices = set()

    def render(text):

        if template_name == "Automatic Best Fit":

            return generate_best_fit_pdf(
                text,
                target_pages
            )

        pdf_data = generate_pdf(
            text,
            template_name
        )

        pages = get_pdf_page_count(pdf_data)

        return {
            "pdf_data": pdf_data,
            "template": template_name,
            "pages": pages,
            "target_met": pages <= target_pages
        }

    result = render(resume_text)

    original_pages = result["pages"]

    if result["target_met"]:

        return {
            "resume_text": resume_text,
            "original_pages": original_pages,
            "final_pages": original_pages,
            "removed_bullets": [],
            "template": result["template"],
            "target_met": True
        }

    candidates = find_removable_bullets(
        resume_text,
        job_description
    )

    updated_resume = resume_text

    for candidate in candidates:

        removed_indices.add(
            candidate["index"]
        )

        removed_bullets.append(
            candidate["text"]
        )

        updated_resume = "\n".join(
            line
            for index, line in enumerate(lines)
            if index not in removed_indices
        )

        result = render(updated_resume)

        if result["target_met"]:

            break

    return {
        "resume_text": updated_resume,
        "original_pages": original_pages,
        "final_pages": result["pages"],
        "removed_bullets": removed_bullets,
        "template": result["template"],
        "target_met": result["target_met"]
    }
