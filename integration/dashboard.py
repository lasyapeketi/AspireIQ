"""
dashboard.py
─────────────────────────────────────────────────────────────────────────────
AspireIQ › integration › dashboard.py

Integrated Candidate Assessment Hub.
"""

import streamlit as st
from textwrap import dedent

from integration.candidate_pipeline import run_pipeline
from integration.report_generator import (
    build_text_report,
    build_json_report,
    get_score_summary,
)


# ─────────────────────────────────────────────────────────────────────────────
# Helper Function
# ─────────────────────────────────────────────────────────────────────────────

def render_html(html_code: str) -> None:
    st.markdown(
        dedent(html_code).strip(),
        unsafe_allow_html=True
    )


# ─────────────────────────────────────────────────────────────────────────────
# CSS
# ─────────────────────────────────────────────────────────────────────────────

DASH_CSS = """
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* Page spacing */
.block-container {
    max-width: 1180px;
    padding-top: 2.6rem;
    padding-left: 3rem;
    padding-right: 3rem;
}

/* Main header */
.dash-header {
    background: rgba(30, 41, 59, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 22px;
    padding: 2.6rem 3rem;
    margin-bottom: 2rem;
    color: white;
    box-shadow: 0 18px 45px rgba(0, 0, 0, 0.16);
}

.dash-header h1 {
    font-size: 46px;
    font-weight: 800;
    line-height: 1.15;
    letter-spacing: -1px;
    margin: 0 0 1rem 0;
    color: white;
}

.dash-header p {
    font-size: 17px;
    line-height: 1.6;
    color: #CBD5E1;
    margin: 0;
}

/* Section titles */
.panel-title {
    font-size: 24px;
    font-weight: 800;
    color: white;
    margin-bottom: 1rem;
}

.input-card-title {
    font-size: 17px;
    font-weight: 800;
    color: white;
    margin-bottom: 0.8rem;
}

.input-card-help {
    font-size: 14px;
    color: #94A3B8;
    line-height: 1.6;
}

/* Streamlit bordered containers */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(30, 41, 59, 0.72);
    border-radius: 18px;
    border: 1px solid rgba(148, 163, 184, 0.18);
}

/* File uploader visibility */
div[data-testid="stFileUploader"] section {
    background: #252631 !important;
    border: 1px solid #334155 !important;
    border-radius: 12px !important;
    color: white !important;
}

div[data-testid="stFileUploader"] small,
div[data-testid="stFileUploader"] span,
div[data-testid="stFileUploader"] p {
    color: #CBD5E1 !important;
}

/* Text area */
textarea {
    background: #252631 !important;
    color: white !important;
    border-radius: 12px !important;
    border: 1px solid #334155 !important;
    font-size: 15px !important;
}

/* Text input */
input {
    background: #252631 !important;
    color: white !important;
    border-radius: 12px !important;
    border: 1px solid #334155 !important;
    font-size: 15px !important;
}

/* Selectbox */
div[data-baseweb="select"] > div {
    background: #252631 !important;
    color: white !important;
    border-radius: 12px !important;
    border: 1px solid #334155 !important;
    min-height: 50px !important;
}

div[data-baseweb="select"] span {
    color: white !important;
    font-size: 15px !important;
}

/* Button */
.stButton > button {
    background: linear-gradient(
        135deg,
        #0EA5E9,
        #14B8A6
    ) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    padding: 0.78rem 1.65rem !important;
}

/* Empty result card */
.empty-result-card {
    background: rgba(30, 41, 59, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 20px;
    padding: 3.5rem 2rem;
    text-align: center;
    color: white;
    box-shadow: 0 18px 45px rgba(0, 0, 0, 0.16);
}

.empty-icon {
    font-size: 3rem;
    margin-bottom: 1rem;
}

.empty-title {
    font-size: 24px;
    font-weight: 800;
    color: white;
    margin-bottom: 0.6rem;
}

.empty-text {
    font-size: 15.5px;
    line-height: 1.7;
    color: #CBD5E1;
}

/* Assessment Flow Native Section */
div[data-testid="stVerticalBlockBorderWrapper"] h3 {
    color: white !important;
    font-size: 20px !important;
    font-weight: 800 !important;
}

div[data-testid="stVerticalBlockBorderWrapper"] h4 {
    color: #14B8A6 !important;
    font-size: 24px !important;
    font-weight: 800 !important;
}

div[data-testid="stVerticalBlockBorderWrapper"] p {
    color: #E2E8F0 !important;
    font-size: 15px !important;
}

/* Score cards */
.score-grid {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin-bottom: 22px;
}

.score-box {
    flex: 1;
    min-width: 130px;
    border-radius: 14px;
    padding: 18px 14px;
    text-align: center;
    color: white;
}

.score-v {
    font-size: 2rem;
    font-weight: 800;
}

.score-l {
    font-size: 0.78rem;
    opacity: 0.9;
    margin-top: 4px;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}

/* Gauge */
.gauge-wrap {
    text-align: center;
    padding: 18px 0 10px;
}

.gauge-ring {
    display: inline-flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    width: 185px;
    height: 185px;
    border-radius: 50%;
    border: 14px solid;
    margin: 0 auto 12px;
}

.gauge-num {
    font-size: 3.2rem;
    font-weight: 800;
    line-height: 1;
}

.gauge-unit {
    font-size: 0.8rem;
    opacity: 0.75;
    margin-top: 2px;
}

.gauge-lbl {
    font-size: 1.15rem;
    font-weight: 800;
    margin-top: 8px;
}

/* Progress bar */
.prog-track {
    background: rgba(148, 163, 184, 0.20);
    border-radius: 10px;
    height: 14px;
    overflow: hidden;
    margin: 10px 0 4px;
}

.prog-fill {
    height: 100%;
    border-radius: 10px;
}

/* Result cards */
.r-card {
    background: rgba(30, 41, 59, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 18px;
    padding: 22px 26px;
    margin-bottom: 18px;
    box-shadow: 0 18px 45px rgba(0, 0, 0, 0.12);
}

.r-card-title {
    font-size: 18px;
    font-weight: 800;
    color: white;
    border-bottom: 1px solid rgba(148, 163, 184, 0.22);
    padding-bottom: 10px;
    margin-bottom: 16px;
}

/* Pills */
.pill-row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 8px;
}

.pill-g {
    background: rgba(34, 197, 94, 0.15);
    color: #D1FAE5;
    border: 1px solid rgba(34, 197, 94, 0.38);
    border-radius: 999px;
    padding: 5px 13px;
    font-size: 0.82rem;
    font-weight: 600;
}

.pill-r {
    background: rgba(255, 99, 132, 0.13);
    color: #FFE4E6;
    border: 1px solid rgba(255, 99, 132, 0.35);
    border-radius: 999px;
    padding: 5px 13px;
    font-size: 0.82rem;
    font-weight: 600;
}

.pill-b {
    background: rgba(34, 199, 214, 0.14);
    color: #E0F2FE;
    border: 1px solid rgba(34, 199, 214, 0.35);
    border-radius: 999px;
    padding: 5px 13px;
    font-size: 0.82rem;
    font-weight: 600;
}

/* Sub-score bar */
.sb-row {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
}

.sb-lbl {
    min-width: 150px;
    font-size: 0.88rem;
    font-weight: 700;
    color: #E2E8F0;
}

.sb-track {
    flex: 1;
    background: rgba(148, 163, 184, 0.20);
    border-radius: 8px;
    height: 12px;
    overflow: hidden;
}

.sb-fill {
    height: 100%;
    border-radius: 8px;
}

.sb-num {
    min-width: 36px;
    text-align: right;
    font-size: 0.85rem;
    font-weight: 800;
    color: white;
}

/* Suggestions */
.sug-item {
    background: rgba(30, 41, 59, 0.72);
    color: #CBD5E1;
    border-left: 4px solid #14B8A6;
    border-radius: 0 10px 10px 0;
    padding: 12px 15px;
    margin-bottom: 10px;
    font-size: 0.92rem;
    line-height: 1.6;
}

/* Module badges */
.mod-badge {
    display: inline-block;
    background: rgba(34, 199, 214, 0.14);
    color: #E0F2FE;
    border: 1px solid rgba(34, 199, 214, 0.35);
    border-radius: 999px;
    padding: 5px 12px;
    font-size: 0.78rem;
    font-weight: 700;
    margin: 4px 5px 4px 0;
}

/* Captions */
div[data-testid="stCaptionContainer"] {
    color: #94A3B8 !important;
    font-size: 14px !important;
}

/* Sidebar */
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p {
    font-size: 16px !important;
}

section[data-testid="stSidebar"] h1 {
    font-size: 42px !important;
}

header[data-testid="stHeader"] {
    height: 0px;
}

</style>
"""


