"""
skill_extractor.py
─────────────────────────────────────────────
AspireIQ › modules › resume › skill_extractor.py

RESPONSIBILITY:
  • Accept raw resume text (str)
  • Use spaCy for NLP processing (tokenization, Named Entity Recognition)
  • Extract:
      - Technical skills   (from a curated keyword list + NLP)
      - Education details  (degree / university lines)
      - Project titles     (lines under a "Projects" heading)
  • Return results in a clean dictionary

HOW IT CONNECTS:
  resume_page.py  →  calls extract_skills(raw_text)
                           │
                           ▼
                    returns dict {
                        "skills":    [...],
                        "education": [...],
                        "projects":  [...]
                    }
"""

import re                    # standard library – regular expressions
from typing import Any       # for type hints

import spacy                 # pip install spacy


# ─────────────────────────────────────────────────────────────────────────────
# Load the spaCy language model once at module level so it is not reloaded on
# every function call (loading a model takes ~1 second).
# We use "en_core_web_sm" – the small English model.  Run this command once in
# your terminal to download it:
#
#   python -m spacy download en_core_web_sm
# ─────────────────────────────────────────────────────────────────────────────
try:
    NLP = spacy.load("en_core_web_sm")
except OSError:
    # Friendly error if the model hasn't been downloaded yet
    raise OSError(
        "spaCy model 'en_core_web_sm' not found.\n"
        "Please run this command in your terminal:\n\n"
        "    python -m spacy download en_core_web_sm\n"
    )


# ─────────────────────────────────────────────────────────────────────────────
# TECHNICAL SKILLS DICTIONARY
# A curated list of common technical keywords grouped by category.
# All entries are stored in lowercase for case-insensitive matching.
# ─────────────────────────────────────────────────────────────────────────────
TECHNICAL_SKILLS: dict[str, list[str]] = {
    "programming_languages": [
        "python", "java", "javascript", "typescript", "c", "c++", "c#",
        "r", "go", "golang", "rust", "swift", "kotlin", "scala", "ruby",
        "php", "perl", "matlab", "julia", "dart", "bash", "shell",
    ],
    "web_frameworks": [
        "django", "flask", "fastapi", "react", "angular", "vue", "nextjs",
        "nuxtjs", "express", "spring", "springboot", "laravel", "rails",
        "asp.net", "streamlit", "gradio", "node.js", "nodejs",
    ],
    "databases": [
        "sql", "mysql", "postgresql", "sqlite", "mongodb", "redis",
        "cassandra", "dynamodb", "oracle", "firebase", "supabase",
        "elasticsearch", "neo4j",
    ],
    "data_ml_ai": [
        "machine learning", "deep learning", "neural network", "nlp",
        "natural language processing", "computer vision", "data science",
        "pandas", "numpy", "scipy", "matplotlib", "seaborn", "plotly",
        "scikit-learn", "sklearn", "tensorflow", "keras", "pytorch",
        "xgboost", "lightgbm", "huggingface", "transformers", "spacy",
        "nltk", "opencv", "langchain", "llm",
    ],
    "cloud_devops": [
        "aws", "azure", "gcp", "google cloud", "docker", "kubernetes",
        "jenkins", "ci/cd", "terraform", "ansible", "github actions",
        "linux", "unix", "nginx", "apache",
    ],
    "tools_other": [
        "git", "github", "gitlab", "bitbucket", "jira", "confluence",
        "figma", "postman", "swagger", "rest api", "graphql", "grpc",
        "hadoop", "spark", "kafka", "airflow", "tableau", "power bi",
        "excel", "jupyter", "vs code", "intellij",
    ],
}

# Flatten to a single set for fast lookup
ALL_SKILLS_SET: set[str] = {
    skill
    for category_skills in TECHNICAL_SKILLS.values()
    for skill in category_skills
}

# ─────────────────────────────────────────────────────────────────────────────
# SECTION HEADING PATTERNS
# These regex patterns detect common resume section headings.
# ─────────────────────────────────────────────────────────────────────────────
EDUCATION_PATTERNS = re.compile(
    r"(b\.?tech|b\.?e|b\.?sc|b\.?com|m\.?tech|m\.?sc|m\.?e|mba|ph\.?d"
    r"|bachelor|master|degree|university|institute|college|iit|nit|bits"
    r"|graduation|post.?graduation)",
    re.IGNORECASE,
)

