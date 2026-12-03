
import streamlit as st
import hashlib
import difflib

from modules.resume_parser import extract_resume
from modules.job_analyzer import analyze_job_description
from modules.ats_scorer import calculate_ats_score
from modules.resume_pipeline import run_resume_pipeline
from modules.fact_validator import validate_resume
from modules.llm_client import (
    describe_provider,
    get_provider,
    test_connection
)
from modules.tailor import STRENGTHS
from modules.resume_compressor import compress_resume

from modules.skill_verifier import (
    analyze_skill_gaps,
    build_skill_report
)

from modules.resume_generator import (
    generate_pdf,
    generate_docx,
    get_pdf_page_count,
    generate_best_fit_pdf
)

from modules.resume_storage import (
    save_master_resume,
    load_master_resume,
    delete_master_resume
)

from modules.optimization_config import (
    TARGET_ATS_SCORE,
    TARGET_KEYWORD_COVERAGE,
    MINIMUM_ATS_SCORE
)


# =========================================
# PAGE CONFIGURATION
# =========================================

st.set_page_config(
    page_title="ResumeMatch AI",
    page_icon="📄",
    layout="wide"
)

st.title("📄 ResumeMatch AI")

st.subheader(
    "Intelligent Resume Optimization Engine"
)

st.caption(
    "Rebuilds your resume for each job description - "
    "summary, bullets, projects and skills - for any field, "
    "without inventing anything."
)


# =========================================
# SESSION STATE
# =========================================

def clear_results():

    for key in [
        "analysis",
        "optimization",
        "edited_resume",
        "review_approved",
        "compression_result"
    ]:

        st.session_state.pop(key, None)


def reset_approval():

    st.session_state["review_approved"] = False

    st.session_state.pop(
        "compression_result",
        None
    )


def reset_compression():

    st.session_state.pop(
        "compression_result",
        None
    )


def apply_shortened_resume():

    result = st.session_state.get(
        "compression_result"
    )

    if result:

        st.session_state["edited_resume"] = (
            result["resume_text"]
        )

        reset_approval()


def restore_optimized_resume():

    optimization = st.session_state.get(
        "optimization"
    )

    if optimization:

        st.session_state["edited_resume"] = (
            optimization["optimized_resume"]
        )

        reset_approval()


def remove_saved_resume():

    delete_master_resume()

    st.session_state["upload_version"] = (
        st.session_state.get(
            "upload_version", 0
        ) + 1
    )

    clear_results()


# =========================================
# SIDEBAR
# =========================================

with st.sidebar:

    st.title("ResumeMatch AI")

    st.caption("Version 5.1")

    st.header("AI Configuration")

    st.write(describe_provider())

    if st.button("Test AI connection"):

        if test_connection():
            st.success("AI is reachable.")
        else:
            st.error(
                "AI not reachable. The app will still "
                "work, but only with rule-based tailoring. "
                "Check AI_PROVIDER / GEMINI_API_KEY in .env, "
                "or start Ollama."
            )

    if get_provider() == "ollama":
        st.caption(
            "Tip: small local models give weak rewrites. "
            "Set AI_PROVIDER=gemini in .env for much "
            "better results."
        )

    st.divider()

    st.header("Optimization Targets")

    st.metric(
        "Target ATS Score",
        f"{TARGET_ATS_SCORE:.0f}%"
    )

    st.metric(
        "Keyword Coverage Target",
        f"{TARGET_KEYWORD_COVERAGE:.0f}%"
    )

    st.metric(
        "Minimum ATS Goal",
        f"{MINIMUM_ATS_SCORE:.0f}%"
    )

    st.divider()

    st.header("Application Features")

    features = [
        "Works for any field or industry",
        "Job profile: title, must-haves, key phrases",
        "Evidence matching (your bullets -> requirements)",
        "New summary written for each job",
        "Every bullet rewritten for the role",
        "Projects ranked by relevance",
        "Skills regrouped in the job's wording",
        "Fact checks on every rewritten line",
        "Change log: what changed and why",
        "Professional Templates",
        "One-Page Optimization",
        "PDF and Word Export"
    ]

    for feature in features:

        st.write(f"✅ {feature}")

    st.caption(
        "Never confirm a skill you do not possess."
    )


# =========================================
# MASTER RESUME
# =========================================

try:

    master_resume = load_master_resume()

