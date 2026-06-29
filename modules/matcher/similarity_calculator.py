"""
similarity_calculator.py
─────────────────────────────────────────────
AspireIQ › modules › matcher › similarity_calculator.py

WHAT IS COSINE SIMILARITY?  (explained for beginners)
─────────────────────────────────────────────────────
Imagine two documents as arrows (vectors) in a high-dimensional space
where each dimension represents one word.

• If both arrows point in the SAME direction → they contain similar words
  → cosine of the angle between them = 1.0  → 100% similar

• If they point in COMPLETELY DIFFERENT directions → nothing in common
  → cosine of the angle = 0.0  → 0% similar

Cosine similarity is better than counting word overlaps because it
accounts for document length — a long resume and a short JD can still
score high if they talk about the same topics.

RESPONSIBILITY:
  • Call tfidf_matcher.build_tfidf_vectors() to get the two vectors
  • Compute cosine similarity between them
  • Map the raw score (0.0 – 1.0) to a percentage (0 – 100)
  • Determine the match category (Excellent / Good / Average / Needs Improvement)
  • Generate suggestions based on the score and content
  • Return everything in one MatcherResult dictionary

HOW IT CONNECTS:
  matcher_page.py
      └── calls compute_match(resume_text, jd_text)
                    │
                    ├── calls tfidf_matcher.build_tfidf_vectors()
                    │          └── returns (resume_vec, jd_vec, vectorizer)
                    │
                    ├── calls sklearn cosine_similarity(resume_vec, jd_vec)
                    │
                    └── returns MatcherResult {
                            "percentage":    82,
                            "category":      "Good Match",
                            "color":         "#2d9e6b",
                            "emoji":         "✅",
                            "top_resume_terms": [...],
                            "top_jd_terms":     [...],
                            "common_terms":     [...],
                            "suggestions":   [...]
                        }
"""

from typing import TypedDict

from sklearn.metrics.pairwise import cosine_similarity
# cosine_similarity(A, B):
#   Given two sparse/dense matrices A and B (each with the same number
#   of columns), it returns a matrix of similarity scores.
#   For A.shape=(1,N) and B.shape=(1,N), the result is a (1×1) matrix;
#   we extract the single float from it.

try:
    from modules.matcher.tfidf_matcher import build_tfidf_vectors, get_top_tfidf_terms
except ModuleNotFoundError:
    import sys, os
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
    from modules.matcher.tfidf_matcher import build_tfidf_vectors, get_top_tfidf_terms


# ─────────────────────────────────────────────────────────────────────────────
# MATCH CATEGORY TABLE
# Mirrors the thresholds specified in the project requirements.
# ─────────────────────────────────────────────────────────────────────────────
CATEGORY_TABLE: list[dict] = [
    {
        "min":      90,
        "category": "Excellent Match",
        "color":    "#1a9c3e",          # dark green
        "emoji":    "🏆",
        "bar_color":"#27ae60",
    },
    {
        "min":      75,
        "category": "Good Match",
        "color":    "#2d9e6b",          # teal green
        "emoji":    "✅",
        "bar_color":"#2ecc71",
    },
    {
        "min":      60,
        "category": "Average Match",
        "color":    "#d4a017",          # amber
        "emoji":    "⚠️",
        "bar_color":"#f39c12",
    },
    {
        "min":       0,
        "category": "Needs Improvement",
        "color":    "#c0392b",          # red
        "emoji":    "❌",
        "bar_color":"#e74c3c",
    },
]


# ─────────────────────────────────────────────────────────────────────────────
# RETURN TYPE
# ─────────────────────────────────────────────────────────────────────────────
class MatcherResult(TypedDict):
    percentage:       int           # 0–100 match score
    raw_score:        float         # raw cosine score 0.0–1.0 (for debugging)
    category:         str           # "Excellent Match" | "Good Match" | etc.
    color:            str           # hex colour for the UI
    bar_color:        str           # hex colour for the progress bar
    emoji:            str           # emoji matching the category
    top_resume_terms: list[str]     # top keywords in the resume
    top_jd_terms:     list[str]     # top keywords in the JD
    common_terms:     list[str]     # terms that appear in both
    suggestions:      list[str]     # actionable improvement tips


