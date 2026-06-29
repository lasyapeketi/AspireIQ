import pandas as pd
import plotly.express as px

def get_average_salary(df):
    if "normalized_salary" in df.columns:
        return round(df["normalized_salary"].mean(), 2)
    return 0


def get_highest_paying_roles(df, top_n=10):
    if "job_title" not in df.columns or "normalized_salary" not in df.columns:
        return pd.DataFrame()

    return (
        df.groupby("job_title")["normalized_salary"]
        .mean()
        .sort_values(ascending=False)
        .head(top_n)
        .reset_index()
    )


def create_salary_distribution(df):
    fig = px.histogram(
        df,
        x="normalized_salary",
        nbins=30,
        title="Salary Distribution"
    )

    fig.update_layout(
        xaxis_title="Salary",
        yaxis_title="Number of Jobs"
    )

    return fig