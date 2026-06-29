"""
candidate_pipeline.py
─────────────────────────────────────────────────────────────────────────────
AspireIQ › integration › candidate_pipeline.py

WHAT THIS FILE DOES
────────────────────
Orchestration only. Zero new analysis logic.

Calls each existing module in sequence, packages every result into one
CandidateAssessment TypedDict, and writes it to st.session_state so both
dashboard.py and every sidebar module page stay in sync automatically.

PIPELINE SEQUENCE
──────────────────
  PDF ─► pdf_loader + skill_extractor    → ResumeSection
       ─► ats_calculator                 → AtsSection
       ─► similarity_calculator          → MatcherSection
       ─► skill_gap_analyzer   (if avail)→ SkillGapSection
       ─► audio modules        (if given)→ AudioSection
       ─► placement_engine     (if avail)→ ScoringSection
       ─► feedback_generator   (if avail)→ FeedbackSection
       ─► _compute_overall()             → OverallScores
       → CandidateAssessment
"""

from __future__ import annotations
import importlib
from datetime import datetime
from typing   import TypedDict, Optional
import streamlit as st

# ── Always-present imports ────────────────────────────────────────────────────
from modules.resume.pdf_loader             import load_pdf
from modules.resume.skill_extractor        import extract_skills
from modules.ats.ats_calculator            import calculate_ats_score
from modules.matcher.similarity_calculator import compute_match


def _try_import(path: str, symbol: str):
    """Import symbol from path, return None if module is missing."""
    try:
        return getattr(importlib.import_module(path), symbol, None)
    except (ImportError, ModuleNotFoundError):
        return None


# Optional modules
_transcribe_audio        = _try_import("modules.audio.speech_to_text",          "transcribe_audio")
_analyze_communication   = _try_import("modules.audio.communication_analyzer",  "analyze_communication")
_score_interview         = _try_import("modules.audio.interview_scorer",         "score_interview")
_analyze_skill_gap       = _try_import("modules.skill_gap.skill_gap_analyzer",  "analyze_skill_gap")
_compute_placement_score = _try_import("modules.scoring.placement_engine",      "compute_placement_score")
_generate_feedback       = _try_import("modules.feedback.feedback_generator",   "generate_feedback")


# ─────────────────────────────────────────────────────────────────────────────
# SECTION TYPEDDICTS  – one per module
# ─────────────────────────────────────────────────────────────────────────────

class ResumeSection(TypedDict):
    text: str; skills: list[str]; education: list[str]
    projects: list[str]; word_count: int

class AtsSection(TypedDict):
    score: int; grade: str; color: str; emoji: str
    jd_keywords: list[str]; matched: list[str]
    missing: list[str]; suggestions: list[str]

class MatcherSection(TypedDict):
    percentage: int; raw_score: float; category: str
    color: str; bar_color: str; emoji: str
    top_resume_terms: list[str]; top_jd_terms: list[str]
    common_terms: list[str]; suggestions: list[str]

class SkillGapSection(TypedDict):
    target_role: str; required_skills: list[str]
    matched_skills: list[str]; missing_skills: list[str]
    gap_score: int; recommendations: list[str]

class AudioSection(TypedDict):
    transcript: str; language: str; duration_fmt: str
    word_count: int; wpm: int; wpm_category: str
    filler_count: int; filler_details: dict[str, int]
    filler_rate: float; vocabulary_richness: float
    communication_score: int; interview_grade: str
    grade_color: str; grade_emoji: str
    score_breakdown: dict[str, int]; suggestions: list[str]

class ScoringSection(TypedDict):
    placement_score: int; readiness_grade: str
    readiness_color: str; dimension_scores: dict[str, int]

class FeedbackSection(TypedDict):
    summary: str; strengths: list[str]
    improvements: list[str]; action_items: list[str]

class OverallScores(TypedDict):
    resume_completeness: int; ats_score: int; match_score: int
    skill_gap_score: int; communication_score: int
    overall_score: int; overall_grade: str
    overall_color: str; overall_emoji: str

class CandidateAssessment(TypedDict):
    candidate_name: str; target_role: str
    jd_snippet: str; timestamp: str
    resume: ResumeSection; ats: AtsSection
    matcher: MatcherSection
    skill_gap: Optional[SkillGapSection]
    audio: Optional[AudioSection]
    scoring: Optional[ScoringSection]
    feedback: Optional[FeedbackSection]
    scores: OverallScores
    has_audio: bool; has_skill_gap: bool
    has_scoring: bool; has_feedback: bool
    modules_run: list[str]


