"""
resume_page.py
─────────────────────────────────────────────
AspireIQ › modules › resume › resume_page.py

RESPONSIBILITY:
  • Build the Streamlit UI for the Resume Analyzer module
  • Let the user upload a PDF resume
  • Call pdf_loader  → get raw resume text
  • Call skill_extractor → get skills / education / projects
  • Display everything in a clean, professional layout

HOW IT CONNECTS:
  main.py
    └── imports show_resume_page() from this file
          │
          ├── calls pdf_loader.load_pdf()       ← pdf_loader.py
          └── calls skill_extractor.extract_skills()  ← skill_extractor.py

RUN STANDALONE (for testing this module alone):
  streamlit run modules/resume/resume_page.py
"""

import streamlit as st

# Relative imports work when called from main.py.
# When running standalone, Python needs the project root on sys.path.
try:
    from modules.resume.pdf_loader import load_pdf
    from modules.resume.skill_extractor import extract_skills
except ModuleNotFoundError:
    # Fallback for standalone execution
    import sys, os
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
    from modules.resume.pdf_loader import load_pdf
    from modules.resume.skill_extractor import extract_skills


# ─────────────────────────────────────────────────────────────────────────────
# CUSTOM CSS  – injected once so the page looks polished
# ─────────────────────────────────────────────────────────────────────────────
CUSTOM_CSS = """
<style>
/* ── Page-level typography ──────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Sora:wght@600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* ── Main header ────────────────────────────────────────────── */
.aspire-header {
    background: linear-gradient(135deg, #1e3a5f 0%, #2d6a9f 50%, #1a8cff 100%);
    border-radius: 16px;
    padding: 36px 40px;
    margin-bottom: 28px;
    color: white;
    text-align: center;
    box-shadow: 0 8px 32px rgba(26, 140, 255, 0.25);
}
.aspire-header h1 {
    font-family: 'Sora', sans-serif;
    font-size: 2.4rem;
    font-weight: 700;
    letter-spacing: -0.5px;
    margin: 0 0 6px 0;
}
.aspire-header p {
    font-size: 1.05rem;
    opacity: 0.88;
    margin: 0;
}

/* ── Upload zone ─────────────────────────────────────────────── */
.upload-zone {
    border: 2px dashed #2d6a9f;
    border-radius: 14px;
    padding: 28px;
    text-align: center;
    background: #f0f7ff;
    margin-bottom: 20px;
}

/* ── Section cards ───────────────────────────────────────────── */
.section-card {
    background: #ffffff;
    border: 1px solid #e2eaf3;
    border-radius: 14px;
    padding: 24px 28px;
    margin-bottom: 20px;
    box-shadow: 0 2px 12px rgba(0,0,0,0.05);
}
.section-title {
    font-family: 'Sora', sans-serif;
    font-size: 1.1rem;
    font-weight: 700;
    color: #1e3a5f;
    margin-bottom: 14px;
    display: flex;
    align-items: center;
    gap: 8px;
    border-bottom: 2px solid #e8f0fb;
    padding-bottom: 10px;
}

/* ── Skill pills ─────────────────────────────────────────────── */
.skill-pill-container {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 4px;
}
.skill-pill {
    background: linear-gradient(135deg, #e8f4ff, #d0e8ff);
    color: #1a4f8a;
    border: 1px solid #a8cfee;
    border-radius: 20px;
    padding: 5px 14px;
    font-size: 0.82rem;
    font-weight: 600;
    letter-spacing: 0.2px;
    display: inline-block;
}

/* ── Info items ──────────────────────────────────────────────── */
.info-item {
    background: #f8fbff;
    border-left: 4px solid #2d6a9f;
    border-radius: 0 8px 8px 0;
    padding: 10px 16px;
    margin-bottom: 8px;
    font-size: 0.92rem;
    color: #2c3e50;
    line-height: 1.5;
}

/* ── Metric boxes ────────────────────────────────────────────── */
.metric-row {
    display: flex;
    gap: 14px;
    margin-bottom: 20px;
}
.metric-box {
    flex: 1;
    background: linear-gradient(135deg, #1e3a5f, #2d6a9f);
    border-radius: 12px;
    padding: 18px;
    text-align: center;
    color: white;
}
.metric-box .metric-value {
    font-family: 'Sora', sans-serif;
    font-size: 2rem;
    font-weight: 700;
}
.metric-box .metric-label {
    font-size: 0.78rem;
    opacity: 0.85;
    margin-top: 2px;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}

/* ── Resume text area ────────────────────────────────────────── */
.resume-text-box {
    background: #f5f9ff;
    border: 1px solid #d0dff0;
    border-radius: 10px;
    padding: 18px;
    font-size: 0.82rem;
    font-family: 'Courier New', monospace;
    color: #3a4a5c;
    max-height: 340px;
    overflow-y: auto;
    white-space: pre-wrap;
    line-height: 1.6;
}

/* ── Status badges ───────────────────────────────────────────── */
.badge-success {
    background: #d4edda; color: #155724;
    border-radius: 6px; padding: 4px 10px;
    font-size: 0.78rem; font-weight: 600;
}
.badge-warning {
    background: #fff3cd; color: #856404;
    border-radius: 6px; padding: 4px 10px;
    font-size: 0.78rem; font-weight: 600;
}
</style>
"""


