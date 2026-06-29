import streamlit as st

from modules.scoring.score_calculator import (
    calculate_readiness_score
)

from modules.scoring.score_interpreter import (
    interpret_score
)


# --------------------------------------------------
# Placement Readiness Page Styling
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
.readiness-hero {
    background: rgba(30, 41, 59, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 22px;
    padding: 2.4rem 3rem;
    margin-bottom: 2rem;
    box-shadow: 0 18px 45px rgba(0, 0, 0, 0.16);
}

.readiness-title {
    font-size: 46px;
    font-weight: 800;
    letter-spacing: -1px;
    line-height: 1.15;
    margin-bottom: 1rem;
}

.readiness-subtitle {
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
}

/* Input labels */
label {
    font-size: 15px !important;
    font-weight: 500 !important;
}

/* Number input spacing */
div[data-testid="stNumberInput"] {
    margin-bottom: 1rem;
}

/* Number input box */
div[data-testid="stNumberInput"] input {
    font-size: 16px !important;
    font-weight: 500 !important;
    min-height: 48px !important;
}

/* Plus minus buttons */
div[data-testid="stNumberInput"] button {
    height: 48px !important;
}

/* Button */
.stButton > button {
    font-size: 15px !important;
    font-weight: 600 !important;
    padding: 0.75rem 1.55rem !important;
    border-radius: 12px !important;
    margin-top: 0.2rem;
}

/* Native Streamlit container cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(30, 41, 59, 0.72);
    border-radius: 18px;
}

/* Metric values */
div[data-testid="stMetricValue"] {
    font-size: 34px !important;
    font-weight: 800 !important;
}

/* Metric labels */
div[data-testid="stMetricLabel"] {
    font-size: 15px !important;
    font-weight: 600 !important;
}

/* Sidebar text */
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p {
    font-size: 16px !important;
}

section[data-testid="stSidebar"] h1 {
    font-size: 42px !important;
}

/* Hide Streamlit header gap */
header[data-testid="stHeader"] {
    height: 0px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# Page Header
# --------------------------------------------------

st.markdown("""
<div class="readiness-hero">
    <div class="readiness-title"> Placement Readiness Engine</div>
    <div class="readiness-subtitle">
        Calculate your overall placement readiness using ATS score, resume match,
        skill gap analysis, and communication performance.
    </div>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# Input Section
# --------------------------------------------------

st.markdown(
    '<div class="form-title">Enter Scores</div>',
    unsafe_allow_html=True
)

ats_score = st.number_input(
    "ATS Score",
    min_value=0,
    max_value=100,
    value=80
)

resume_match = st.number_input(
    "Resume Match Score",
    min_value=0,
    max_value=100,
    value=75
)

skill_gap_score = st.number_input(
    "Skill Gap Score",
    min_value=0,
    max_value=100,
    value=85
)

communication_score = st.number_input(
    "Communication Score",
    min_value=0,
    max_value=100,
    value=70
)


# --------------------------------------------------
# Readiness Calculation
# --------------------------------------------------

if st.button("Calculate Readiness"):

    final_score = calculate_readiness_score(
        ats_score,
        resume_match,
        skill_gap_score,
        communication_score
    )

    category = interpret_score(final_score)

    final_score_display = round(final_score, 1)

    st.markdown("## 📊 Placement Readiness Report")

    with st.container(border=True):

        col1, col2 = st.columns([1, 2])

        with col1:
            st.metric(
                label="Readiness Score",
                value=final_score_display
            )

        with col2:
            st.markdown(f"### {category}")
            st.write(
                "Your placement readiness score is calculated using ATS score, "
                "resume match, skill gap score, and communication performance."
            )

        st.divider()

        st.markdown("### Score Breakdown")

        score_col1, score_col2, score_col3, score_col4 = st.columns(4)

        with score_col1:
            st.metric("ATS Score", ats_score)
            st.progress(ats_score / 100)

        with score_col2:
            st.metric("Resume Match", resume_match)
            st.progress(resume_match / 100)

        with score_col3:
            st.metric("Skill Gap", skill_gap_score)
            st.progress(skill_gap_score / 100)

        with score_col4:
            st.metric("Communication", communication_score)
            st.progress(communication_score / 100)

    st.markdown("## 📌 Personalized Suggestions")

    suggestions = []

    if communication_score < 80:
        suggestions.append(
            (
                "Improve Communication",
                "Practice mock interviews, speak clearly, and improve confidence while explaining your projects."
            )
        )

    if skill_gap_score < 80:
        suggestions.append(
            (
                "Strengthen Missing Skills",
                "Focus on the important technical skills required for your target job role."
            )
        )

    if resume_match < 80:
        suggestions.append(
            (
                "Optimize Resume Keywords",
                "Add relevant role-based keywords, tools, technologies, and measurable project impact."
            )
        )

    if ats_score < 80:
        suggestions.append(
            (
                "Improve ATS Compatibility",
                "Use simple formatting, proper section headings, and job-specific keywords."
            )
        )

    if (
        ats_score >= 80 and
        resume_match >= 80 and
        skill_gap_score >= 80 and
        communication_score >= 80
    ):
        suggestions.append(
            (
                "Excellent Profile",
                "Your profile is strong. Keep practicing interviews and continue improving your projects."
            )
        )

    suggestion_col1, suggestion_col2 = st.columns(2)

    for index, suggestion in enumerate(suggestions):
        title = suggestion[0]
        message = suggestion[1]

        if index % 2 == 0:
            with suggestion_col1:
                with st.container(border=True):
                    st.markdown(f"### {title}")
                    st.write(message)
        else:
            with suggestion_col2:
                with st.container(border=True):
                    st.markdown(f"### {title}")
                    st.write(message)