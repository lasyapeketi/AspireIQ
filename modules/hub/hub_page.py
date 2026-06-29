import streamlit as st

from modules.skill_gap.gap_analyzer import find_missing_skills
from modules.feedback.feedback_generator import generate_feedback
from modules.feedback.learning_recommender import generate_learning_recommendations
from modules.feedback.career_advisor import get_career_advice

from modules.hub.assessment_engine import create_assessment
from modules.hub.report_generator import generate_report

st.title("🚀 AspireIQ Career Assessment Hub")

# --------------------------------------------------
# User Inputs
# --------------------------------------------------

target_role = st.selectbox(
    "Select Target Role",
    [
        "Data Scientist",
        "ML Engineer",
        "Data Analyst"
    ]
)

user_input = st.text_input(
    "Enter Your Skills (comma separated)",
    "Python, SQL"
)

placement_score = st.number_input(
    "Placement Readiness Score",
    min_value=0,
    max_value=100,
    value=82
)

# --------------------------------------------------
# Role Skill Mapping
# --------------------------------------------------

role_skills = {

    "Data Scientist": [
        "Python",
        "SQL",
        "Statistics",
        "Machine Learning",
        "Pandas"
    ],

    "ML Engineer": [
        "Python",
        "Docker",
        "AWS",
        "Machine Learning"
    ],

    "Data Analyst": [
        "SQL",
        "Excel",
        "Power BI",
        "Python"
    ]
}

# --------------------------------------------------
# Analyze Button
# --------------------------------------------------

if st.button("Run Assessment"):

    user_skills = [
        skill.strip()
        for skill in user_input.split(",")
        if skill.strip()
    ]

    required_skills = role_skills[target_role]

    # Skill Gap Analysis
    missing_skills = find_missing_skills(
        user_skills,
        required_skills
    )

    # Feedback
    feedback = generate_feedback(
        user_skills,
        missing_skills
    )

    # Recommendations
    recommendations = generate_learning_recommendations(
        missing_skills
    )

    # Career Advice
    career_advice = get_career_advice(
        target_role
    )

    # Assessment Object
    assessment = create_assessment(
        placement_score,
        feedback["strengths"],
        missing_skills,
        recommendations,
        career_advice
    )

    report = generate_report(
        assessment
    )

    # --------------------------------------------------
    # Display Results
    # --------------------------------------------------

    st.header("📊 Assessment Summary")

    st.metric(
        "Placement Readiness",
        f"{report['Placement Score']}%"
    )

    st.subheader("💪 Strengths")

    for skill in report["Strengths"]:
        st.write(f"• {skill}")

    st.subheader("❌ Missing Skills")

    for skill in report["Missing Skills"]:
        st.write(f"• {skill}")

    st.subheader("📚 Recommendations")

    for item in report["Recommendations"]:
        st.write(f"• {item}")

    st.subheader("🎯 Career Advice")

    for item in report["Career Advice"]:
        st.write(f"• {item}")

    if placement_score >= 75:
        st.success(
            f"You are close to being placement-ready for {target_role} roles."
        )
    else:
        st.warning(
            "Focus on improving your skills before applying."
        )