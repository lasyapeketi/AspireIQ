"""
ats_calculator.py
─────────────────────────────────────────────
AspireIQ › modules › ats › ats_calculator.py

RESPONSIBILITY:
  • Orchestrate the ATS scoring pipeline
  • Call keyword_matcher to extract JD keywords and match them to resume
  • Calculate the ATS score as a percentage
  • Generate human-readable improvement suggestions
  • Return everything in one clean result dictionary

HOW IT CONNECTS:
  ats_page.py
      └── calls calculate_ats_score(resume_skills, jd_text)
                       │
                       ├── calls keyword_matcher.extract_jd_keywords(jd_text)
                       │          └── returns list of JD keywords
                       │
                       ├── calls keyword_matcher.match_keywords(jd_kw, resume_skills)
                       │          └── returns matched / missing lists
                       │
                       └── returns AtsResult dict:
                               {
                                 "score":        78,          ← integer 0–100
                                 "grade":        "Good",
                                 "color":        "#f0a500",
                                 "jd_keywords":  [...],
                                 "matched":      [...],
                                 "missing":      [...],
                                 "suggestions":  [...]        ← list of strings
                               }
"""

from typing import TypedDict

# Import from our sibling module inside the ats package
try:
    from modules.ats.keyword_matcher import extract_jd_keywords, match_keywords
except ModuleNotFoundError:
    import sys, os
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
    from modules.ats.keyword_matcher import extract_jd_keywords, match_keywords


# ─────────────────────────────────────────────────────────────────────────────
# SCORE GRADE TABLE
# Maps score ranges to a label, a hex colour, and an emoji for the UI.
# ─────────────────────────────────────────────────────────────────────────────
GRADE_TABLE: list[dict] = [
    # score ≥ threshold → use this grade
    {"min": 85, "grade": "Excellent",    "color": "#1a9c3e", "emoji": "🏆"},
    {"min": 70, "grade": "Good",         "color": "#2d9e6b", "emoji": "✅"},
    {"min": 55, "grade": "Fair",         "color": "#e0a820", "emoji": "⚠️"},
    {"min": 40, "grade": "Needs Work",   "color": "#d45f00", "emoji": "🔧"},
    {"min":  0, "grade": "Poor",         "color": "#c0392b", "emoji": "❌"},
]


# ─────────────────────────────────────────────────────────────────────────────
# RETURN TYPE
# ─────────────────────────────────────────────────────────────────────────────
class AtsResult(TypedDict):
    score:        int           # 0–100
    grade:        str           # "Excellent" / "Good" / "Fair" / "Needs Work" / "Poor"
    color:        str           # hex colour matching the grade (for UI)
    emoji:        str           # emoji matching the grade
    jd_keywords:  list[str]     # all keywords found in the JD
    matched:      list[str]     # resume skills that appear in JD keywords
    missing:      list[str]     # JD keywords missing from resume
    suggestions:  list[str]     # actionable improvement tips


# ─────────────────────────────────────────────────────────────────────────────
# PUBLIC FUNCTION
# ─────────────────────────────────────────────────────────────────────────────

def calculate_ats_score(
    resume_skills: list[str],
    jd_text:       str,
) -> AtsResult:
    """
    Run the full ATS scoring pipeline and return a comprehensive result.

    Parameters
    ----------
    resume_skills : list[str]
        Skills extracted from the resume by skill_extractor.extract_skills().
        This comes from  st.session_state["resume_skills"]  in ats_page.py.

    jd_text : str
        Raw job description text typed / pasted by the user in the UI.

    Returns
    -------
    AtsResult (TypedDict)
        All data the UI needs: score, grade, matched, missing, suggestions.

    Score formula
    -------------
    ATS Score = (number of matched keywords / total JD keywords) × 100

    If the JD has no recognised keywords, score = 0 with a warning suggestion.
    If the resume has no skills, score = 0 with a prompt to analyse the resume.

    Example
    -------
    >>> result = calculate_ats_score(["Python", "SQL"], "We need Python, SQL, and AWS")
    >>> result["score"]
    67
    >>> result["matched"]
    ["Python", "SQL"]
    >>> result["missing"]
    ["AWS"]
    """

    # ── Guard: empty inputs ──────────────────────────────────────────────────
    if not jd_text or not jd_text.strip():
        return _empty_result("Please paste a job description to calculate your ATS score.")

    if not resume_skills:
        return _empty_result(
            "No resume skills found. Please upload and analyse your resume first "
            "using the Resume Analyzer module."
        )

    # ── Step 1: Extract keywords from the JD ────────────────────────────────
    jd_keywords = extract_jd_keywords(jd_text)

    if not jd_keywords:
        return _empty_result(
            "No recognisable technical keywords were found in this job description. "
            "Try pasting a more detailed JD that lists specific technologies or skills."
        )

    # ── Step 2: Match JD keywords against resume skills ─────────────────────
    match_result = match_keywords(jd_keywords, resume_skills)

    matched = match_result["matched"]
    missing = match_result["missing"]

    # ── Step 3: Calculate score ──────────────────────────────────────────────
    total    = len(jd_keywords)
    n_match  = len(matched)
    score    = round((n_match / total) * 100) if total > 0 else 0

    # ── Step 4: Determine grade ──────────────────────────────────────────────
    grade_info = _get_grade(score)

    # ── Step 5: Generate suggestions ────────────────────────────────────────
    suggestions = _generate_suggestions(score, matched, missing, resume_skills)

    return AtsResult(
        score       = score,
        grade       = grade_info["grade"],
        color       = grade_info["color"],
        emoji       = grade_info["emoji"],
        jd_keywords = jd_keywords,
        matched     = matched,
        missing     = missing,
        suggestions = suggestions,
    )


