# =============================================================================
# assessment_engine.py
# -----------------------------------------------------------------------------
# PURPOSE:
#   This file acts as the "brain" of the Candidate Assessment Hub.
#   It collects outputs from all four Member 2 modules:
#       1. Resume Analyzer      → extracted skills, education, projects
#       2. ATS Score Calculator → keyword match score
#       3. Resume Matcher       → job description match %
#       4. Interview Audio Analyzer → communication & interview score
#   ...and combines them into one unified AssessmentResult object.
#
# HOW IT CONNECTS:
#   - assessment_page.py calls run_full_assessment() after collecting user inputs
#   - report_generator.py receives the AssessmentResult object to build the report
# =============================================================================

from dataclasses import dataclass, field
from typing import List, Dict, Optional
import datetime


# ---------------------------------------------------------------------------
# DATA CLASSES — these are simple containers (like structs) to hold results
# ---------------------------------------------------------------------------

@dataclass
class ResumeData:
    """Holds everything extracted from the resume PDF."""
    raw_text: str = ""
    skills: List[str] = field(default_factory=list)
    education: List[Dict] = field(default_factory=list)   # e.g. [{"degree": "B.Tech", "college": "XYZ"}]
    projects: List[Dict] = field(default_factory=list)    # e.g. [{"title": "...", "description": "..."}]
    experience_years: float = 0.0


@dataclass
class ATSData:
    """Holds ATS scoring results."""
    score: float = 0.0               # 0–100
    matched_keywords: List[str] = field(default_factory=list)
    missing_keywords: List[str] = field(default_factory=list)
    total_keywords_checked: int = 0


@dataclass
class MatcherData:
    """Holds resume-to-job-description match results."""
    match_percentage: float = 0.0    # 0–100
    job_title: str = ""
    top_matching_skills: List[str] = field(default_factory=list)
    skill_gaps: List[str] = field(default_factory=list)


@dataclass
class AudioData:
    """Holds interview audio analysis results."""
    transcript: str = ""
    communication_score: float = 0.0    # 0–100
    interview_score: float = 0.0        # 0–100
    clarity_score: float = 0.0
    confidence_score: float = 0.0
    filler_word_count: int = 0
    speaking_pace: str = "Normal"       # "Slow" | "Normal" | "Fast"
    feedback: List[str] = field(default_factory=list)