# ─────────────────────────────────────────────────────────────────────────────
# COMPONENT HELPERS  – small functions that render individual UI sections
# ─────────────────────────────────────────────────────────────────────────────

def _render_skills_section(skills: list[str]) -> None:
    """Render the Skills section as coloured pill badges."""
    st.markdown(
        '<div class="section-card">'
        '<div class="section-title">🛠️ Technical Skills</div>',
        unsafe_allow_html=True,
    )

    if skills:
        pills_html = '<div class="skill-pill-container">' + "".join(
            f'<span class="skill-pill">{skill}</span>' for skill in skills
        ) + "</div>"
        st.markdown(pills_html, unsafe_allow_html=True)
    else:
        st.markdown(
            '<span class="badge-warning">⚠️ No technical skills detected. '
            "Try a resume with a dedicated 'Skills' section.</span>",
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)


def _render_education_section(education: list[str]) -> None:
    """Render education details as styled list items."""
    st.markdown(
        '<div class="section-card">'
        '<div class="section-title">🎓 Education</div>',
        unsafe_allow_html=True,
    )

    if education:
        for item in education:
            st.markdown(
                f'<div class="info-item">📘 {item}</div>',
                unsafe_allow_html=True,
            )
    else:
        st.markdown(
            '<span class="badge-warning">⚠️ No education details detected. '
            "Ensure your resume has an 'Education' section.</span>",
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)


def _render_projects_section(projects: list[str]) -> None:
    """Render project titles as styled list items."""
    st.markdown(
        '<div class="section-card">'
        '<div class="section-title">🚀 Projects</div>',
        unsafe_allow_html=True,
    )

    if projects:
        for i, project in enumerate(projects, start=1):
            st.markdown(
                f'<div class="info-item">📌 <strong>Project {i}:</strong> {project}</div>',
                unsafe_allow_html=True,
            )
    else:
        st.markdown(
            '<span class="badge-warning">⚠️ No projects detected. '
            "Add a 'Projects' section to your resume.</span>",
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)