# ─────────────────────────────────────────────────────────────────────────────
# PUBLIC FUNCTION
# ─────────────────────────────────────────────────────────────────────────────

def compute_match(
    resume_text: str,
    jd_text:     str,
) -> MatcherResult:
    """
    Run the full TF-IDF + Cosine Similarity pipeline and return a result
    dict with everything the UI needs.

    Parameters
    ----------
    resume_text : str
        Full resume text from st.session_state["resume_text"].
        Set by resume_page.py after the user uploads their PDF.

    jd_text : str
        Job description text pasted by the user in matcher_page.py.

    Returns
    -------
    MatcherResult (TypedDict)
        See class definition above for all keys.

    How the percentage is calculated
    ----------------------------------
    1. Build TF-IDF vectors for both texts.
    2. cosine_similarity(resume_vec, jd_vec) → raw score in [0.0, 1.0].
    3. Multiply by 100 and round to get an integer percentage.

    Note on TF-IDF cosine similarity vs keyword ATS score
    -------------------------------------------------------
    • ATS score (ats_calculator.py)  = exact keyword matching — "does Python
      appear in the resume?"  Binary yes/no per keyword.
    • Matcher score (this file)      = semantic/statistical similarity — how
      closely does the OVERALL content of the resume align with the JD?
    Both approaches are complementary and give different insights.
    """

    # ── Step 1: Build TF-IDF vectors ────────────────────────────────────────
    # This may raise ValueError if either text is empty — let it bubble up
    # to matcher_page.py so the UI can display a friendly error.
    resume_vec, jd_vec, vectorizer = build_tfidf_vectors(resume_text, jd_text)

    # ── Step 2: Compute cosine similarity ────────────────────────────────────
    # cosine_similarity returns a 2D array [[score]]; extract the float
    raw_score: float = float(cosine_similarity(resume_vec, jd_vec)[0][0])

    # Convert to integer percentage (0–100)
    percentage: int = min(100, round(raw_score * 100))

    # ── Step 3: Determine category ───────────────────────────────────────────
    cat_info = _get_category(percentage)

    # ── Step 4: Extract top terms for insight panels ─────────────────────────
    top_resume_terms = get_top_tfidf_terms(vectorizer, resume_vec, top_n=20)
    top_jd_terms     = get_top_tfidf_terms(vectorizer, jd_vec,     top_n=20)

    # Common terms = words that appear in BOTH top lists
    # These are the concepts that make the resume relevant to this JD
    resume_set = set(top_resume_terms)
    jd_set     = set(top_jd_terms)
    common_terms = sorted(resume_set & jd_set)

    # ── Step 5: Generate suggestions ────────────────────────────────────────
    suggestions = _generate_suggestions(
        percentage    = percentage,
        top_jd_terms  = top_jd_terms,
        common_terms  = common_terms,
        resume_text   = resume_text,
    )

    return MatcherResult(
        percentage       = percentage,
        raw_score        = round(raw_score, 4),
        category         = cat_info["category"],
        color            = cat_info["color"],
        bar_color        = cat_info["bar_color"],
        emoji            = cat_info["emoji"],
        top_resume_terms = top_resume_terms[:15],
        top_jd_terms     = top_jd_terms[:15],
        common_terms     = common_terms,
        suggestions      = suggestions,
    )


# ─────────────────────────────────────────────────────────────────────────────
# PRIVATE HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _get_category(percentage: int) -> dict:
    """Return the category dict (label, color, emoji) for a given score."""
    for entry in CATEGORY_TABLE:
        if percentage >= entry["min"]:
            return entry
    return CATEGORY_TABLE[-1]   # fallback