PROJECT_SECTION_PATTERN = re.compile(
    r"^\s*(projects?|project\s+experience|academic\s+projects?"
    r"|personal\s+projects?|key\s+projects?)\s*$",
    re.IGNORECASE,
)

BULLET_OR_HEADING = re.compile(r"^[\•\-\*\▶\►\✓\→\●\○\■\□\✦\★]?\s*(.+)")


# ─────────────────────────────────────────────────────────────────────────────
# PUBLIC FUNCTION
# ─────────────────────────────────────────────────────────────────────────────

def extract_skills(text: str) -> dict[str, list[str]]:
    """
    Extract skills, education, and projects from raw resume text.

    Parameters
    ----------
    text : str
        The full text extracted from a PDF resume by pdf_loader.load_pdf()

    Returns
    -------
    dict with three keys:
        "skills"    – list of str  (unique technical skills found)
        "education" – list of str  (education-related lines)
        "projects"  – list of str  (project titles / descriptions)

    Example
    -------
    >>> result = extract_skills(resume_text)
    >>> result
    {
        "skills":    ["Python", "SQL", "Machine Learning"],
        "education": ["B.Tech Computer Science – XYZ University, 2024"],
        "projects":  ["Job Recommendation System", "Sentiment Analyser"]
    }
    """

    if not text or not text.strip():
        return {"skills": [], "education": [], "projects": []}

    skills    = _extract_technical_skills(text)
    education = _extract_education(text)
    projects  = _extract_projects(text)

    return {
        "skills":    skills,
        "education": education,
        "projects":  projects,
    }


# ─────────────────────────────────────────────────────────────────────────────
# PRIVATE HELPER FUNCTIONS
# (prefixed with _ to signal they are internal to this module)
# ─────────────────────────────────────────────────────────────────────────────

def _extract_technical_skills(text: str) -> list[str]:
    """
    Find technical skills in `text` using two strategies:

    Strategy 1 – Keyword matching:
      Check every phrase in ALL_SKILLS_SET against the lowercase text.
      Multi-word phrases (e.g. "machine learning") need word-boundary matching.

    Strategy 2 – spaCy NER (Named Entity Recognition):
      spaCy can sometimes detect technology-related proper nouns (PRODUCT, ORG)
      that are not in our curated list.  We add any short, capitalised tokens
      that appear to be tools/libraries.
    """
    text_lower = text.lower()
    found: set[str] = set()

    # --- Strategy 1: keyword list ---
    for skill in ALL_SKILLS_SET:
        if " " in skill:
            # Multi-word: use regex word boundary on the whole phrase
            pattern = re.compile(r"\b" + re.escape(skill) + r"\b", re.IGNORECASE)
            if pattern.search(text):
                found.add(_title_case_skill(skill))
        else:
            # Single word: simple substring check with word boundaries
            pattern = re.compile(r"\b" + re.escape(skill) + r"\b", re.IGNORECASE)
            if pattern.search(text):
                found.add(_title_case_skill(skill))

    # --- Strategy 2: spaCy NER ---
    doc = NLP(text[:100_000])   # spaCy has a character limit; 100k is plenty
    for ent in doc.ents:
        # PRODUCT and ORG entities often include software / tools
        if ent.label_ in ("PRODUCT", "ORG"):
            token = ent.text.strip()
            # Keep only short tokens (likely tool names, not company paragraphs)
            if 1 < len(token) <= 30 and _looks_like_tech(token):
                found.add(token)

    return sorted(found)   # alphabetical order for a clean display


def _extract_education(text: str) -> list[str]:
    """
    Return lines that mention degrees, universities, or education keywords.
    We look for the EDUCATION section heading first, then fall back to
    pattern matching across the whole text.
    """
    lines = text.splitlines()
    education_lines: list[str] = []

    in_education_section = False
    education_heading = re.compile(
        r"^\s*(education|academic\s+background|qualifications?)\s*$",
        re.IGNORECASE,
    )
    next_section_heading = re.compile(
        r"^\s*(experience|skills?|projects?|certifications?|awards?|"
        r"publications?|references?|summary|objective|contact)\s*$",
        re.IGNORECASE,
    )

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        # Detect education section start
        if education_heading.match(stripped):
            in_education_section = True
            continue

        # Detect start of a NEW section (exit education section)
        if in_education_section and next_section_heading.match(stripped):
            in_education_section = False
            continue

        if in_education_section:
            education_lines.append(stripped)
        elif EDUCATION_PATTERNS.search(stripped):
            # Fallback: the line itself mentions education keywords
            education_lines.append(stripped)

    # Deduplicate while preserving order
    return _deduplicate(education_lines)


