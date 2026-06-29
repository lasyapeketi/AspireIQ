import streamlit as st
from textwrap import dedent

# --------------------------------------------------
# Page Config
# --------------------------------------------------

st.set_page_config(
    page_title="AspireIQ",
    page_icon="",
    layout="wide"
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
# Professional Dashboard Theme
# --------------------------------------------------

render_html("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* Keep Streamlit top controls visible */
header[data-testid="stHeader"] {
    background: transparent !important;
    height: 3.2rem !important;
    display: block !important;
}

/* Show Deploy button and settings menu */
div[data-testid="stToolbar"] {
    display: flex !important;
    visibility: visible !important;
    opacity: 1 !important;
}

/* Hide only top decoration line */
div[data-testid="stDecoration"] {
    display: none !important;
}

/* Show status/settings area */
div[data-testid="stStatusWidget"] {
    display: block !important;
    visibility: visible !important;
    opacity: 1 !important;
}

/* Show Streamlit menu */
#MainMenu {
    visibility: visible !important;
}

/* Hide footer only */
footer {
    visibility: hidden !important;
}

/* Main Background */
.stApp {
    background: linear-gradient(
        135deg,
        #0F172A,
        #111827
    );
}

/* Page Spacing */
.block-container {
    max-width: 1180px;
    padding-top: 2.2rem;
    padding-left: 3.2rem;
    padding-right: 3.2rem;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #0F172A,
        #1E293B
    );
}

/* Sidebar AspireIQ Text Logo */
.sidebar-brand {
    margin-top: 42px;
    margin-bottom: 36px;
    text-align: center;
    font-family: 'Inter', sans-serif;
    font-size: 44px;
    font-weight: 800;
    letter-spacing: -1.5px;
    line-height: 1;
}

.sidebar-brand .aspire {
    color: #FFFFFF;
}

.sidebar-brand .iq {
    color: #FF7043;
}

/* Sidebar Navigation Design */
div[role="radiogroup"] {
    gap: 8px;
}

/* Navigation item */
div[role="radiogroup"] label {
    background: rgba(30, 41, 59, 0.45) !important;
    border: 1px solid rgba(148, 163, 184, 0.16) !important;
    border-radius: 14px !important;
    padding: 12px 14px !important;
    margin-bottom: 8px !important;
    transition: all 0.25s ease !important;
}

/* Navigation text */
div[role="radiogroup"] label p {
    color: #CBD5E1 !important;
    font-size: 15.5px !important;
    font-weight: 600 !important;
}

/* Hover effect */
div[role="radiogroup"] label:hover {
    background: rgba(255, 112, 67, 0.14) !important;
    border-color: rgba(255, 112, 67, 0.55) !important;
    transform: translateX(4px);
}

/* Selected navigation item */
div[role="radiogroup"] label:has(input:checked) {
    background: linear-gradient(
        135deg,
        rgba(14, 165, 233, 0.22),
        rgba(20, 184, 166, 0.18)
    ) !important;
    border-color: #14B8A6 !important;
    border-left: 5px solid #FF7043 !important;
    box-shadow: 0 8px 22px rgba(20, 184, 166, 0.16);
}

/* Selected navigation text */
div[role="radiogroup"] label:has(input:checked) p {
    color: white !important;
    font-weight: 800 !important;
}

/* Radio circle styling */
div[role="radiogroup"] input[type="radio"] {
    accent-color: #FF7043 !important;
}

/* Hero Card */
.hero-card {
    background: linear-gradient(
        135deg,
        #102A43,
        #1E3A5F,
        #D4AF37
    );
    padding: 60px;
    border-radius: 24px;
    color: white;
    margin-bottom: 30px;
    box-shadow: 0 12px 30px rgba(0,0,0,.25);
}

.hero-card p {
    font-size: 17px;
    line-height: 1.8;
    max-width: 900px;
}

/* Feature Cards */
.feature-card {
    background: #1E293B;
    border: 1px solid #334155;
    border-radius: 18px;
    padding: 25px;
    margin-bottom: 15px;
    transition: all 0.3s ease;
}

