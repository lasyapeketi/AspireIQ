def generate_learning_recommendations(missing_skills):

    recommendations = []

    for skill in missing_skills:

        if skill.lower() == "docker":
            recommendations.append(
                "Learn Docker Fundamentals"
            )

        elif skill.lower() == "statistics":
            recommendations.append(
                "Learn Statistics Fundamentals"
            )

        elif skill.lower() == "machine learning":
            recommendations.append(
                "Build a Machine Learning Project"
            )

        elif skill.lower() == "aws":
            recommendations.append(
                "Complete AWS Cloud Practitioner Course"
            )

        elif skill.lower() == "pandas":
            recommendations.append(
                "Practice Pandas Data Analysis"
            )

        else:
            recommendations.append(
                f"Learn {skill}"
            )

    return recommendations