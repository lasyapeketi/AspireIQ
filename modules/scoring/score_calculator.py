def calculate_readiness_score(
    ats_score,
    resume_match,
    skill_gap_score,
    communication_score
):
    final_score = (
        ats_score * 0.30 +
        resume_match * 0.30 +
        skill_gap_score * 0.20 +
        communication_score * 0.20
    )

    return round(final_score, 2)