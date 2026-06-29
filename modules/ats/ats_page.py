"""
ats_page.py
─────────────────────────────────────────────
AspireIQ › modules › ats › ats_page.py

RESPONSIBILITY:
  • Build the Streamlit UI for the ATS Score Calculator module
  • Read resume skills from st.session_state (saved by resume_page.py)
  • Accept job description text from the user
  • Call ats_calculator.calculate_ats_score()
  • Display: ATS score gauge, matched keywords, missing keywords, suggestions

HOW IT CONNECTS:
  main.py
    └── calls show_ats_page()
                  │
                  ├── reads  st.session_state["resume_skills"]   ← set by resume_page.py
                  ├── reads  st.session_state["resume_text"]     ← set by resume_page.py
                  └── calls  ats_calculator.calculate_ats_score()
                                    └── calls keyword_matcher functions

INTEGRATION NOTE:
  resume_page.py must save data to st.session_state so this page can read it.
  The updated resume_page.py (shown in main.py section) does exactly that.

RUN STANDALONE (for testing this module alone):
  streamlit run modules/ats/ats_page.py
"""

import streamlit as st

try:
    from modules.ats.ats_calculator import calculate_ats_score
except ModuleNotFoundError:
    import sys, os
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
    from modules.ats.ats_calculator import calculate_ats_score


