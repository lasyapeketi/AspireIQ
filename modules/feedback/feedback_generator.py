def generate_feedback(current_skills, missing_skills):

    strengths = current_skills

    weaknesses = missing_skills

    improvement_areas = []

    for skill in missing_skills:
        improvement_areas.append(skill)

    return {
        "strengths": strengths,
        "weaknesses": weaknesses,
        "improvement_areas": improvement_areas
    }