# ─────────────────────────────────────────────────────────────────────────────
# COMPONENT RENDERERS
# ─────────────────────────────────────────────────────────────────────────────

def _gauge(score: int, grade: str, emoji: str, color: str) -> None:
    render_html(f"""
    <div class="gauge-wrap">
        <div class="gauge-ring" style="border-color:{color};color:{color};">
            <div class="gauge-num">{score}</div>
            <div class="gauge-unit">/ 100</div>
        </div>
        <div class="gauge-lbl" style="color:{color};">{emoji} {grade}</div>
    </div>

    <div class="prog-track">
        <div class="prog-fill" style="width:{score}%;background:{color};"></div>
    </div>
    """)


def _score_cards(sm: dict) -> None:
    boxes = [
        ("ATS Score", sm["ats"], "#0F172A", "#14B8A6"),
        ("Match Score", sm["match"], "#1E293B", "#0EA5E9"),
        ("Resume", sm["completeness"], "#1E293B", "#14B8A6"),
    ]

    if sm["gap"] < 100:
        boxes.append(("Skill Gap", sm["gap"], "#1E293B", "#7C3AED"))

    if sm["comm"] > 0:
        boxes.append(("Comm Score", sm["comm"], "#1E293B", "#D97706"))

    html = '<div class="score-grid">'

    for label, val, c1, c2 in boxes:
        html += (
            f'<div class="score-box" '
            f'style="background:linear-gradient(135deg,{c1},{c2});">'
            f'<div class="score-v">{val}</div>'
            f'<div class="score-l">{label}</div>'
            f'</div>'
        )

    html += "</div>"

    st.markdown(html, unsafe_allow_html=True)