# ─────────────────────────────────────────────────────────────────────────────
# WEIGHT TABLES  (must each sum to 1.0)
# ─────────────────────────────────────────────────────────────────────────────
_W = {
    "base": {
        "resume_completeness": 0.20,
        "ats_score":           0.45,
        "match_score":         0.35,
    },
    "with_audio": {
        "resume_completeness": 0.15,
        "ats_score":           0.35,
        "match_score":         0.25,
        "communication_score": 0.25,
    },
    "with_gap": {
        "resume_completeness": 0.15,
        "ats_score":           0.30,
        "match_score":         0.25,
        "skill_gap_score":     0.30,
    },
    "full": {
        "resume_completeness": 0.10,
        "ats_score":           0.25,
        "match_score":         0.20,
        "skill_gap_score":     0.25,
        "communication_score": 0.20,
    },
}

_GRADES = [
    {"min": 85, "grade": "Excellent",  "color": "#1a9c3e", "emoji": "🏆"},
    {"min": 70, "grade": "Good",       "color": "#2d9e6b", "emoji": "✅"},
    {"min": 55, "grade": "Average",    "color": "#e0a820", "emoji": "⚠️"},
    {"min": 40, "grade": "Needs Work", "color": "#d45f00", "emoji": "🔧"},
    {"min":  0, "grade": "Poor",       "color": "#c0392b", "emoji": "❌"},
]


# ─────────────────────────────────────────────────────────────────────────────
# STEP RUNNERS
# ─────────────────────────────────────────────────────────────────────────────

def _step_resume(pdf) -> ResumeSection:
    raw = load_pdf(pdf)
    if not raw.strip():
        raise ValueError("No text extracted. Upload a text-based PDF (not a scan).")
    info = extract_skills(raw)
    return ResumeSection(text=raw, skills=info["skills"],
        education=info["education"], projects=info["projects"],
        word_count=len(raw.split()))


def _step_ats(skills: list[str], jd: str) -> AtsSection:
    r = calculate_ats_score(skills, jd)
    return AtsSection(score=r["score"], grade=r["grade"], color=r["color"],
        emoji=r["emoji"], jd_keywords=r["jd_keywords"], matched=r["matched"],
        missing=r["missing"], suggestions=r["suggestions"])


def _step_matcher(text: str, jd: str) -> MatcherSection:
    r = compute_match(text, jd)
    return MatcherSection(percentage=r["percentage"], raw_score=r["raw_score"],
        category=r["category"], color=r["color"], bar_color=r["bar_color"],
        emoji=r["emoji"], top_resume_terms=r["top_resume_terms"],
        top_jd_terms=r["top_jd_terms"], common_terms=r["common_terms"],
        suggestions=r["suggestions"])


def _step_skill_gap(skills: list[str], role: str, jd: str) -> Optional[SkillGapSection]:
    if not _analyze_skill_gap:
        return None
    try:
        r = _analyze_skill_gap(candidate_skills=skills, target_role=role, jd_text=jd)
        return SkillGapSection(target_role=r.get("target_role", role),
            required_skills=r.get("required_skills", []),
            matched_skills=r.get("matched_skills", []),
            missing_skills=r.get("missing_skills", []),
            gap_score=r.get("gap_score", 50),
            recommendations=r.get("recommendations", []))
    except Exception:
        return None


def _step_audio(audio_file) -> Optional[AudioSection]:
    if None in (_transcribe_audio, _analyze_communication, _score_interview):
        return None
    try:
        tr  = _transcribe_audio(audio_file)
        met = _analyze_communication(tr["transcript"], tr["duration_sec"])
        sc  = _score_interview(met)
        return AudioSection(
            transcript=tr["transcript"], language=tr["language"],
            duration_fmt=met["duration_fmt"], word_count=met["word_count"],
            wpm=met["wpm"], wpm_category=met["wpm_category"],
            filler_count=met["filler_count"], filler_details=met["filler_details"],
            filler_rate=met["filler_rate"], vocabulary_richness=met["vocabulary_richness"],
            communication_score=sc["communication_score"],
            interview_grade=sc["interview_grade"], grade_color=sc["grade_color"],
            grade_emoji=sc["grade_emoji"], score_breakdown=dict(sc["score_breakdown"]),
            suggestions=sc["suggestions"])
    except Exception:
        return None


def _step_scoring(data: dict) -> Optional[ScoringSection]:
    if not _compute_placement_score:
        return None
    try:
        r = _compute_placement_score(data)
        return ScoringSection(placement_score=r.get("placement_score", 0),
            readiness_grade=r.get("readiness_grade", "N/A"),
            readiness_color=r.get("readiness_color", "#95a5a6"),
            dimension_scores=r.get("dimension_scores", {}))
    except Exception:
        return None


def _step_feedback(data: dict) -> Optional[FeedbackSection]:
    if not _generate_feedback:
        return None
    try:
        r = _generate_feedback(data)
        return FeedbackSection(summary=r.get("summary", ""),
            strengths=r.get("strengths", []),
            improvements=r.get("improvements", []),
            action_items=r.get("action_items", []))
    except Exception:
        return None