except Exception as error:

    master_resume = None

    st.error(
        f"Master resume loading failed: {error}"
    )


resume_text = None

col1, col2 = st.columns(2)


with col1:

    st.header("Master Resume")

    if master_resume:

        st.success(
            "Saved master resume available"
        )

        st.write(
            master_resume["file_name"]
        )

        st.caption(
            f"Last updated: "
            f"{master_resume['updated_at']}"
        )

        with st.expander("View Master Resume"):

            st.text(
                master_resume["resume_text"]
            )

        st.button(
            "Delete Saved Resume",
            on_click=remove_saved_resume
        )

    resume = st.file_uploader(
        "Upload or replace your master resume",
        type=["pdf", "docx"],
        key=(
            "resume_upload_"
            + str(
                st.session_state.get(
                    "upload_version", 0
                )
            )
        )
    )

    if resume is not None:

        try:

            resume_text = extract_resume(resume)

            st.success(
                f"Uploaded: {resume.name}"
            )

            if st.button(
                "Save as Master Resume"
            ):

                save_master_resume(
                    resume_text,
                    resume.name
                )

                st.rerun()

        except Exception as error:

            resume_text = None

            st.error(str(error))

    elif master_resume:

        resume_text = master_resume[
            "resume_text"
        ]

    else:

        st.info(
            "Upload your original resume."
        )

    st.caption(
        "Saved resume data is unencrypted. "
        "OneDrive folders may synchronize "
        "this information to the cloud."
    )


with col2:

    st.header("Job Description")

    job_description = st.text_area(
        "Paste the complete job description",
        height=280
    )


# =========================================
# INPUT CHANGE DETECTION
# =========================================

signature = hashlib.sha256(
    repr(
        (resume_text, job_description)
    ).encode("utf-8")
).hexdigest()


if st.session_state.get(
    "input_signature"
) != signature:

    clear_results()

    st.session_state[
        "confirmed_skills"
    ] = []

    st.session_state[
        "input_signature"
    ] = signature


# =========================================
# ANALYSIS AND SKILL VERIFICATION
# =========================================

confirmed_skills = []

if resume_text and job_description.strip():

    gaps = analyze_skill_gaps(
        resume_text,
        job_description
    )

    st.divider()

    st.header(
        "Intelligent Keyword Gap Resolution"
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Required Keywords",
        gaps["total_required"]
    )

    c2.metric(
        "Matched Keywords",
        gaps["total_matched"]
    )

    c3.metric(
        "Missing Keywords",
        gaps["total_missing"]
    )

    c4.metric(
        "Keyword Coverage",
        f"{gaps['coverage']}%"
        if gaps["coverage"] is not None
        else "N/A"
    )

    if gaps["coverage"] is not None:

        st.progress(
            gaps["coverage"] / 100
        )

    if gaps["missing_skills"]:

        st.subheader(
            "Verify Your Additional Skills"
        )

        st.warning(
            "Select only skills you genuinely "
            "possess. Do not select skills "
            "only to increase your ATS score."
        )

        if gaps["missing_must_have"]:

            st.write(
                "**Required by the job but not on your "
                "resume:** "
                + ", ".join(gaps["missing_must_have"])
            )

        if gaps["semantic_suggestions"]:

            with st.expander(
                "Your resume may already show some of these"
            ):

                for item in gaps["semantic_suggestions"]:

                    st.markdown(f"**{item['skill']}**")

                    for line in item["evidence"]:
                        st.caption(line)

        confirmed_skills = st.multiselect(
            "Which missing skills do you possess?",
            options=gaps["missing_skills"],
            key="confirmed_skills"
        )

    else:

        st.success(
            "No missing recognized keywords."
        )

    confirmation_signature = hashlib.sha256(
        repr(
            (signature, sorted(confirmed_skills))
        ).encode("utf-8")
    ).hexdigest()

    if st.session_state.get(
        "confirmation_signature"
    ) != confirmation_signature:

        clear_results()

        st.session_state[
            "confirmation_signature"
        ] = confirmation_signature

    potential = analyze_skill_gaps(
        resume_text,
        job_description,
        confirmed_skills
    )

    p1, p2, p3 = st.columns(3)

    p1.metric(
        "Potential Matches",
        f"{potential['total_matched']}/"
        f"{potential['total_required']}"
    )

    p2.metric(
        "Potential Coverage",
        f"{potential['coverage']}%"
        if potential["coverage"] is not None
        else "N/A"
    )

    p3.metric(
        "Remaining Gaps",
        potential["total_missing"]
    )

    if potential["target_met"]:

        st.success(
            "100% potential keyword coverage "
            "with confirmed skills."
        )

    else:

        st.info(
            "Remaining requirements will not be "
            "added without supporting information."
        )

    with st.expander(
        "View Existing Skill Evidence"
    ):

        report = build_skill_report(
            resume_text,
            job_description
        )

        for item in report:

            st.markdown(
                f"**{item['skill']}**"
            )

            if item["evidence"]:

                for evidence in item["evidence"]:

                    st.write(evidence)

            else:

                st.caption(
                    "No explicit evidence detected."
                )