def _pills(items: list[str], css_class: str, empty_msg: str) -> None:
    if items:
        html = '<div class="pill-row">'

        for item in items:
            html += f'<span class="{css_class}">{item}</span>'

        html += "</div>"
    else:
        html = f'<span style="color:#94A3B8;font-size:.9rem;">{empty_msg}</span>'

    render_html(html)


def _sub_bar(label: str, score: int) -> None:
    color = "#22C55E" if score >= 75 else "#EAB308" if score >= 50 else "#EF4444"

    render_html(f"""
    <div class="sb-row">
        <div class="sb-lbl">{label}</div>
        <div class="sb-track">
            <div class="sb-fill" style="width:{score}%;background:{color};"></div>
        </div>
        <div class="sb-num">{score}</div>
    </div>
    """)


def _section_card_open(title: str) -> None:
    render_html(f"""
    <div class="r-card">
        <div class="r-card-title">{title}</div>
    """)


def _section_card_close() -> None:
    render_html("""
    </div>
    """)


def _suggestions(tips: list[str]) -> None:
    for tip in tips:
        render_html(f"""
        <div class="sug-item">{tip}</div>
        """)


# ─────────────────────────────────────────────────────────────────────────────
# RESULTS RENDERER
# ─────────────────────────────────────────────────────────────────────────────

