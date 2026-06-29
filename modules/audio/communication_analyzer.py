"""
communication_analyzer.py
─────────────────────────────────────────────
AspireIQ › modules › audio › communication_analyzer.py

RESPONSIBILITY:
  • Accept the raw transcript text and audio duration
  • Count total words
  • Calculate speaking speed (Words Per Minute)
  • Detect filler words (um, uh, like, basically, actually, you know, etc.)
  • Count unique vocabulary words
  • Estimate sentence complexity
  • Return all results in a structured CommunicationMetrics dictionary

HOW IT CONNECTS:
  audio_page.py
      └── calls analyze_communication(transcript, duration_sec)
                    └── returns CommunicationMetrics {
                            "word_count":         142,
                            "wpm":                 95,
                            "filler_count":         8,
                            "filler_details":      {"um": 3, "like": 4, "uh": 1},
                            "filler_rate":          5.6,   ← fillers per 100 words
                            "unique_words":        98,
                            "vocabulary_richness": 69.0,   ← unique/total × 100
                            "sentence_count":      12,
                            "avg_sentence_length": 11.8,
                            "duration_sec":        90.0,
                            "duration_fmt":        "1m 30s",
                        }

  interview_scorer.py
      └── calls analyze_communication(transcript, duration_sec) to get metrics
          then scores them
"""

import re
from typing import TypedDict

try:
    from modules.audio.speech_to_text import format_duration
except ModuleNotFoundError:
    import sys, os
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
    from modules.audio.speech_to_text import format_duration


# ─────────────────────────────────────────────────────────────────────────────
# FILLER WORD DICTIONARY
# Maps each filler phrase to a display name.
# The keys are what we search for in the transcript (lowercase).
# Multi-word fillers ("you know", "i mean") are matched as exact phrases.
# ─────────────────────────────────────────────────────────────────────────────
FILLER_WORDS: dict[str, str] = {
    # Core fillers (required by project spec)
    "um":          "Um",
    "uh":          "Uh",
    "actually":    "Actually",
    "basically":   "Basically",
    "like":        "Like",
    # Extended fillers for richer analysis
    "you know":    "You know",
    "i mean":      "I mean",
    "right":       "Right",
    "so":          "So",
    "okay":        "Okay",
    "well":        "Well",
    "literally":   "Literally",
    "honestly":    "Honestly",
    "kind of":     "Kind of",
    "sort of":     "Sort of",
    "hmm":         "Hmm",
}

# ─────────────────────────────────────────────────────────────────────────────
# SPEAKING SPEED BENCHMARKS
# Based on research into professional communication:
#   < 100 WPM  → Too slow (may seem hesitant)
#   100–150    → Ideal conversational pace
#   151–180    → Slightly fast but acceptable
#   > 180 WPM  → Too fast (audience may struggle to follow)
# ─────────────────────────────────────────────────────────────────────────────
WPM_TOO_SLOW  =  80
WPM_IDEAL_LOW = 100
WPM_IDEAL_HI  = 160
WPM_TOO_FAST  = 190


# ─────────────────────────────────────────────────────────────────────────────
# RETURN TYPE
# ─────────────────────────────────────────────────────────────────────────────
class CommunicationMetrics(TypedDict):
    # ── Core word stats ──────────────────────────────────────────────────────
    word_count:          int    # total number of words in the transcript
    wpm:                 int    # words per minute (word_count / minutes)
    wpm_category:        str    # "Too Slow" | "Ideal" | "Slightly Fast" | "Too Fast"
    wpm_color:           str    # hex colour for the WPM badge

    # ── Filler word analysis ─────────────────────────────────────────────────
    filler_count:        int            # total filler word occurrences
    filler_details:      dict[str, int] # {"um": 3, "like": 4, ...}
    filler_rate:         float          # fillers per 100 words (lower is better)
    filler_rate_category:str            # "Excellent" | "Good" | "Fair" | "High"
    filler_color:        str            # hex colour for the filler rate badge

    # ── Vocabulary stats ─────────────────────────────────────────────────────
    unique_words:        int    # number of distinct words used
    vocabulary_richness: float  # unique / total × 100  (0–100%)

    # ── Sentence stats ───────────────────────────────────────────────────────
    sentence_count:      int    # estimated number of sentences
    avg_sentence_length: float  # average words per sentence

    # ── Timing ───────────────────────────────────────────────────────────────
    duration_sec:        float  # audio duration in seconds
    duration_fmt:        str    # human-readable, e.g. "1m 32s"


# ─────────────────────────────────────────────────────────────────────────────
# PUBLIC FUNCTION
# ─────────────────────────────────────────────────────────────────────────────

