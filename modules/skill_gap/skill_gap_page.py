import streamlit as st
from html import escape

from modules.skill_gap.role_loader import load_roles
from modules.skill_gap.gap_analyzer import find_missing_skills
from modules.skill_gap.recommendations import generate_recommendations


# --------------------------------------------------
# Skill Gap Page Styling
# --------------------------------------------------

st.markdown("""
<style>

.block-container {
    max-width: 1100px;
    padding-top: 2.6rem;
    padding-left: 3rem;
    padding-right: 3rem;
}

/* Hero section */
.skill-hero {
    background: rgba(30, 41, 59, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 22px;
    padding: 2.4rem 3rem;
    margin-bottom: 2rem;
    box-shadow: 0 18px 45px rgba(0, 0, 0, 0.16);
}

.skill-title {
    font-size: 46px;
    font-weight: 800;
    letter-spacing: -1px;
    margin-bottom: 1rem;
    line-height: 1.15;
}

.skill-subtitle {
    font-size: 17px;
    line-height: 1.6;
    max-width: 850px;
    opacity: 0.9;
}

.form-title {
    font-size: 25px;
    font-weight: 800;
    margin-top: 0.6rem;
    margin-bottom: 1.4rem;
    line-height: 1.2;
}

/* Labels */
label {
    font-size: 15px !important;
    font-weight: 500 !important;
}

div[data-testid="stWidgetLabel"] {
    margin-bottom: 0.25rem;
}

div[data-testid="stSelectbox"],
div[data-testid="stTextInput"] {
    margin-bottom: 1.1rem;
}

/* Selectbox */
div[data-baseweb="select"] > div {
    min-height: 50px !important;
    border-radius: 11px !important;
    font-size: 16px !important;
    display: flex;
    align-items: center;
}

div[data-baseweb="select"] span {
    font-size: 16px !important;
    font-weight: 500 !important;
}

/* Text input */
div[data-baseweb="input"] > div {
    min-height: 50px !important;
    border-radius: 11px !important;
}

input {
    font-size: 16px !important;
    font-weight: 500 !important;
}

/* Button */
.stButton > button {
    font-size: 15px !important;
    font-weight: 600 !important;
    padding: 0.75rem 1.55rem !important;
    border-radius: 12px !important;
    margin-top: 0.1rem;
}

/* Streamlit bordered cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(30, 41, 59, 0.72);
    border-radius: 18px;
    border: 1px solid rgba(148, 163, 184, 0.18);
}

/* Metrics */
div[data-testid="stMetricValue"] {
    font-size: 32px !important;
    font-weight: 850 !important;
}

div[data-testid="stMetricLabel"] {
    font-size: 14px !important;
    font-weight: 600 !important;
}

/* Section title */
.result-title {
    font-size: 27px;
    font-weight: 800;
    margin-top: 2.2rem;
    margin-bottom: 1rem;
}

/* Skill chips */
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
    font-size: 15px;
    font-weight: 600;
}

.missing-chip {
    display: inline-block;
    padding: 0.55rem 0.9rem;
    margin: 0.35rem;
    border-radius: 999px;
    background: rgba(255, 99, 132, 0.13);
    border: 1px solid rgba(255, 99, 132, 0.35);
    font-size: 15px;
    font-weight: 600;
}

.empty-card {
    background: rgba(30, 41, 59, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 18px;
    padding: 1.2rem 1.4rem;
    font-size: 16px;
    font-weight: 600;
    margin-bottom: 1.5rem;
}

/* Recommendation cards */
.recommendation-title {
    font-size: 17px;
    font-weight: 800;
    margin-bottom: 0.4rem;
}

.recommendation-text {
    font-size: 15px;
    line-height: 1.6;
    opacity: 0.85;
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
""", unsafe_allow_html=True)


# --------------------------------------------------
# Helper Functions
# --------------------------------------------------

def show_skill_chips(skills, chip_class, empty_message):
    if not skills:
        st.markdown(
            f'<div class="empty-card">{empty_message}</div>',
            unsafe_allow_html=True
        )
        return

    chips_html = '<div class="chips-wrap">'

    for skill in skills:
        chips_html += f'<span class="{chip_class}">{escape(skill)}</span>'

    chips_html += '</div>'

    st.markdown(chips_html, unsafe_allow_html=True)


# --------------------------------------------------
# Page Header
# --------------------------------------------------

st.markdown("""
<div class="skill-hero">
    <div class="skill-title">Skill Gap Analyzer</div>
    <div class="skill-subtitle">
        Compare your current skills with your target job role and find the exact skills
        you need to improve for better placement readiness.
    </div>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# Load Roles
# --------------------------------------------------

roles = load_roles("data/role_skills.json")


# --------------------------------------------------
# Input Section
# --------------------------------------------------

st.markdown(
    '<div class="form-title">Analyze Your Skill Gap</div>',
    unsafe_allow_html=True
)

selected_role = st.selectbox(
    "Select Target Role",
    list(roles.keys())
)

user_input = st.text_input(
    "Enter your skills, separated by commas"
)

analyze_button = st.button("Analyze Skills")


# --------------------------------------------------
# Skill Gap Analysis
# --------------------------------------------------

if analyze_button:

    user_skills = [
        skill.strip().lower()
        for skill in user_input.split(",")
        if skill.strip()
    ]

    if not user_skills:
        st.warning("Please enter at least one skill to analyze.")
    else:
        required_skills = roles[selected_role]

        missing_skills = find_missing_skills(
            user_skills,
            required_skills
        )

        recommendations = generate_recommendations(
            missing_skills
        )

        # Summary cards
        summary_col1, summary_col2, summary_col3 = st.columns(3)

        with summary_col1:
            with st.container(border=True):
                st.metric("Your Skills", len(user_skills))

        with summary_col2:
            with st.container(border=True):
                st.metric("Required Skills", len(required_skills))

        with summary_col3:
            with st.container(border=True):
                st.metric("Missing Skills", len(missing_skills))

        # Current skills
        st.markdown(
            '<div class="result-title">Current Skills</div>',
            unsafe_allow_html=True
        )

        show_skill_chips(
            user_skills,
            "skill-chip",
            "No current skills entered."
        )

        # Missing skills
        st.markdown(
            '<div class="result-title">Missing Skills</div>',
            unsafe_allow_html=True
        )

        show_skill_chips(
            missing_skills,
            "missing-chip",
            "Great! No missing skills found for this role."
        )

        # Recommendations
        st.markdown(
            '<div class="result-title">Recommendations</div>',
            unsafe_allow_html=True
        )

        if not recommendations:
            st.markdown(
                '<div class="empty-card">No recommendations needed right now.</div>',
                unsafe_allow_html=True
            )
        else:
            rec_col1, rec_col2 = st.columns(2)

            for index, recommendation in enumerate(recommendations, start=1):

                if index % 2 != 0:
                    with rec_col1:
                        with st.container(border=True):
                            st.markdown(
                                f'<div class="recommendation-title">Step {index}</div>',
                                unsafe_allow_html=True
                            )
                            st.markdown(
                                f'<div class="recommendation-text">{escape(recommendation)}</div>',
                                unsafe_allow_html=True
                            )
                else:
                    with rec_col2:
                        with st.container(border=True):
                            st.markdown(
                                f'<div class="recommendation-title">Step {index}</div>',
                                unsafe_allow_html=True
                            )
                            st.markdown(
                                f'<div class="recommendation-text">{escape(recommendation)}</div>',
                                unsafe_allow_html=True
                            )