def _render_results(a: dict) -> None:
    scores = a["scores"]
    score_summary = get_score_summary(a)

    render_html(
        "<b>Modules completed:</b> " +
        "".join(
            f'<span class="mod-badge">{module}</span>'
            for module in a["modules_run"]
        )
    )

    st.caption(f"Generated: {a['timestamp']}  ·  Target Role: {a['target_role']}")
    st.markdown("---")

    col_gauge, col_cards = st.columns([1, 2], gap="large")

    with col_gauge:
        _section_card_open("Overall Score")
        _gauge(
            scores["overall_score"],
            scores["overall_grade"],
            scores["overall_emoji"],
            scores["overall_color"]
        )
        _section_card_close()

    with col_cards:
        _section_card_open("Score Breakdown")
        _score_cards(score_summary)

        _sub_bar("Resume Completeness", scores["resume_completeness"])
        _sub_bar("ATS Score", scores["ats_score"])
        _sub_bar("Match Score", scores["match_score"])

        if a["has_skill_gap"]:
            _sub_bar("Skill Gap Score", scores["skill_gap_score"])

        if a["has_audio"]:
            _sub_bar("Communication", scores["communication_score"])

        _section_card_close()

    st.markdown("---")

    with st.expander("Resume Analysis", expanded=True):
        resume = a["resume"]

        col_a, col_b = st.columns(2)

        with col_a:
            st.metric("Word Count", resume["word_count"])
            st.metric("Skills Found", len(resume["skills"]))

        with col_b:
            st.metric("Education Entries", len(resume["education"]))
            st.metric("Projects Found", len(resume["projects"]))

        st.markdown("**Technical Skills:**")
        _pills(resume["skills"], "pill-b", "No skills detected")

        if resume["education"]:
            st.markdown("**Education:**")
            for item in resume["education"]:
                st.markdown(f"- {item}")

        if resume["projects"]:
            st.markdown("**Projects:**")
            for item in resume["projects"]:
                st.markdown(f"- {item}")

    with st.expander(
        f"ATS Score — {a['ats']['score']}/100  {a['ats']['emoji']} {a['ats']['grade']}",
        expanded=True,
    ):
        ats = a["ats"]

        tab_matched, tab_missing, tab_suggestions = st.tabs([
            f"Matched ({len(ats['matched'])})",
            f"Missing ({len(ats['missing'])})",
            "Suggestions",
        ])

        with tab_matched:
            _pills(ats["matched"], "pill-g", "No matched keywords")

        with tab_missing:
            _pills(ats["missing"], "pill-r", "No missing keywords")

        with tab_suggestions:
            _suggestions(ats["suggestions"])

    with st.expander(
        f"Resume Match — {a['matcher']['percentage']}%  "
        f"{a['matcher']['emoji']} {a['matcher']['category']}",
        expanded=True,
    ):
        matcher = a["matcher"]

        tab_common, tab_resume, tab_jd, tab_suggestions = st.tabs([
            f"Shared ({len(matcher['common_terms'])})",
            f"Resume ({len(matcher['top_resume_terms'])})",
            f"JD ({len(matcher['top_jd_terms'])})",
            "Suggestions",
        ])

        with tab_common:
            _pills(matcher["common_terms"], "pill-g", "No shared keywords")

        with tab_resume:
            _pills(matcher["top_resume_terms"], "pill-b", "No terms found")

        with tab_jd:
            _pills(matcher["top_jd_terms"], "pill-b", "No terms found")

        with tab_suggestions:
            _suggestions(matcher["suggestions"])

    if a["has_skill_gap"] and a["skill_gap"]:
        skill_gap = a["skill_gap"]

        with st.expander(
            f"Skill Gap — {skill_gap['gap_score']}/100  ({skill_gap['target_role']})",
            expanded=False,
        ):
            col_x, col_y = st.columns(2)

            with col_x:
                st.markdown("**Skills You Have:**")
                _pills(skill_gap["matched_skills"], "pill-g", "None matched")

            with col_y:
                st.markdown("**Skills to Learn:**")
                _pills(skill_gap["missing_skills"], "pill-r", "No gaps")

            if skill_gap["recommendations"]:
                st.markdown("**Recommendations:**")
                _suggestions(skill_gap["recommendations"])

    if a["has_audio"] and a["audio"]:
        audio = a["audio"]

        with st.expander(
            f"Communication — {audio['communication_score']}/100  "
            f"{audio['grade_emoji']} {audio['interview_grade']}",
            expanded=False,
        ):
            c1, c2, c3, c4 = st.columns(4)

            c1.metric("Duration", audio["duration_fmt"])
            c2.metric("WPM", f"{audio['wpm']} ({audio['wpm_category']})")
            c3.metric("Filler Words", audio["filler_count"])
            c4.metric("Vocab Richness", f"{audio['vocabulary_richness']}%")

            tab_breakdown, tab_filler, tab_transcript, tab_coaching = st.tabs([
                "Score Breakdown",
                "Filler Words",
                "Transcript",
                "Coaching",
            ])

            with tab_breakdown:
                for dimension, score in audio["score_breakdown"].items():
                    label = dimension.replace("_score", "").replace("_", " ").title()
                    _sub_bar(label, score)

            with tab_filler:
                if audio["filler_details"]:
                    for word, count in audio["filler_details"].items():
                        st.markdown(f"**{word}** — {count} times")
                else:
                    st.success("No significant filler words detected.")

            with tab_transcript:
                st.text_area(
                    "Full Transcript",
                    audio["transcript"],
                    height=200,
                    disabled=True
                )

            with tab_coaching:
                _suggestions(audio["suggestions"])

    if a["has_scoring"] and a["scoring"]:
        placement = a["scoring"]

        with st.expander(
            f"Placement Readiness — {placement['placement_score']}/100  "
            f"{placement['readiness_grade']}",
            expanded=False,
        ):
            if placement["dimension_scores"]:
                for dimension, score in placement["dimension_scores"].items():
                    _sub_bar(dimension, score)

    if a["has_feedback"] and a["feedback"]:
        feedback = a["feedback"]

        with st.expander("Personalised Feedback", expanded=False):
            if feedback["summary"]:
                st.info(feedback["summary"])

            col_s, col_i = st.columns(2)

            with col_s:
                if feedback["strengths"]:
                    st.markdown("**Strengths:**")
                    for item in feedback["strengths"]:
                        st.markdown(f"- {item}")

            with col_i:
                if feedback["improvements"]:
                    st.markdown("**To Improve:**")
                    for item in feedback["improvements"]:
                        st.markdown(f"- {item}")

            if feedback["action_items"]:
                st.markdown("**Action Items:**")
                for index, item in enumerate(feedback["action_items"], 1):
                    st.markdown(f"{index}. {item}")

    st.markdown("---")

    with st.expander("Full Assessment Report", expanded=False):
        st.markdown(build_text_report(a))

    col_text, col_json = st.columns(2)

    with col_text:
        st.download_button(
            "Download Report (.txt)",
            data=build_text_report(a),
            file_name=f"aspireiq_{a['candidate_name'].replace(' ', '_')}_report.txt",
            mime="text/plain",
            use_container_width=True,
        )

    with col_json:
        st.download_button(
            "Download Data (.json)",
            data=build_json_report(a),
            file_name=f"aspireiq_{a['candidate_name'].replace(' ', '_')}_data.json",
            mime="application/json",
            use_container_width=True,
        )