@dataclass
class AssessmentResult:
    """
    The master object that holds EVERYTHING about one candidate assessment.
    This is what gets passed to report_generator.py.
    """
    candidate_name: str = "Candidate"
    assessment_date: str = field(
        default_factory=lambda: datetime.datetime.now().strftime("%d %B %Y, %I:%M %p")
    )

    # Sub-results from each module
    resume: ResumeData = field(default_factory=ResumeData)
    ats: ATSData = field(default_factory=ATSData)
    matcher: MatcherData = field(default_factory=MatcherData)
    audio: AudioData = field(default_factory=AudioData)

    # Computed composite scores
    overall_score: float = 0.0
    readiness_level: str = ""       # "Highly Ready" | "Ready" | "Needs Improvement"
    recommendations: List[str] = field(default_factory=list)

    # Flags: which modules were actually run?
    modules_run: List[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# SCORING WEIGHTS — change these to adjust how the final score is calculated
# ---------------------------------------------------------------------------

WEIGHTS = {
    "ats":        0.30,   # 30% weight → ATS score
    "matcher":    0.30,   # 30% weight → Job match score
    "audio":      0.25,   # 25% weight → Interview communication score
    "resume":     0.15,   # 15% weight → Resume completeness bonus
}


# ---------------------------------------------------------------------------
# HELPER: Compute resume completeness (0–100) from extracted resume data
# ---------------------------------------------------------------------------

def _compute_resume_completeness(resume: ResumeData) -> float:
    """
    A simple heuristic to score how complete the resume is.
    More sections filled = higher completeness score.
    """
    score = 0.0

    if resume.skills:
        score += 30   # Has skills section
    if resume.education:
        score += 25   # Has education section
    if resume.projects:
        score += 25   # Has projects section
    if resume.raw_text and len(resume.raw_text) > 200:
        score += 20   # Has substantial content

    return min(score, 100.0)


# ---------------------------------------------------------------------------
# HELPER: Generate text recommendations based on scores
# ---------------------------------------------------------------------------

def _generate_recommendations(
    ats: ATSData,
    matcher: MatcherData,
    audio: AudioData,
    resume: ResumeData
) -> List[str]:
    """
    Looks at weak areas and returns actionable recommendation strings.
    These appear in the final report.
    """
    recs = []

    # ATS-based recommendations
    if ats.score < 50:
        recs.append(
            "🔴 ATS Score is low. Add more industry-relevant keywords to your resume. "
            f"Missing keywords: {', '.join(ats.missing_keywords[:5]) if ats.missing_keywords else 'N/A'}."
        )
    elif ats.score < 75:
        recs.append(
            "🟡 ATS Score is moderate. Consider tailoring your resume for each job description "
            "by including more specific technical keywords."
        )
    else:
        recs.append("🟢 Great ATS Score! Your resume is well-optimized for keyword matching.")

    # Job match recommendations
    if matcher.match_percentage < 50:
        recs.append(
            f"🔴 Resume-Job match is low ({matcher.match_percentage:.1f}%). "
            "Your current resume does not align strongly with the target job. "
            "Focus on acquiring or highlighting these skills: "
            f"{', '.join(matcher.skill_gaps[:5]) if matcher.skill_gaps else 'N/A'}."
        )
    elif matcher.match_percentage < 75:
        recs.append(
            f"🟡 Resume-Job match is moderate ({matcher.match_percentage:.1f}%). "
            "Strengthen your resume by adding projects that demonstrate the missing skills."
        )
    else:
        recs.append(
            f"🟢 Strong job match ({matcher.match_percentage:.1f}%)! "
            "Your profile aligns well with the target role."
        )

    # Audio/communication recommendations
    if audio.communication_score < 50:
        recs.append(
            "🔴 Communication score needs improvement. Practice speaking clearly and confidently. "
            "Reduce filler words (um, uh, like) and maintain a steady pace."
        )
    elif audio.communication_score < 75:
        recs.append(
            "🟡 Communication is decent. Work on structuring your answers using the STAR method "
            "(Situation, Task, Action, Result) for better clarity."
        )
    else:
        recs.append("🟢 Excellent communication skills! Keep practicing to maintain this level.")

    # Skills gap recommendation
    if len(resume.skills) < 5:
        recs.append(
            "🟡 Your resume lists very few skills. Add a dedicated Skills section with both "
            "technical and soft skills relevant to your target role."
        )

    return recs


# ---------------------------------------------------------------------------
# HELPER: Determine readiness level from overall score
# ---------------------------------------------------------------------------

def _get_readiness_level(score: float) -> str:
    if score >= 75:
        return "Highly Ready"
    elif score >= 50:
        return "Ready"
    else:
        return "Needs Improvement"


# ---------------------------------------------------------------------------
# MAIN PUBLIC FUNCTION — called by assessment_page.py
# ---------------------------------------------------------------------------

def run_full_assessment(
    candidate_name: str,
    resume_data: Optional[ResumeData] = None,
    ats_data: Optional[ATSData] = None,
    matcher_data: Optional[MatcherData] = None,
    audio_data: Optional[AudioData] = None,
) -> AssessmentResult:
    """
    Aggregates results from all modules into one AssessmentResult.

    Parameters
    ----------
    candidate_name : str
        Name of the candidate being assessed.
    resume_data   : ResumeData   (from Resume Analyzer module)
    ats_data      : ATSData      (from ATS Score Calculator module)
    matcher_data  : MatcherData  (from Resume Matcher module)
    audio_data    : AudioData    (from Interview Audio Analyzer module)

    Returns
    -------
    AssessmentResult — a single object with everything needed for the report.
    """

    # Use empty defaults if a module was skipped
    resume  = resume_data  or ResumeData()
    ats     = ats_data     or ATSData()
    matcher = matcher_data or MatcherData()
    audio   = audio_data   or AudioData()

    # Track which modules were actually provided
    modules_run = []
    if resume_data:  modules_run.append("Resume Analyzer")
    if ats_data:     modules_run.append("ATS Score Calculator")
    if matcher_data: modules_run.append("Resume Matcher")
    if audio_data:   modules_run.append("Interview Audio Analyzer")

    # Compute resume completeness as a pseudo-score
    resume_score = _compute_resume_completeness(resume)

    # Weighted overall score — only count modules that were actually run
    total_weight = 0.0
    weighted_sum = 0.0

    if ats_data:
        weighted_sum += ats.score * WEIGHTS["ats"]
        total_weight += WEIGHTS["ats"]

    if matcher_data:
        weighted_sum += matcher.match_percentage * WEIGHTS["matcher"]
        total_weight += WEIGHTS["matcher"]

    if audio_data:
        weighted_sum += audio.communication_score * WEIGHTS["audio"]
        total_weight += WEIGHTS["audio"]

    if resume_data:
        weighted_sum += resume_score * WEIGHTS["resume"]
        total_weight += WEIGHTS["resume"]

    # Avoid division by zero if no modules were run
    overall_score = (weighted_sum / total_weight) if total_weight > 0 else 0.0

    # Generate natural-language recommendations
    recommendations = _generate_recommendations(ats, matcher, audio, resume)

    # Assemble and return the final result object
    result = AssessmentResult(
        candidate_name   = candidate_name,
        resume           = resume,
        ats              = ats,
        matcher          = matcher,
        audio            = audio,
        overall_score    = round(overall_score, 2),
        readiness_level  = _get_readiness_level(overall_score),
        recommendations  = recommendations,
        modules_run      = modules_run,
    )

    return result