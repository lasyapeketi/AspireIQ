def create_assessment(
    score,
    strengths,
    missing_skills,
    recommendations,
    career_advice
):

    assessment = {
        "score": score,
        "strengths": strengths,
        "missing_skills": missing_skills,
        "recommendations": recommendations,
        "career_advice": career_advice
    }

    return assessment