def _extract_projects(text: str) -> list[str]:
    """
    Return project titles / first-line descriptions found under a
    'Projects' section heading.  Falls back to looking for lines that
    start with common project-indicator words.
    """
    lines = text.splitlines()
    project_lines: list[str] = []

    in_projects_section = False
    next_section_heading = re.compile(
        r"^\s*(education|experience|skills?|certifications?|awards?|"
        r"publications?|references?|summary|objective|contact|"
        r"internships?|work\s+experience)\s*$",
        re.IGNORECASE,
    )
    # Patterns that suggest a project title line
    project_title_hints = re.compile(
        r"(system|application|app|platform|tool|model|analyser|analyzer|"
        r"predictor|classifier|detector|recommendation|chatbot|bot|website|"
        r"dashboard|portal|engine|generator|framework)",
        re.IGNORECASE,
    )

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        # Detect Projects section start
        if PROJECT_SECTION_PATTERN.match(stripped):
            in_projects_section = True
            continue

        # Detect start of a NEW section
        if in_projects_section and next_section_heading.match(stripped):
            in_projects_section = False
            continue

        if in_projects_section:
            # Skip very long lines (likely descriptions, not titles)
            if len(stripped) < 120:
                # Strip leading bullets
                match = BULLET_OR_HEADING.match(stripped)
                if match:
                    project_lines.append(match.group(1).strip())

        elif project_title_hints.search(stripped) and len(stripped) < 100:
            # Fallback heuristic outside a named section
            project_lines.append(stripped)

    return _deduplicate(project_lines)


# ─────────────────────────────────────────────────────────────────────────────
# UTILITY FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def _title_case_skill(skill: str) -> str:
    """
    Return a nicely capitalised version of a skill name.
    Special cases (e.g. 'sql' → 'SQL', 'aws' → 'AWS') are handled first.
    """
    UPPERCASE_SKILLS = {
        "sql", "aws", "gcp", "nlp", "api", "ci/cd", "html", "css",
        "php", "r", "c", "c++", "c#", "ai", "ml", "dl", "llm",
    }
    if skill.lower() in UPPERCASE_SKILLS:
        return skill.upper()

    PROPER_CASE = {
        "python": "Python", "java": "Java", "javascript": "JavaScript",
        "typescript": "TypeScript", "nodejs": "Node.js", "node.js": "Node.js",
        "reactjs": "React.js", "nextjs": "Next.js", "nuxtjs": "Nuxt.js",
        "mysql": "MySQL", "postgresql": "PostgreSQL", "mongodb": "MongoDB",
        "github": "GitHub", "gitlab": "GitLab", "django": "Django",
        "flask": "Flask", "fastapi": "FastAPI", "tensorflow": "TensorFlow",
        "pytorch": "PyTorch", "scikit-learn": "Scikit-learn",
        "sklearn": "Scikit-learn", "huggingface": "HuggingFace",
        "langchain": "LangChain", "openai": "OpenAI",
        "machine learning": "Machine Learning",
        "deep learning": "Deep Learning",
        "natural language processing": "Natural Language Processing",
        "computer vision": "Computer Vision",
        "data science": "Data Science",
        "neural network": "Neural Network",
        "rest api": "REST API",
        "google cloud": "Google Cloud",
        "power bi": "Power BI",
        "github actions": "GitHub Actions",
    }
    return PROPER_CASE.get(skill.lower(), skill.title())


def _looks_like_tech(token: str) -> bool:
    """
    Return True if a spaCy-detected entity looks like a technology name
    rather than a person, place, or general organisation.
    """
    # Reject tokens that are purely numbers or very common English words
    common_words = {
        "The", "A", "An", "This", "That", "We", "I", "You", "He",
        "She", "They", "It", "Our", "My", "Your", "Their",
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December",
        "Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
        "Saturday", "Sunday",
    }
    if token in common_words:
        return False
    if token.isdigit():
        return False
    return True


def _deduplicate(items: list[str]) -> list[str]:
    """Remove duplicates while preserving insertion order."""
    seen: set[str] = set()
    result: list[str] = []
    for item in items:
        key = item.lower().strip()
        if key and key not in seen:
            seen.add(key)
            result.append(item)
    return result
