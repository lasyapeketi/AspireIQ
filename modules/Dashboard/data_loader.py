import pandas as pd
import streamlit as st

@st.cache_data
def load_data(file_path: str) -> pd.DataFrame:

    df = pd.read_csv(file_path)

    df = df.rename(columns={
        "title": "job_title",
        "company_name": "company"
    })

    text_columns = ["job_title", "company", "location", "skills"]
    for col in text_columns:
        if col in df.columns:
            df[col] = df[col].fillna("Unknown")

    numeric_columns = df.select_dtypes(include=["number"]).columns
    for col in numeric_columns:
        df[col] = df[col].fillna(df[col].median())

    return df