def _render_metrics(skills: list, education: list, projects: list) -> None:
    """Show a quick summary row of counts."""
    st.markdown(
        f"""
        <div class="metric-row">
          <div class="metric-box">
            <div class="metric-value">{len(skills)}</div>
            <div class="metric-label">Skills Found</div>
          </div>
          <div class="metric-box">
            <div class="metric-value">{len(education)}</div>
            <div class="metric-label">Education Entries</div>
          </div>
          <div class="metric-box">
            <div class="metric-value">{len(projects)}</div>
            <div class="metric-label">Projects Found</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────────────────────────────────────
# MAIN PAGE FUNCTION  – called by main.py
# ─────────────────────────────────────────────────────────────────────────────

def show_resume_page() -> None:
    """
    Entry point for the Resume Analyzer page.
    Call this from main.py to render the full UI.
    """

    # Inject custom styles
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    # ── Page Header ───────────────────────────────────────────────────────────
    st.markdown(
        """
        <div class="aspire-header">
          <h1>📄 Resume Analyzer</h1>
          <p>Upload your PDF resume — AspireIQ will extract your skills,
             education, and projects instantly.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── File Upload ───────────────────────────────────────────────────────────
    st.markdown(
        '<div class="upload-zone">'
        "<strong>📁 Drag and drop your PDF resume here, or click Browse files</strong>"
        "</div>",
        unsafe_allow_html=True,
    )

    uploaded_file = st.file_uploader(
        label="Upload your resume (PDF only)",
        type=["pdf"],
        help="Only PDF format is supported. Maximum recommended size: 10 MB.",
        label_visibility="collapsed",   # hides the label – our custom div above serves as label
    )

    # ── Processing Pipeline ───────────────────────────────────────────────────
    if uploaded_file is not None:

        st.markdown("---")

        # Show a spinner while processing – good UX for slower machines
        with st.spinner("🔍 Reading your resume… please wait"):
            try:
                # STEP 1: Extract raw text from the PDF
                raw_text = load_pdf(uploaded_file)

                if not raw_text.strip():
                    st.error(
                        "⚠️ Could not extract any text from this PDF.\n\n"
                        "This usually happens with scanned / image-based PDFs. "
                        "Please use a text-based PDF (e.g. exported from Word or Google Docs)."
                    )
                    return

                # STEP 2: NLP analysis
                analysis = extract_skills(raw_text)
                skills    = analysis["skills"]
                education = analysis["education"]
                projects  = analysis["projects"]

                # ── INTEGRATION: Save to session_state ──────────────────
                # The ATS Calculator and Resume Matcher pages read these values.
                # Saving here means the user only uploads once — all
                # modules share the same extracted data automatically.
                st.session_state["resume_skills"] = skills
                st.session_state["resume_text"]   = raw_text
                st.session_state["resume_name"]   = uploaded_file.name
                # Clear previous results when a new resume is uploaded
                if "ats_result" in st.session_state:
                    del st.session_state["ats_result"]
                if "matcher_result" in st.session_state:
                    del st.session_state["matcher_result"]

            except ValueError as ve:
                st.error(f"❌ File Error: {ve}")
                return
            except OSError as oe:
                st.error(f"❌ NLP Model Error: {oe}")
                return
            except Exception as exc:
                st.error(f"❌ Unexpected error: {exc}")
                return

        # ── Success banner ──────────────────────────────────────────────────
        st.success(
            f"✅ Resume analysed successfully!  "
            f"Found **{len(skills)} skills**, "
            f"**{len(education)} education entries**, and "
            f"**{len(projects)} projects**."
        )

        # ── Summary metrics ─────────────────────────────────────────────────
        _render_metrics(skills, education, projects)

        # ── Two-column layout: extracted info (left) | raw text (right) ─────
        col_left, col_right = st.columns([3, 2], gap="large")

        with col_left:
            _render_skills_section(skills)
            _render_education_section(education)
            _render_projects_section(projects)

        with col_right:
            st.markdown(
                '<div class="section-card">'
                '<div class="section-title">📝 Extracted Resume Text</div>',
                unsafe_allow_html=True,
            )
            # Show a scrollable preview of the raw text
            preview_text = raw_text[:3000] + ("…" if len(raw_text) > 3000 else "")
            st.markdown(
                f'<div class="resume-text-box">{preview_text}</div>',
                unsafe_allow_html=True,
            )
            st.caption(f"Showing first 3 000 characters · Total: {len(raw_text):,} chars")
            st.markdown("</div>", unsafe_allow_html=True)

            # Download button for the extracted JSON
            import json
            json_data = json.dumps(
                {"skills": skills, "education": education, "projects": projects},
                indent=2,
            )
            st.download_button(
                label="⬇️ Download Analysis (JSON)",
                data=json_data,
                file_name="aspireiq_resume_analysis.json",
                mime="application/json",
            )

    else:
        # ── Empty-state guidance ────────────────────────────────────────────
        st.markdown(
            """
            <div class="section-card" style="text-align:center; padding: 40px;">
              <div style="font-size: 3rem; margin-bottom: 12px;">📋</div>
              <div style="font-family:'Sora',sans-serif; font-size:1.15rem;
                          font-weight:700; color:#1e3a5f; margin-bottom: 8px;">
                No Resume Uploaded Yet
              </div>
              <div style="color:#5a7a9a; font-size:0.92rem; line-height:1.6;">
                Upload your PDF resume above to get started.<br>
                AspireIQ will extract your <strong>technical skills</strong>,
                <strong>education background</strong>, and
                <strong>project experience</strong> automatically.
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Quick tips for beginners
        with st.expander("💡 Tips for best results"):
            st.markdown(
                """
                - Use a **text-based PDF** (e.g. exported from Word, Google Docs, or Overleaf).
                  Scanned image PDFs cannot be read.
                - Add clear **section headings** like *Skills*, *Education*, and *Projects*
                  so the extractor can find each section reliably.
                - List your skills in a comma-separated or bullet-point format.
                - Make sure your resume is **not password-protected**.
                """
            )


# ─────────────────────────────────────────────────────────────────────────────
# STANDALONE ENTRY POINT
# Allows: streamlit run modules/resume/resume_page.py
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    st.set_page_config(
        page_title="AspireIQ – Resume Analyzer",
        page_icon="📄",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    show_resume_page()