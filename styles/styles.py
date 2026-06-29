import streamlit as st

def apply_global_styles():
    st.markdown("""
    <style>

    /* Main page width and spacing */
    .main .block-container {
        max-width: 1200px;
        padding-top: 4rem;
        padding-left: 4rem;
        padding-right: 4rem;
    }

    /* Normal app text */
    html, body, [class*="css"] {
        font-size: 17px;
    }

    /* Top small heading */
    .status-text {
        font-size: 18px;
        font-weight: 700;
        letter-spacing: 0.6px;
        margin-bottom: 30px;
        color: #eaf2ff;
    }

    /* Page main title */
    .page-title {
        font-size: 48px;
        font-weight: 800;
        margin-bottom: 30px;
        color: white;
        line-height: 1.2;
    }

    /* Input labels */
    label {
        font-size: 17px !important;
        font-weight: 600 !important;
        color: #eaf2ff !important;
    }

    /* Dropdown text */
    div[data-baseweb="select"] * {
        font-size: 16px !important;
    }

    /* Text input */
    .stTextInput input {
        font-size: 16px !important;
        height: 48px !important;
    }

    /* Button */
    .stButton button {
        font-size: 16px !important;
        font-weight: 600 !important;
        padding: 12px 28px !important;
        border-radius: 12px !important;
    }

    /* Sidebar title */
    section[data-testid="stSidebar"] h1 {
        font-size: 42px !important;
        font-weight: 800 !important;
    }

    /* Sidebar text */
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span {
        font-size: 16px !important;
    }

    /* Sidebar spacing */
    section[data-testid="stSidebar"] {
        width: 330px !important;
    }

    </style>
    """, unsafe_allow_html=True)