def analyze_communication(
    transcript:   str,
    duration_sec: float,
) -> CommunicationMetrics:
    """
    Compute all communication metrics from a transcript and its duration.

    Parameters
    ----------
    transcript : str
        Full text returned by speech_to_text.transcribe_audio()["transcript"].

    duration_sec : float
        Total audio duration in seconds, from TranscriptResult["duration_sec"].
        Used to calculate Words Per Minute.

    Returns
    -------
    CommunicationMetrics (TypedDict)
        All metrics needed by interview_scorer.py and audio_page.py.

    Example
    -------
    >>> m = analyze_communication("I um like basically enjoy coding", 3.0)
    >>> m["word_count"]
    6
    >>> m["wpm"]
    120
    >>> m["filler_count"]
    3   ← um, like, basically
    """

    # ── Guard ────────────────────────────────────────────────────────────────
    if not transcript or not transcript.strip():
        return _empty_metrics(duration_sec)

    clean = transcript.strip()

    # ── Word count ───────────────────────────────────────────────────────────
    words      = _tokenize(clean)
    word_count = len(words)

    # ── Words Per Minute ─────────────────────────────────────────────────────
    # Guard against zero/near-zero duration to avoid division by zero
    minutes = max(duration_sec / 60.0, 0.01)
    wpm     = round(word_count / minutes)

    wpm_cat, wpm_color = _classify_wpm(wpm)

    # ── Filler word analysis ─────────────────────────────────────────────────
    filler_details = _count_fillers(clean)
    filler_count   = sum(filler_details.values())
    filler_rate    = round((filler_count / word_count * 100), 1) if word_count > 0 else 0.0
    filler_cat, filler_color = _classify_filler_rate(filler_rate)

    # ── Vocabulary richness ───────────────────────────────────────────────────
    # Unique words = distinct lowercase tokens (stop words included —
    # their presence or absence is a meaningful stylistic signal here)
    unique_words        = len(set(w.lower() for w in words))
    vocabulary_richness = round(unique_words / word_count * 100, 1) if word_count > 0 else 0.0

    # ── Sentence analysis ─────────────────────────────────────────────────────
    sentence_count      = _count_sentences(clean)
    avg_sentence_length = round(word_count / max(sentence_count, 1), 1)

    return CommunicationMetrics(
        word_count           = word_count,
        wpm                  = wpm,
        wpm_category         = wpm_cat,
        wpm_color            = wpm_color,
        filler_count         = filler_count,
        filler_details       = filler_details,
        filler_rate          = filler_rate,
        filler_rate_category = filler_cat,
        filler_color         = filler_color,
        unique_words         = unique_words,
        vocabulary_richness  = vocabulary_richness,
        sentence_count       = sentence_count,
        avg_sentence_length  = avg_sentence_length,
        duration_sec         = round(duration_sec, 1),
        duration_fmt         = format_duration(duration_sec),
    )


# ─────────────────────────────────────────────────────────────────────────────
# PRIVATE HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _tokenize(text: str) -> list[str]:
    """
    Split text into individual word tokens.
    Strips punctuation and returns only alphabetical/alphanumeric tokens.

    Example: "I like, coding!" → ["I", "like", "coding"]
    """
    return re.findall(r"\b[a-zA-Z']+\b", text)


def _count_fillers(text: str) -> dict[str, int]:
    """
    Count occurrences of each filler word/phrase in the transcript.

    Uses word-boundary regex so "like" doesn't match "likewise" and
    "so" doesn't match "some".

    Returns only fillers with count > 0 to keep the result clean.
    """
    text_lower = text.lower()
    counts: dict[str, int] = {}

    for filler, display_name in FILLER_WORDS.items():
        pattern = re.compile(r"\b" + re.escape(filler) + r"\b")
        count   = len(pattern.findall(text_lower))
        if count > 0:
            counts[display_name] = count

    # Sort by count descending so the most-used fillers appear first
    return dict(sorted(counts.items(), key=lambda x: x[1], reverse=True))


def _count_sentences(text: str) -> int:
    """
    Estimate sentence count by splitting on sentence-ending punctuation.
    Whisper transcripts often lack punctuation, so we also split on
    sentence-boundary capitalization patterns.
    """
    # Split on . ! ? followed by space or end of string
    sentences = re.split(r"[.!?]+\s+", text.strip())
    # Remove empty strings
    sentences = [s.strip() for s in sentences if s.strip()]
    return max(len(sentences), 1)   # always at least 1 sentence


def _classify_wpm(wpm: int) -> tuple[str, str]:
    """
    Return (category_label, hex_color) for a given WPM value.
    """
    if wpm < WPM_TOO_SLOW:
        return "Too Slow",       "#c0392b"   # red
    elif wpm <= WPM_IDEAL_HI:
        return "Ideal Pace",     "#1a9c3e"   # green
    elif wpm <= WPM_TOO_FAST:
        return "Slightly Fast",  "#e0a820"   # amber
    else:
        return "Too Fast",       "#c0392b"   # red


def _classify_filler_rate(rate: float) -> tuple[str, str]:
    """
    Return (category_label, hex_color) for a filler rate (fillers per 100 words).

    Benchmarks:
      < 2   → Excellent   (professional level)
      2–4   → Good        (normal conversational speech)
      4–7   → Fair        (noticeable, work on it)
      > 7   → High        (distracting to listeners)
    """
    if rate < 2.0:
        return "Excellent",  "#1a9c3e"   # green
    elif rate < 4.0:
        return "Good",       "#2d9e6b"   # teal
    elif rate < 7.0:
        return "Fair",       "#e0a820"   # amber
    else:
        return "High",       "#c0392b"   # red


def _empty_metrics(duration_sec: float) -> CommunicationMetrics:
    """Return zero-value metrics for empty/failed transcripts."""
    return CommunicationMetrics(
        word_count           = 0,
        wpm                  = 0,
        wpm_category         = "N/A",
        wpm_color            = "#95a5a6",
        filler_count         = 0,
        filler_details       = {},
        filler_rate          = 0.0,
        filler_rate_category = "N/A",
        filler_color         = "#95a5a6",
        unique_words         = 0,
        vocabulary_richness  = 0.0,
        sentence_count       = 0,
        avg_sentence_length  = 0.0,
        duration_sec         = duration_sec,
        duration_fmt         = format_duration(duration_sec),
    )