.feature-card:hover {
    transform: translateY(-5px);
    border-color: #0EA5E9;
    box-shadow: 0px 10px 25px rgba(14,165,233,0.2);
}

.feature-title {
    font-size: 20px;
    font-weight: 700;
    color: white;
}

.feature-desc {
    color: #94A3B8;
    margin-top: 10px;
    line-height: 1.6;
}

/* About Section */
.about-card {
    background: rgba(30, 41, 59, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 22px;
    padding: 34px 38px;
    margin-top: 25px;
    margin-bottom: 28px;
    box-shadow: 0 18px 45px rgba(0, 0, 0, 0.16);
}

.about-title {
    font-size: 34px;
    font-weight: 800;
    color: white;
    margin-bottom: 14px;
    letter-spacing: -0.5px;
}

.about-subtitle {
    font-size: 18px;
    font-weight: 700;
    color: #E2E8F0;
    margin-bottom: 12px;
}

.about-text {
    font-size: 16.5px;
    line-height: 1.8;
    color: #CBD5E1;
    max-width: 1000px;
}

/* Section Title */
.section-title {
    font-size: 30px;
    font-weight: 800;
    color: white;
    margin-top: 35px;
    margin-bottom: 20px;
}

/* Highlight Cards */
.highlight-card {
    background: #1E293B;
    border: 1px solid #334155;
    border-radius: 18px;
    padding: 24px;
    margin-bottom: 18px;
    transition: all 0.3s ease;
}

.highlight-card:hover {
    transform: translateY(-4px);
    border-color: #14B8A6;
    box-shadow: 0px 10px 25px rgba(20,184,166,0.18);
}

.highlight-card-title {
    font-size: 19px;
    font-weight: 800;
    color: white;
    margin-bottom: 10px;
}

.highlight-card-text {
    font-size: 15.5px;
    color: #94A3B8;
    line-height: 1.7;
}

/* Future Enhancement Cards */
.future-card {
    background: linear-gradient(
        135deg,
        rgba(30, 41, 59, 0.95),
        rgba(15, 23, 42, 0.85)
    );
    border: 1px solid rgba(20, 184, 166, 0.28);
    border-radius: 16px;
    padding: 19px 22px;
    margin-bottom: 16px;
    transition: all 0.3s ease;
    min-height: 126px;
    position: relative;
    overflow: hidden;
}

.future-card::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    width: 5px;
    height: 100%;
    background: linear-gradient(
        180deg,
        #FF7043,
        #14B8A6
    );
}

.future-card:hover {
    transform: translateY(-4px);
    border-color: #14B8A6;
    box-shadow: 0px 12px 28px rgba(20,184,166,0.16);
}

.future-tag {
    display: inline-block;
    background: rgba(255, 112, 67, 0.14);
    color: #FDBA74;
    border: 1px solid rgba(255, 112, 67, 0.35);
    border-radius: 999px;
    padding: 4px 11px;
    font-size: 11.5px;
    font-weight: 800;
    margin-bottom: 10px;
}

.future-title {
    font-size: 18px;
    font-weight: 800;
    color: white;
    margin-bottom: 8px;
}

.future-text {
    font-size: 14.5px;
    color: #94A3B8;
    line-height: 1.65;
}

/* Developer Card */
.developer-card {
    background: linear-gradient(
        135deg,
        rgba(30, 41, 59, 0.92),
        rgba(15, 23, 42, 0.92)
    );
    border: 1px solid rgba(148, 163, 184, 0.20);
    border-radius: 22px;
    padding: 34px 38px;
    margin-top: 28px;
    margin-bottom: 28px;
    box-shadow: 0 18px 45px rgba(0, 0, 0, 0.18);
}

.developer-title {
    font-size: 32px;
    font-weight: 800;
    color: white;
    margin-bottom: 12px;
}

.developer-name {
    font-size: 22px;
    font-weight: 800;
    color: #FF7043;
    margin-bottom: 10px;
}

