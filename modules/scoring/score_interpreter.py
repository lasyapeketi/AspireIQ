def interpret_score(score):

    if score >= 90:
        return "Placement Ready"

    elif score >= 75:
        return "Almost Ready"

    elif score >= 60:
        return "Needs Improvement"

    else:
        return "Not Ready"