# ─────────────────────────────────────────────────────────────────────────────
# COMMON TARGET ROLES
# ─────────────────────────────────────────────────────────────────────────────

COMMON_ROLES = [
    "Custom (type below)",
    "Data Scientist",
    "Data Analyst",
    "Data Engineer",
    "Machine Learning Engineer",
    "AI Engineer",
    "Software Engineer (Backend)",
    "Software Engineer (Frontend)",
    "Full Stack Developer",
    "DevOps Engineer",
    "Cloud Engineer",
    "Product Manager",
    "Business Analyst",
]


# ─────────────────────────────────────────────────────────────────────────────
# MAIN PAGE FUNCTION
# ─────────────────────────────────────────────────────────────────────────────

def show_dashboard_page() -> None:

    render_html(DASH_CSS)

    from integration.candidate_pipeline import (
        _transcribe_audio,
        _analyze_skill_gap,
        _compute_placement_score,
        _generate_feedback,
    )

    render_html("""
    <div class="dash-header">
        <h1>Candidate Assessment Hub</h1>
        <p>Upload your resume, paste a job description, and generate a complete placement readiness report.</p>
    </div>
    """)

    col_in, col_out = st.columns([1, 2], gap="large")

    with col_in:
        render_html("""
        <div class="panel-title">Inputs</div>
        """)

        with st.container(border=True):
            render_html("""
            <div class="input-card-title">Resume PDF</div>
            <div class="input-card-help">Upload a text-based PDF resume for analysis.</div>
            """)

            uploaded_pdf = st.file_uploader(
                "Upload PDF",
                type=["pdf"],
                help="Text-based PDF only, not a scanned image",
                label_visibility="collapsed",
            )

            if uploaded_pdf:
                st.caption(
                    f"{uploaded_pdf.name} · {len(uploaded_pdf.getvalue()) / 1024:.0f} KB"
                )

        with st.container(border=True):
            render_html("""
            <div class="input-card-title">Job Description</div>
            <div class="input-card-help">Paste the job description you want to compare your resume with.</div>
            """)

            jd_text = st.text_area(
                "Paste JD",
                height=200,
                placeholder="Paste the full job description here...",
                label_visibility="collapsed",
            )

            if jd_text:
                st.caption(f"{len(jd_text.split()):,} words")

        with st.container(border=True):
            render_html("""
            <div class="input-card-title">Target Role</div>
            <div class="input-card-help">Choose your target role or type your own role.</div>
            """)

            role_choice = st.selectbox(
                "Select role",
                COMMON_ROLES,
                label_visibility="collapsed"
            )

            if role_choice == "Custom (type below)":
                target_role = st.text_input(
                    "Type your target role",
                    placeholder="Example: MLOps Engineer",
                    label_visibility="collapsed"
                )
            else:
                target_role = role_choice

        with st.container(border=True):
            render_html("""
            <div class="input-card-title">Interview Audio</div>
            <div class="input-card-help">Optional: upload a short interview answer recording.</div>
            """)

            uploaded_audio = st.file_uploader(
                "Upload audio",
                type=["wav", "mp3", "mp4", "m4a", "flac", "ogg", "webm"],
                help="Upload a recording of your interview answer",
                label_visibility="collapsed",
            )

            if uploaded_audio:
                st.audio(uploaded_audio)
                st.caption(uploaded_audio.name)
            else:
                st.caption("Skip this for a text-only assessment.")

        run_btn = st.button(
            "Analyse Candidate",
            use_container_width=True,
            type="primary",
            disabled=(uploaded_pdf is None or not jd_text.strip()),
        )

        st.markdown("---")

        with st.container(border=True):
            st.markdown("### Assessment Flow")

            flow_col1, flow_col2, flow_col3 = st.columns(3)

            with flow_col1:
                st.markdown("#### 1")
                st.markdown("**Resume Scan**")
                st.caption("Extracts skills, education, projects, and resume details.")

            with flow_col2:
                st.markdown("#### 2")
                st.markdown("**Job Match**")
                st.caption("Compares your resume with the job description.")

            with flow_col3:
                st.markdown("#### 3")
                st.markdown("**Final Report**")
                st.caption("Generates readiness score and improvement suggestions.")

    with col_out:
        render_html("""
        <div class="panel-title">Assessment Results</div>
        """)

        if run_btn:
            st.session_state.pop("assessment", None)

            stages = [
                "Analysing resume...",
                "Calculating ATS score...",
                "Computing match similarity...",
            ]

            if _analyze_skill_gap:
                stages.append("Analysing skill gap...")

            if uploaded_audio and _transcribe_audio:
                stages.append("Transcribing audio...")

            progress = st.progress(0)
            status = st.empty()

            try:
                for index, message in enumerate(stages):
                    status.info(message)
                    progress.progress(
                        int((index + 0.5) / len(stages) * 100)
                    )

                assessment = run_pipeline(
                    uploaded_pdf=uploaded_pdf,
                    jd_text=jd_text,
                    target_role=target_role or "Not specified",
                    uploaded_audio=uploaded_audio,
                )

                progress.progress(100)

                status.success(
                    f"Assessment complete! Overall score: "
                    f"**{assessment['scores']['overall_score']}/100** "
                    f"{assessment['scores']['overall_emoji']} "
                    f"{assessment['scores']['overall_grade']}"
                )

            except (ValueError, RuntimeError) as error:
                progress.empty()
                status.error(error)
                st.stop()

            except Exception as error:
                progress.empty()
                status.error(f"Unexpected error: {error}")
                st.stop()

        assessment = st.session_state.get("assessment")

        if assessment is None:
            render_html("""
            <div class="empty-result-card">
                <div class="empty-icon">📊</div>
                <div class="empty-title">Ready for Assessment</div>
                <div class="empty-text">
                    Upload your resume and paste a job description on the left.
                    <br>
                    Then click <b>Analyse Candidate</b> to generate your report.
                </div>
            </div>
            """)
        else:
            _render_results(assessment)