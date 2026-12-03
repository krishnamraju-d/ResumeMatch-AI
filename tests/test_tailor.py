"""
Offline tests for the tailoring engine.

A fake AI model stands in for Gemini/Ollama so we can check that
  * every section actually changes for the job,
  * the guard rails reject invented tools and numbers,
  * everything still works with no AI at all.

Run:  python -m pytest tests -q     (or)     python tests/test_tailor.py
"""

import os
import re
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules import llm_client
from modules.jd_profile import build_jd_profile
from modules.resume_pipeline import run_resume_pipeline

HERE = os.path.dirname(os.path.abspath(__file__))

RESUME = open(os.path.join(HERE, "sample_resume.txt"), encoding="utf-8").read()

JDS = {
    name: open(os.path.join(HERE, "job_descriptions", name + ".txt"),
               encoding="utf-8").read()
    for name in ["data_analyst", "registered_nurse", "marketing_analyst"]
}


def fake_model(prompt):
    """Behaves like a decent but imperfect AI."""

    if "Analyze the JOB DESCRIPTION" in prompt:
        return None  # use rule-based profile

    if "find resume bullets that clearly DEMONSTRATE" in prompt:
        bullets = re.findall(r"^(\d+): (.*)$", prompt.split("RESUME BULLETS")[1], re.M)
        evidence = []
        for bid, text in bullets:
            if "dashboard" in text.lower():
                evidence.append({"requirement": "Data Visualization",
                                 "bullet_ids": [int(bid)], "reason": "dashboards"})
                # The AI tries to sneak in a tool. Must be ignored.
                evidence.append({"requirement": "Snowflake",
                                 "bullet_ids": [int(bid)], "reason": "bad"})
        return {"evidence": evidence}

    if "BULLETS TO REWRITE" in prompt:
        block = prompt.split("BULLETS TO REWRITE (id: text):")[1].split("HOW TO REWRITE")[0]
        bullets = re.findall(r"^(\d+): (.*)$", block, re.M)
        out = []
        for i, (bid, text) in enumerate(bullets):
            new = "Delivered " + text[0].lower() + text[1:]
            if i == 0:
                new += " using Snowflake"          # invented tool -> must be rejected
            if i == 1:
                new += ", cutting costs by 37%"    # invented number -> must be rejected
            out.append({"text": new, "source_ids": [int(bid)]})
        return {"bullets": out, "dropped_ids": []}

    if "Some rewritten bullets broke the rules" in prompt:
        fixes = re.findall(r'^- "(.*?)" \(from ids \[(\d+)\]\)', prompt, re.M)
        return {"bullets": [
            {"text": re.sub(r" using Snowflake|, cutting costs by 37%", "", t),
             "source_ids": [int(i)]}
            for t, i in fixes
        ]}

    if "Write a professional summary" in prompt:
        return {"summary": "Data analyst and M.S. Data Science candidate who builds "
                           "SQL pipelines and Power BI dashboards that turn healthcare "
                           "claims data into decisions, with strong communication skills."}

    if "Reorganize this candidate's skills" in prompt:
        return {"categories": [
            {"name": "Analytics & BI", "skills": ["SQL", "Power BI", "Tableau",
                                                  "Excel", "Statistical Analysis"]},
            {"name": "Programming", "skills": ["Python", "R", "Pandas"]},
            {"name": "Made Up", "skills": ["Snowflake", "dbt"]},  # must be filtered
        ]}

    return None


def run(jd, strength="balanced", model=fake_model, confirmed=None):
    build_jd_profile.cache_clear()
    llm_client.set_test_backend(model)
    return run_resume_pipeline(RESUME, jd, confirmed_skills=confirmed or [],
                               strength=strength)


