def generate_report(assessment):

    report = {
        "Placement Score": assessment["score"],
        "Strengths": assessment["strengths"],
        "Missing Skills": assessment["missing_skills"],
        "Recommendations": assessment["recommendations"],
        "Career Advice": assessment["career_advice"]
    }

    return report