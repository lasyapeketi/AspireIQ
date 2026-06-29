import streamlit as st
from html import escape
from textwrap import dedent

from modules.feedback.feedback_generator import (
    generate_feedback
)

from modules.feedback.learning_recommender import (
    generate_learning_recommendations
)

from modules.feedback.career_advisor import (
    get_career_advice
)


# --------------------------------------------------
# Helper Function
# --------------------------------------------------

def render_html(html_code):
    st.markdown(
        dedent(html_code).strip(),
        unsafe_allow_html=True
    )


# --------------------------------------------------
# Career Feedback Page Styling
# --------------------------------------------------

render_html("""
<style>

.block-container {
    max-width: 1100px;
    padding-top: 2.6rem;
    padding-left: 3rem;
    padding-right: 3rem;
}

/* Hero Section */
.feedback-hero {
    background: rgba(30, 41, 59, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 22px;
    padding: 2.4rem 3rem;
    margin-bottom: 2rem;
    box-shadow: 0 18px 45px rgba(0, 0, 0, 0.16);
}

.feedback-title {
    font-size: 46px;
    font-weight: 800;
    letter-spacing: -1px;
    line-height: 1.15;
    margin-bottom: 1rem;
    color: white;
}

.feedback-subtitle {
    font-size: 17px;
    line-height: 1.6;
    max-width: 850px;
    color: #CBD5E1;
}

/* Form Title */
.form-title {
    font-size: 25px;
    font-weight: 800;
    margin-top: 0.6rem;
    margin-bottom: 1.4rem;
    color: white;
}

/* Labels */
label {
    font-size: 15px !important;
    font-weight: 500 !important;
}

div[data-testid="stWidgetLabel"] {
    margin-bottom: 0.25rem;
}

/* Equal spacing for all input widgets */
div[data-testid="stSelectbox"],
div[data-testid="stTextInput"] {
    margin-bottom: 1.35rem;
}

/* Selectbox fixed height */
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    height: 52px !important;
    min-height: 52px !important;
    border-radius: 12px !important;
    display: flex !important;
    align-items: center !important;
}

div[data-testid="stSelectbox"] span {
    font-size: 16px !important;
    font-weight: 500 !important;
}

/* Text input fixed height */
div[data-testid="stTextInput"] div[data-baseweb="input"] {
    height: 52px !important;
    min-height: 52px !important;
    border-radius: 12px !important;
}

div[data-testid="stTextInput"] input {
    height: 52px !important;
    min-height: 52px !important;
    font-size: 16px !important;
    font-weight: 500 !important;
}

/* Button */
.stButton > button {
    font-size: 15px !important;
    font-weight: 600 !important;
    padding: 0.78rem 1.65rem !important;
    border-radius: 12px !important;
    margin-top: 0.1rem;
}

/* Streamlit bordered cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(30, 41, 59, 0.72);
    border-radius: 18px;
    border: 1px solid rgba(148, 163, 184, 0.18);
}

/* Metric */
div[data-testid="stMetricValue"] {
    font-size: 34px !important;
    font-weight: 850 !important;
}

div[data-testid="stMetricLabel"] {
    font-size: 15px !important;
    font-weight: 600 !important;
}

/* Section Title */
.result-title {
    font-size: 27px;
    font-weight: 800;
    color: white;
    margin-top: 2.2rem;
    margin-bottom: 1rem;
}

/* Small Cards */
.feedback-card-title {
    font-size: 17px;
    font-weight: 800;
    color: white;
    margin-bottom: 0.45rem;
}

.feedback-card-text {
    font-size: 15.5px;
    line-height: 1.6;
    color: #CBD5E1;
}

/* Skill Chips */
.chips-wrap {
    background: rgba(30, 41, 59, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 18px;
    padding: 1.2rem 1.3rem;
    margin-bottom: 1.5rem;
}

.skill-chip {
    display: inline-block;
    padding: 0.55rem 0.9rem;
    margin: 0.35rem;
    border-radius: 999px;
    background: rgba(34, 199, 214, 0.14);
    border: 1px solid rgba(34, 199, 214, 0.35);
    color: #E2E8F0;
    font-size: 15px;
    font-weight: 600;
}

.weak-chip {
    display: inline-block;
    padding: 0.55rem 0.9rem;
    margin: 0.35rem;
    border-radius: 999px;
    background: rgba(255, 99, 132, 0.13);
    border: 1px solid rgba(255, 99, 132, 0.35);
    color: #E2E8F0;
    font-size: 15px;
    font-weight: 600;
}

.empty-card {
    background: rgba(30, 41, 59, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 18px;
    padding: 1.2rem 1.4rem;
    color: #CBD5E1;
    font-size: 16px;
    font-weight: 600;
    margin-bottom: 1.5rem;
}

/* Sidebar */
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p {
    font-size: 16px !important;
}

section[data-testid="stSidebar"] h1 {
    font-size: 42px !important;
}

header[data-testid="stHeader"] {
    height: 0px;
}

</style>
""")


# --------------------------------------------------
# Helper Display Functions
# --------------------------------------------------

