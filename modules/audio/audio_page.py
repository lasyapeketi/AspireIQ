"""
audio_page.py
─────────────────────────────────────────────
AspireIQ › modules › audio › audio_page.py

RESPONSIBILITY:
  • Build the Streamlit UI for the Interview Audio Analyzer module
  • Accept an audio file upload
  • Call speech_to_text.transcribe_audio() → get transcript
  • Call communication_analyzer.analyze_communication() → get metrics
  • Call interview_scorer.score_interview() → get scores + suggestions
  • Display everything in a professional, readable layout

HOW IT CONNECTS:
  main.py
    └── calls show_audio_page()
                  │
                  ├── speech_to_text.transcribe_audio(file)
                  │       └── returns TranscriptResult
                  ├── communication_analyzer.analyze_communication(text, duration)
                  │       └── returns CommunicationMetrics
                  └── interview_scorer.score_interview(metrics)
                          └── returns InterviewScore

RUN STANDALONE (for testing):
  streamlit run modules/audio/audio_page.py
"""

import streamlit as st

try:
    from modules.audio.speech_to_text       import transcribe_audio, format_duration
    from modules.audio.communication_analyzer import analyze_communication
    from modules.audio.interview_scorer      import score_interview
except ModuleNotFoundError:
    import sys, os
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
    from modules.audio.speech_to_text         import transcribe_audio, format_duration
    from modules.audio.communication_analyzer import analyze_communication
    from modules.audio.interview_scorer       import score_interview


