from modules.tailor import tailor_resume
from modules.fact_validator import validate_resume
from modules.ats_scorer import calculate_ats_score
from modules.skill_verifier import analyze_skill_gaps
from modules.optimization_config import TARGET_ATS_SCORE


def run_resume_pipeline(original_resume, job_description, max_attempts=None,
                        confirmed_skills=None, strength="balanced",
                        progress=None):

    if not original_resume.strip():
        raise ValueError("Resume cannot be empty.")

    if not job_description.strip():
        raise ValueError("Job description cannot be empty.")

    original_score = calculate_ats_score(original_resume, job_description)

    result = tailor_resume(
        original_resume,
        job_description,
        confirmed_skills=confirmed_skills,
        strength=strength,
        progress=progress
    )

    tailored = result["resume_text"]
    confirmed = result["confirmed_skills"]

    validation = validate_resume(
        original_resume,
        tailored,
        confirmed,
        job_description=job_description,
        inferred_skills=result["inferred_terms"]
    )

    optimized_score = calculate_ats_score(tailored, job_description)
    gaps = analyze_skill_gaps(tailored, job_description, confirmed)

    before = original_score["ats_score"]
    after = optimized_score["ats_score"]

    improvement = (
        round(after - before, 2)
        if before is not None and after is not None else None
    )

    changes = result["changes"]

    history = [{
        "attempt": 1,
        "strength": strength,
        "ats_score": after,
        "matched_skills": gaps["total_matched"],
        "missing_skills": gaps["total_missing"],
        "keyword_coverage": gaps["coverage"],
        "bullets_rewritten": sum(c["type"] in {"rewritten", "merged"} for c in changes),
        "bullets_removed": sum(c["type"] == "removed" for c in changes),
        "rewrites_rejected": sum(c["type"].startswith("kept") for c in changes),
        "passed": validation["passed"],
        "warnings": validation["warnings"]
    }]

    return {
        "original_resume": original_resume,
        "optimized_resume": tailored,
        "original_score": original_score,
        "optimized_score": optimized_score,
        "score_improvement": improvement,
        "validation": validation,
        "attempts": 1,
        "history": history,
        "success": validation["passed"],
        "requires_human_review": True,
        "confirmed_skills": confirmed,
        "inferred_skills": result["inferred_terms"],
        "evidence": result["evidence"],
        "changes": changes,
        "jd_profile": result["profile"],
        "summary_source": result["summary_source"],
        "strength": strength,
        "skill_gap_analysis": gaps,
        "matched_keywords": gaps["total_matched"],
        "total_keywords": gaps["total_required"],
        "missing_keywords": gaps["missing_skills"],
        "keyword_coverage": gaps["coverage"],
        "target_met": (
            gaps["target_met"] and after is not None and after >= TARGET_ATS_SCORE
        )
    }
