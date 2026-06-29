"""
interview_scorer.py
─────────────────────────────────────────────
AspireIQ › modules › audio › interview_scorer.py

RESPONSIBILITY:
  • Accept a CommunicationMetrics dict (from communication_analyzer.py)
  • Apply rule-based scoring across 4 dimensions:
      1. Fluency Score     – based on filler-word rate
      2. Pace Score        – based on WPM category
      3. Vocabulary Score  – based on vocabulary richness
      4. Clarity Score     – based on average sentence length
  • Combine them into an overall Communication Score (0–100)
  • Generate an overall Interview Readiness Grade
  • Generate targeted, actionable improvement suggestions
  • Return everything in one InterviewScore dict

HOW IT CONNECTS:
  audio_page.py
      └── calls score_interview(metrics)
                    └── metrics comes from communication_analyzer.analyze_communication()
                    └── returns InterviewScore {
                            "communication_score": 74,
                            "interview_grade":     "Good",
                            "grade_color":         "#2d9e6b",
                            "fluency_score":       60,
                            "pace_score":          90,
                            "vocabulary_score":    80,
                            "clarity_score":       70,
                            "score_breakdown":     { ... },
                            "suggestions":         [ ... ],
                        }

WHY RULE-BASED?
  Rule-based scoring is:
  • Transparent  – you can see exactly why a score changed
  • Beginner-friendly – no training data or ML model needed
  • Predictable  – same input always gives same output
  • Fast         – runs in microseconds
"""

from typing import TypedDict

try:
    from modules.audio.communication_analyzer import CommunicationMetrics
except ModuleNotFoundError:
    import sys, os
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
    from modules.audio.communication_analyzer import CommunicationMetrics


# ─────────────────────────────────────────────────────────────────────────────
# SCORING WEIGHTS
# The four sub-scores are combined using these weights.
# They must sum to 1.0.
# ─────────────────────────────────────────────────────────────────────────────
WEIGHTS: dict[str, float] = {
    "fluency":    0.35,   # Filler words most strongly affect perceived fluency
    "pace":       0.25,   # Speaking speed matters for clarity and engagement
    "vocabulary": 0.20,   # Word variety signals confidence and preparation
    "clarity":    0.20,   # Sentence length affects how easy you are to follow
}

# ─────────────────────────────────────────────────────────────────────────────
# GRADE TABLE
# Maps score ranges to grade labels, colours, and emojis.
# ─────────────────────────────────────────────────────────────────────────────
GRADE_TABLE: list[dict] = [
    {"min": 85, "grade": "Excellent",       "color": "#1a9c3e", "emoji": "🏆"},
    {"min": 70, "grade": "Good",            "color": "#2d9e6b", "emoji": "✅"},
    {"min": 55, "grade": "Average",         "color": "#e0a820", "emoji": "⚠️"},
    {"min": 40, "grade": "Needs Practice",  "color": "#d45f00", "emoji": "🔧"},
    {"min":  0, "grade": "Needs Work",      "color": "#c0392b", "emoji": "❌"},
]


# ─────────────────────────────────────────────────────────────────────────────
# RETURN TYPE
# ─────────────────────────────────────────────────────────────────────────────
class ScoreBreakdown(TypedDict):
    fluency_score:    int    # 0–100 — how filler-free the speech is
    pace_score:       int    # 0–100 — how well-paced the speech is
    vocabulary_score: int    # 0–100 — vocabulary variety
    clarity_score:    int    # 0–100 — sentence structure clarity


class InterviewScore(TypedDict):
    communication_score: int           # overall weighted score 0–100
    interview_grade:     str           # "Excellent" | "Good" | etc.
    grade_color:         str           # hex colour
    grade_emoji:         str           # emoji
    score_breakdown:     ScoreBreakdown
    suggestions:         list[str]     # actionable tips


# ─────────────────────────────────────────────────────────────────────────────
# PUBLIC FUNCTION
# ─────────────────────────────────────────────────────────────────────────────