# =========================================
# ANALYZE AND OPTIMIZE BUTTONS
# =========================================

st.divider()

strength_labels = {
    "light": "Light polish - same bullets, sharper wording "
             "and the job's terms",
    "balanced": "Balanced rewrite (recommended) - every bullet "
                "rewritten and re-ordered for the job",
    "bold": "Full re-targeting - reframe everything toward "
            "the role, trim what doesn't help (career changes)"
}

strength = st.radio(
    "How much should the resume change?",
    options=list(strength_labels),
    format_func=lambda key: strength_labels[key],
    index=1,
    key="tailoring_strength"
)

button1, button2 = st.columns(2)


with button1:

    analyze_button = st.button(
        "Analyze Resume",
        use_container_width=True
    )


with button2:

    optimize_button = st.button(
        "Automatically Optimize Resume",
        type="primary",
        use_container_width=True
    )


if analyze_button or optimize_button:

    if not resume_text:

        st.error(
            "Please upload or save your resume."
        )

    elif not job_description.strip():

        st.error(
            "Please enter a job description."
        )

    else:

        clear_results()

        try:

            job_analysis = analyze_job_description(
                job_description
            )

            ats_result = calculate_ats_score(
                resume_text,
                job_description
            )

            st.session_state["analysis"] = {
                "resume_text": resume_text,
                "job_analysis": job_analysis,
                "ats_result": ats_result
            }

            if optimize_button:

                progress_bar = st.progress(
                    0.0,
                    text="Starting..."
                )

                def show_progress(message, fraction):

                    progress_bar.progress(
                        min(1.0, max(0.0, fraction)),
                        text=message
                    )

                optimization = run_resume_pipeline(
                    resume_text,
                    job_description,
                    confirmed_skills=confirmed_skills,
                    strength=strength,
                    progress=show_progress
                )

                progress_bar.empty()

                st.session_state[
                    "optimization"
                ] = optimization

                if optimization["success"]:

                    st.success(
                        "Resume optimization completed."
                    )

                else:

                    st.warning(
                        "Review optimization warnings."
                    )

            else:

                st.success(
                    "Resume analysis completed."
                )

        except Exception as error:

            st.error(
                f"Operation failed: {error}"
            )


# =========================================
# ATS DASHBOARD
# =========================================