def _generate_suggestions(
    percentage:   int,
    top_jd_terms: list[str],
    common_terms: list[str],
    resume_text:  str,
) -> list[str]:
    """
    Generate 4–6 actionable, specific suggestions based on the match
    score and content of the JD vs resume.
    """
    tips: list[str] = []
    resume_lower = resume_text.lower()

    # ── Tip 1: Score-level headline ──────────────────────────────────────────
    if percentage >= 90:
        tips.append(
            "🏆 Excellent content alignment! Your resume strongly mirrors the "
            "language and topics in this job description. "
            "Focus on interview preparation — you're very likely to pass ATS screening."
        )
    elif percentage >= 75:
        tips.append(
            "✅ Good match! Your resume covers many of the key topics in the JD. "
            "Refine your language to more closely mirror the JD's wording — "
            "ATS systems often do exact-phrase matching."
        )
    elif percentage >= 60:
        tips.append(
            "⚠️ Average match. The topics partially overlap, but the JD uses "
            "different terminology than your resume. Try rewriting some bullet "
            "points to use the exact phrases from the JD."
        )
    else:
        tips.append(
            "❌ Low similarity score. Your resume content is significantly different "
            "from what this job requires. Consider tailoring this resume specifically "
            "for this role — do not use a generic resume."
        )

    # ── Tip 2: Mirror JD language ────────────────────────────────────────────
    # Find top JD terms that are NOT in the resume text at all
    missing_jd_terms = [
        t for t in top_jd_terms
        if t not in resume_lower and len(t) > 3
    ][:5]

    if missing_jd_terms:
        terms_str = ", ".join(f'"{t}"' for t in missing_jd_terms)
        tips.append(
            f"📝 Mirror the JD's language: The following key terms from the JD were "
            f"not found in your resume: {terms_str}. "
            "Add them naturally in your skills section or project descriptions."
        )

    # ── Tip 3: Common terms (strengths) ─────────────────────────────────────
    if common_terms:
        shared_str = ", ".join(common_terms[:6])
        tips.append(
            f"💪 Your strongest alignment is on: {shared_str}. "
            "These terms appear prominently in both your resume and the JD — "
            "make sure they feature in your opening summary too."
        )

    # ── Tip 4: Resume summary / objective ────────────────────────────────────
    has_summary = any(
        phrase in resume_lower
        for phrase in ["summary", "objective", "profile", "about me", "overview"]
    )
    if not has_summary:
        tips.append(
            "📋 Add a Professional Summary at the top of your resume. "
            "A 3–4 line summary that uses the JD's exact keywords dramatically "
            "increases both TF-IDF similarity scores and human readability."
        )

    # ── Tip 5: Content density ────────────────────────────────────────────────
    word_count = len(resume_text.split())
    if word_count < 300:
        tips.append(
            f"📄 Your resume is quite short ({word_count} words). "
            "ATS systems favour resumes with 400–700 words. "
            "Expand your project descriptions, add bullet points for each role, "
            "and include a skills section listing all relevant technologies."
        )
    elif word_count > 900:
        tips.append(
            f"📄 Your resume is quite long ({word_count} words). "
            "Keep it to 1–2 pages (400–700 words) so ATS parsers can process "
            "it cleanly and recruiters can scan it in 30 seconds."
        )

    # ── Tip 6: Quantify achievements ─────────────────────────────────────────
    has_numbers = any(
        char.isdigit() for char in resume_text
    )
    if not has_numbers:
        tips.append(
            "🔢 Add numbers and metrics to your resume. "
            "Example: 'Improved model accuracy by 12%' or 'Reduced load time by 40%'. "
            "Quantified achievements score better with both ATS parsers and recruiters."
        )

    # ── Tip 7: Format reminder ────────────────────────────────────────────────
    tips.append(
        "🎯 Tailor tip: Save a different version of your resume for each job. "
        "Customising the opening summary and skills section per JD can raise "
        "your similarity score by 15–25 percentage points."
    )

    return tips