.developer-text {
    font-size: 16px;
    color: #CBD5E1;
    line-height: 1.8;
    margin-bottom: 0;
}

/* Tech Stack Cards */
.tech-card {
    background: rgba(15, 23, 42, 0.65);
    border: 1px solid #334155;
    border-radius: 14px;
    padding: 16px;
    color: #E2E8F0;
    font-size: 15.5px;
    font-weight: 600;
    margin-bottom: 14px;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(
        135deg,
        #0EA5E9,
        #14B8A6
    );
    color: white;
    border: none;
    border-radius: 12px;
    font-weight: 600;
    padding: 10px 24px;
    transition: all 0.3s ease;
}

.stButton > button:hover {
    transform: translateY(-3px);
    box-shadow: 0 10px 20px rgba(14,165,233,0.3);
}

/* Headers */
h1 {
    color: white !important;
    font-size: 3rem !important;
    font-weight: 800 !important;
    letter-spacing: -1px;
}

h2 {
    color: white !important;
    font-size: 2rem !important;
    font-weight: 700 !important;
}

h3 {
    color: #E2E8F0 !important;
    font-size: 1.3rem !important;
    font-weight: 600 !important;
}

h4 {
    color: #E2E8F0;
}

/* Metric Cards */
div[data-testid="metric-container"] {
    background-color: #1E293B;
    border: 1px solid #334155;
    border-left: 5px solid #0EA5E9;
    border-radius: 18px;
    padding: 20px;
    box-shadow: 0px 2px 8px rgba(0,0,0,0.15);
}

/* Metric Text */
div[data-testid="metric-container"] label {
    color: white !important;
}

div[data-testid="metric-container"] div {
    color: white !important;
}

/* Text */
p, li {
    color: #CBD5E1;
}

/* Horizontal Line */
hr {
    border: 1px solid #334155;
}

/* Tables */
[data-testid="stDataFrame"] {
    border-radius: 12px;
}

/* Expander */
.streamlit-expanderHeader {
    color: white;
    font-weight: bold;
}