if "analysis" in st.session_state:

    analysis = st.session_state[
        "analysis"
    ]

    result = analysis["ats_result"]

    st.header(
        "Resume Compatibility Dashboard"
    )

    c1, c2, c3, c4 = st.columns(4)

    score = result["ats_score"]

    keyword_score = result[
        "keyword_score"
    ]

    c1.metric(
        "Original ATS Score",
        f"{score}%"
        if score is not None
        else "N/A"
    )

    c2.metric(
        "Keyword Match",
        f"{keyword_score}%"
        if keyword_score is not None
        else "N/A"
    )

    c3.metric(
        "Matched Skills",
        result["total_matched"]
    )

    c4.metric(
        "Missing Skills",
        len(result["missing_skills"])
    )

    if score is not None:

        st.progress(
            max(
                0.0,
                min(1.0, score / 100)
            )
        )

    st.info(
        f"Resume Rating: {result['rating']}"
    )

    st.caption(
        "Estimated compatibility score, "
        "not an actual employer ATS result."
    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "Skills Analysis",
        "Resume Corrections",
        "Job Requirements",
        "Original Resume"
    ])

    with tab1:

        left, right = st.columns(2)

        with left:

            st.subheader("Matched Skills")

            for skill in result[
                "matched_skills"
            ]:

                st.success(skill)

        with right:

            st.subheader("Missing Skills")

            for skill in result[
                "missing_skills"
            ]:

                st.warning(skill)

    with tab2:

        st.subheader("Resume Sections")

        for section in result[
            "found_sections"
        ]:

            st.success(
                f"Found: {section}"
            )

        for section in result[
            "missing_sections"
        ]:

            st.warning(
                f"Review: {section}"
            )

    with tab3:

        job = analysis["job_analysis"]

        j1, j2, j3 = st.columns(3)
        j1.metric("Job Title", job["job_title"])
        j2.metric("Industry", job["industry"])
        j3.metric("Level", job["seniority"])

        st.caption(f"Analysis method: {job['source']}")

        for category, skills in job[
            "categorized_skills"
        ].items():

            st.markdown(
                f"**{category}**"
            )

            if category == "Main Responsibilities":
                for item in skills:
                    st.write("- " + item)
            else:
                st.write(
                    ", ".join(skills)
                )

        st.subheader(
            "Experience Requirements"
        )

        st.write(
            job["experience"]
            or "Not detected"
        )

        st.subheader(
            "Education Requirements"
        )

        st.write(
            job["education"]
            or "Not detected"
        )

    with tab4:

        st.text_area(
            "Extracted Resume",
            value=analysis["resume_text"],
            height=500,
            disabled=True
        )


# =========================================
# OPTIMIZATION RESULTS
# =========================================