def show_chips(items, chip_class, empty_message):
    if not items:
        render_html(f"""
        <div class="empty-card">{escape(empty_message)}</div>
        """)
        return

    chips_html = '<div class="chips-wrap">'

    for item in items:
        chips_html += f'<span class="{chip_class}">{escape(item)}</span>'

    chips_html += '</div>'

    render_html(chips_html)


def show_cards(items, title_prefix):
    if not items:
        render_html("""
        <div class="empty-card">No items available.</div>
        """)
        return

    col1, col2 = st.columns(2, gap="large")

    for index, item in enumerate(items, start=1):
        if index % 2 != 0:
            with col1:
                with st.container(border=True):
                    render_html(f"""
                    <div class="feedback-card-title">{title_prefix} {index}</div>
                    <div class="feedback-card-text">{escape(item)}</div>
                    """)
        else:
            with col2:
                with st.container(border=True):
                    render_html(f"""
                    <div class="feedback-card-title">{title_prefix} {index}</div>
                    <div class="feedback-card-text">{escape(item)}</div>
                    """)


# --------------------------------------------------
# Page Header
# --------------------------------------------------

render_html("""
<div class="feedback-hero">
    <div class="feedback-title">Career Feedback</div>
    <div class="feedback-subtitle">
        Generate personalized feedback based on your target role, current skills,
        missing skills, and placement readiness score.
    </div>
</div>
""")


# --------------------------------------------------
# Input Section
# --------------------------------------------------

render_html("""
<div class="form-title">Generate Career Feedback</div>
""")

top_col1, top_col2 = st.columns([1, 1], gap="large")

with top_col1:
    target_role = st.selectbox(
        "Select Target Role",
        [
            "Data Scientist",
            "ML Engineer",
            "Data Analyst"
        ]
    )

with top_col2:
    placement_score_input = st.text_input(
        "Placement Readiness Score",
        "78"
    )

skill_col1, skill_col2 = st.columns([1, 1], gap="large")

with skill_col1:
    current_skills_input = st.text_input(
        "Enter Current Skills",
        "Python, SQL"
    )

with skill_col2:
    missing_skills_input = st.text_input(
        "Enter Missing Skills",
        "Statistics, Docker, Machine Learning"
    )

generate_button = st.button("Generate Feedback")


# --------------------------------------------------
# Feedback Generation
# --------------------------------------------------

if generate_button:

    try:
        placement_score = int(placement_score_input)

        if placement_score < 0 or placement_score > 100:
            st.error("Placement Readiness Score must be between 0 and 100.")
            st.stop()

    except ValueError:
        st.error("Please enter a valid number for Placement Readiness Score.")
        st.stop()

    current_skills = [
        skill.strip()
        for skill in current_skills_input.split(",")
        if skill.strip()
    ]

    missing_skills = [
        skill.strip()
        for skill in missing_skills_input.split(",")
        if skill.strip()
    ]

    feedback = generate_feedback(
        current_skills,
        missing_skills
    )

    recommendations = generate_learning_recommendations(
        missing_skills
    )

    career_advice = get_career_advice(
        target_role
    )

    # --------------------------------------------------
    # Placement Readiness Result
    # --------------------------------------------------

    render_html("""
    <div class="result-title">Placement Readiness Summary</div>
    """)

    with st.container(border=True):
        col1, col2 = st.columns([1, 2])

        with col1:
            st.metric(
                "Placement Score",
                placement_score
            )

        with col2:
            if placement_score >= 75:
                st.success(
                    f"You are close to being placement ready for {target_role} roles."
                )
            else:
                st.warning(
                    "Focus on improving your skills before applying."
                )

            st.write(
                "This score helps you understand how ready you are for your selected career path."
            )

    # --------------------------------------------------
    # Skills Summary
    # --------------------------------------------------

    summary_col1, summary_col2, summary_col3 = st.columns(3)

    with summary_col1:
        with st.container(border=True):
            st.metric("Current Skills", len(current_skills))

    with summary_col2:
        with st.container(border=True):
            st.metric("Missing Skills", len(missing_skills))

    with summary_col3:
        with st.container(border=True):
            st.metric("Target Role", target_role)

    # --------------------------------------------------
    # Strengths
    # --------------------------------------------------

    render_html("""
    <div class="result-title">Strengths</div>
    """)

    show_chips(
        feedback["strengths"],
        "skill-chip",
        "No strengths detected yet."
    )

    # --------------------------------------------------
    # Weaknesses
    # --------------------------------------------------

    render_html("""
    <div class="result-title">Weaknesses</div>
    """)

    show_chips(
        feedback["weaknesses"],
        "weak-chip",
        "No weaknesses detected."
    )

    # --------------------------------------------------
    # Improvement Areas
    # --------------------------------------------------

    render_html("""
    <div class="result-title">Improvement Areas</div>
    """)

    show_cards(
        feedback["improvement_areas"],
        "Area"
    )

    # --------------------------------------------------
    # Learning Recommendations
    # --------------------------------------------------

    render_html("""
    <div class="result-title">Learning Recommendations</div>
    """)

    show_cards(
        recommendations,
        "Recommendation"
    )

    # --------------------------------------------------
    # Career Advice
    # --------------------------------------------------

    render_html("""
    <div class="result-title">Career Advice</div>
    """)

    show_cards(
        career_advice,
        "Advice"
    )