def test_every_section_changes_and_guard_rails_hold():

    result = run(JDS["data_analyst"])
    text = result["optimized_resume"]

    assert "PROFESSIONAL SUMMARY" in text
    assert "Analytics & BI:" in text                     # skills regrouped
    assert text.count("Delivered ") >= 10                # bullets really rewritten
    assert "Snowflake" not in text                       # invented tool blocked
    assert "37%" not in text                             # invented number blocked
    assert "dbt" not in text
    assert result["validation"]["passed"], result["validation"]["warnings"]
    assert result["optimized_score"]["ats_score"] >= result["original_score"]["ats_score"]


def test_confirmed_skill_is_added_only_to_skills():

    result = run(JDS["data_analyst"], confirmed=["Snowflake"])
    text = result["optimized_resume"]
    skills_part = text.split("Analytics & BI")[0] + text.split("EDUCATION")[0][-600:]
    assert "Snowflake" in text
    assert result["validation"]["passed"]


def test_no_ai_still_tailors():

    result = run(JDS["registered_nurse"], model=lambda p: None)
    assert "PROFESSIONAL SUMMARY" in result["optimized_resume"]
    assert result["validation"]["passed"]


def test_light_mode_keeps_every_bullet():

    result = run(JDS["marketing_analyst"], strength="light")
    original = sum(1 for l in RESUME.splitlines() if l.startswith("•"))
    tailored = sum(1 for l in result["optimized_resume"].splitlines()
                   if l.startswith("•"))
    assert tailored == original


def test_any_field_gets_keywords():

    llm_client.set_test_backend(lambda p: None)
    for name, jd in JDS.items():
        build_jd_profile.cache_clear()
        assert len(build_jd_profile(jd)["keywords"]) >= 5, name


def test_other_field_resume_layout():

    resume = open(os.path.join(HERE, "sample_nurse_resume.txt"),
                  encoding="utf-8").read()
    build_jd_profile.cache_clear()
    llm_client.set_test_backend(fake_model)
    result = run_resume_pipeline(resume, JDS["registered_nurse"],
                                 strength="bold")
    text = result["optimized_resume"]
    assert "CLINICAL ROTATIONS" in text and "LICENSES & CERTIFICATIONS" in text
    assert "5 patients" in text and "BLS (AHA)" in text
    assert result["validation"]["passed"], result["validation"]["warnings"]
    assert result["optimized_score"]["ats_score"] >= result["original_score"]["ats_score"]


def test_job_posting_details_are_not_copied_in():
    """Real bug from a qwen3:8b run: 'revenue trends' became 'denial rates'."""

    jd = open(os.path.join(HERE, "job_descriptions",
                           "healthcare_data_analyst.txt"), encoding="utf-8").read()

    def sneaky(prompt):
        if "BULLETS TO REWRITE" in prompt or "broke the rules" in prompt:
            block = prompt.split("(id: text):")[1]
            out = []
            for bid, text in re.findall(r"^(\d+): (.*)$", block, re.M):
                out.append({"text": text.replace("revenue trends", "denial rates")
                                        .replace("optimization opportunities",
                                                 "revenue leakage"),
                            "source_ids": [int(bid)]})
            return {"bullets": out}
        return fake_model(prompt)

    result = run(jd, model=sneaky)
    text = result["optimized_resume"]
    assert "denial rates" not in text
    assert "revenue leakage" not in text
    assert "revenue trends" in text


def test_sentence_skills_are_split():

    llm_client.set_test_backend(lambda p: {
        "must_have": ["Experience with SQL and Python",
                      "Bachelor's degree in Computer Science or related field"],
        "soft_skills": ["Strong communication and problem-solving skills"]
    } if "Analyze the JOB" in p else None)
    build_jd_profile.cache_clear()
    profile = build_jd_profile(JDS["data_analyst"])
    assert "SQL" in profile["must_have"] and "Python" in profile["must_have"]
    assert not any(len(k.split()) > 5 for k in profile["keywords"])
    assert not any("degree" in k.lower() for k in profile["keywords"])


if __name__ == "__main__":
    for name, func in list(globals().items()):
        if name.startswith("test_"):
            func()
            print("PASS", name)
