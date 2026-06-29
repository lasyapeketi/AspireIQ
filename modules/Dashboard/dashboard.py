# =============================================================================
# Job Market Intelligence Dashboard
# =============================================================================
# This module provides an interactive dashboard for analyzing job market data.
# It displays key metrics and visualizations to help understand hiring trends.
# =============================================================================

import streamlit as st
import pandas as pd
import plotly.express as px

from modules.Dashboard.data_loader import load_data

from modules.Dashboard.salary_analysis import (
    get_average_salary,
    get_highest_paying_roles,
    create_salary_distribution
)

from modules.Dashboard.skill_analysis import (
    get_top_skills,
    create_skill_chart
)


# -----------------------------------------------------------------------------
# Page Configuration
# -----------------------------------------------------------------------------

st.set_page_config(
    page_title="Job Market Intelligence",
    page_icon="📊",
    layout="wide"
)


# --------------------------------------------------
# Dashboard Page Styling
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
.dashboard-hero {
    background: rgba(30, 41, 59, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 22px;
    padding: 2.4rem 3rem;
    margin-bottom: 2rem;
    box-shadow: 0 18px 45px rgba(0, 0, 0, 0.16);
}

/* Main heading */
.dashboard-title {
    font-size: 46px;
    font-weight: 800;
    letter-spacing: -1px;
    line-height: 1.15;
    margin-bottom: 1rem;
}

/* Subtitle */
.dashboard-subtitle {
    font-size: 17px;
    line-height: 1.6;
    max-width: 850px;
    opacity: 0.9;
}

/* Section cards */
.dashboard-card {
    background: rgba(30, 41, 59, 0.72);
    padding: 1.4rem 1.8rem;
    border-radius: 18px;
    margin-top: 1.8rem;
    margin-bottom: 1.4rem;
    box-shadow: 0 18px 45px rgba(0, 0, 0, 0.16);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-left: 5px solid #14B8A6;
}

.dashboard-card h2 {
    font-size: 28px;
    font-weight: 800;
    margin: 0;
}

/* Metric styling */
div[data-testid="stMetricValue"] {
    font-size: 32px !important;
    font-weight: 850 !important;
}

div[data-testid="stMetricLabel"] {
    font-size: 15px !important;
    font-weight: 600 !important;
}

/* Subheaders */
h3 {
    font-size: 24px !important;
    font-weight: 800 !important;
    margin-top: 1.4rem !important;
}

/* Sidebar text */
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p {
    font-size: 16px !important;
}

/* Sidebar title */
section[data-testid="stSidebar"] h1 {
    font-size: 42px !important;
}

/* Hide Streamlit header gap */
header[data-testid="stHeader"] {
    height: 0px;
}

</style>
""", unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# Visualization Functions
# -----------------------------------------------------------------------------

def create_bar_chart(df: pd.DataFrame, column: str, title: str, top_n: int = 10) -> px.bar:
    """
    Create a horizontal bar chart showing the top N values for a column.
    """

    counts = df[column].value_counts().head(top_n).reset_index()
    counts.columns = [column, "count"]

    counts = counts.sort_values("count", ascending=True)

    fig = px.bar(
        counts,
        x="count",
        y=column,
        orientation="h",
        title=title,
        color="count",
        color_continuous_scale=[
            "#0F172A",
            "#1E293B",
            "#14B8A6"
        ]
    )

    fig.update_layout(
        xaxis_title="Number of Jobs",
        yaxis_title="",
        showlegend=False,
        coloraxis_showscale=False,
        height=400,

        paper_bgcolor="#1E293B",
        plot_bgcolor="#1E293B",

        font=dict(color="white"),

        xaxis=dict(
            color="white",
            gridcolor="#334155"
        ),

        yaxis=dict(
            color="white",
            gridcolor="#334155"
        )
    )

    return fig


# -----------------------------------------------------------------------------
# Main Dashboard Application
# -----------------------------------------------------------------------------

def main():
    """
    Main function that runs the Streamlit dashboard application.
    """

    # -------------------------------------------------------------------------
    # Dashboard Header
    # -------------------------------------------------------------------------

    st.markdown("""
<div class="dashboard-hero">
    <div class="dashboard-title">Job Market Intelligence Dashboard</div>
    <div class="dashboard-subtitle">
        Analyze hiring trends, job opportunities, salary insights, top roles,
        and in-demand skills from the job market dataset.
    </div>
</div>
""", unsafe_allow_html=True)

    # -------------------------------------------------------------------------
    # Data Loading Section
    # -------------------------------------------------------------------------

    DATA_FILE = "data/postings.csv"

    try:
        df = load_data(DATA_FILE)

    except FileNotFoundError:
        st.error(f"Dataset not found: `{DATA_FILE}`")
        st.info(
            """
            **How to fix this:**
            1. Place your CSV file inside the `data` folder.
            2. Rename your file to `postings.csv`, OR
            3. Update the `DATA_FILE` variable in the code to match your filename.

            **Expected CSV columns:**
            - `job_title` — The title of the job position
            - `company` — The hiring company name
            - `location` — Job location
            - `skills` — Required skills for the job
            - `salary` — Salary information
            """
        )
        st.stop()

    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        st.stop()

    # -------------------------------------------------------------------------
    # Key Metrics Section
    # -------------------------------------------------------------------------

    st.markdown("""
<div class="dashboard-card">
    <h2>Key Metrics</h2>
</div>
""", unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)

    total_jobs = len(df)
    unique_companies = df["company"].nunique() if "company" in df.columns else 0
    unique_locations = df["location"].nunique() if "location" in df.columns else 0
    average_salary = get_average_salary(df)

    with col1:
        st.metric(
            label="Total Jobs",
            value=f"{total_jobs:,}"
        )

    with col2:
        st.metric(
            label="Unique Companies",
            value=f"{unique_companies:,}"
        )

    with col3:
        st.metric(
            label="Unique Locations",
            value=f"{unique_locations:,}"
        )

    with col4:
        st.metric(
            label="Average Salary",
            value=f"{average_salary:,.0f}"
        )

    st.markdown("---")

    # -------------------------------------------------------------------------
    # Market Insights Section
    # -------------------------------------------------------------------------

    st.markdown("""
<div class="dashboard-card">
    <h2>Market Insights</h2>
</div>
""", unsafe_allow_html=True)

    if "job_title" in df.columns:
        st.subheader("Top 10 Job Titles")

        fig_jobs = create_bar_chart(
            df,
            column="job_title",
            title="Most In-Demand Job Titles",
            top_n=10
        )

        st.plotly_chart(fig_jobs, use_container_width=True)

    else:
        st.warning("Column `job_title` not found in dataset.")

    st.markdown("---")

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        if "location" in df.columns:
            st.subheader("Top 10 Hiring Locations")

            fig_locations = create_bar_chart(
                df,
                column="location",
                title="Top Hiring Locations",
                top_n=10
            )

            st.plotly_chart(fig_locations, use_container_width=True)

        else:
            st.warning("Column `location` not found in dataset.")

    with chart_col2:
        if "company" in df.columns:
            st.subheader("Top 10 Companies")

            fig_companies = create_bar_chart(
                df,
                column="company",
                title="Top Hiring Companies",
                top_n=10
            )

            st.plotly_chart(fig_companies, use_container_width=True)

        else:
            st.warning("Column `company` not found in dataset.")

    # -------------------------------------------------------------------------
    # Salary Analysis Section
    # -------------------------------------------------------------------------

    st.markdown("---")

    st.markdown("""
<div class="dashboard-card">
    <h2>Salary Analysis</h2>
</div>
""", unsafe_allow_html=True)

    salary_fig = create_salary_distribution(df)
    st.plotly_chart(salary_fig, use_container_width=True)

    st.subheader("Highest Paying Roles")

    top_roles = get_highest_paying_roles(df)

    st.dataframe(
        top_roles,
        use_container_width=True
    )

    # -------------------------------------------------------------------------
    # Skill Analysis Section
    # -------------------------------------------------------------------------

    st.markdown("---")

    st.markdown("""
<div class="dashboard-card">
    <h2>Skill Analysis</h2>
</div>
""", unsafe_allow_html=True)

    skill_fig = create_skill_chart(df)
    st.plotly_chart(skill_fig, use_container_width=True)

    st.subheader("Top Skills")

    top_skills = get_top_skills(df)

    st.dataframe(
        top_skills,
        use_container_width=True
    )

    # -------------------------------------------------------------------------
    # Data Preview Section
    # -------------------------------------------------------------------------

    st.markdown("---")

    with st.expander("Preview Raw Data"):
        st.dataframe(df.head(100), use_container_width=True)
        st.caption(f"Showing first 100 rows of {total_jobs:,} total records.")

    # -------------------------------------------------------------------------
    # Footer
    # -------------------------------------------------------------------------

    st.markdown("---")


# -----------------------------------------------------------------------------
# Entry Point
# -----------------------------------------------------------------------------

main()