</style>
""")

# --------------------------------------------------
# Sidebar
# --------------------------------------------------

st.sidebar.markdown(
    """
    <div class="sidebar-brand">
        <span class="aspire">Aspire</span><span class="iq">IQ</span>
    </div>
    """,
    unsafe_allow_html=True
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Home",
        "Job Market Dashboard",
        "Skill Gap Analyzer",
        "Placement Readiness",
        "Career Feedback",
        "Career Assessment Hub",
        "About AspireIQ"
    ]
)

# --------------------------------------------------
# Home Page
# --------------------------------------------------

if page == "Home":

    render_html("""
    <div class="hero-card">
        <h1>AspireIQ</h1>
        <h2>Placement Readiness & Career Guidance Platform</h2>
        <p>
            Helping students become placement-ready through
            career assessment, skill analysis, placement intelligence,
            and personalized career guidance.
        </p>
    </div>
    """)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("## Platform Features")

    col1, col2 = st.columns(2)

    with col1:
        render_html("""
        <div class="feature-card">
            <div class="feature-title">Job Market Dashboard</div>
            <div class="feature-desc">
                Analyze hiring trends, top skills and market demand.
            </div>
        </div>
        """)

        render_html("""
        <div class="feature-card">
            <div class="feature-title">Skill Gap Analyzer</div>
            <div class="feature-desc">
                Identify missing skills and improve employability.
            </div>
        </div>
        """)

        render_html("""
        <div class="feature-card">
            <div class="feature-title">Placement Readiness</div>
            <div class="feature-desc">
                Measure placement preparation and readiness score.
            </div>
        </div>
        """)

    with col2:
        render_html("""
        <div class="feature-card">
            <div class="feature-title">Career Feedback</div>
            <div class="feature-desc">
                Get personalized career suggestions.
            </div>
        </div>
        """)

        render_html("""
        <div class="feature-card">
            <div class="feature-title">Career Assessment Hub</div>
            <div class="feature-desc">
                Assess aptitude, technical skills and career strengths.
            </div>
        </div>
        """)

    st.markdown("---")

    # --------------------------------------------------
    # About Section
    # --------------------------------------------------

    render_html("""
    <div class="about-card">
        <div class="about-title">About AspireIQ</div>
        <div class="about-subtitle">Career preparation support for students</div>
        <div class="about-text">
            AspireIQ is a placement readiness platform designed to help students understand
            job market trends, identify skill gaps, evaluate placement readiness, and receive
            focused career guidance.
            <br><br>
            The platform brings together job market analytics, skill gap analysis, readiness
            scoring, and personalized feedback to help students prepare effectively for
            campus placements and early career opportunities.
        </div>
    </div>
    """)

    # --------------------------------------------------
    # Platform Highlights
    # --------------------------------------------------

    render_html("""
    <div class="section-title">Platform Highlights</div>
    """)

    highlight_col1, highlight_col2 = st.columns(2)

    with highlight_col1:
        render_html("""
        <div class="highlight-card">
            <div class="highlight-card-title">Job Market Intelligence</div>
            <div class="highlight-card-text">
                Understand hiring trends, top job roles, company demand, location trends,
                salary insights, and in-demand skills.
            </div>
        </div>
        """)

        render_html("""
        <div class="highlight-card">
            <div class="highlight-card-title">Placement Readiness Scoring</div>
            <div class="highlight-card-text">
                Calculate readiness using ATS score, resume match, skill gap score,
                and communication performance.
            </div>
        </div>
        """)

    with highlight_col2:
        render_html("""
        <div class="highlight-card">
            <div class="highlight-card-title">Skill Gap Detection</div>
            <div class="highlight-card-text">
                Compare student skills with target job roles and identify missing skills
                needed to improve employability.
            </div>
        </div>
        """)

        render_html("""
        <div class="highlight-card">
            <div class="highlight-card-title">Personalized Career Feedback</div>
            <div class="highlight-card-text">
                Provide practical suggestions to improve resume quality, technical skills,
                interview preparation, and career direction.
            </div>
        </div>
        """)

# --------------------------------------------------
# Job Market Dashboard
# --------------------------------------------------

elif page == "Job Market Dashboard":
    try:
        with open(
            "modules/Dashboard/dashboard.py",
            encoding="utf-8"
        ) as f:
            exec(f.read())
    except Exception as e:
        st.error(f"Error loading Dashboard: {e}")

# --------------------------------------------------
# Skill Gap Analyzer
# --------------------------------------------------

elif page == "Skill Gap Analyzer":
    try:
        with open(
            "modules/skill_gap/skill_gap_page.py",
            encoding="utf-8"
        ) as f:
            exec(f.read())
    except Exception as e:
        st.error(f"Error loading Skill Gap Analyzer: {e}")

# --------------------------------------------------
# Placement Readiness
# --------------------------------------------------

elif page == "Placement Readiness":
    try:
        with open(
            "modules/scoring/readiness_page.py",
            encoding="utf-8"
        ) as f:
            exec(f.read())
    except Exception as e:
        st.error(f"Error loading Placement Readiness: {e}")

# --------------------------------------------------
# Career Feedback
# --------------------------------------------------

elif page == "Career Feedback":
    try:
        with open(
            "modules/feedback/feedback_page.py",
            encoding="utf-8"
        ) as f:
            exec(f.read())
    except Exception as e:
        st.error(f"Error loading Career Feedback: {e}")

# --------------------------------------------------
# Career Assessment Hub
# --------------------------------------------------

elif page == "Career Assessment Hub":
    try:
        import importlib
        import integration.dashboard as assessment_dashboard

        importlib.reload(assessment_dashboard)

        assessment_dashboard.show_dashboard_page()

    except Exception as e:
        st.error(f"Error loading Career Assessment Hub: {e}")

# --------------------------------------------------
# About AspireIQ
# --------------------------------------------------

elif page == "About AspireIQ":

    render_html("""
    <div class="about-card">
        <div class="about-title">About AspireIQ</div>
        <div class="about-subtitle">Placement Readiness & Career Guidance Platform</div>
        <div class="about-text">
            AspireIQ helps students become placement-ready through career assessment,
            skill analysis, job market intelligence, readiness scoring, and personalized feedback.
            <br><br>
            It is designed as a student-focused career preparation system that supports
            better decision-making, targeted learning, and improved placement preparation.
        </div>
    </div>
    """)

    render_html("""
    <div class="section-title">Core Modules</div>
    """)

    module_col1, module_col2 = st.columns(2)

    with module_col1:
        render_html("""
        <div class="highlight-card">
            <div class="highlight-card-title">Job Market Dashboard</div>
            <div class="highlight-card-text">
                Displays job trends, hiring companies, top locations, salary analysis,
                and skill demand from job market data.
            </div>
        </div>
        """)

        render_html("""
        <div class="highlight-card">
            <div class="highlight-card-title">Placement Readiness Engine</div>
            <div class="highlight-card-text">
                Measures readiness using resume match, ATS score, skill gap score,
                and communication score.
            </div>
        </div>
        """)

    with module_col2:
        render_html("""
        <div class="highlight-card">
            <div class="highlight-card-title">Skill Gap Analyzer</div>
            <div class="highlight-card-text">
                Compares user skills with selected target roles and recommends missing
                skills to learn.
            </div>
        </div>
        """)

        render_html("""
        <div class="highlight-card">
            <div class="highlight-card-title">Career Feedback System</div>
            <div class="highlight-card-text">
                Provides personalized suggestions to improve placement preparation
                and career direction.
            </div>
        </div>
        """)

    # --------------------------------------------------
    # Future Enhancements
    # --------------------------------------------------

    render_html("""
    <div class="section-title">Future Enhancements</div>
    """)

    future_col1, future_col2 = st.columns(2)

    with future_col1:
        render_html("""
        <div class="future-card">
            <div class="future-tag">Planned</div>
            <div class="future-title">Career Guidance Chatbot</div>
            <div class="future-text">
                Add an interactive chatbot to answer career, resume, placement,
                and skill-related questions.
            </div>
        </div>
        """)

        render_html("""
        <div class="future-card">
            <div class="future-tag">Planned</div>
            <div class="future-title">Interview Question Generator</div>
            <div class="future-text">
                Generate role-based interview questions for technical,
                aptitude, HR, and communication practice.
            </div>
        </div>
        """)

    with future_col2:
        render_html("""
        <div class="future-card">
            <div class="future-tag">Planned</div>
            <div class="future-title">Resume Improvement Assistant</div>
            <div class="future-text">
                Suggest better resume points, missing sections, project improvements,
                and stronger skill presentation.
            </div>
        </div>
        """)

        render_html("""
        <div class="future-card">
            <div class="future-tag">Planned</div>
            <div class="future-title">Job Recommendation System</div>
            <div class="future-text">
                Recommend suitable job roles based on skills, readiness level,
                resume strength, and career interests.
            </div>
        </div>
        """)

    render_html("""
    <div class="about-card">
        <div class="about-title">Technologies Used</div>
    </div>
    """)

    tech_col1, tech_col2, tech_col3 = st.columns(3)

    with tech_col1:
        render_html('<div class="tech-card">Python</div>')
        render_html('<div class="tech-card">Streamlit</div>')

    with tech_col2:
        render_html('<div class="tech-card">Pandas</div>')
        render_html('<div class="tech-card">Plotly</div>')

    with tech_col3:
        render_html('<div class="tech-card">Scikit-Learn</div>')
        render_html('<div class="tech-card">spaCy</div>')

    render_html("""
    <div class="developer-card">
        <div class="developer-title">Developed By</div>
        <div class="developer-name">AspireIQ Team</div>
        <div class="developer-text">
            AspireIQ was developed as a student-focused placement readiness project
            to support career preparation, skill analysis, job market understanding,
            readiness scoring, and personalized improvement planning.
        </div>
    </div>
    """)