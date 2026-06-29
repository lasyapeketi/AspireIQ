"""
keyword_matcher.py
─────────────────────────────────────────────
AspireIQ › modules › ats › keyword_matcher.py

RESPONSIBILITY:
  • Accept a raw job description (str)
  • Extract all meaningful keywords from it
  • Accept resume skills (list[str]) from the existing Resume Analyzer
  • Compare JD keywords vs resume skills
  • Return matched keywords and missing keywords

HOW IT CONNECTS:
  ats_calculator.py
      └── calls extract_jd_keywords(jd_text)
                  └── returns jd_keywords (list[str])
      └── calls match_keywords(jd_keywords, resume_skills)
                  └── returns {
                          "matched":  [...],
                          "missing":  [...],
                          "jd_keywords": [...]
                      }

DATA FLOW:
  resume_page.py  ──► st.session_state["resume_skills"]
                                │
                                ▼
  ats_page.py  ──► ats_calculator.calculate_ats_score(
                        resume_skills = st.session_state["resume_skills"],
                        jd_text       = user_typed_jd
                   )
                         │
                         ▼
                   keyword_matcher.match_keywords(...)
"""

import re                    # standard library – regular expressions
from typing import TypedDict # for structured return type hints


# ─────────────────────────────────────────────────────────────────────────────
# SHARED TECHNICAL SKILLS MASTER LIST
# This mirrors the list in skill_extractor.py so that JD keyword extraction
# uses the same vocabulary as resume skill extraction.
# Keeping them in sync means matched/missing comparisons are always fair.
# ─────────────────────────────────────────────────────────────────────────────
TECH_KEYWORDS: list[str] = [
    # Programming languages
    "python", "java", "javascript", "typescript", "c", "c++", "c#",
    "r", "go", "golang", "rust", "swift", "kotlin", "scala", "ruby",
    "php", "perl", "matlab", "julia", "dart", "bash", "shell",

    # Web frameworks
    "django", "flask", "fastapi", "react", "angular", "vue", "nextjs",
    "nuxtjs", "express", "spring", "springboot", "laravel", "rails",
    "asp.net", "streamlit", "gradio", "node.js", "nodejs",

    # Databases
    "sql", "mysql", "postgresql", "sqlite", "mongodb", "redis",
    "cassandra", "dynamodb", "oracle", "firebase", "supabase",
    "elasticsearch", "neo4j",

    # Data / ML / AI
    "machine learning", "deep learning", "neural network", "nlp",
    "natural language processing", "computer vision", "data science",
    "pandas", "numpy", "scipy", "matplotlib", "seaborn", "plotly",
    "scikit-learn", "sklearn", "tensorflow", "keras", "pytorch",
    "xgboost", "lightgbm", "huggingface", "transformers", "spacy",
    "nltk", "opencv", "langchain", "llm", "generative ai", "gen ai",

    # Cloud & DevOps
    "aws", "azure", "gcp", "google cloud", "docker", "kubernetes",
    "jenkins", "ci/cd", "terraform", "ansible", "github actions",
    "linux", "unix", "nginx", "apache",

    # Tools & Others
    "git", "github", "gitlab", "bitbucket", "jira", "confluence",
    "figma", "postman", "swagger", "rest api", "graphql", "grpc",
    "hadoop", "spark", "kafka", "airflow", "tableau", "power bi",
    "excel", "jupyter", "vs code", "intellij",

    # Soft / professional skills often in JDs
    "communication", "teamwork", "problem solving", "leadership",
    "agile", "scrum", "kanban", "project management", "time management",
    "critical thinking", "collaboration", "analytical", "presentation",

    # CS fundamentals often in JDs
    "data structures", "algorithms", "object oriented", "oop",
    "system design", "microservices", "api development",
    "software development", "software engineering",
    "testing", "unit testing", "debugging", "code review",

    # Roles / domains often in JDs
    "data analyst", "data engineer", "data scientist",
    "backend", "frontend", "full stack", "fullstack",
    "cloud computing", "cybersecurity", "devops", "mlops",
    "business intelligence", "bi", "etl", "data pipeline",
    "statistics", "probability", "linear algebra",
    "research", "internship", "graduate",
]

# Build a set (lowercase) for O(1) membership checks
TECH_KEYWORDS_SET: set[str] = set(TECH_KEYWORDS)


# ─────────────────────────────────────────────────────────────────────────────
# TYPE DEFINITION FOR THE RETURN VALUE
# TypedDict lets us document exactly what keys the return dict will have.
# ─────────────────────────────────────────────────────────────────────────────
class MatchResult(TypedDict):
    jd_keywords:  list[str]   # all keywords found in the job description
    matched:      list[str]   # keywords present in BOTH jd and resume
    missing:      list[str]   # keywords in jd but NOT in resume


# ─────────────────────────────────────────────────────────────────────────────
# PUBLIC FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def extract_jd_keywords(jd_text: str) -> list[str]:
    """
    Extract all recognised technical / professional keywords from a job
    description text.

    Strategy
    --------
    We scan the JD text for every phrase in TECH_KEYWORDS_SET using
    word-boundary regex.  This is the same approach used by skill_extractor.py,
    which ensures the vocabulary is consistent between resume parsing and JD
    parsing.

    Parameters
    ----------
    jd_text : str
        Raw text of a job description (copy-pasted by the user)

    Returns
    -------
    list[str]
        Sorted list of unique keywords found in the JD, in display-friendly
        title case (e.g. "Python", "Machine Learning", "REST API")
    """
    if not jd_text or not jd_text.strip():
        return []

    found: set[str] = set()

    for keyword in TECH_KEYWORDS_SET:
        # Build a word-boundary regex for each keyword
        # re.escape handles special chars like c++, ci/cd
        pattern = re.compile(
            r"\b" + re.escape(keyword) + r"\b",
            re.IGNORECASE,
        )
        if pattern.search(jd_text):
            found.add(_normalise_keyword(keyword))

    return sorted(found)


