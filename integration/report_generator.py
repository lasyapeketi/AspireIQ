"""
report_generator.py
─────────────────────────────────────────────────────────────────────────────
AspireIQ › integration › report_generator.py

RESPONSIBILITY
──────────────
Read the CandidateAssessment object (from session_state or passed directly)
and produce two output formats:

  1. build_text_report(assessment) → str
     A structured plain-text / Markdown report.  Used for:
       • The in-page expandable text report
       • The .txt download button

  2. build_json_report(assessment) → str
     A pretty-printed JSON string. Used for:
       • The .json download button
       • API integrations or data exports

No Streamlit calls here — this is pure data transformation.
dashboard.py calls these functions and handles rendering.
"""

from __future__ import annotations
import json
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from integration.candidate_pipeline import CandidateAssessment


# ─────────────────────────────────────────────────────────────────────────────
# PUBLIC FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def build_text_report(a: dict) -> str:
    """
    Generate a complete plain-text / Markdown assessment report.

    Parameters
    ----------
    a : dict   The CandidateAssessment dict from st.session_state["assessment"].

    Returns
    -------
    str  — Multi-section Markdown string ready for st.markdown() or download.
    """
    sc    = a["scores"]
    lines: list[str] = []

    # ── Header ────────────────────────────────────────────────────────────────
    lines += [
        "# 🎓 AspireIQ — Candidate Assessment Report",
        "",
        f"**Candidate :** {a['candidate_name']}",
        f"**Target Role:** {a['target_role']}",
        f"**Generated  :** {a['timestamp']}",
        f"**Modules Run:** {' · '.join(a['modules_run'])}",
        "",
        "---",
        "",
    ]

    # ── Overall Score Card ────────────────────────────────────────────────────
    lines += [
        "## 📊 Overall Assessment",
        "",
        f"| Dimension | Score |",
        f"|-----------|-------|",
        f"| Resume Completeness | {sc['resume_completeness']} / 100 |",
        f"| ATS Score           | {sc['ats_score']} / 100 |",
        f"| Resume Match        | {sc['match_score']} / 100 |",
    ]
    if a["has_skill_gap"]:
        lines.append(f"| Skill Gap Score     | {sc['skill_gap_score']} / 100 |")
    if a["has_audio"]:
        lines.append(f"| Communication Score | {sc['communication_score']} / 100 |")
    lines += [
        f"| **Overall Score**   | **{sc['overall_score']} / 100** |",
        f"| **Grade**           | **{sc['overall_emoji']} {sc['overall_grade']}** |",
        "",
        "---",
        "",
    ]

    # ── Resume Analysis ───────────────────────────────────────────────────────
    r = a["resume"]
    lines += [
        "## 📄 Resume Analysis",
        "",
        f"**Word Count:** {r['word_count']}",
        "",
        "**Technical Skills Detected:**",
    ]
    if r["skills"]:
        lines.append(", ".join(r["skills"]))
    else:
        lines.append("No skills detected.")
    lines += ["", "**Education:**"]
    for e in r["education"] or ["Not detected"]:
        lines.append(f"- {e}")
    lines += ["", "**Projects:**"]
    for p in r["projects"] or ["Not detected"]:
        lines.append(f"- {p}")
    lines += ["", "---", ""]

    # ── ATS Score ─────────────────────────────────────────────────────────────
    at = a["ats"]
    lines += [
        "## 🎯 ATS Score Analysis",
        "",
        f"**ATS Score:** {at['score']}/100  {at['emoji']} {at['grade']}",
        "",
        f"**Matched Keywords ({len(at['matched'])}):** "
        + (", ".join(at["matched"][:20]) if at["matched"] else "None"),
        "",
        f"**Missing Keywords ({len(at['missing'])}):** "
        + (", ".join(at["missing"][:20]) if at["missing"] else "None"),
        "",
        "**Suggestions:**",
    ]
    for tip in at["suggestions"]:
        lines.append(f"- {tip}")
    lines += ["", "---", ""]

    # ── Resume Match ──────────────────────────────────────────────────────────
    mt = a["matcher"]
    lines += [
        "## 🔍 Resume Match (TF-IDF)",
        "",
        f"**Match Score:** {mt['percentage']}%  {mt['emoji']} {mt['category']}",
        "",
        f"**Shared Keywords:** "
        + (", ".join(mt["common_terms"][:15]) if mt["common_terms"] else "None"),
        "",
        "**Suggestions:**",
    ]
    for tip in mt["suggestions"]:
        lines.append(f"- {tip}")
    lines += ["", "---", ""]

    # ── Skill Gap (optional) ──────────────────────────────────────────────────
    if a["has_skill_gap"] and a["skill_gap"]:
        sg = a["skill_gap"]
        lines += [
            "## 📊 Skill Gap Analysis",
            "",
            f"**Target Role:** {sg['target_role']}",
            f"**Gap Score:** {sg['gap_score']}/100",
            "",
            f"**Skills You Have ({len(sg['matched_skills'])}):** "
            + (", ".join(sg["matched_skills"]) if sg["matched_skills"] else "None"),
            "",
            f"**Skills to Learn ({len(sg['missing_skills'])}):** "
            + (", ".join(sg["missing_skills"][:15]) if sg["missing_skills"] else "None"),
            "",
            "**Recommendations:**",
        ]
        for rec in sg["recommendations"]:
            lines.append(f"- {rec}")
        lines += ["", "---", ""]

    # ── Audio Analysis (optional) ─────────────────────────────────────────────
    if a["has_audio"] and a["audio"]:
        au = a["audio"]
        lines += [
            "## 🎙️ Interview Audio Analysis",
            "",
            f"**Communication Score:** {au['communication_score']}/100  "
            f"{au['grade_emoji']} {au['interview_grade']}",
            f"**Duration:** {au['duration_fmt']}  "
            f"**Words:** {au['word_count']}  "
            f"**WPM:** {au['wpm']} ({au['wpm_category']})",
            f"**Filler Words:** {au['filler_count']} "
            f"({au['filler_rate']}/100 words)",
            f"**Vocabulary Richness:** {au['vocabulary_richness']}%",
            "",
            "**Filler Word Breakdown:**",
        ]
        if au["filler_details"]:
            for w, c in au["filler_details"].items():
                lines.append(f"  - \"{w}\": {c}×")
        else:
            lines.append("  None detected — excellent!")
        lines += ["", "**Score Breakdown:**"]
        for dim, score in au["score_breakdown"].items():
            label = dim.replace("_score", "").replace("_", " ").title()
            lines.append(f"  - {label}: {score}/100")
        lines += ["", "**Coaching Tips:**"]
        for tip in au["suggestions"]:
            lines.append(f"- {tip}")
        lines += ["", "---", ""]

    # ── Placement Readiness (optional) ────────────────────────────────────────
    if a["has_scoring"] and a["scoring"]:
        ps = a["scoring"]
        lines += [
            "## ⭐ Placement Readiness",
            "",
            f"**Score:** {ps['placement_score']}/100  {ps['readiness_grade']}",
            "",
        ]
        if ps["dimension_scores"]:
            lines.append("**Dimension Breakdown:**")
            for dim, score in ps["dimension_scores"].items():
                lines.append(f"  - {dim}: {score}/100")
        lines += ["", "---", ""]

    # ── Feedback (optional) ───────────────────────────────────────────────────
    if a["has_feedback"] and a["feedback"]:
        fb = a["feedback"]
        lines += [
            "## 💬 Personalised Feedback",
            "",
        ]
        if fb["summary"]:
            lines += [fb["summary"], ""]
        if fb["strengths"]:
            lines.append("**Strengths:**")
            for s in fb["strengths"]:
                lines.append(f"- {s}")
            lines.append("")
        if fb["improvements"]:
            lines.append("**Areas to Improve:**")
            for s in fb["improvements"]:
                lines.append(f"- {s}")
            lines.append("")
        if fb["action_items"]:
            lines.append("**Action Items:**")
            for i, item in enumerate(fb["action_items"], 1):
                lines.append(f"{i}. {item}")
            lines.append("")
        lines += ["---", ""]

    # ── Footer ────────────────────────────────────────────────────────────────
    lines += [
        "",
        "_Generated by AspireIQ — AI-Powered Placement Readiness Platform_",
    ]
    return "\n".join(lines)


def build_json_report(a: dict) -> str:
    """
    Serialise the CandidateAssessment to a clean, pretty-printed JSON string.

    Removes raw resume text to keep file size reasonable.
    """
    safe = {k: v for k, v in a.items() if k != "resume"}
    if a.get("resume"):
        safe["resume"] = {
            "skills":     a["resume"]["skills"],
            "education":  a["resume"]["education"],
            "projects":   a["resume"]["projects"],
            "word_count": a["resume"]["word_count"],
        }
    return json.dumps(safe, indent=2, ensure_ascii=False, default=str)


def get_score_summary(a: dict) -> dict[str, int | str]:
    """
    Return a flat dict of key scores for quick rendering (e.g. metric cards).
    """
    sc = a["scores"]
    return {
        "overall":    sc["overall_score"],
        "grade":      sc["overall_grade"],
        "color":      sc["overall_color"],
        "emoji":      sc["overall_emoji"],
        "ats":        sc["ats_score"],
        "match":      sc["match_score"],
        "completeness": sc["resume_completeness"],
        "gap":        sc["skill_gap_score"],
        "comm":       sc["communication_score"],
    }