# ─────────────────────────────────────────────────────────────────────────────
# CUSTOM CSS  – consistent with the Resume Analyzer visual design
# ─────────────────────────────────────────────────────────────────────────────
ATS_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Sora:wght@600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* ── Page header ─────────────────────────────────────────────── */
.ats-header {
    background: linear-gradient(135deg, #0d2b4e 0%, #1a5276 50%, #117a8b 100%);
    border-radius: 16px;
    padding: 36px 40px;
    margin-bottom: 28px;
    color: white;
    text-align: center;
    box-shadow: 0 8px 32px rgba(17, 122, 139, 0.30);
}
.ats-header h1 { font-family:'Sora',sans-serif; font-size:2.4rem;
                  font-weight:700; letter-spacing:-0.5px; margin:0 0 6px 0; }
.ats-header p  { font-size:1.05rem; opacity:0.88; margin:0; }

/* ── Section cards ───────────────────────────────────────────── */
.ats-card {
    background: #ffffff;
    border: 1px solid #e2eaf3;
    border-radius: 14px;
    padding: 24px 28px;
    margin-bottom: 20px;
    box-shadow: 0 2px 12px rgba(0,0,0,0.05);
}
.card-title {
    font-family: 'Sora', sans-serif;
    font-size: 1.05rem; font-weight: 700; color: #0d2b4e;
    border-bottom: 2px solid #e8f0fb; padding-bottom: 10px; margin-bottom: 16px;
}

/* ── Score gauge ─────────────────────────────────────────────── */
.score-wrapper {
    text-align: center;
    padding: 20px 0 10px 0;
}
.score-circle {
    display: inline-flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    width: 170px; height: 170px;
    border-radius: 50%;
    border: 10px solid;
    margin: 0 auto 12px auto;
}
.score-number {
    font-family: 'Sora', sans-serif;
    font-size: 3rem; font-weight: 700; line-height: 1;
}
.score-label {
    font-size: 0.78rem; letter-spacing: 1px; text-transform: uppercase;
    opacity: 0.75; margin-top: 4px;
}
.score-grade {
    font-family: 'Sora', sans-serif;
    font-size: 1.2rem; font-weight: 700; margin-top: 6px;
}

/* ── Keyword pills ───────────────────────────────────────────── */
.pill-row { display:flex; flex-wrap:wrap; gap:8px; margin-top:4px; }

.pill-matched {
    background: linear-gradient(135deg, #d4efdf, #a9dfbf);
    color: #1a6b3a; border: 1px solid #82c8a0;
    border-radius: 20px; padding: 5px 14px;
    font-size: 0.82rem; font-weight: 600; display: inline-block;
}
.pill-missing {
    background: linear-gradient(135deg, #fde8e8, #fbbcbc);
    color: #8b1a1a; border: 1px solid #f08080;
    border-radius: 20px; padding: 5px 14px;
    font-size: 0.82rem; font-weight: 600; display: inline-block;
}
.pill-jd {
    background: linear-gradient(135deg, #e8f0ff, #ccd9ff);
    color: #1a2f8a; border: 1px solid #99b3ff;
    border-radius: 20px; padding: 5px 14px;
    font-size: 0.82rem; font-weight: 600; display: inline-block;
}

/* ── Suggestion items ────────────────────────────────────────── */
.suggestion-item {
    background: #f8fbff;
    border-left: 4px solid #117a8b;
    border-radius: 0 8px 8px 0;
    padding: 12px 16px;
    margin-bottom: 10px;
    font-size: 0.91rem;
    color: #2c3e50;
    line-height: 1.6;
}

/* ── Stats row ───────────────────────────────────────────────── */
.stats-row { display:flex; gap:14px; margin-bottom:20px; }
.stat-box {
    flex: 1; border-radius: 12px; padding: 18px;
    text-align: center; color: white;
}
.stat-value { font-family:'Sora',sans-serif; font-size:2rem; font-weight:700; }
.stat-label { font-size:0.75rem; opacity:0.85; margin-top:2px;
               letter-spacing:0.5px; text-transform:uppercase; }

/* ── Progress bar custom ─────────────────────────────────────── */
.progress-wrapper { margin: 10px 0 4px 0; }
.progress-track {
    background: #e8eef5; border-radius: 10px; height: 14px; overflow: hidden;
}
.progress-fill {
    height: 100%; border-radius: 10px;
    transition: width 0.6s ease;
}

/* ── Info banner ──────────────────────────────────────────────── */
.info-banner {
    background: #eaf4fb; border: 1px solid #aed6f1;
    border-radius: 10px; padding: 14px 18px;
    color: #1a4f6e; font-size: 0.88rem; line-height: 1.6;
    margin-bottom: 16px;
}
</style>
"""


# ─────────────────────────────────────────────────────────────────────────────
# COMPONENT RENDERERS
# ─────────────────────────────────────────────────────────────────────────────

def _render_score_gauge(score: int, grade: str, color: str, emoji: str) -> None:
    """Render the circular ATS score display."""
    text_color = color
    st.markdown(
        f"""
        <div class="score-wrapper">
          <div class="score-circle" style="border-color:{color}; color:{text_color};">
            <div class="score-number">{score}</div>
            <div class="score-label">out of 100</div>
          </div>
          <div class="score-grade" style="color:{color};">{emoji} {grade}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Progress bar underneath the circle
    st.markdown(
        f"""
        <div class="progress-wrapper">
          <div class="progress-track">
            <div class="progress-fill"
                 style="width:{score}%; background:{color};"></div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_stats_row(
    total_jd: int,
    matched: int,
    missing: int,
) -> None:
    """Render the 3-box stats summary."""
    st.markdown(
        f"""
        <div class="stats-row">
          <div class="stat-box" style="background:linear-gradient(135deg,#0d2b4e,#1a5276);">
            <div class="stat-value">{total_jd}</div>
            <div class="stat-label">JD Keywords</div>
          </div>
          <div class="stat-box" style="background:linear-gradient(135deg,#145a32,#1e8449);">
            <div class="stat-value">{matched}</div>
            <div class="stat-label">Matched ✅</div>
          </div>
          <div class="stat-box" style="background:linear-gradient(135deg,#7b241c,#c0392b);">
            <div class="stat-value">{missing}</div>
            <div class="stat-label">Missing ❌</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_pill_section(
    title: str,
    pills: list[str],
    pill_class: str,
    empty_msg: str,
) -> None:
    """Render a titled section of coloured keyword pills."""
    st.markdown(
        f'<div class="ats-card"><div class="card-title">{title}</div>',
        unsafe_allow_html=True,
    )
    if pills:
        html = '<div class="pill-row">' + "".join(
            f'<span class="{pill_class}">{p}</span>' for p in pills
        ) + "</div>"
        st.markdown(html, unsafe_allow_html=True)
    else:
        st.markdown(
            f'<div style="color:#7f8c8d; font-size:0.9rem;">{empty_msg}</div>',
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)


def _render_suggestions(suggestions: list[str]) -> None:
    """Render improvement suggestions as styled items."""
    st.markdown(
        '<div class="ats-card"><div class="card-title">💡 Improvement Suggestions</div>',
        unsafe_allow_html=True,
    )
    for tip in suggestions:
        st.markdown(
            f'<div class="suggestion-item">{tip}</div>',
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# MAIN PAGE FUNCTION  – called by main.py
# ─────────────────────────────────────────────────────────────────────────────

def show_ats_page() -> None:
    """
    Entry point for the ATS Score Calculator page.
    Called from main.py when the user selects this module in the sidebar.
    """

    # Inject CSS
    st.markdown(ATS_CSS, unsafe_allow_html=True)

    # ── Header ────────────────────────────────────────────────────────────────
    st.markdown(
        """
        <div class="ats-header">
          <h1>🎯 ATS Score Calculator</h1>
          <p>Paste a job description and see how well your resume matches it —
             before you apply.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Check if resume has been analysed ────────────────────────────────────
    # resume_page.py saves skills to session_state after analysis.
    resume_skills: list[str] = st.session_state.get("resume_skills", [])
    resume_name:   str       = st.session_state.get("resume_name", "")

    if not resume_skills:
        # Resume not yet analysed — show a helpful prompt
        st.markdown(
            """
            <div class="info-banner">
              ℹ️ <strong>No resume detected.</strong>
              Please go to the <strong>📄 Resume Analyzer</strong> page first,
              upload your PDF resume, and run the analysis.
              Your skills will then be automatically available here.
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Allow manual skill entry as a fallback for testing
        with st.expander("🔧 Or enter your skills manually (for testing)"):
            manual_skills = st.text_input(
                "Type your skills separated by commas:",
                placeholder="Python, SQL, Machine Learning, Django",
            )
            if manual_skills:
                resume_skills = [s.strip() for s in manual_skills.split(",") if s.strip()]
                st.success(f"✅ Using {len(resume_skills)} manually entered skills.")
    else:
        # Resume skills are loaded — show a confirmation banner
        st.markdown(
            f"""
            <div class="info-banner">
              ✅ <strong>Resume loaded:</strong> {resume_name or "your resume"}
              &nbsp;·&nbsp; <strong>{len(resume_skills)} skills detected</strong>
              &nbsp;·&nbsp; Ready to calculate your ATS score.
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")

    # ── Two-column layout: JD input (left) | Results (right) ─────────────────
    col_input, col_results = st.columns([2, 3], gap="large")

    with col_input:
        st.markdown("### 📋 Paste Job Description")
        st.caption(
            "Copy the full job description from LinkedIn, Naukri, Indeed, or "
            "the company's careers page and paste it below."
        )

        jd_text = st.text_area(
            label="Job Description",
            height=360,
            placeholder=(
                "Paste the job description here…\n\n"
                "Example:\n"
                "We are looking for a Data Scientist with experience in Python, "
                "Machine Learning, and SQL. Knowledge of TensorFlow or PyTorch "
                "is a plus. Familiarity with AWS and Docker preferred…"
            ),
            label_visibility="collapsed",
        )

        # Show how many chars were pasted
        if jd_text:
            st.caption(f"📝 {len(jd_text):,} characters · {len(jd_text.split()):,} words")

        # Calculate button
        calculate_btn = st.button(
            label="🚀 Calculate ATS Score",
            use_container_width=True,
            type="primary",
        )

        # Show resume skills currently loaded (for user reference)
        if resume_skills:
            with st.expander(f"👀 Your resume skills ({len(resume_skills)})"):
                skills_html = '<div class="pill-row">' + "".join(
                    f'<span class="pill-jd">{s}</span>' for s in resume_skills
                ) + "</div>"
                st.markdown(skills_html, unsafe_allow_html=True)

    with col_results:
        st.markdown("### 📊 ATS Analysis Results")

        # ── Run calculation when button is clicked ────────────────────────────
        if calculate_btn:
            if not jd_text.strip():
                st.warning("⚠️ Please paste a job description before calculating.")
            elif not resume_skills:
                st.error("❌ No resume skills found. Please analyse your resume first.")
            else:
                with st.spinner("🔍 Analysing keyword match…"):
                    result = calculate_ats_score(resume_skills, jd_text)

                # Save result to session_state so it persists on re-render
                st.session_state["ats_result"] = result

        # ── Display stored result (persists across re-renders) ───────────────
        result = st.session_state.get("ats_result", None)

        if result is None:
            # Empty state
            st.markdown(
                """
                <div class="ats-card" style="text-align:center; padding:50px 20px;">
                  <div style="font-size:3.5rem; margin-bottom:14px;">🎯</div>
                  <div style="font-family:'Sora',sans-serif; font-size:1.1rem;
                               font-weight:700; color:#0d2b4e; margin-bottom:8px;">
                    Awaiting Analysis
                  </div>
                  <div style="color:#5a7a9a; font-size:0.9rem; line-height:1.6;">
                    Paste a job description on the left and click<br>
                    <strong>Calculate ATS Score</strong> to see your results.
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        else:
            # ── Score Gauge ──────────────────────────────────────────────────
            st.markdown('<div class="ats-card"><div class="card-title">🎯 Your ATS Score</div>', unsafe_allow_html=True)
            _render_score_gauge(
                score = result["score"],
                grade = result["grade"],
                color = result["color"],
                emoji = result["emoji"],
            )
            st.markdown("</div>", unsafe_allow_html=True)

            # ── Stats Summary ────────────────────────────────────────────────
            _render_stats_row(
                total_jd = len(result["jd_keywords"]),
                matched  = len(result["matched"]),
                missing  = len(result["missing"]),
            )

            # ── Tabs: Matched / Missing / All JD Keywords ────────────────────
            tab_matched, tab_missing, tab_all = st.tabs([
                f"✅ Matched ({len(result['matched'])})",
                f"❌ Missing ({len(result['missing'])})",
                f"📋 All JD Keywords ({len(result['jd_keywords'])})",
            ])

            with tab_matched:
                _render_pill_section(
                    title      = "✅ Keywords Found in Your Resume",
                    pills      = result["matched"],
                    pill_class = "pill-matched",
                    empty_msg  = "No keywords matched. Try analysing a more detailed resume.",
                )

            with tab_missing:
                _render_pill_section(
                    title      = "❌ Keywords Missing from Your Resume",
                    pills      = result["missing"],
                    pill_class = "pill-missing",
                    empty_msg  = "🎉 No missing keywords — perfect match!",
                )

            with tab_all:
                _render_pill_section(
                    title      = "📋 All Keywords Found in Job Description",
                    pills      = result["jd_keywords"],
                    pill_class = "pill-jd",
                    empty_msg  = "No keywords detected in the job description.",
                )

            # ── Suggestions ──────────────────────────────────────────────────
            _render_suggestions(result["suggestions"])

            # ── Download Report ──────────────────────────────────────────────
            import json
            report = {
                "ats_score":   result["score"],
                "grade":       result["grade"],
                "jd_keywords": result["jd_keywords"],
                "matched":     result["matched"],
                "missing":     result["missing"],
                "suggestions": result["suggestions"],
            }
            st.download_button(
                label     = "⬇️ Download ATS Report (JSON)",
                data      = json.dumps(report, indent=2),
                file_name = "aspireiq_ats_report.json",
                mime      = "application/json",
            )


# ─────────────────────────────────────────────────────────────────────────────
# STANDALONE ENTRY POINT
# Allows: streamlit run modules/ats/ats_page.py
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    st.set_page_config(
        page_title = "AspireIQ – ATS Calculator",
        page_icon  = "🎯",
        layout     = "wide",
        initial_sidebar_state = "collapsed",
    )
    show_ats_page()