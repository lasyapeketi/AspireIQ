import pandas as pd
import plotly.express as px
from collections import Counter

def get_top_skills(df, top_n=10):

    if "skills_desc" not in df.columns:
        return pd.DataFrame()

    skills_text = " ".join(df["skills_desc"].dropna().astype(str))

    skills_list = []

    for skill in skills_text.split(","):
        skills_list.append(skill.strip())

    skill_counts = Counter(skills_list)

    top_skills = pd.DataFrame(
        skill_counts.most_common(top_n),
        columns=["Skill", "Count"]
    )

    return top_skills


def create_skill_chart(df):

    top_skills = get_top_skills(df)

    fig = px.bar(
        top_skills,
        x="Count",
        y="Skill",
        orientation="h",
        title="Top Demanded Skills"
    )

    return fig