if "optimization" in st.session_state:

    optimization = st.session_state[
        "optimization"
    ]

    original_resume = optimization[
        "original_resume"
    ]

    optimized_resume = optimization[
        "optimized_resume"
    ]

    verified_skills = optimization.get(
        "confirmed_skills",
        []
    )

    st.divider()

    st.header(
        "AI Resume Optimization Results"
    )

    if "edited_resume" not in st.session_state:

        st.session_state[
            "edited_resume"
        ] = optimized_resume

    c1, c2 = st.columns(2)

    with c1:

        st.subheader("Original Resume")

        st.text_area(
            "Original content",
            value=original_resume,
            height=600,
            disabled=True
        )

    with c2:

        st.subheader("Optimized Resume")

        st.text_area(
            "Review and edit generated resume",
            key="edited_resume",
            height=600,
            on_change=reset_approval
        )

        st.button(
            "Restore AI Optimized Resume",
            on_click=restore_optimized_resume
        )

    edited_resume = st.session_state[
        "edited_resume"
    ]


    # =====================================
    # FINAL SCORE CALCULATION
    # =====================================

    updated_score = calculate_ats_score(
        edited_resume,
        job_description
    )

    final_gaps = analyze_skill_gaps(
        edited_resume,
        job_description,
        verified_skills
    )

    before = optimization[
        "original_score"
    ]["ats_score"]

    after = updated_score[
        "ats_score"
    ]

    improvement = (
        round(after - before, 2)
        if before is not None
        and after is not None
        else None
    )

    validation = validate_resume(
        original_resume,
        edited_resume,
        verified_skills,
        job_description=job_description,
        inferred_skills=optimization.get(
            "inferred_skills", []
        )
    )

    st.header(
        "Final Optimization Results"
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Original ATS",
        f"{before}%"
        if before is not None
        else "N/A"
    )

    c2.metric(
        "Final ATS",
        f"{after}%"
        if after is not None
        else "N/A"
    )

    c3.metric(
        "Improvement",
        f"{improvement:+.2f} points"
        if improvement is not None
        else "N/A"
    )

    c4.metric(
        "Validation Warnings",
        len(validation["warnings"])
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Final Keyword Matches",
        f"{final_gaps['total_matched']}/"
        f"{final_gaps['total_required']}"
    )

    c2.metric(
        "Keyword Coverage",
        f"{final_gaps['coverage']}%"
        if final_gaps["coverage"] is not None
        else "N/A"
    )

    c3.metric(
        "Remaining Missing Keywords",
        final_gaps["total_missing"]
    )

    if final_gaps["coverage"] is not None:

        st.progress(
            final_gaps["coverage"] / 100
        )

    if (
        final_gaps["target_met"]
        and validation["passed"]
    ):

        st.success(
            "100% recognized keyword coverage achieved."
        )

    elif (
        after is not None
        and after >= MINIMUM_ATS_SCORE
        and validation["passed"]
    ):

        st.success(
            "Minimum ATS score target achieved."
        )

    else:

        st.info(
            "Additional verified qualifications "
            "may be needed to reach your target."
        )

    st.caption(
        "Keyword coverage is not a guarantee "
        "of job eligibility or employer ATS success."
    )

    if final_gaps["missing_skills"]:

        with st.expander(
            "Remaining Missing Keywords"
        ):

            for skill in final_gaps[
                "missing_skills"
            ]:

                st.warning(skill)

    with st.expander(
        "Optimization Attempt History"
    ):

        st.dataframe(
            optimization["history"],
            use_container_width=True
        )

    changes = optimization.get("changes", [])

    st.subheader("What Changed and Why")

    if changes:

        counts = {}

        for change in changes:
            counts[change["type"]] = counts.get(
                change["type"], 0
            ) + 1

        st.write(
            " · ".join(
                f"{count} {kind}"
                for kind, count in counts.items()
            )
        )

        with st.expander(
            "See every change", expanded=True
        ):

            for change in changes:

                st.markdown(
                    f"**{change['section']}** - "
                    f"_{change['type']}_ - "
                    f"{change['note']}"
                )

                if change["before"] and change["after"]:

                    b, a = st.columns(2)
                    b.caption("Before")
                    b.write(change["before"])
                    a.caption("After")
                    a.write(change["after"])

                elif change["before"]:

                    st.caption(change["before"])

                st.divider()

    else:

        st.info(
            "No changes were made. Check the AI "
            "connection in the sidebar."
        )

    if optimization.get("inferred_skills"):

        st.warning(
            "These job requirements were matched to "
            "specific bullets of yours and may now be "
            "named in the text. Make sure you agree: "
            + ", ".join(optimization["inferred_skills"])
        )

    with st.expander(
        "View Complete Resume Changes"
    ):

        changes = difflib.unified_diff(
            original_resume.splitlines(),
            edited_resume.splitlines(),
            fromfile="Original Resume",
            tofile="Optimized Resume",
            lineterm=""
        )

        st.code(
            "\n".join(changes),
            language="diff"
        )


    # =====================================
    # FACT VALIDATION
    # =====================================

    st.header("Fact Validation")

    if verified_skills:

        st.write(
            "User-confirmed skills: "
            + ", ".join(verified_skills)
        )

    if validation["passed"]:

        st.success(
            "No unsupported information detected "
            "by the current validation checks."
        )

    else:

        for warning in validation[
            "warnings"
        ]:

            st.error(warning)

    st.caption(
        "Automated validation cannot verify "
        "every factual claim. Human review "
        "is required."
    )


    # =====================================
    # RESUME FORMATTING
    # =====================================

    st.divider()

    st.header("Resume Formatting")

    c1, c2 = st.columns(2)

    with c1:

        template_name = st.selectbox(
            "Choose Resume Template",
            [
                "Automatic Best Fit",
                "Professional",
                "Compact",
                "Classic"
            ],
            key="selected_template",
            on_change=reset_compression
        )

    with c2:

        page_preference = st.selectbox(
            "Preferred Maximum Resume Length",
            [
                "One Page",
                "Two Pages",
                "Automatic"
            ],
            key="selected_page_length",
            on_change=reset_compression
        )

    target_pages = {
        "One Page": 1,
        "Two Pages": 2,
        "Automatic": None
    }[page_preference]


    # =====================================
    # INTELLIGENT RESUME SHORTENING
    # =====================================

    st.subheader(
        "Intelligent Resume Shortening"
    )

    st.caption(
        "Reduce lower-priority content "
        "without changing the master resume."
    )

    if target_pages is not None:

        if st.button(
            "Optimize Resume Length",
            use_container_width=True,
            disabled=not edited_resume.strip()
        ):

            try:

                compression = compress_resume(
                    edited_resume,
                    job_description,
                    target_pages=target_pages,
                    template_name=template_name
                )

                st.session_state[
                    "compression_result"
                ] = compression

            except Exception as error:

                st.error(str(error))

    if "compression_result" in st.session_state:

        compression = st.session_state[
            "compression_result"
        ]

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Original Pages",
            compression["original_pages"]
        )

        c2.metric(
            "Final Pages",
            compression["final_pages"]
        )

        c3.metric(
            "Removed Bullets",
            len(
                compression["removed_bullets"]
            )
        )

        if compression["target_met"]:

            st.success(
                "Selected PDF page limit achieved."
            )

        else:

            st.warning(
                "Selected page limit could "
                "not be reached."
            )

        shortened_resume = compression[
            "resume_text"
        ]

        shortened_score = calculate_ats_score(
            shortened_resume,
            job_description
        )["ats_score"]

        shortened_gaps = analyze_skill_gaps(
            shortened_resume,
            job_description
        )

        shortened_validation = validate_resume(
            original_resume,
            shortened_resume,
            verified_skills
        )

        st.metric(
            "Shortened Resume ATS Score",
            f"{shortened_score}%"
            if shortened_score is not None
            else "N/A"
        )

        st.metric(
            "Shortened Keyword Matches",
            f"{shortened_gaps['total_matched']}/"
            f"{shortened_gaps['total_required']}"
        )

        lost_keywords = sorted(
            set(final_gaps["matched_skills"])
            - set(shortened_gaps["matched_skills"])
        )

        if lost_keywords:

            st.warning(
                "Shortening removed these matches: "
                + ", ".join(lost_keywords)
            )

        with st.expander(
            "Removed Resume Content"
        ):

            for bullet in compression[
                "removed_bullets"
            ]:

                st.write(bullet)

            if not compression["removed_bullets"]:

                st.write(
                    "No content was removed."
                )

        with st.expander(
            "Shortened Resume Preview"
        ):

            st.text_area(
                "Preview",
                value=shortened_resume,
                height=400,
                disabled=True
            )

        st.button(
            "Apply Shortened Resume",
            on_click=apply_shortened_resume,
            disabled=(
                not shortened_validation["passed"]
                or shortened_resume == edited_resume
            )
        )


    # =====================================
    # HUMAN APPROVAL
    # =====================================

    st.divider()

    st.header("Download Optimized Resume")

    approved = st.checkbox(
        "I have reviewed the resume and "
        "confirmed all information is accurate.",
        key="review_approved"
    )

    can_download = (
        approved
        and validation["passed"]
        and bool(edited_resume.strip())
    )


    # =====================================
    # DOCUMENT GENERATION
    # =====================================

    if can_download:

        try:

            if (
                template_name == "Automatic Best Fit"
                and target_pages is not None
            ):

                fit = generate_best_fit_pdf(
                    edited_resume,
                    target_pages
                )

                pdf_data = fit["pdf_data"]

                selected_template = fit[
                    "template"
                ]

                page_count = fit["pages"]

            else:

                selected_template = (
                    "Professional"
                    if template_name
                    == "Automatic Best Fit"
                    else template_name
                )

                pdf_data = generate_pdf(
                    edited_resume,
                    selected_template
                )

                page_count = get_pdf_page_count(
                    pdf_data
                )

            docx_data = generate_docx(
                edited_resume,
                selected_template
            )

            m1, m2 = st.columns(2)

            m1.metric(
                "PDF Pages",
                page_count
            )

            m2.metric(
                "Selected Template",
                selected_template
            )

            if (
                target_pages is not None
                and page_count > target_pages
            ):

                st.warning(
                    "Resume exceeds the preferred "
                    "page limit. Consider shortening "
                    "or selecting Compact."
                )

            else:

                st.success(
                    "Your resume is ready to download."
                )

            d1, d2, d3 = st.columns(3)

            with d1:

                st.download_button(
                    "Download PDF",
                    data=pdf_data,
                    file_name="optimized_resume.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

            with d2:

                st.download_button(
                    "Download Word",
                    data=docx_data,
                    file_name="optimized_resume.docx",
                    mime=(
                        "application/vnd.openxmlformats-"
                        "officedocument.wordprocessingml.document"
                    ),
                    use_container_width=True
                )

            with d3:

                st.download_button(
                    "Download Text",
                    data=edited_resume,
                    file_name="optimized_resume.txt",
                    mime="text/plain",
                    use_container_width=True
                )

            st.caption(
                "Word pagination may differ "
                "from PDF pagination."
            )

        except Exception as error:

            st.error(
                f"Document generation failed: {error}"
            )

    else:

        st.info(
            "Review and approve your resume "
            "before downloading."
        )


# =========================================
# FOOTER
# =========================================

st.divider()

st.caption(
    f"ResumeMatch AI v5.1 | {describe_provider()} | "
    "Python | Streamlit"
)