def score_interview(metrics: CommunicationMetrics) -> InterviewScore:
    """
    Apply rule-based scoring to communication metrics and return a full
    interview readiness assessment.

    Parameters
    ----------
    metrics : CommunicationMetrics
        Dictionary returned by communication_analyzer.analyze_communication().

    Returns
    -------
    InterviewScore (TypedDict)
        Overall score, grade, sub-score breakdown, and suggestions.

    Scoring Rules (all scores are integers 0–100)
    ──────────────────────────────────────────────
    FLUENCY SCORE  (based on filler rate = fillers per 100 words)
        0–2  fillers/100 words  → 100  (Excellent — virtually filler-free)
        2–4  fillers/100 words  →  75  (Good — normal speech)
        4–7  fillers/100 words  →  50  (Fair — noticeable)
        7–12 fillers/100 words  →  25  (Poor — distracting)
        > 12 fillers/100 words  →   0  (Very poor — hard to follow)

    PACE SCORE  (based on WPM category)
        Ideal Pace      → 100
        Slightly Fast   →  70
        Too Slow        →  50
        Too Fast        →  30

    VOCABULARY SCORE  (based on vocabulary richness = unique/total × 100)
        ≥ 65%   → 100  (high variety — sounds prepared)
        50–65%  →  80
        35–50%  →  60
        20–35%  →  40
        < 20%   →  20  (very repetitive vocabulary)

    CLARITY SCORE  (based on average sentence length)
        10–20 words/sentence → 100  (clear, structured answers)
        8–10  words/sentence →  80
        20–25 words/sentence →  80  (slightly long but ok)
        5–8   words/sentence →  60  (too short / fragmented)
        25–35 words/sentence →  55  (run-on sentences)
        < 5   words/sentence →  40  (very fragmented)
        > 35  words/sentence →  30  (very hard to follow)

    OVERALL SCORE = sum(sub_score × weight for each dimension)
    """

    # ── Guard: handle empty/zero metrics ────────────────────────────────────
    if metrics["word_count"] == 0:
        return _empty_score("No speech content was detected to score.")

    # ── Compute sub-scores ───────────────────────────────────────────────────
    fluency_score    = _score_fluency(metrics["filler_rate"])
    pace_score       = _score_pace(metrics["wpm_category"])
    vocabulary_score = _score_vocabulary(metrics["vocabulary_richness"])
    clarity_score    = _score_clarity(metrics["avg_sentence_length"])

    # ── Compute weighted overall score ───────────────────────────────────────
    raw_score = (
        fluency_score    * WEIGHTS["fluency"]    +
        pace_score       * WEIGHTS["pace"]       +
        vocabulary_score * WEIGHTS["vocabulary"] +
        clarity_score    * WEIGHTS["clarity"]
    )
    communication_score = min(100, max(0, round(raw_score)))

    # ── Determine grade ──────────────────────────────────────────────────────
    grade_info = _get_grade(communication_score)

    # ── Generate suggestions ─────────────────────────────────────────────────
    suggestions = _generate_suggestions(
        metrics          = metrics,
        fluency_score    = fluency_score,
        pace_score       = pace_score,
        vocabulary_score = vocabulary_score,
        clarity_score    = clarity_score,
        overall_score    = communication_score,
    )

    return InterviewScore(
        communication_score = communication_score,
        interview_grade     = grade_info["grade"],
        grade_color         = grade_info["color"],
        grade_emoji         = grade_info["emoji"],
        score_breakdown     = ScoreBreakdown(
            fluency_score    = fluency_score,
            pace_score       = pace_score,
            vocabulary_score = vocabulary_score,
            clarity_score    = clarity_score,
        ),
        suggestions = suggestions,
    )


# ─────────────────────────────────────────────────────────────────────────────
# PRIVATE SCORING FUNCTIONS
# Each returns an integer 0–100.
# ─────────────────────────────────────────────────────────────────────────────

def _score_fluency(filler_rate: float) -> int:
    """Score based on filler words per 100 words spoken."""
    if filler_rate < 2.0:
        return 100
    elif filler_rate < 4.0:
        return 75
    elif filler_rate < 7.0:
        return 50
    elif filler_rate < 12.0:
        return 25
    else:
        return 0


def _score_pace(wpm_category: str) -> int:
    """Score based on the WPM category string from communication_analyzer."""
    pace_scores = {
        "Ideal Pace":     100,
        "Slightly Fast":   70,
        "Too Slow":        50,
        "Too Fast":        30,
        "N/A":             50,   # fallback
    }
    return pace_scores.get(wpm_category, 50)


def _score_vocabulary(richness: float) -> int:
    """Score based on vocabulary richness percentage (unique/total × 100)."""
    if richness >= 65.0:
        return 100
    elif richness >= 50.0:
        return 80
    elif richness >= 35.0:
        return 60
    elif richness >= 20.0:
        return 40
    else:
        return 20


def _score_clarity(avg_sentence_length: float) -> int:
    """Score based on average words per sentence."""
    asl = avg_sentence_length
    if 10.0 <= asl <= 20.0:
        return 100
    elif 8.0 <= asl < 10.0:
        return 80
    elif 20.0 < asl <= 25.0:
        return 80
    elif 5.0 <= asl < 8.0:
        return 60
    elif 25.0 < asl <= 35.0:
        return 55
    elif asl < 5.0:
        return 40
    else:   # > 35
        return 30


def _get_grade(score: int) -> dict:
    """Return grade dict for a given overall score."""
    for entry in GRADE_TABLE:
        if score >= entry["min"]:
            return entry
    return GRADE_TABLE[-1]


# ─────────────────────────────────────────────────────────────────────────────
# SUGGESTION GENERATOR
# Produces specific, actionable feedback tied to the actual metrics.
# ─────────────────────────────────────────────────────────────────────────────

