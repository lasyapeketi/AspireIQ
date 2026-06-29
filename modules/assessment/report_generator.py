# =============================================================================
# report_generator.py
# -----------------------------------------------------------------------------
# PURPOSE:
#   Takes an AssessmentResult object (from assessment_engine.py) and generates
#   a clean, structured candidate report as both:
#       1. A Python dictionary  → used internally by assessment_page.py
#       2. A Markdown string    → can be displayed or downloaded
#
# HOW IT CONNECTS:
#   - Imports AssessmentResult from assessment_engine.py
#   - Called by assessment_page.py to render the final report section
#   - Can also be used standalone to export a .md or .txt report file
# =============================================================================

import os
import sys

# Make sure Python can find assessment_engine.py in the same folder
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from assessment_engine import AssessmentResult


# ---------------------------------------------------------------------------
# SCORE BADGE HELPERS — turn a number into a colored label
# ---------------------------------------------------------------------------

def _score_badge(score: float) -> str:
    """Returns an emoji badge based on score range."""
    if score >= 75:
        return "🟢 Excellent"
    elif score >= 50:
        return "🟡 Moderate"
    else:
        return "🔴 Needs Work"


def _readiness_emoji(level: str) -> str:
    """Returns an emoji for the readiness level."""
    mapping = {
        "Highly Ready":      "🚀",
        "Ready":             "✅",
        "Needs Improvement": "⚠️",
    }
    return mapping.get(level, "📋")


# ---------------------------------------------------------------------------
# CORE FUNCTION 1: Generate a Python dict report (used by Streamlit UI)
# ---------------------------------------------------------------------------

def generate_report_dict(result: AssessmentResult) -> dict:
    """
    Converts an AssessmentResult into a clean Python dictionary.
    This is the format that assessment_page.py reads to render UI cards.

    Returns a dict with these top-level keys:
        - summary       : High-level overview info
        - scores        : All module scores with badges
        - skills        : Extracted, matched, and missing skills
        - education     : Parsed education entries
        - projects      : Parsed project entries
        - audio_details : Communication breakdown
        - recommendations: List of actionable recommendation strings
        - modules_run   : Which modules contributed to this report
    """

    report = {}

    # ── SUMMARY ──────────────────────────────────────────────────────────────
    report["summary"] = {
        "candidate_name":   result.candidate_name,
        "assessment_date":  result.assessment_date,
        "overall_score":    result.overall_score,
        "overall_badge":    _score_badge(result.overall_score),
        "readiness_level":  result.readiness_level,
        "readiness_emoji":  _readiness_emoji(result.readiness_level),
        "modules_run":      result.modules_run,
    }

    # ── SCORES ───────────────────────────────────────────────────────────────
    report["scores"] = {
        "ats": {
            "value": result.ats.score,
            "badge": _score_badge(result.ats.score),
            "matched_keywords":  result.ats.matched_keywords,
            "missing_keywords":  result.ats.missing_keywords,
            "total_checked":     result.ats.total_keywords_checked,
        },
        "matcher": {
            "value":               result.matcher.match_percentage,
            "badge":               _score_badge(result.matcher.match_percentage),
            "job_title":           result.matcher.job_title,
            "top_matching_skills": result.matcher.top_matching_skills,
            "skill_gaps":          result.matcher.skill_gaps,
        },
        "communication": {
            "value":            result.audio.communication_score,
            "badge":            _score_badge(result.audio.communication_score),
            "interview_score":  result.audio.interview_score,
        },
        "overall": {
            "value": result.overall_score,
            "badge": _score_badge(result.overall_score),
        },
    }

    # ── SKILLS ───────────────────────────────────────────────────────────────
    # Combine skills from resume + matcher to get full picture
    all_extracted_skills = result.resume.skills
    matched_skills       = result.matcher.top_matching_skills
    missing_skills       = result.ats.missing_keywords + result.matcher.skill_gaps

    # Remove duplicates while preserving order
    seen = set()
    unique_missing = []
    for s in missing_skills:
        if s.lower() not in seen:
            seen.add(s.lower())
            unique_missing.append(s)

    report["skills"] = {
        "extracted":  all_extracted_skills,
        "matched":    matched_skills,
        "missing":    unique_missing[:10],  # Show top 10 missing skills max
        "count":      len(all_extracted_skills),
    }

    # ── EDUCATION ────────────────────────────────────────────────────────────
    report["education"] = result.resume.education  # list of dicts

    # ── PROJECTS ─────────────────────────────────────────────────────────────
    report["projects"] = result.resume.projects    # list of dicts

    # ── AUDIO / COMMUNICATION DETAILS ────────────────────────────────────────
    report["audio_details"] = {
        "transcript":       result.audio.transcript,
        "clarity_score":    result.audio.clarity_score,
        "confidence_score": result.audio.confidence_score,
        "filler_words":     result.audio.filler_word_count,
        "speaking_pace":    result.audio.speaking_pace,
        "feedback":         result.audio.feedback,
    }

    # ── RECOMMENDATIONS ───────────────────────────────────────────────────────
    report["recommendations"] = result.recommendations

    return report


