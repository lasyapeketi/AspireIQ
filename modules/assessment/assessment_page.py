# =============================================================================
# assessment_page.py
# -----------------------------------------------------------------------------
# PURPOSE:
#   The main Streamlit UI for the Candidate Assessment Hub.
#   This is the page the user sees and interacts with.
#
# WHAT IT DOES:
#   1. Accepts user inputs (resume PDF, job description, audio file, name)
#   2. Calls each module to process inputs
#   3. Passes results to assessment_engine.py → run_full_assessment()
#   4. Passes AssessmentResult to report_generator.py → generate_report_dict()
#   5. Displays everything in a beautiful, organized Streamlit dashboard
#
# HOW TO RUN:
#   streamlit run assessment_page.py
#
# DEPENDENCIES:
#   pip install streamlit plotly
#   (plus all deps from previous modules: pdfplumber, sklearn, speechbrain, etc.)
# =============================================================================

import os
import sys
import tempfile

import streamlit as st
import plotly.graph_objects as go

# ── PATH SETUP ──────────────────────────────────────────────────────────────
# Allow Python to find sibling modules (resume/, ats/, matcher/, audio/)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODULES_DIR = os.path.join(BASE_DIR, "..", "..")  # up to AspireIQ/modules/
sys.path.insert(0, BASE_DIR)
sys.path.insert(0, MODULES_DIR)

# ── IMPORT YOUR EXISTING MODULES ────────────────────────────────────────────
# These are the modules you built on Days 2–6.
# If your function/class names differ, update the imports below accordingly.

try:
    from resume.resume_analyzer import parse_resume          # Day 2–3
    RESUME_MODULE_AVAILABLE = True
except ImportError:
    RESUME_MODULE_AVAILABLE = False

try:
    from ats.ats_calculator import calculate_ats_score       # Day 4
    ATS_MODULE_AVAILABLE = True
except ImportError:
    ATS_MODULE_AVAILABLE = False

try:
    from matcher.resume_matcher import match_resume_to_job   # Day 5
    MATCHER_MODULE_AVAILABLE = True
except ImportError:
    MATCHER_MODULE_AVAILABLE = False

try:
    from audio.audio_analyzer import analyze_audio           # Day 6
    AUDIO_MODULE_AVAILABLE = True
except ImportError:
    AUDIO_MODULE_AVAILABLE = False

# ── IMPORT THIS MODULE'S OWN ENGINE & REPORT ────────────────────────────────
from assessment_engine import (
    AssessmentResult, ResumeData, ATSData, MatcherData, AudioData,
    run_full_assessment
)
from report_generator import generate_report_dict, generate_markdown_report


# =============================================================================
# STREAMLIT PAGE CONFIG
# =============================================================================