def _generate_suggestions(
    metrics:          CommunicationMetrics,
    fluency_score:    int,
    pace_score:       int,
    vocabulary_score: int,
    clarity_score:    int,
    overall_score:    int,
) -> list[str]:
    """Build a prioritised list of coaching suggestions."""
    tips: list[str] = []

    # ── Overall headline ─────────────────────────────────────────────────────
    if overall_score >= 85:
        tips.append(
            "🏆 Excellent communication! Your speech is fluent, well-paced, and clear. "
            "Focus on deepening your technical content and storytelling for the interview."
        )
    elif overall_score >= 70:
        tips.append(
            "✅ Good communication skills. A few refinements will make your answers "
            "noticeably more polished. See the specific tips below."
        )
    elif overall_score >= 55:
        tips.append(
            "⚠️ Average performance. Interviewers may notice hesitation or pace issues. "
            "Practise the specific areas below before your next mock interview."
        )
    else:
        tips.append(
            "🔧 Your communication needs practice. Record yourself daily for 5 minutes "
            "answering common interview questions. Consistency beats perfection."
        )

    # ── Filler word tips ─────────────────────────────────────────────────────
    if fluency_score < 75:
        top_fillers = list(metrics["filler_details"].items())[:3]
        if top_fillers:
            filler_str = ", ".join(f'"{f}" ({c}×)' for f, c in top_fillers)
            tips.append(
                f"🗣️ Filler words detected: {filler_str}. "
                "Replace them with a 1–2 second PAUSE — silence sounds confident; "
                "fillers sound nervous. Record yourself and listen back."
            )
        if metrics["filler_rate"] > 7.0:
            tips.append(
                "💡 Filler reduction exercise: Record a 1-minute answer, transcribe it, "
                "count fillers, then re-record. Aim to halve the count each attempt. "
                "Awareness is the first step to elimination."
            )

    # ── Pace tips ─────────────────────────────────────────────────────────────
    wpm = metrics["wpm"]
    if pace_score < 70:
        if metrics["wpm_category"] == "Too Fast":
            tips.append(
                f"⏩ You spoke at {wpm} WPM — that's too fast for an interview. "
                "Aim for 120–150 WPM. Try reading a passage aloud and timing yourself. "
                "Slow down at key points to signal importance."
            )
        elif metrics["wpm_category"] == "Slightly Fast":
            tips.append(
                f"⏩ Your pace ({wpm} WPM) is slightly fast. Slow down by 10–15%. "
                "Pause after making key points — it gives the interviewer time to absorb "
                "what you said and makes you sound more authoritative."
            )
        elif metrics["wpm_category"] == "Too Slow":
            tips.append(
                f"⏸️ You spoke at {wpm} WPM — that's slower than ideal (100–160 WPM). "
                "Practise answering questions with a timer. Aim to fill 90 seconds per "
                "answer without trailing off or long pauses."
            )

    # ── Vocabulary tips ───────────────────────────────────────────────────────
    if vocabulary_score < 60:
        tips.append(
            f"📚 Vocabulary richness: {metrics['vocabulary_richness']}% unique words. "
            "Repetitive vocabulary can signal lack of preparation. "
            "Prepare 3–5 synonyms for common words you use (e.g. 'good' → 'effective', "
            "'strong', 'robust', 'solid'). Review your answers before the interview."
        )

    # ── Sentence clarity tips ─────────────────────────────────────────────────
    asl = metrics["avg_sentence_length"]
    if clarity_score < 70:
        if asl > 25:
            tips.append(
                f"📝 Your answers average {asl:.0f} words per sentence — quite long. "
                "Break long answers into shorter sentences. Use the STAR format: "
                "Situation → Task → Action → Result. Each point = one clear sentence."
            )
        elif asl < 8:
            tips.append(
                f"📝 Your average sentence length ({asl:.0f} words) is short and fragmented. "
                "Build fuller answers using the STAR technique. Aim for complete thoughts "
                "with 10–20 words per sentence to sound structured and confident."
            )

    # ── Content length tips ───────────────────────────────────────────────────
    if metrics["word_count"] < 80:
        tips.append(
            f"⏱️ Your answer was only {metrics['word_count']} words ({metrics['duration_fmt']}). "
            "Most interview answers should be 1.5–2.5 minutes (150–300 words). "
            "Add a specific example, metric, or outcome to extend your answer."
        )
    elif metrics["word_count"] > 400:
        tips.append(
            f"⏱️ Your answer was {metrics['word_count']} words ({metrics['duration_fmt']}). "
            "Aim for 1.5–2.5 minutes per answer. "
            "Interviewers appreciate concise, well-structured responses over lengthy monologues."
        )

    # ── Practice tip (always included) ───────────────────────────────────────
    tips.append(
        "🎯 Practice strategy: Use the STAR method (Situation, Task, Action, Result) "
        "for every behavioural question. Record yourself on your phone, watch it back, "
        "and identify one thing to fix per session. 10 minutes of deliberate practice "
        "daily produces noticeable improvement within a week."
    )

    return tips


def _empty_score(reason: str) -> InterviewScore:
    """Return a zero-score result with a single explanatory suggestion."""
    return InterviewScore(
        communication_score = 0,
        interview_grade     = "N/A",
        grade_color         = "#95a5a6",
        grade_emoji         = "ℹ️",
        score_breakdown     = ScoreBreakdown(
            fluency_score    = 0,
            pace_score       = 0,
            vocabulary_score = 0,
            clarity_score    = 0,
        ),
        suggestions = [reason],
    )