# ─────────────────────────────────────────────────────────────────────────────
# PRIVATE HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _get_grade(score: int) -> dict:
    """Return the grade dict (label, color, emoji) matching the score."""
    for entry in GRADE_TABLE:
        if score >= entry["min"]:
            return entry
    return GRADE_TABLE[-1]   # fallback: "Poor"


def _generate_suggestions(
    score:         int,
    matched:       list[str],
    missing:       list[str],
    resume_skills: list[str],
) -> list[str]:
    """
    Build a list of actionable, human-readable suggestions based on the
    score and the specific missing keywords.

    Suggestions are ordered from most impactful to least impactful.
    """
    tips: list[str] = []

    # ── Tip 1: Score-level advice ────────────────────────────────────────────
    if score >= 85:
        tips.append(
            "🏆 Outstanding match! Your resume is highly aligned with this job. "
            "Focus on tailoring your cover letter and preparing for technical interviews."
        )
    elif score >= 70:
        tips.append(
            "✅ Good match! A few targeted additions will push you into the top candidate pool. "
            "Address the missing keywords below to further strengthen your application."
        )
    elif score >= 55:
        tips.append(
            "⚠️ Fair match. ATS systems may filter out your resume before a human reads it. "
            "Add the missing keywords to your Skills section and project descriptions."
        )
    elif score >= 40:
        tips.append(
            "🔧 Your resume needs significant improvement to pass ATS screening for this role. "
            "Prioritise learning and adding the top missing skills listed below."
        )
    else:
        tips.append(
            "❌ Low ATS score. This job may require skills not yet on your resume. "
            "Consider building projects with the missing technologies before applying."
        )

    # ── Tip 2: Missing skills – top 5 most important ─────────────────────────
    if missing:
        top_missing = missing[:5]
        missing_str = ", ".join(top_missing)
        tips.append(
            f"📌 Add these high-priority keywords to your resume: {missing_str}. "
            "Mention them naturally in your Skills section, project descriptions, "
            "or work experience bullets."
        )

    # ── Tip 3: Category-specific advice ─────────────────────────────────────
    # Check if missing skills fall into recognisable categories
    missing_lower = {m.lower() for m in missing}

    cloud_skills = {"aws", "azure", "gcp", "google cloud", "docker", "kubernetes"}
    if cloud_skills & missing_lower:
        tips.append(
            "☁️ This job requires cloud/DevOps skills. If you haven't used them in projects, "
            "try free-tier AWS or GCP accounts to build hands-on experience."
        )

    ml_skills = {"machine learning", "deep learning", "tensorflow", "pytorch",
                 "scikit-learn", "nlp", "computer vision"}
    if ml_skills & missing_lower:
        tips.append(
            "🤖 ML/AI skills are required. Add relevant Kaggle competitions, "
            "personal ML projects, or Coursera/fast.ai courses to your resume."
        )

    db_skills = {"sql", "mysql", "postgresql", "mongodb", "redis"}
    if db_skills & missing_lower:
        tips.append(
            "🗄️ Database skills are missing. Even a small CRUD project using MySQL or "
            "MongoDB demonstrates hands-on database experience."
        )

    soft_skills = {"agile", "scrum", "communication", "teamwork", "leadership"}
    if soft_skills & missing_lower:
        tips.append(
            "🤝 Soft skills like Agile/Scrum are mentioned in the JD. Add them to a "
            "'Methodologies' or 'Work Style' section if you've used them in projects or college."
        )

    # ── Tip 4: Keyword placement advice ─────────────────────────────────────
    if matched and len(matched) >= 3:
        tips.append(
            "💡 Pro tip: Make sure matched keywords appear in multiple sections "
            "(Skills, Projects, and Experience) — not just listed once. "
            "ATS parsers weigh keywords by frequency and context."
        )

    # ── Tip 5: Resume formatting reminder ───────────────────────────────────
    tips.append(
        "📄 ATS formatting tip: Use a clean, single-column layout. Avoid tables, "
        "images, headers/footers, and fancy fonts — they confuse many ATS parsers."
    )

    return tips


def _empty_result(warning_message: str) -> AtsResult:
    """Return a zero-score result with a single explanatory suggestion."""
    return AtsResult(
        score       = 0,
        grade       = "N/A",
        color       = "#95a5a6",
        emoji       = "ℹ️",
        jd_keywords = [],
        matched     = [],
        missing     = [],
        suggestions = [warning_message],
    )