st.set_page_config(
    page_title="AspireIQ – Candidate Assessment Hub",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =============================================================================
# CUSTOM CSS — clean, professional look
# =============================================================================

st.markdown("""
<style>
    /* ── Global font & background ── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    /* ── Top header banner ── */
    .hero-banner {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        padding: 2.5rem 2rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        color: white;
        text-align: center;
    }
    .hero-banner h1 { font-size: 2.4rem; font-weight: 700; margin: 0; letter-spacing: -0.5px; }
    .hero-banner p  { font-size: 1.05rem; opacity: 0.75; margin: 0.5rem 0 0; }

    /* ── Score cards ── */
    .score-card {
        background: white;
        border: 1px solid #e8ecf0;
        border-radius: 12px;
        padding: 1.25rem 1rem;
        text-align: center;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        height: 100%;
    }
    .score-card .label  { font-size: 0.78rem; color: #6b7280; font-weight: 500; text-transform: uppercase; letter-spacing: 0.06em; }
    .score-card .value  { font-size: 2.2rem; font-weight: 700; color: #111827; margin: 0.25rem 0; }
    .score-card .badge  { font-size: 0.85rem; font-weight: 500; }

    /* ── Section headers ── */
    .section-header {
        font-size: 1.1rem;
        font-weight: 600;
        color: #111827;
        border-left: 4px solid #0f3460;
        padding-left: 0.75rem;
        margin: 1.5rem 0 1rem;
    }

    /* ── Skill tags ── */
    .skill-tag {
        display: inline-block;
        background: #eff6ff;
        color: #1d4ed8;
        border: 1px solid #bfdbfe;
        border-radius: 20px;
        padding: 0.25rem 0.75rem;
        font-size: 0.8rem;
        font-weight: 500;
        margin: 0.2rem;
    }
    .skill-tag.missing {
        background: #fff1f2;
        color: #be123c;
        border-color: #fecdd3;
    }
    .skill-tag.matched {
        background: #f0fdf4;
        color: #15803d;
        border-color: #bbf7d0;
    }

    /* ── Recommendation cards ── */
    .rec-card {
        background: #fafafa;
        border: 1px solid #e5e7eb;
        border-radius: 10px;
        padding: 0.9rem 1.1rem;
        margin-bottom: 0.6rem;
        font-size: 0.9rem;
        line-height: 1.55;
    }

    /* ── Overall readiness badge ── */
    .readiness-badge {
        display: inline-block;
        padding: 0.5rem 1.5rem;
        border-radius: 30px;
        font-weight: 700;
        font-size: 1.1rem;
    }
    .readiness-highly  { background: #dcfce7; color: #15803d; }
    .readiness-ready   { background: #fef9c3; color: #a16207; }
    .readiness-needs   { background: #fee2e2; color: #b91c1c; }

    /* ── Dividers ── */
    hr { border: none; border-top: 1px solid #e5e7eb; margin: 1.5rem 0; }

    /* ── Module status pills ── */
    .module-pill {
        display: inline-block;
        background: #e0f2fe;
        color: #0369a1;
        border-radius: 20px;
        padding: 0.2rem 0.7rem;
        font-size: 0.78rem;
        font-weight: 500;
        margin: 0.15rem;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] { background: #f8fafc; }
</style>
""", unsafe_allow_html=True)


# =============================================================================
# HELPER UI COMPONENTS
# =============================================================================

def render_score_card(label: str, value: float, badge: str):
    """Renders a single score card with label, number, and emoji badge."""
    st.markdown(f"""
    <div class="score-card">
        <div class="label">{label}</div>
        <div class="value">{value:.1f}</div>
        <div class="badge">{badge}</div>
    </div>
    """, unsafe_allow_html=True)


def render_skill_tags(skills: list, tag_class: str = ""):
    """Renders a list of skill tags as styled bubbles."""
    if not skills:
        st.caption("None found.")
        return
    tags_html = "".join(
        f'<span class="skill-tag {tag_class}">{s}</span>'
        for s in skills
    )
    st.markdown(tags_html, unsafe_allow_html=True)


def render_gauge_chart(value: float, title: str, color: str = "#0f3460") -> go.Figure:
    """Creates a Plotly gauge/dial chart for a score 0–100."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={"text": title, "font": {"size": 14, "family": "Inter"}},
        number={"suffix": "/100", "font": {"size": 22, "family": "Inter"}},
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "#9ca3af"},
            "bar":  {"color": color, "thickness": 0.3},
            "steps": [
                {"range": [0,  50],  "color": "#fee2e2"},
                {"range": [50, 75],  "color": "#fef9c3"},
                {"range": [75, 100], "color": "#dcfce7"},
            ],
            "threshold": {
                "line":      {"color": color, "width": 3},
                "thickness": 0.85,
                "value":     value,
            },
        },
    ))
    fig.update_layout(
        height=200,
        margin=dict(t=40, b=10, l=20, r=20),
        paper_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter"},
    )
    return fig


# =============================================================================
# MOCK WRAPPERS
# (Remove these once your actual module functions are wired in)
# =============================================================================

def _mock_resume_data(pdf_bytes: bytes) -> ResumeData:
    """Placeholder — replace with: parse_resume(pdf_bytes)"""
    return ResumeData(
        raw_text="Sample resume content...",
        skills=["Python", "Machine Learning", "SQL", "NLP", "TensorFlow", "Git", "REST APIs"],
        education=[{"degree": "B.Tech CSE", "college": "ABC University", "year": "2024"}],
        projects=[
            {"title": "Sentiment Analyzer", "description": "Built an NLP model to classify tweets."},
            {"title": "Resume Parser",       "description": "PDF parser using pdfplumber + spaCy."},
        ],
        experience_years=0.5,
    )


def _mock_ats_data(resume_text: str, job_description: str) -> ATSData:
    """Placeholder — replace with: calculate_ats_score(resume_text, job_description)"""
    import random
    score = random.uniform(55, 85)
    return ATSData(
        score=score,
        matched_keywords=["Python", "Machine Learning", "NLP", "Git"],
        missing_keywords=["Docker", "Kubernetes", "AWS", "FastAPI"],
        total_keywords_checked=20,
    )


def _mock_matcher_data(resume_text: str, job_description: str) -> MatcherData:
    """Placeholder — replace with: match_resume_to_job(resume_text, job_description)"""
    import random
    pct = random.uniform(50, 80)
    return MatcherData(
        match_percentage=pct,
        job_title="ML Engineer",
        top_matching_skills=["Python", "NLP", "TensorFlow"],
        skill_gaps=["Docker", "CI/CD pipelines", "Cloud deployment"],
    )


def _mock_audio_data(audio_path: str) -> AudioData:
    """Placeholder — replace with: analyze_audio(audio_path)"""
    import random
    comm_score = random.uniform(55, 90)
    return AudioData(
        transcript="I have experience building machine learning models and deploying them...",
        communication_score=comm_score,
        interview_score=comm_score * 0.9,
        clarity_score=random.uniform(60, 90),
        confidence_score=random.uniform(55, 85),
        filler_word_count=random.randint(2, 12),
        speaking_pace="Normal",
        feedback=[
            "Good use of technical vocabulary.",
            "Reduce filler words like 'um' and 'uh'.",
            "Maintain a consistent pace throughout the answer.",
        ],
    )


# =============================================================================
# MODULE RUNNER — calls real modules if available, mock otherwise
# =============================================================================

def run_resume_module(pdf_bytes: bytes) -> ResumeData:
    if RESUME_MODULE_AVAILABLE:
        raw = parse_resume(pdf_bytes)
        # Adapt your module's output to ResumeData — adjust field names as needed
        return ResumeData(
            raw_text=raw.get("raw_text", ""),
            skills=raw.get("skills", []),
            education=raw.get("education", []),
            projects=raw.get("projects", []),
            experience_years=raw.get("experience_years", 0.0),
        )
    return _mock_resume_data(pdf_bytes)


def run_ats_module(resume_text: str, job_desc: str) -> ATSData:
    if ATS_MODULE_AVAILABLE:
        raw = calculate_ats_score(resume_text, job_desc)
        return ATSData(
            score=raw.get("score", 0.0),
            matched_keywords=raw.get("matched_keywords", []),
            missing_keywords=raw.get("missing_keywords", []),
            total_keywords_checked=raw.get("total_keywords_checked", 0),
        )
    return _mock_ats_data(resume_text, job_desc)


def run_matcher_module(resume_text: str, job_desc: str) -> MatcherData:
    if MATCHER_MODULE_AVAILABLE:
        raw = match_resume_to_job(resume_text, job_desc)
        return MatcherData(
            match_percentage=raw.get("match_percentage", 0.0),
            job_title=raw.get("job_title", ""),
            top_matching_skills=raw.get("top_matching_skills", []),
            skill_gaps=raw.get("skill_gaps", []),
        )
    return _mock_matcher_data(resume_text, job_desc)


def run_audio_module(audio_file) -> AudioData:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
        tmp.write(audio_file.read())
        tmp_path = tmp.name
    if AUDIO_MODULE_AVAILABLE:
        raw = analyze_audio(tmp_path)
        return AudioData(
            transcript=raw.get("transcript", ""),
            communication_score=raw.get("communication_score", 0.0),
            interview_score=raw.get("interview_score", 0.0),
            clarity_score=raw.get("clarity_score", 0.0),
            confidence_score=raw.get("confidence_score", 0.0),
            filler_word_count=raw.get("filler_word_count", 0),
            speaking_pace=raw.get("speaking_pace", "Normal"),
            feedback=raw.get("feedback", []),
        )
    return _mock_audio_data(tmp_path)


# =============================================================================
# SIDEBAR — INPUTS
# =============================================================================

def render_sidebar():
    """
    All inputs are collected in the sidebar.
    Returns a dict of user inputs.
    """
    with st.sidebar:
        st.markdown("## 🎯 AspireIQ")
        st.markdown("**Candidate Assessment Hub**")
        st.markdown("---")

        candidate_name = st.text_input(
            "👤 Candidate Name",
            placeholder="e.g. Arjun Sharma",
            help="Enter the candidate's full name."
        )

        st.markdown("---")
        st.markdown("### 📄 Step 1 — Resume")
        resume_file = st.file_uploader(
            "Upload Resume (PDF)",
            type=["pdf"],
            help="Upload the candidate's resume as a PDF file."
        )

        st.markdown("### 💼 Step 2 — Job Description")
        job_desc = st.text_area(
            "Paste Job Description",
            height=140,
            placeholder="Paste the full job description here...",
            help="The resume will be matched and scored against this job description."
        )

        st.markdown("### 🎙️ Step 3 — Interview Audio (Optional)")
        audio_file = st.file_uploader(
            "Upload Interview Audio",
            type=["wav", "mp3", "m4a"],
            help="Upload a recording of the mock/actual interview."
        )

        st.markdown("---")

        # Show which modules will be active
        st.markdown("**Modules that will run:**")
        if resume_file:
            st.markdown('<span class="module-pill">✅ Resume Analyzer</span>', unsafe_allow_html=True)
            if job_desc:
                st.markdown('<span class="module-pill">✅ ATS Calculator</span>', unsafe_allow_html=True)
                st.markdown('<span class="module-pill">✅ Resume Matcher</span>', unsafe_allow_html=True)
        if audio_file:
            st.markdown('<span class="module-pill">✅ Audio Analyzer</span>', unsafe_allow_html=True)

        st.markdown("---")
        run_btn = st.button("🚀 Run Assessment", type="primary", use_container_width=True)

    return {
        "candidate_name": candidate_name or "Candidate",
        "resume_file":    resume_file,
        "job_desc":       job_desc,
        "audio_file":     audio_file,
        "run":            run_btn,
    }


# =============================================================================
# MAIN REPORT RENDERER
# =============================================================================

def render_assessment_report(report: dict, result: AssessmentResult):
    """
    Renders the full assessment dashboard given a report dict.
    Called after run_full_assessment() completes.
    """

    summary = report["summary"]
    scores  = report["scores"]
    skills  = report["skills"]

    # ── HERO HEADER ──────────────────────────────────────────────────────────
    st.markdown(f"""
    <div class="hero-banner">
        <h1>📋 Candidate Assessment Report</h1>
        <p><strong>{summary['candidate_name']}</strong> · {summary['assessment_date']}</p>
    </div>
    """, unsafe_allow_html=True)

    # ── READINESS BADGE ───────────────────────────────────────────────────────
    level = summary["readiness_level"]
    css_class = {
        "Highly Ready":      "readiness-highly",
        "Ready":             "readiness-ready",
        "Needs Improvement": "readiness-needs",
    }.get(level, "readiness-needs")

    col_l, col_m, col_r = st.columns([1, 2, 1])
    with col_m:
        st.markdown(f"""
        <div style="text-align:center; margin-bottom: 1rem;">
            <div style="font-size:0.85rem; color:#6b7280; margin-bottom:0.4rem;">
                PLACEMENT READINESS
            </div>
            <span class="readiness-badge {css_class}">
                {summary['readiness_emoji']} {level} — {summary['overall_score']:.1f} / 100
            </span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # ── SCORE CARDS (4 in a row) ──────────────────────────────────────────────
    st.markdown('<div class="section-header">📊 Score Breakdown</div>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_score_card("ATS Score",      scores["ats"]["value"],           scores["ats"]["badge"])
    with c2:
        render_score_card("Job Match",      scores["matcher"]["value"],       scores["matcher"]["badge"])
    with c3:
        render_score_card("Communication",  scores["communication"]["value"], scores["communication"]["badge"])
    with c4:
        render_score_card("Overall Score",  scores["overall"]["value"],       scores["overall"]["badge"])

    st.markdown("<br>", unsafe_allow_html=True)

    # ── GAUGE CHARTS ─────────────────────────────────────────────────────────
    g1, g2, g3, g4 = st.columns(4)
    with g1:
        st.plotly_chart(render_gauge_chart(scores["ats"]["value"],           "ATS Score",     "#3b82f6"), use_container_width=True, key="gauge_ats")
    with g2:
        st.plotly_chart(render_gauge_chart(scores["matcher"]["value"],       "Job Match",     "#8b5cf6"), use_container_width=True, key="gauge_match")
    with g3:
        st.plotly_chart(render_gauge_chart(scores["communication"]["value"], "Communication", "#06b6d4"), use_container_width=True, key="gauge_comm")
    with g4:
        st.plotly_chart(render_gauge_chart(scores["overall"]["value"],       "Overall",       "#0f3460"), use_container_width=True, key="gauge_overall")

    st.markdown("---")

    # ── TWO-COLUMN LAYOUT: Skills | Education & Projects ─────────────────────
    left_col, right_col = st.columns([1, 1], gap="large")

    with left_col:
        # Skills
        st.markdown('<div class="section-header">🛠️ Skills Analysis</div>', unsafe_allow_html=True)

        st.markdown(f"**Extracted from Resume** ({skills['count']} skills)")
        render_skill_tags(skills["extracted"])

        st.markdown("<br>**Matching Job Description**", unsafe_allow_html=True)
        render_skill_tags(skills["matched"], tag_class="matched")

        st.markdown("<br>**Missing / Gap Skills**", unsafe_allow_html=True)
        render_skill_tags(skills["missing"], tag_class="missing")

    with right_col:
        # Education
        if report["education"]:
            st.markdown('<div class="section-header">🎓 Education</div>', unsafe_allow_html=True)
            for edu in report["education"]:
                if isinstance(edu, dict):
                    degree  = edu.get("degree", "Degree")
                    college = edu.get("college", edu.get("institution", ""))
                    year    = edu.get("year", edu.get("graduation_year", ""))
                    st.markdown(f"**{degree}**  \n{college}" + (f" · {year}" if year else ""))
                else:
                    st.markdown(f"- {edu}")

        # Projects
        if report["projects"]:
            st.markdown('<div class="section-header">💼 Projects</div>', unsafe_allow_html=True)
            for proj in report["projects"]:
                if isinstance(proj, dict):
                    with st.expander(proj.get("title", "Project")):
                        st.write(proj.get("description", proj.get("summary", "No description.")))
                else:
                    st.markdown(f"- {proj}")

    st.markdown("---")

    # ── ATS KEYWORD DETAILS ───────────────────────────────────────────────────
    ats = scores["ats"]
    if ats.get("matched_keywords") or ats.get("missing_keywords"):
        st.markdown('<div class="section-header">🔍 ATS Keyword Breakdown</div>', unsafe_allow_html=True)
        ka, kb = st.columns(2)
        with ka:
            st.markdown(f"**✅ Matched Keywords** ({len(ats['matched_keywords'])})")
            render_skill_tags(ats["matched_keywords"], tag_class="matched")
        with kb:
            st.markdown(f"**❌ Missing Keywords** ({len(ats['missing_keywords'])})")
            render_skill_tags(ats["missing_keywords"], tag_class="missing")
        st.markdown("---")

    # ── COMMUNICATION ANALYSIS ────────────────────────────────────────────────
    audio = report["audio_details"]
    if audio.get("transcript"):
        st.markdown('<div class="section-header">🎙️ Interview Communication Analysis</div>', unsafe_allow_html=True)

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Clarity",        f"{audio['clarity_score']:.0f}/100")
        m2.metric("Confidence",     f"{audio['confidence_score']:.0f}/100")
        m3.metric("Filler Words",   audio["filler_words"])
        m4.metric("Speaking Pace",  audio["speaking_pace"])

        if audio.get("feedback"):
            st.markdown("**💬 Feedback:**")
            for fb in audio["feedback"]:
                st.markdown(f"- {fb}")

        if audio.get("transcript"):
            with st.expander("📝 View Interview Transcript"):
                st.write(audio["transcript"])

        st.markdown("---")

    # ── RECOMMENDATIONS ───────────────────────────────────────────────────────
    st.markdown('<div class="section-header">💡 Recommendations</div>', unsafe_allow_html=True)
    for rec in report["recommendations"]:
        st.markdown(f'<div class="rec-card">{rec}</div>', unsafe_allow_html=True)

    st.markdown("---")

    # ── DOWNLOAD REPORT ───────────────────────────────────────────────────────
    md_report = generate_markdown_report(result)
    safe_name = summary["candidate_name"].replace(" ", "_")
    st.download_button(
        label="⬇️ Download Full Report (.md)",
        data=md_report,
        file_name=f"{safe_name}_AspireIQ_Report.md",
        mime="text/markdown",
        use_container_width=True,
    )


# =============================================================================
# MAIN APP ENTRY POINT
# =============================================================================

def main():
    # ── Collect inputs from sidebar ──────────────────────────────────────────
    inputs = render_sidebar()

    # ── Default landing screen (no assessment run yet) ───────────────────────
    if not inputs["run"]:
        st.markdown("""
        <div class="hero-banner">
            <h1>🎯 Candidate Assessment Hub</h1>
            <p>Upload a resume, paste a job description, and optionally add an audio recording
            to get a full placement readiness report.</p>
        </div>
        """, unsafe_allow_html=True)

        col1, col2, col3, col4 = st.columns(4)
        col1.info("📄 **Step 1**\nUpload resume PDF")
        col2.info("💼 **Step 2**\nPaste job description")
        col3.info("🎙️ **Step 3**\nUpload interview audio *(optional)*")
        col4.success("🚀 **Step 4**\nClick 'Run Assessment'")
        return

    # ── Validate minimum inputs ───────────────────────────────────────────────
    if not inputs["resume_file"]:
        st.warning("⚠️ Please upload a resume PDF to run the assessment.")
        return

    if not inputs["job_desc"].strip():
        st.warning("⚠️ Please paste a job description to enable ATS and Matcher scoring.")

    # ── Run all modules with a progress bar ──────────────────────────────────
    progress = st.progress(0, text="Initializing...")

    resume_data  = None
    ats_data     = None
    matcher_data = None
    audio_data   = None

    # Step 1: Resume
    progress.progress(10, text="📄 Analyzing resume...")
    resume_data = run_resume_module(inputs["resume_file"].read())

    # Step 2: ATS
    if inputs["job_desc"].strip():
        progress.progress(35, text="🔍 Calculating ATS score...")
        ats_data = run_ats_module(resume_data.raw_text, inputs["job_desc"])

    # Step 3: Matcher
    if inputs["job_desc"].strip():
        progress.progress(60, text="🔗 Matching resume to job description...")
        matcher_data = run_matcher_module(resume_data.raw_text, inputs["job_desc"])

    # Step 4: Audio
    if inputs["audio_file"]:
        progress.progress(80, text="🎙️ Analyzing interview audio...")
        audio_data = run_audio_module(inputs["audio_file"])

    # Step 5: Aggregate
    progress.progress(95, text="📊 Generating assessment report...")
    result = run_full_assessment(
        candidate_name=inputs["candidate_name"],
        resume_data=resume_data,
        ats_data=ats_data,
        matcher_data=matcher_data,
        audio_data=audio_data,
    )

    progress.progress(100, text="✅ Done!")
    progress.empty()

    # ── Generate and render the report ───────────────────────────────────────
    report = generate_report_dict(result)
    render_assessment_report(report, result)


# =============================================================================
# RUN
# =============================================================================

if __name__ == "__main__":
    main()