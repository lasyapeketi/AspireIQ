"""
matcher_page.py
─────────────────────────────────────────────
AspireIQ › modules › matcher › matcher_page.py

RESPONSIBILITY:
  • Build the Streamlit UI for the Resume Matcher module
  • Read resume text from st.session_state (saved by resume_page.py)
  • Accept job description input from the user
  • Call similarity_calculator.compute_match()
  • Display:
      – Match percentage with animated gauge
      – Match category (Excellent / Good / Average / Needs Improvement)
      – Top resume keywords, top JD keywords, common keywords
      – Actionable suggestions

HOW IT CONNECTS:
  main.py
    └── calls show_matcher_page()
                  │
                  ├── reads st.session_state["resume_text"]    ← set by resume_page.py
                  ├── reads st.session_state["resume_name"]    ← set by resume_page.py
                  └── calls similarity_calculator.compute_match(resume_text, jd_text)
                                └── returns MatcherResult dict

RUN STANDALONE (for testing):
  streamlit run modules/matcher/matcher_page.py
"""

import streamlit as st

try:
    from modules.matcher.similarity_calculator import compute_match
except ModuleNotFoundError:
    import sys, os
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
    from modules.matcher.similarity_calculator import compute_match


# ─────────────────────────────────────────────────────────────────────────────
# CUSTOM CSS
# Visual design stays consistent with Resume Analyzer and ATS Calculator.
# New accent colour: deep violet / indigo to distinguish this module.
# ─────────────────────────────────────────────────────────────────────────────
MATCHER_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Sora:wght@600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* ── Page header ─────────────────────────────────────────────── */
.matcher-header {
    background: linear-gradient(135deg, #1a0533 0%, #4a1080 50%, #7b2fbe 100%);
    border-radius: 16px;
    padding: 36px 40px;
    margin-bottom: 28px;
    color: white;
    text-align: center;
    box-shadow: 0 8px 32px rgba(123, 47, 190, 0.30);
}
.matcher-header h1 {
    font-family: 'Sora', sans-serif;
    font-size: 2.4rem; font-weight: 700;
    letter-spacing: -0.5px; margin: 0 0 6px 0;
}
.matcher-header p { font-size: 1.05rem; opacity: 0.88; margin: 0; }

/* ── Cards ───────────────────────────────────────────────────── */
.m-card {
    background: #ffffff;
    border: 1px solid #e2e0f0;
    border-radius: 14px;
    padding: 24px 28px;
    margin-bottom: 20px;
    box-shadow: 0 2px 12px rgba(74,16,128,0.06);
}
.m-card-title {
    font-family: 'Sora', sans-serif;
    font-size: 1.05rem; font-weight: 700; color: #2c0a52;
    border-bottom: 2px solid #ede8f8;
    padding-bottom: 10px; margin-bottom: 16px;
}

/* ── Score gauge ─────────────────────────────────────────────── */
.gauge-wrap { text-align: center; padding: 20px 0 8px 0; }
.gauge-ring {
    display: inline-flex; flex-direction: column;
    align-items: center; justify-content: center;
    width: 180px; height: 180px;
    border-radius: 50%; border: 12px solid;
    margin: 0 auto 12px auto;
    transition: border-color 0.4s ease;
}
.gauge-pct {
    font-family: 'Sora', sans-serif;
    font-size: 3.2rem; font-weight: 700; line-height: 1;
}
.gauge-unit { font-size: 0.8rem; opacity: 0.65; margin-top: 2px; }
.gauge-cat  {
    font-family: 'Sora', sans-serif;
    font-size: 1.15rem; font-weight: 700; margin-top: 8px;
}

/* ── Progress bar ────────────────────────────────────────────── */
.prog-track {
    background: #ede8f8; border-radius: 10px;
    height: 16px; overflow: hidden; margin: 10px 0 4px 0;
}
.prog-fill { height: 100%; border-radius: 10px; transition: width 0.6s ease; }

/* ── Stats row ───────────────────────────────────────────────── */
.stat-row { display:flex; gap:14px; margin-bottom:20px; }
.stat-box {
    flex:1; border-radius:12px; padding:18px;
    text-align:center; color:white;
}
.stat-v { font-family:'Sora',sans-serif; font-size:1.9rem; font-weight:700; }
.stat-l { font-size:0.73rem; opacity:0.85; margin-top:2px;
           letter-spacing:0.5px; text-transform:uppercase; }

/* ── Keyword pills ───────────────────────────────────────────── */
.pill-row { display:flex; flex-wrap:wrap; gap:8px; margin-top:6px; }

.pill-resume {
    background:linear-gradient(135deg,#f0e8ff,#ddd0f8);
    color:#3b0a7a; border:1px solid #c9b0f0;
    border-radius:20px; padding:5px 14px;
    font-size:0.82rem; font-weight:600; display:inline-block;
}
.pill-jd {
    background:linear-gradient(135deg,#e8f0ff,#ccd9ff);
    color:#1a2f8a; border:1px solid #99b3ff;
    border-radius:20px; padding:5px 14px;
    font-size:0.82rem; font-weight:600; display:inline-block;
}
.pill-common {
    background:linear-gradient(135deg,#d4f8e8,#a9f0cc);
    color:#0a4a28; border:1px solid #60d09a;
    border-radius:20px; padding:5px 14px;
    font-size:0.82rem; font-weight:600; display:inline-block;
}

/* ── Suggestions ─────────────────────────────────────────────── */
.sug-item {
    background:#f9f5ff;
    border-left:4px solid #7b2fbe;
    border-radius:0 8px 8px 0;
    padding:12px 16px; margin-bottom:10px;
    font-size:0.91rem; color:#2c3e50; line-height:1.6;
}

/* ── Info / warning banners ──────────────────────────────────── */
.info-banner {
    background:#f0eaff; border:1px solid #c9b0f0;
    border-radius:10px; padding:14px 18px;
    color:#3b0a7a; font-size:0.88rem; line-height:1.6;
    margin-bottom:16px;
}
.how-it-works {
    background:#faf8ff; border:1px solid #ddd0f8;
    border-radius:12px; padding:20px 24px;
    margin-bottom:20px;
}
.how-it-works h4 {
    font-family:'Sora',sans-serif; color:#4a1080;
    margin:0 0 10px 0; font-size:1rem;
}
.how-it-works p {
    color:#555; font-size:0.88rem; line-height:1.7; margin:0;
}

/* ── Comparison table ────────────────────────────────────────── */
.compare-row {
    display:grid; grid-template-columns:1fr 1fr;
    gap:16px; margin-top:4px;
}
.compare-col { }
.compare-col-title {
    font-size:0.8rem; font-weight:700; letter-spacing:0.5px;
    text-transform:uppercase; margin-bottom:10px;
}
</style>
"""


# ─────────────────────────────────────────────────────────────────────────────
# COMPONENT RENDERERS
# ─────────────────────────────────────────────────────────────────────────────

def _render_gauge(pct: int, color: str, bar_color: str, category: str, emoji: str) -> None:
    """Render the circular match percentage gauge."""
    st.markdown(
        f"""
        <div class="gauge-wrap">
          <div class="gauge-ring" style="border-color:{color}; color:{color};">
            <div class="gauge-pct">{pct}</div>
            <div class="gauge-unit">% match</div>
          </div>
          <div class="gauge-cat" style="color:{color};">{emoji} {category}</div>
        </div>
        <div class="prog-track">
          <div class="prog-fill"
               style="width:{pct}%; background:linear-gradient(90deg,{color},{bar_color});"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_stat_row(pct: int, resume_terms: int, jd_terms: int, common: int) -> None:
    """Four quick-stat boxes."""
    st.markdown(
        f"""
        <div class="stat-row">
          <div class="stat-box" style="background:linear-gradient(135deg,#2c0a52,#4a1080);">
            <div class="stat-v">{pct}%</div>
            <div class="stat-l">Match Score</div>
          </div>
          <div class="stat-box" style="background:linear-gradient(135deg,#4a1080,#7b2fbe);">
            <div class="stat-v">{resume_terms}</div>
            <div class="stat-l">Resume Keywords</div>
          </div>
          <div class="stat-box" style="background:linear-gradient(135deg,#0a4a28,#1e8449);">
            <div class="stat-v">{common}</div>
            <div class="stat-l">Shared Keywords</div>
          </div>
          <div class="stat-box" style="background:linear-gradient(135deg,#1a2f8a,#2d6a9f);">
            <div class="stat-v">{jd_terms}</div>
            <div class="stat-l">JD Keywords</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_pills(pills: list[str], css_class: str, empty_msg: str) -> None:
    """Render a list of terms as coloured pills."""
    if pills:
        html = '<div class="pill-row">' + "".join(
            f'<span class="{css_class}">{p}</span>' for p in pills
        ) + "</div>"
        st.markdown(html, unsafe_allow_html=True)
    else:
        st.markdown(
            f'<div style="color:#888; font-size:0.9rem;">{empty_msg}</div>',
            unsafe_allow_html=True,
        )


def _render_suggestions(suggestions: list[str]) -> None:
    """Render improvement suggestions as bordered items."""
    st.markdown(
        '<div class="m-card"><div class="m-card-title">💡 Suggestions to Improve Your Match</div>',
        unsafe_allow_html=True,
    )
    for tip in suggestions:
        st.markdown(f'<div class="sug-item">{tip}</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# MAIN PAGE FUNCTION  – called by main.py
# ─────────────────────────────────────────────────────────────────────────────

def show_matcher_page() -> None:
    """
    Entry point for the Resume Matcher page.
    Called from main.py when the user selects this module in the sidebar.
    """

    # Inject CSS
    st.markdown(MATCHER_CSS, unsafe_allow_html=True)

    # ── Header ────────────────────────────────────────────────────────────────
    st.markdown(
        """
        <div class="matcher-header">
          <h1>🔍 Resume Matcher</h1>
          <p>Using TF-IDF &amp; Cosine Similarity to measure how closely
             your resume content aligns with any job description.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── How It Works (beginner explanation) ──────────────────────────────────
    with st.expander("🧠 How does Resume Matching work?", expanded=False):
        st.markdown(
            """
            <div class="how-it-works">
              <h4>TF-IDF + Cosine Similarity — in plain English</h4>
              <p>
                <strong>Step 1 — TF-IDF Vectorisation:</strong>
                Both your resume and the job description are converted into
                lists of numbers called <em>vectors</em>.  Each number represents
                how important a particular word is in that document.
                Common words like "the" and "is" get low scores;
                rare, specific words like "TensorFlow" or "PostgreSQL" get high scores.
                <br><br>
                <strong>Step 2 — Cosine Similarity:</strong>
                We measure the angle between the two vectors.
                If they point in the same direction (same topics, same words),
                the angle is small → high similarity score.
                If they point in opposite directions (nothing in common),
                the angle is large → low score.
                <br><br>
                <strong>Result:</strong>
                A percentage from 0% to 100% that tells you how well
                your resume content matches the job description.
                This is different from the ATS Score, which counts exact keyword matches.
                The Matcher score measures overall <em>content alignment</em>.
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ── Check if resume is loaded ─────────────────────────────────────────────
    resume_text: str = st.session_state.get("resume_text", "")
    resume_name: str = st.session_state.get("resume_name", "")

    if not resume_text:
        st.markdown(
            """
            <div class="info-banner">
              ℹ️ <strong>No resume detected.</strong>
              Please go to the <strong>📄 Resume Analyzer</strong> first,
              upload your PDF, and run the analysis.
              Your resume text will then be available here automatically.
            </div>
            """,
            unsafe_allow_html=True,
        )
        # Manual text entry fallback
        with st.expander("🔧 Or paste your resume text manually (for testing)"):
            manual_text = st.text_area(
                "Paste your resume text here:",
                height=200,
                placeholder="Paste the full text of your resume…",
            )
            if manual_text.strip():
                resume_text = manual_text.strip()
                st.success(
                    f"✅ Using manually entered resume text "
                    f"({len(resume_text.split()):,} words)."
                )
    else:
        st.markdown(
            f"""
            <div class="info-banner">
              ✅ <strong>Resume loaded:</strong> {resume_name or "your resume"}
              &nbsp;·&nbsp;
              <strong>{len(resume_text.split()):,} words detected</strong>
              &nbsp;·&nbsp; Ready to match.
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")

    # ── Two-column layout ─────────────────────────────────────────────────────
    col_left, col_right = st.columns([2, 3], gap="large")

    with col_left:
        st.markdown("### 📋 Paste Job Description")
        st.caption(
            "Copy the full job description from LinkedIn, Naukri, Indeed "
            "or any careers page and paste it below."
        )

        jd_text = st.text_area(
            label="Job Description",
            height=340,
            placeholder=(
                "Paste the job description here…\n\n"
                "Tip: include the full JD — role overview, responsibilities,\n"
                "requirements, and preferred skills — for the most accurate match."
            ),
            label_visibility="collapsed",
        )

        if jd_text:
            st.caption(
                f"📝 {len(jd_text):,} characters · "
                f"{len(jd_text.split()):,} words"
            )

        match_btn = st.button(
            label="🔍 Calculate Match Score",
            use_container_width=True,
            type="primary",
        )

        # ── Difference vs ATS Score ───────────────────────────────────────────
        st.markdown("---")
        st.markdown(
            """
            <div class="m-card" style="padding:16px 20px;">
              <div class="m-card-title" style="font-size:0.9rem;">
                🆚 Resume Matcher vs ATS Score
              </div>
              <table style="width:100%; font-size:0.82rem; border-collapse:collapse;">
                <tr style="background:#f5f0ff;">
                  <th style="padding:6px 10px; text-align:left;">Feature</th>
                  <th style="padding:6px 10px; text-align:left;">Matcher</th>
                  <th style="padding:6px 10px; text-align:left;">ATS Score</th>
                </tr>
                <tr>
                  <td style="padding:6px 10px;">Method</td>
                  <td style="padding:6px 10px;">TF-IDF + Cosine</td>
                  <td style="padding:6px 10px;">Keyword Count</td>
                </tr>
                <tr style="background:#faf8ff;">
                  <td style="padding:6px 10px;">Measures</td>
                  <td style="padding:6px 10px;">Content similarity</td>
                  <td style="padding:6px 10px;">Exact keyword hits</td>
                </tr>
                <tr>
                  <td style="padding:6px 10px;">Best for</td>
                  <td style="padding:6px 10px;">Overall alignment</td>
                  <td style="padding:6px 10px;">Keyword gap analysis</td>
                </tr>
              </table>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_right:
        st.markdown("### 📊 Match Analysis Results")

        # ── Run calculation ───────────────────────────────────────────────────
        if match_btn:
            if not jd_text.strip():
                st.warning("⚠️ Please paste a job description before matching.")
            elif not resume_text.strip():
                st.error("❌ No resume text found. Please upload your resume first.")
            else:
                with st.spinner("⚙️ Running TF-IDF vectorisation and cosine similarity…"):
                    try:
                        result = compute_match(resume_text, jd_text)
                        st.session_state["matcher_result"] = result
                        # Also clear old result on new calculation
                    except ValueError as ve:
                        st.error(f"❌ {ve}")
                        st.stop()
                    except Exception as exc:
                        st.error(f"❌ Unexpected error: {exc}")
                        st.stop()

        # ── Render stored result ──────────────────────────────────────────────
        result = st.session_state.get("matcher_result", None)

        if result is None:
            # Empty state
            st.markdown(
                """
                <div class="m-card" style="text-align:center; padding:50px 20px;">
                  <div style="font-size:3.5rem; margin-bottom:14px;">🔍</div>
                  <div style="font-family:'Sora',sans-serif; font-size:1.1rem;
                               font-weight:700; color:#2c0a52; margin-bottom:8px;">
                    Awaiting Analysis
                  </div>
                  <div style="color:#6a5a8a; font-size:0.9rem; line-height:1.6;">
                    Paste a job description and click<br>
                    <strong>Calculate Match Score</strong> to see your results.
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        else:
            # ── Score Gauge ──────────────────────────────────────────────────
            st.markdown(
                '<div class="m-card"><div class="m-card-title">🎯 Match Score</div>',
                unsafe_allow_html=True,
            )
            _render_gauge(
                pct      = result["percentage"],
                color    = result["color"],
                bar_color= result["bar_color"],
                category = result["category"],
                emoji    = result["emoji"],
            )
            st.markdown("</div>", unsafe_allow_html=True)

            # ── Stats row ────────────────────────────────────────────────────
            _render_stat_row(
                pct          = result["percentage"],
                resume_terms = len(result["top_resume_terms"]),
                jd_terms     = len(result["top_jd_terms"]),
                common       = len(result["common_terms"]),
            )

            # ── Keyword Analysis Tabs ────────────────────────────────────────
            tab_common, tab_resume, tab_jd = st.tabs([
                f"🤝 Shared Keywords ({len(result['common_terms'])})",
                f"📄 Resume Keywords ({len(result['top_resume_terms'])})",
                f"📋 JD Keywords ({len(result['top_jd_terms'])})",
            ])

            with tab_common:
                st.markdown(
                    '<div class="m-card"><div class="m-card-title">'
                    "🤝 Keywords Found in Both Resume &amp; JD</div>",
                    unsafe_allow_html=True,
                )
                st.caption(
                    "These are the concepts your resume and the JD agree on — "
                    "your strongest matching points."
                )
                _render_pills(
                    result["common_terms"],
                    "pill-common",
                    "No overlapping keywords detected. Try mirroring the JD language more closely.",
                )
                st.markdown("</div>", unsafe_allow_html=True)

            with tab_resume:
                st.markdown(
                    '<div class="m-card"><div class="m-card-title">'
                    "📄 Top Keywords from Your Resume</div>",
                    unsafe_allow_html=True,
                )
                st.caption(
                    "The most important words in your resume according to TF-IDF weighting."
                )
                _render_pills(
                    result["top_resume_terms"],
                    "pill-resume",
                    "No significant keywords found.",
                )
                st.markdown("</div>", unsafe_allow_html=True)

            with tab_jd:
                st.markdown(
                    '<div class="m-card"><div class="m-card-title">'
                    "📋 Top Keywords from the Job Description</div>",
                    unsafe_allow_html=True,
                )
                st.caption(
                    "The most important words in the JD — these are what the employer values most."
                )
                _render_pills(
                    result["top_jd_terms"],
                    "pill-jd",
                    "No significant keywords found in the JD.",
                )
                st.markdown("</div>", unsafe_allow_html=True)

            # ── Suggestions ──────────────────────────────────────────────────
            _render_suggestions(result["suggestions"])

            # ── Technical Detail (debug / learning) ──────────────────────────
            with st.expander("🔬 Technical Details (raw cosine score)"):
                st.markdown(
                    f"""
                    | Metric | Value |
                    |---|---|
                    | Raw Cosine Score | `{result['raw_score']}` (range: 0.0 – 1.0) |
                    | Match Percentage | `{result['percentage']}%` |
                    | Category | `{result['category']}` |
                    | Resume top terms analysed | `{len(result['top_resume_terms'])}` |
                    | JD top terms analysed | `{len(result['top_jd_terms'])}` |
                    | Shared terms | `{len(result['common_terms'])}` |
                    """
                )
                st.caption(
                    "Raw cosine score × 100 = match percentage. "
                    "Scores are influenced by vocabulary overlap, bigrams, "
                    "and IDF weights — not just keyword counts."
                )

            # ── Download Report ──────────────────────────────────────────────
            import json
            report = {
                "match_percentage":   result["percentage"],
                "raw_cosine_score":   result["raw_score"],
                "category":           result["category"],
                "common_terms":       result["common_terms"],
                "top_resume_terms":   result["top_resume_terms"],
                "top_jd_terms":       result["top_jd_terms"],
                "suggestions":        result["suggestions"],
            }
            st.download_button(
                label     = "⬇️ Download Match Report (JSON)",
                data      = json.dumps(report, indent=2),
                file_name = "aspireiq_match_report.json",
                mime      = "application/json",
            )


# ─────────────────────────────────────────────────────────────────────────────
# STANDALONE ENTRY POINT
# Allows: streamlit run modules/matcher/matcher_page.py
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    st.set_page_config(
        page_title = "AspireIQ – Resume Matcher",
        page_icon  = "🔍",
        layout     = "wide",
        initial_sidebar_state = "collapsed",
    )
    show_matcher_page()