# ─────────────────────────────────────────────────────────────────────────────
# CUSTOM CSS
# Accent colour: deep teal / dark green — distinct from all prior modules:
#   Resume Analyzer  → blue   (#1e3a5f)
#   ATS Calculator   → dark cyan (#0d2b4e → #117a8b)
#   Resume Matcher   → violet (#1a0533 → #7b2fbe)
#   Audio Analyzer   → dark teal (#0a2e2a → #0e7c6e)  ← this module
# ─────────────────────────────────────────────────────────────────────────────
AUDIO_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Sora:wght@600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* ── Page header ─────────────────────────────────────────────── */
.audio-header {
    background: linear-gradient(135deg, #0a2e2a 0%, #0e5c52 50%, #0e7c6e 100%);
    border-radius: 16px;
    padding: 36px 40px;
    margin-bottom: 28px;
    color: white;
    text-align: center;
    box-shadow: 0 8px 32px rgba(14, 124, 110, 0.30);
}
.audio-header h1 {
    font-family: 'Sora', sans-serif;
    font-size: 2.4rem; font-weight: 700;
    letter-spacing: -0.5px; margin: 0 0 6px 0;
}
.audio-header p { font-size: 1.05rem; opacity: 0.88; margin: 0; }

/* ── Cards ───────────────────────────────────────────────────── */
.a-card {
    background: #ffffff;
    border: 1px solid #d4eae7;
    border-radius: 14px;
    padding: 24px 28px;
    margin-bottom: 20px;
    box-shadow: 0 2px 12px rgba(14,92,82,0.06);
}
.a-card-title {
    font-family: 'Sora', sans-serif;
    font-size: 1.05rem; font-weight: 700; color: #0a2e2a;
    border-bottom: 2px solid #d4eae7;
    padding-bottom: 10px; margin-bottom: 16px;
}

/* ── Score gauge (reused pattern from matcher_page) ──────────── */
.gauge-wrap { text-align: center; padding: 20px 0 8px 0; }
.gauge-ring {
    display: inline-flex; flex-direction: column;
    align-items: center; justify-content: center;
    width: 170px; height: 170px;
    border-radius: 50%; border: 12px solid;
    margin: 0 auto 12px auto;
}
.gauge-num  { font-family:'Sora',sans-serif; font-size:3rem; font-weight:700; line-height:1; }
.gauge-unit { font-size:0.78rem; opacity:0.65; margin-top:2px; }
.gauge-lbl  { font-family:'Sora',sans-serif; font-size:1.1rem; font-weight:700; margin-top:8px; }

/* ── Progress bar ────────────────────────────────────────────── */
.prog-track { background:#d4eae7; border-radius:10px; height:14px;
               overflow:hidden; margin:10px 0 4px 0; }
.prog-fill  { height:100%; border-radius:10px; }

/* ── Sub-score bars ──────────────────────────────────────────── */
.sub-score-row { display:flex; align-items:center; gap:14px; margin-bottom:12px; }
.sub-score-label { min-width:130px; font-size:0.88rem; font-weight:600; color:#1a3a35; }
.sub-score-bar-wrap { flex:1; background:#e8f5f3; border-radius:8px;
                       height:12px; overflow:hidden; }
.sub-score-bar { height:100%; border-radius:8px; }
.sub-score-num { min-width:36px; text-align:right; font-size:0.85rem;
                  font-weight:700; color:#0a2e2a; }

/* ── Metric boxes (stats row) ────────────────────────────────── */
.stat-row { display:flex; gap:12px; flex-wrap:wrap; margin-bottom:20px; }
.stat-box {
    flex:1; min-width:120px;
    border-radius:12px; padding:16px 14px;
    text-align:center; color:white;
}
.stat-v { font-family:'Sora',sans-serif; font-size:1.8rem; font-weight:700; }
.stat-l { font-size:0.72rem; opacity:0.88; margin-top:2px;
           letter-spacing:0.5px; text-transform:uppercase; }

/* ── Badges ──────────────────────────────────────────────────── */
.badge {
    display:inline-block; border-radius:20px; padding:4px 12px;
    font-size:0.78rem; font-weight:700; letter-spacing:0.3px;
}

/* ── Filler word table ───────────────────────────────────────── */
.filler-row {
    display:flex; justify-content:space-between; align-items:center;
    padding:8px 12px; border-radius:8px; margin-bottom:6px;
    background:#f0faf8; border:1px solid #c5e8e2;
}
.filler-word  { font-weight:600; font-size:0.9rem; color:#0a2e2a; }
.filler-count { background:#0e5c52; color:white; border-radius:14px;
                 padding:2px 10px; font-size:0.8rem; font-weight:700; }
.filler-bar-wrap { flex:1; margin:0 12px; background:#e8f5f3;
                    border-radius:6px; height:8px; overflow:hidden; }
.filler-bar { height:100%; border-radius:6px; background:#0e7c6e; }

/* ── Transcript box ──────────────────────────────────────────── */
.transcript-box {
    background:#f5faf9; border:1px solid #c5e8e2;
    border-radius:10px; padding:18px;
    font-size:0.88rem; line-height:1.8; color:#1a3a35;
    max-height:300px; overflow-y:auto;
    white-space:pre-wrap;
    font-family:'Inter', sans-serif;
}

/* ── Segment timeline ────────────────────────────────────────── */
.seg-item {
    display:flex; gap:12px; align-items:flex-start;
    padding:8px 0; border-bottom:1px solid #e8f5f3;
}
.seg-time { min-width:70px; font-size:0.78rem; font-weight:600;
             color:#0e7c6e; font-family:monospace; }
.seg-text { font-size:0.88rem; color:#2c3e50; line-height:1.5; }

/* ── Suggestion items ────────────────────────────────────────── */
.sug-item {
    background:#f5faf9; border-left:4px solid #0e7c6e;
    border-radius:0 8px 8px 0; padding:12px 16px;
    margin-bottom:10px; font-size:0.91rem;
    color:#2c3e50; line-height:1.6;
}

/* ── Info banner ─────────────────────────────────────────────── */
.info-banner {
    background:#e8f5f3; border:1px solid #a8ddd6;
    border-radius:10px; padding:14px 18px;
    color:#0a2e2a; font-size:0.88rem; line-height:1.6; margin-bottom:16px;
}
</style>
"""


# ─────────────────────────────────────────────────────────────────────────────
# COMPONENT RENDERERS
# ─────────────────────────────────────────────────────────────────────────────

def _render_score_gauge(score: int, grade: str, emoji: str, color: str) -> None:
    st.markdown(
        f"""
        <div class="gauge-wrap">
          <div class="gauge-ring" style="border-color:{color}; color:{color};">
            <div class="gauge-num">{score}</div>
            <div class="gauge-unit">out of 100</div>
          </div>
          <div class="gauge-lbl" style="color:{color};">{emoji} {grade}</div>
        </div>
        <div class="prog-track">
          <div class="prog-fill" style="width:{score}%;
               background:linear-gradient(90deg,{color},{color}aa);"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_sub_score_bar(label: str, score: int) -> None:
    """Render a single labelled horizontal progress bar for a sub-score."""
    # Colour: green for high, amber for mid, red for low
    if score >= 75:
        bar_color = "#1a9c3e"
    elif score >= 50:
        bar_color = "#e0a820"
    else:
        bar_color = "#c0392b"

    st.markdown(
        f"""
        <div class="sub-score-row">
          <div class="sub-score-label">{label}</div>
          <div class="sub-score-bar-wrap">
            <div class="sub-score-bar" style="width:{score}%; background:{bar_color};"></div>
          </div>
          <div class="sub-score-num">{score}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_stat_row(metrics) -> None:
    """5-box stats row: duration, word count, WPM, fillers, vocabulary."""
    wpm_color    = metrics["wpm_color"]
    filler_color = metrics["filler_color"]

    st.markdown(
        f"""
        <div class="stat-row">
          <div class="stat-box" style="background:linear-gradient(135deg,#0a2e2a,#0e5c52);">
            <div class="stat-v">{metrics['duration_fmt']}</div>
            <div class="stat-l">Duration</div>
          </div>
          <div class="stat-box" style="background:linear-gradient(135deg,#0e5c52,#0e7c6e);">
            <div class="stat-v">{metrics['word_count']}</div>
            <div class="stat-l">Total Words</div>
          </div>
          <div class="stat-box" style="background:{wpm_color};">
            <div class="stat-v">{metrics['wpm']}</div>
            <div class="stat-l">Words/Min</div>
          </div>
          <div class="stat-box" style="background:{filler_color};">
            <div class="stat-v">{metrics['filler_count']}</div>
            <div class="stat-l">Filler Words</div>
          </div>
          <div class="stat-box" style="background:linear-gradient(135deg,#1a3a6b,#2d6a9f);">
            <div class="stat-v">{metrics['vocabulary_richness']}%</div>
            <div class="stat-l">Vocab Richness</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_filler_details(filler_details: dict[str, int]) -> None:
    """Render a visual breakdown of each filler word found."""
    if not filler_details:
        st.markdown(
            '<div style="color:#2d9e6b; font-weight:600;">🎉 No significant filler words detected!</div>',
            unsafe_allow_html=True,
        )
        return

    max_count = max(filler_details.values()) if filler_details else 1

    for word, count in filler_details.items():
        bar_pct = int((count / max_count) * 100)
        st.markdown(
            f"""
            <div class="filler-row">
              <span class="filler-word">"{word}"</span>
              <div class="filler-bar-wrap">
                <div class="filler-bar" style="width:{bar_pct}%;"></div>
              </div>
              <span class="filler-count">{count}×</span>
            </div>
            """,
            unsafe_allow_html=True,
        )


def _render_transcript(transcript: str) -> None:
    """Render the full transcript in a scrollable box."""
    # Escape HTML special characters to prevent injection
    safe_text = transcript.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    st.markdown(
        f'<div class="transcript-box">{safe_text}</div>',
        unsafe_allow_html=True,
    )


def _render_segments(segments: list) -> None:
    """Render per-segment timeline (timestamp → text)."""
    for seg in segments[:30]:   # cap at 30 for performance
        start_s = int(seg["start"])
        end_s   = int(seg["end"])
        mins_s  = start_s // 60
        secs_s  = start_s % 60
        mins_e  = end_s // 60
        secs_e  = end_s % 60
        time_str = f"{mins_s}:{secs_s:02d} – {mins_e}:{secs_e:02d}"
        safe_text = seg["text"].replace("&", "&amp;").replace("<", "&lt;")
        st.markdown(
            f"""
            <div class="seg-item">
              <div class="seg-time">{time_str}</div>
              <div class="seg-text">{safe_text}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def _render_suggestions(suggestions: list[str]) -> None:
    """Render coaching suggestions."""
    st.markdown(
        '<div class="a-card"><div class="a-card-title">💡 Coaching Suggestions</div>',
        unsafe_allow_html=True,
    )
    for tip in suggestions:
        st.markdown(f'<div class="sug-item">{tip}</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# MAIN PAGE FUNCTION  – called by main.py
# ─────────────────────────────────────────────────────────────────────────────

def show_audio_page() -> None:
    """
    Entry point for the Interview Audio Analyzer page.
    Called from main.py when the user navigates to this module.
    """

    st.markdown(AUDIO_CSS, unsafe_allow_html=True)

    # ── Header ────────────────────────────────────────────────────────────────
    st.markdown(
        """
        <div class="audio-header">
          <h1>🎙️ Interview Audio Analyzer</h1>
          <p>Upload a recording of your interview answer — AspireIQ will
             transcribe it and score your communication skills.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── How it works (beginner explainer) ────────────────────────────────────
    with st.expander("🧠 How does the Audio Analyzer work?", expanded=False):
        st.markdown(
            """
            **Step 1 – Speech to Text (Faster-Whisper)**
            Your audio file is transcribed into text using OpenAI's Whisper model,
            running locally on your machine — no data is sent to any server.

            **Step 2 – Communication Analysis**
            We count your total words, calculate your speaking speed (Words Per Minute),
            and detect filler words like *"um"*, *"uh"*, *"like"*, and *"basically"*.

            **Step 3 – Interview Scoring**
            A rule-based scoring engine evaluates four dimensions:
            - **Fluency** – how filler-free your speech is
            - **Pace** – whether your speaking speed is in the ideal range
            - **Vocabulary** – word variety and richness
            - **Clarity** – sentence length and structure

            These are weighted and combined into an overall Communication Score (0–100).

            **Ideal benchmarks:**
            - WPM: 100–160 (conversational interview pace)
            - Filler rate: < 2 per 100 words
            - Vocabulary richness: > 60% unique words
            - Avg sentence length: 10–20 words
            """
        )

    st.markdown("---")

    # ── Two-column layout ─────────────────────────────────────────────────────
    col_upload, col_results = st.columns([1, 2], gap="large")

    with col_upload:
        st.markdown("### 🎤 Upload Your Recording")
        st.caption(
            "Record yourself answering a common interview question such as "
            "'Tell me about yourself' or 'Describe a challenging project.' "
            "Then upload the file below."
        )

        uploaded_file = st.file_uploader(
            label       = "Audio file",
            type        = ["wav", "mp3", "mp4", "m4a", "flac", "ogg", "webm"],
            help        = "Accepted formats: WAV, MP3, MP4, M4A, FLAC, OGG, WEBM",
            label_visibility = "collapsed",
        )

        if uploaded_file:
            file_size_mb = len(uploaded_file.getvalue()) / (1024 * 1024)
            st.caption(
                f"📁 {uploaded_file.name} · "
                f"{file_size_mb:.1f} MB · "
                f"{uploaded_file.type}"
            )
            # Play back the audio directly in the browser
            st.audio(uploaded_file)

        analyse_btn = st.button(
            label            = "🔍 Analyse My Interview",
            use_container_width = True,
            type             = "primary",
            disabled         = (uploaded_file is None),
        )

        # ── Quick tips ────────────────────────────────────────────────────────
        st.markdown("---")
        st.markdown(
            """
            <div class="a-card" style="padding:16px 18px;">
              <div class="a-card-title" style="font-size:0.9rem;">
                📋 Recording Tips
              </div>
              <ul style="font-size:0.83rem; color:#1a3a35; line-height:1.8; margin:0; padding-left:18px;">
                <li>Speak in a <strong>quiet room</strong> — background noise reduces accuracy</li>
                <li>Keep recordings <strong>30 seconds – 3 minutes</strong> for best results</li>
                <li>Use <strong>WAV or MP3</strong> format for highest quality</li>
                <li>Phone recordings (M4A) work perfectly fine</li>
                <li>Answer a real interview question — don't just read text</li>
              </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_results:
        st.markdown("### 📊 Analysis Results")

        # ── Run analysis pipeline ─────────────────────────────────────────────
        if analyse_btn and uploaded_file is not None:
            # Clear previous result when new file is analysed
            if "audio_result" in st.session_state:
                del st.session_state["audio_result"]

            # ── Stage 1: Transcription ────────────────────────────────────────
            with st.spinner("🎙️ Transcribing audio with Faster-Whisper… (this may take 10–30s)"):
                try:
                    transcript_result = transcribe_audio(uploaded_file)
                except (ValueError, RuntimeError) as exc:
                    st.error(f"❌ Transcription error: {exc}")
                    st.stop()

            # ── Stage 2: Communication analysis ──────────────────────────────
            with st.spinner("📊 Analysing communication metrics…"):
                metrics = analyze_communication(
                    transcript   = transcript_result["transcript"],
                    duration_sec = transcript_result["duration_sec"],
                )

            # ── Stage 3: Interview scoring ────────────────────────────────────
            with st.spinner("🏆 Calculating interview score…"):
                score_result = score_interview(metrics)

            # Save everything to session state so results persist when user
            # scrolls or clicks other elements on the page
            st.session_state["audio_result"] = {
                "transcript_result": transcript_result,
                "metrics":           metrics,
                "score_result":      score_result,
            }

        # ── Display stored result ─────────────────────────────────────────────
        stored = st.session_state.get("audio_result", None)

        if stored is None:
            # Empty state
            st.markdown(
                """
                <div class="a-card" style="text-align:center; padding:60px 20px;">
                  <div style="font-size:3.5rem; margin-bottom:14px;">🎙️</div>
                  <div style="font-family:'Sora',sans-serif; font-size:1.1rem;
                               font-weight:700; color:#0a2e2a; margin-bottom:8px;">
                    Awaiting Audio Upload
                  </div>
                  <div style="color:#3a6b64; font-size:0.9rem; line-height:1.6;">
                    Upload a recording and click<br>
                    <strong>Analyse My Interview</strong> to see your results.
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            transcript_result = stored["transcript_result"]
            metrics           = stored["metrics"]
            score_result      = stored["score_result"]

            st.success(
                f"✅ Analysis complete!  "
                f"**{metrics['word_count']} words** transcribed · "
                f"**{metrics['wpm']} WPM** · "
                f"**{metrics['filler_count']} filler words** detected"
            )

            # ── Section 1: Overall Score Gauge ───────────────────────────────
            st.markdown(
                '<div class="a-card"><div class="a-card-title">🏆 Communication Score</div>',
                unsafe_allow_html=True,
            )
            _render_score_gauge(
                score  = score_result["communication_score"],
                grade  = score_result["interview_grade"],
                emoji  = score_result["grade_emoji"],
                color  = score_result["grade_color"],
            )
            st.markdown("</div>", unsafe_allow_html=True)

            # ── Section 2: Stats summary row ──────────────────────────────────
            _render_stat_row(metrics)

            # ── Section 3: Sub-score breakdown ───────────────────────────────
            st.markdown(
                '<div class="a-card"><div class="a-card-title">📐 Score Breakdown</div>',
                unsafe_allow_html=True,
            )
            breakdown = score_result["score_breakdown"]
            _render_sub_score_bar("🗣️ Fluency",    breakdown["fluency_score"])
            _render_sub_score_bar("⏱️ Pace",        breakdown["pace_score"])
            _render_sub_score_bar("📚 Vocabulary",  breakdown["vocabulary_score"])
            _render_sub_score_bar("📝 Clarity",     breakdown["clarity_score"])

            # Weight explanation
            st.markdown(
                """
                <div style="font-size:0.78rem; color:#3a6b64; margin-top:10px;">
                  Weights: Fluency 35% · Pace 25% · Vocabulary 20% · Clarity 20%
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown("</div>", unsafe_allow_html=True)

            # ── Section 4: Detailed tabs ──────────────────────────────────────
            tab_fillers, tab_metrics, tab_transcript, tab_timeline = st.tabs([
                f"🔤 Filler Words ({metrics['filler_count']})",
                "📊 Detailed Metrics",
                "📄 Full Transcript",
                f"⏱️ Timeline ({len(transcript_result['segments'])} segments)",
            ])

            with tab_fillers:
                st.markdown(
                    '<div class="a-card"><div class="a-card-title">🔤 Filler Word Breakdown</div>',
                    unsafe_allow_html=True,
                )
                st.caption(
                    f"Filler rate: **{metrics['filler_rate']}** fillers per 100 words "
                    f"— **{metrics['filler_rate_category']}**"
                )
                _render_filler_details(metrics["filler_details"])
                st.markdown("</div>", unsafe_allow_html=True)

            with tab_metrics:
                st.markdown('<div class="a-card"><div class="a-card-title">📊 Full Metrics</div>', unsafe_allow_html=True)
                col_a, col_b = st.columns(2)
                with col_a:
                    st.metric("Duration",         metrics["duration_fmt"])
                    st.metric("Total Words",       metrics["word_count"])
                    st.metric("Words Per Minute",  f"{metrics['wpm']} WPM")
                    st.metric("WPM Category",      metrics["wpm_category"])
                with col_b:
                    st.metric("Unique Words",      metrics["unique_words"])
                    st.metric("Vocabulary Richness", f"{metrics['vocabulary_richness']}%")
                    st.metric("Sentences",         metrics["sentence_count"])
                    st.metric("Avg Sentence Length", f"{metrics['avg_sentence_length']} words")
                st.markdown("</div>", unsafe_allow_html=True)

            with tab_transcript:
                st.markdown(
                    '<div class="a-card"><div class="a-card-title">📄 Full Transcript</div>',
                    unsafe_allow_html=True,
                )
                st.caption(
                    f"Language detected: **{transcript_result['language'].upper()}** · "
                    f"Total length: **{len(transcript_result['transcript']):,} characters**"
                )
                _render_transcript(transcript_result["transcript"])
                st.markdown("</div>", unsafe_allow_html=True)

            with tab_timeline:
                st.markdown(
                    '<div class="a-card"><div class="a-card-title">⏱️ Segment Timeline</div>',
                    unsafe_allow_html=True,
                )
                st.caption("Each segment shows the timestamp range and the words spoken in that window.")
                if transcript_result["segments"]:
                    _render_segments(transcript_result["segments"])
                    if len(transcript_result["segments"]) > 30:
                        st.caption(
                            f"Showing first 30 of {len(transcript_result['segments'])} segments."
                        )
                else:
                    st.info("No segment data available.")
                st.markdown("</div>", unsafe_allow_html=True)

            # ── Section 5: Suggestions ────────────────────────────────────────
            _render_suggestions(score_result["suggestions"])

            # ── Section 6: Download JSON report ─────────────────────────────
            import json
            report = {
                "communication_score": score_result["communication_score"],
                "interview_grade":     score_result["interview_grade"],
                "score_breakdown": {
                    "fluency_score":    breakdown["fluency_score"],
                    "pace_score":       breakdown["pace_score"],
                    "vocabulary_score": breakdown["vocabulary_score"],
                    "clarity_score":    breakdown["clarity_score"],
                },
                "metrics": {
                    "word_count":          metrics["word_count"],
                    "wpm":                 metrics["wpm"],
                    "wpm_category":        metrics["wpm_category"],
                    "filler_count":        metrics["filler_count"],
                    "filler_details":      metrics["filler_details"],
                    "filler_rate":         metrics["filler_rate"],
                    "unique_words":        metrics["unique_words"],
                    "vocabulary_richness": metrics["vocabulary_richness"],
                    "sentence_count":      metrics["sentence_count"],
                    "avg_sentence_length": metrics["avg_sentence_length"],
                    "duration_fmt":        metrics["duration_fmt"],
                },
                "transcript":  transcript_result["transcript"],
                "language":    transcript_result["language"],
                "suggestions": score_result["suggestions"],
            }
            st.download_button(
                label     = "⬇️ Download Analysis Report (JSON)",
                data      = json.dumps(report, indent=2, ensure_ascii=False),
                file_name = "aspireiq_audio_analysis.json",
                mime      = "application/json",
            )


# ─────────────────────────────────────────────────────────────────────────────
# STANDALONE ENTRY POINT
# Allows: streamlit run modules/audio/audio_page.py
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    st.set_page_config(
        page_title            = "AspireIQ – Audio Analyzer",
        page_icon             = "🎙️",
        layout                = "wide",
        initial_sidebar_state = "collapsed",
    )
    show_audio_page()