def match_keywords(
    jd_keywords:    list[str],
    resume_skills:  list[str],
) -> MatchResult:
    """
    Compare job-description keywords against resume skills to find what
    the candidate has and what they are missing.

    Parameters
    ----------
    jd_keywords : list[str]
        Output of extract_jd_keywords() — keywords required by the job.

    resume_skills : list[str]
        Output of skill_extractor.extract_skills()["skills"] — skills
        already extracted from the candidate's resume.

    Returns
    -------
    MatchResult (TypedDict) with keys:
        "jd_keywords" – all JD keywords
        "matched"     – keywords found in both JD and resume
        "missing"     – keywords in JD but absent from resume

    How matching works
    ------------------
    We normalise both lists to lowercase before comparing so that
    "Python" == "python" == "PYTHON".  The original display-case strings
    are preserved in the output.
    """
    if not jd_keywords:
        return {"jd_keywords": [], "matched": [], "missing": []}

    # Normalise resume skills to lowercase for comparison
    resume_lower: set[str] = {s.lower().strip() for s in resume_skills}

    matched: list[str] = []
    missing: list[str] = []

    for kw in jd_keywords:
        kw_lower = kw.lower().strip()

        # Check for exact match first
        if kw_lower in resume_lower:
            matched.append(kw)
            continue

        # Check for partial match:
        # e.g. JD says "Machine Learning", resume has "ML" → count as matched
        # e.g. JD says "Scikit-learn", resume has "Scikit-learn" (title case)
        partial_match_found = False
        for resume_skill_lower in resume_lower:
            if _is_partial_match(kw_lower, resume_skill_lower):
                partial_match_found = True
                break

        if partial_match_found:
            matched.append(kw)
        else:
            missing.append(kw)

    return {
        "jd_keywords": jd_keywords,
        "matched":     sorted(matched),
        "missing":     sorted(missing),
    }


# ─────────────────────────────────────────────────────────────────────────────
# PRIVATE HELPERS
# ─────────────────────────────────────────────────────────────────────────────

# Abbreviation map: if the JD says the long form and the resume has the short
# form (or vice versa), we still count it as a match.
_ABBREVIATIONS: dict[str, str] = {
    "machine learning":               "ml",
    "natural language processing":    "nlp",
    "artificial intelligence":        "ai",
    "deep learning":                  "dl",
    "large language model":           "llm",
    "object oriented programming":    "oop",
    "continuous integration":         "ci",
    "continuous deployment":          "cd",
    "business intelligence":          "bi",
    "scikit-learn":                   "sklearn",
    "scikit learn":                   "sklearn",
    "node.js":                        "nodejs",
    "generative ai":                  "gen ai",
}
# Reverse map so we can look up in both directions
_ABBREV_REVERSE: dict[str, str] = {v: k for k, v in _ABBREVIATIONS.items()}


def _is_partial_match(a: str, b: str) -> bool:
    """
    Return True if strings a and b refer to the same concept via:
      1. One is a known abbreviation of the other
      2. One contains the other as a substring (for compound phrases)
    """
    # Abbreviation check (both directions)
    if _ABBREVIATIONS.get(a) == b or _ABBREVIATIONS.get(b) == a:
        return True
    if _ABBREV_REVERSE.get(a) == b or _ABBREV_REVERSE.get(b) == a:
        return True
    # Substring check (e.g. "postgresql" inside "postgresql database")
    if len(a) > 3 and a in b:
        return True
    if len(b) > 3 and b in a:
        return True
    return False


def _normalise_keyword(keyword: str) -> str:
    """
    Return a human-friendly display version of a keyword.
    e.g. "machine learning" → "Machine Learning"
         "aws"              → "AWS"
         "ci/cd"            → "CI/CD"
    """
    UPPERCASE = {
        "sql", "aws", "gcp", "api", "nlp", "llm", "ai", "ml", "dl",
        "oop", "bi", "etl", "ci/cd", "html", "css", "php", "r", "c",
        "c++", "c#",
    }
    if keyword.lower() in UPPERCASE:
        return keyword.upper()

    PROPER = {
        "python": "Python", "java": "Java", "javascript": "JavaScript",
        "typescript": "TypeScript", "node.js": "Node.js", "nodejs": "Node.js",
        "mysql": "MySQL", "postgresql": "PostgreSQL", "mongodb": "MongoDB",
        "github": "GitHub", "gitlab": "GitLab", "django": "Django",
        "flask": "Flask", "fastapi": "FastAPI", "tensorflow": "TensorFlow",
        "pytorch": "PyTorch", "scikit-learn": "Scikit-learn",
        "sklearn": "Scikit-learn", "huggingface": "HuggingFace",
        "langchain": "LangChain", "power bi": "Power BI",
        "github actions": "GitHub Actions", "google cloud": "Google Cloud",
        "rest api": "REST API", "machine learning": "Machine Learning",
        "deep learning": "Deep Learning", "data science": "Data Science",
        "computer vision": "Computer Vision", "neural network": "Neural Network",
        "natural language processing": "Natural Language Processing",
        "object oriented": "Object Oriented", "generative ai": "Generative AI",
        "gen ai": "Gen AI", "data structures": "Data Structures",
        "software engineering": "Software Engineering",
        "system design": "System Design", "microservices": "Microservices",
        "agile": "Agile", "scrum": "Scrum", "kanban": "Kanban",
        "full stack": "Full Stack", "fullstack": "Full Stack",
    }
    return PROPER.get(keyword.lower(), keyword.title())