# ---------------------------------------------------------------------------
# CORE FUNCTION 2: Generate a Markdown string report (downloadable)
# ---------------------------------------------------------------------------

def generate_markdown_report(result: AssessmentResult) -> str:
    """
    Produces a full Markdown-formatted text report.
    This can be displayed with st.markdown() or offered as a file download.

    Returns a single multiline string.
    """

    r = result  # shorthand

    lines = []

    # Header
    lines.append(f"# 📋 AspireIQ Candidate Assessment Report")
    lines.append(f"")
    lines.append(f"**Candidate:** {r.candidate_name}  ")
    lines.append(f"**Assessment Date:** {r.assessment_date}  ")
    lines.append(f"**Modules Run:** {', '.join(r.modules_run) if r.modules_run else 'None'}  ")
    lines.append(f"")
    lines.append("---")

    # Overall Score
    lines.append(f"")
    lines.append(f"## 🎯 Overall Placement Readiness")
    lines.append(f"")
    lines.append(f"| Metric | Value |")
    lines.append(f"|---|---|")
    lines.append(f"| Overall Score | **{r.overall_score:.1f} / 100** |")
    lines.append(f"| Readiness Level | {_readiness_emoji(r.readiness_level)} **{r.readiness_level}** |")
    lines.append(f"")
    lines.append("---")

    # Score Breakdown
    lines.append(f"")
    lines.append(f"## 📊 Score Breakdown")
    lines.append(f"")
    lines.append(f"| Module | Score | Status |")
    lines.append(f"|---|---|---|")
    lines.append(f"| ATS Score | {r.ats.score:.1f} / 100 | {_score_badge(r.ats.score)} |")
    lines.append(f"| Resume-Job Match | {r.matcher.match_percentage:.1f} / 100 | {_score_badge(r.matcher.match_percentage)} |")
    lines.append(f"| Communication Score | {r.audio.communication_score:.1f} / 100 | {_score_badge(r.audio.communication_score)} |")
    lines.append(f"| Interview Score | {r.audio.interview_score:.1f} / 100 | {_score_badge(r.audio.interview_score)} |")
    lines.append(f"")
    lines.append("---")

    # Skills
    lines.append(f"")
    lines.append(f"## 🛠️ Skills Analysis")
    lines.append(f"")
    lines.append(f"### ✅ Extracted Skills ({len(r.resume.skills)} found)")
    if r.resume.skills:
        lines.append(f"`{'` · `'.join(r.resume.skills)}`")
    else:
        lines.append("_No skills extracted._")

    lines.append(f"")
    lines.append(f"### ✅ Skills Matching Job Description")
    if r.matcher.top_matching_skills:
        lines.append(f"`{'` · `'.join(r.matcher.top_matching_skills)}`")
    else:
        lines.append("_No matching skills found._")

    lines.append(f"")
    lines.append(f"### ❌ Missing / Gap Skills")
    missing = list(set(r.ats.missing_keywords + r.matcher.skill_gaps))
    if missing:
        lines.append(f"`{'` · `'.join(missing[:10])}`")
    else:
        lines.append("_No major skill gaps identified._")

    lines.append(f"")
    lines.append("---")

    # ATS Details
    if r.ats.matched_keywords or r.ats.missing_keywords:
        lines.append(f"")
        lines.append(f"## 🔍 ATS Keyword Analysis")
        lines.append(f"")
        lines.append(f"- **Total Keywords Checked:** {r.ats.total_keywords_checked}")
        lines.append(f"- **Matched:** {len(r.ats.matched_keywords)}")
        lines.append(f"- **Missing:** {len(r.ats.missing_keywords)}")
        if r.ats.missing_keywords:
            lines.append(f"- **Missing Keywords:** {', '.join(r.ats.missing_keywords[:8])}")
        lines.append(f"")
        lines.append("---")

    # Education
    if r.resume.education:
        lines.append(f"")
        lines.append(f"## 🎓 Education")
        lines.append(f"")
        for edu in r.resume.education:
            if isinstance(edu, dict):
                degree  = edu.get("degree", "Degree")
                college = edu.get("college", edu.get("institution", "Institution"))
                year    = edu.get("year", edu.get("graduation_year", ""))
                lines.append(f"- **{degree}** — {college} {f'({year})' if year else ''}")
            else:
                lines.append(f"- {edu}")
        lines.append(f"")
        lines.append("---")

    # Projects
    if r.resume.projects:
        lines.append(f"")
        lines.append(f"## 💼 Projects")
        lines.append(f"")
        for proj in r.resume.projects:
            if isinstance(proj, dict):
                title = proj.get("title", "Project")
                desc  = proj.get("description", proj.get("summary", ""))
                lines.append(f"### {title}")
                if desc:
                    lines.append(f"{desc}")
                lines.append(f"")
            else:
                lines.append(f"- {proj}")
        lines.append("---")

    # Communication Details
    if r.audio.transcript:
        lines.append(f"")
        lines.append(f"## 🎙️ Interview Communication Analysis")
        lines.append(f"")
        lines.append(f"| Metric | Value |")
        lines.append(f"|---|---|")
        lines.append(f"| Clarity Score | {r.audio.clarity_score:.1f} / 100 |")
        lines.append(f"| Confidence Score | {r.audio.confidence_score:.1f} / 100 |")
        lines.append(f"| Filler Words Used | {r.audio.filler_word_count} |")
        lines.append(f"| Speaking Pace | {r.audio.speaking_pace} |")
        if r.audio.feedback:
            lines.append(f"")
            lines.append(f"**Feedback:**")
            for fb in r.audio.feedback:
                lines.append(f"- {fb}")
        lines.append(f"")
        lines.append("---")

    # Recommendations
    lines.append(f"")
    lines.append(f"## 💡 Recommendations")
    lines.append(f"")
    for i, rec in enumerate(r.recommendations, 1):
        lines.append(f"{i}. {rec}")
        lines.append(f"")

    lines.append("---")
    lines.append(f"_Report generated by AspireIQ · {r.assessment_date}_")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CONVENIENCE FUNCTION: Save report to a .md file
# ---------------------------------------------------------------------------

def save_report_to_file(result: AssessmentResult, output_path: str = "candidate_report.md") -> str:
    """
    Saves the Markdown report to a file on disk.
    Returns the path of the saved file.

    Usage (from assessment_page.py):
        path = save_report_to_file(result, "John_Doe_report.md")
        st.download_button("Download Report", open(path).read(), file_name=path)
    """
    md_content = generate_markdown_report(result)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(md_content)
    return output_path