# ─────────────────────────────────────────────────────────────────────────────
# SCORING HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _resume_completeness(r: ResumeSection) -> int:
    s  = 0
    wc = r["word_count"]
    if wc >= 500: s += 30
    elif wc >= 300: s += 20
    elif wc >= 150: s += 10
    n = len(r["skills"])
    if n >= 10: s += 25
    elif n >= 5: s += 18
    elif n >= 2: s += 10
    if r["education"]: s += 20
    p = len(r["projects"])
    if p >= 3: s += 25
    elif p >= 1: s += 15
    return min(100, s)


def _compute_overall(rc, ats, match, gap, comm, has_audio, has_gap) -> OverallScores:
    key = ("full" if has_audio and has_gap
           else "with_audio" if has_audio
           else "with_gap"   if has_gap
           else "base")
    vals = dict(resume_completeness=rc, ats_score=ats, match_score=match,
                skill_gap_score=gap, communication_score=comm)
    raw  = sum(vals[k] * v for k, v in _W[key].items())
    overall = min(100, max(0, round(raw)))
    g = next((g for g in _GRADES if overall >= g["min"]), _GRADES[-1])
    return OverallScores(resume_completeness=rc, ats_score=ats, match_score=match,
        skill_gap_score=gap, communication_score=comm,
        overall_score=overall, overall_grade=g["grade"],
        overall_color=g["color"], overall_emoji=g["emoji"])


# ─────────────────────────────────────────────────────────────────────────────
# PUBLIC ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

def run_pipeline(uploaded_pdf, jd_text: str, target_role: str,
                 uploaded_audio=None) -> CandidateAssessment:
    """
    Run the complete candidate assessment pipeline.

    Parameters
    ----------
    uploaded_pdf    Streamlit UploadedFile  — candidate's PDF resume
    jd_text         str                     — full job description text
    target_role     str                     — e.g. "Data Scientist"
    uploaded_audio  UploadedFile | None     — interview audio (optional)

    Returns
    -------
    CandidateAssessment — also written to st.session_state["assessment"]
    """
    if uploaded_pdf is None:
        raise ValueError("Please upload a PDF resume.")
    if not jd_text or not jd_text.strip():
        raise ValueError("Please paste a job description.")

    target_role    = (target_role or "Not specified").strip()
    candidate_name = (uploaded_pdf.name.replace(".pdf", "")
                      .replace("_", " ").replace("-", " ").title())
    modules_run: list[str] = []

    # Step 1
    resume = _step_resume(uploaded_pdf)
    modules_run.append("📄 Resume Analyzer")
    st.session_state.update(resume_text=resume["text"],
        resume_name=uploaded_pdf.name, resume_skills=resume["skills"])
    for k in ("ats_result", "matcher_result", "audio_result", "assessment"):
        st.session_state.pop(k, None)

    # Step 2
    ats = _step_ats(resume["skills"], jd_text)
    st.session_state["ats_result"] = dict(ats)
    modules_run.append("🎯 ATS Score Calculator")

    # Step 3
    matcher = _step_matcher(resume["text"], jd_text)
    st.session_state["matcher_result"] = dict(matcher)
    modules_run.append("🔍 Resume Matcher")

    # Step 4 (optional)
    skill_gap = _step_skill_gap(resume["skills"], target_role, jd_text)
    has_gap   = skill_gap is not None
    if has_gap:
        modules_run.append("📊 Skill Gap Analyzer")

    # Step 5 (optional)
    has_audio = uploaded_audio is not None
    audio: Optional[AudioSection] = None
    if has_audio:
        audio     = _step_audio(uploaded_audio)
        has_audio = audio is not None
        if has_audio:
            modules_run.append("🎙️ Interview Audio Analyzer")

    # Step 6 (optional)
    interim  = dict(resume=resume, ats=ats, matcher=matcher,
                    skill_gap=skill_gap, audio=audio)
    scoring  = _step_scoring(interim)
    feedback = _step_feedback(interim)
    if scoring:  modules_run.append("⭐ Placement Readiness Engine")
    if feedback: modules_run.append("💬 Feedback Generator")

    # Overall
    rc     = _resume_completeness(resume)
    scores = _compute_overall(
        rc, ats["score"], matcher["percentage"],
        skill_gap["gap_score"] if skill_gap else 100,
        audio["communication_score"] if audio else 0,
        has_audio, has_gap)

    assessment = CandidateAssessment(
        candidate_name=candidate_name, target_role=target_role,
        jd_snippet=jd_text[:200].strip(),
        timestamp=datetime.now().strftime("%d %b %Y, %I:%M %p"),
        resume=resume, ats=ats, matcher=matcher,
        skill_gap=skill_gap, audio=audio, scoring=scoring, feedback=feedback,
        scores=scores, has_audio=has_audio, has_skill_gap=has_gap,
        has_scoring=scoring is not None, has_feedback=feedback is not None,
        modules_run=modules_run)

    st.session_state["assessment"] = assessment
    return assessment