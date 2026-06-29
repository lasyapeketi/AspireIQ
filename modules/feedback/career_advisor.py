def get_career_advice(target_role):

    if target_role.lower() == "data scientist":

        return [
            "Learn Statistics",
            "Build Machine Learning Projects",
            "Practice SQL",
            "Create a Data Science Portfolio"
        ]

    elif target_role.lower() == "ml engineer":

        return [
            "Learn Machine Learning",
            "Practice Python",
            "Learn Docker",
            "Study AWS"
        ]

    elif target_role.lower() == "data analyst":

        return [
            "Master SQL",
            "Learn Power BI",
            "Practice Excel",
            "Build Analytics Projects"
        ]

    else:

        return [
            "Keep improving your technical skills",
            "Build projects",
            "Practice interviews"
        ]