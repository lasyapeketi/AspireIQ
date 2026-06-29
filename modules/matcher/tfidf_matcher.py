"""
tfidf_matcher.py
─────────────────────────────────────────────
AspireIQ › modules › matcher › tfidf_matcher.py

WHAT IS TF-IDF?  (explained for beginners)
─────────────────────────────────────────────
TF-IDF stands for Term Frequency – Inverse Document Frequency.
It is a way to measure how IMPORTANT a word is inside a document.

  • TF  (Term Frequency)  = how often a word appears in ONE document
  • IDF (Inverse Doc Freq) = how rare that word is ACROSS all documents

Words like "the", "and", "is" appear everywhere → low IDF → low score.
Words like "TensorFlow", "PostgreSQL" are rare → high IDF → high score.

The result is a VECTOR (a list of numbers) — one number per word in the
vocabulary.  Two similar documents will produce similar vectors.

RESPONSIBILITY:
  • Accept resume text (str) and job-description text (str)
  • Clean and preprocess both texts
  • Convert both into TF-IDF vectors using scikit-learn
  • Return the two vectors so similarity_calculator.py can compare them

HOW IT CONNECTS:
  similarity_calculator.py
      └── calls build_tfidf_vectors(resume_text, jd_text)
                    └── returns (resume_vector, jd_vector, vectorizer)
                               ↓
              compute_cosine_similarity(resume_vector, jd_vector)
                    └── returns match_percentage (float)
"""

import re                                          # standard library – regex
from typing import Tuple                           # for type hints

from sklearn.feature_extraction.text import TfidfVectorizer
# TfidfVectorizer:
#   Given a list of text documents, it builds a vocabulary of all words,
#   then converts each document into a TF-IDF vector.
#   We always pass it exactly 2 documents: [resume_text, jd_text].
#   Output shape: (2 documents  ×  N vocabulary words)

import scipy.sparse                                # type for the returned matrix


# ─────────────────────────────────────────────────────────────────────────────
# STOP WORDS
# These are common English words that carry no meaning for matching.
# scikit-learn has a built-in English stop-word list; we add a few
# tech-resume-specific extras.
# ─────────────────────────────────────────────────────────────────────────────
EXTRA_STOP_WORDS: list[str] = [
    # Resume boilerplate words that appear in almost every resume/JD
    "responsible", "responsibilities", "requirement", "requirements",
    "experience", "experienced", "including", "include", "includes",
    "ability", "strong", "good", "excellent", "knowledge", "understanding",
    "work", "worked", "working", "team", "teams", "company", "position",
    "role", "candidate", "candidates", "applicant", "applicants",
    "degree", "university", "college", "institute", "years", "year",
    "month", "months", "minimum", "maximum", "preferred", "plus",
    "bonus", "opportunity", "opportunities", "join", "looking",
    # Generic filler
    "etc", "eg", "ie", "also", "well", "like", "using", "used", "use",
    "based", "related", "relevant", "various", "given", "new", "may",
    "will", "shall", "must", "should", "would", "could", "able",
]


# ─────────────────────────────────────────────────────────────────────────────
# PUBLIC FUNCTION
# ─────────────────────────────────────────────────────────────────────────────

def build_tfidf_vectors(
    resume_text: str,
    jd_text:     str,
) -> Tuple[scipy.sparse.csr_matrix, scipy.sparse.csr_matrix, TfidfVectorizer]:
    """
    Preprocess and convert resume + JD text into TF-IDF vectors.

    Parameters
    ----------
    resume_text : str
        Raw text extracted from the PDF resume (from pdf_loader.load_pdf,
        stored in st.session_state["resume_text"]).

    jd_text : str
        Raw job-description text typed/pasted by the user in the UI.

    Returns
    -------
    Tuple of three items:
        resume_vector : sparse matrix (1 × vocab_size)
            TF-IDF representation of the resume.

        jd_vector : sparse matrix (1 × vocab_size)
            TF-IDF representation of the job description.

        vectorizer : TfidfVectorizer
            The fitted vectorizer — returned so callers can inspect the
            vocabulary or feature names if needed.

    Why return a tuple?
    -------------------
    similarity_calculator.py receives both vectors and computes their
    cosine similarity.  The vectorizer is included so the vocabulary
    (all words used to build vectors) is accessible for debugging.

    Example
    -------
    >>> rv, jv, vec = build_tfidf_vectors(resume_text, jd_text)
    >>> rv.shape
    (1, 342)   ← 1 document,  342 unique words in vocabulary
    """

    # ── Guard: empty inputs ──────────────────────────────────────────────────
    if not resume_text or not resume_text.strip():
        raise ValueError(
            "Resume text is empty. Please upload and analyse your resume first."
        )
    if not jd_text or not jd_text.strip():
        raise ValueError(
            "Job description is empty. Please paste a job description."
        )

    # ── Step 1: Preprocess both texts ────────────────────────────────────────
    clean_resume = _preprocess(resume_text)
    clean_jd     = _preprocess(jd_text)

    # ── Step 2: Build and fit the TF-IDF vectorizer on BOTH texts ───────────
    # We fit on both documents together so the vocabulary (column indices)
    # is the same for both vectors — required for cosine similarity to work.
    vectorizer = TfidfVectorizer(
        stop_words   = _build_stop_words(),   # ignore common/filler words
        ngram_range  = (1, 2),                # unigrams AND bigrams
        # ↑ bigrams let us capture "machine learning", "data science",
        #   "software engineer" as single features instead of split words.
        min_df       = 1,                     # keep words appearing ≥1 time
        max_df       = 1.0,                   # keep all words (both docs only)
        sublinear_tf = True,                  # dampen high raw term counts
        # ↑ sublinear_tf=True applies log(TF)+1 instead of raw TF,
        #   preventing very frequent words from dominating the vector.
        max_features = 5000,                  # cap vocab size for performance
    )

    # fit_transform returns a (2 × vocab_size) sparse matrix
    tfidf_matrix = vectorizer.fit_transform([clean_resume, clean_jd])

    # Slice out row 0 (resume) and row 1 (job description)
    resume_vector = tfidf_matrix[0]   # shape: (1, vocab_size)
    jd_vector     = tfidf_matrix[1]   # shape: (1, vocab_size)

    return resume_vector, jd_vector, vectorizer


def get_top_tfidf_terms(
    vectorizer: TfidfVectorizer,
    vector:     scipy.sparse.csr_matrix,
    top_n:      int = 15,
) -> list[str]:
    """
    Return the top N most important words from a TF-IDF vector.

    Useful for showing the user which words in their resume/JD were
    weighted most heavily by the model.

    Parameters
    ----------
    vectorizer : TfidfVectorizer   The fitted vectorizer (from build_tfidf_vectors)
    vector     : sparse matrix     One document's TF-IDF vector
    top_n      : int               How many top terms to return (default 15)

    Returns
    -------
    list[str]   Top terms sorted by TF-IDF weight, highest first.
    """
    # Get the feature (word) names array
    feature_names = vectorizer.get_feature_names_out()

    # Convert sparse vector to a flat numpy array of scores
    scores = vector.toarray().flatten()

    # Pair each word with its score, sort descending, take top_n
    word_score_pairs = sorted(
        zip(feature_names, scores),
        key=lambda pair: pair[1],
        reverse=True,
    )
    return [word for word, score in word_score_pairs[:top_n] if score > 0]


# ─────────────────────────────────────────────────────────────────────────────
# PRIVATE HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _preprocess(text: str) -> str:
    """
    Clean raw text so TF-IDF is not distracted by punctuation, numbers,
    special characters, or inconsistent capitalisation.

    Steps:
      1. Lowercase everything
      2. Expand common abbreviations (c++ → cplusplus)
      3. Remove URLs
      4. Remove special characters except hyphens between words
      5. Collapse multiple spaces into one
      6. Strip leading/trailing whitespace
    """
    text = text.lower()

    # Expand programming language names that get destroyed by punctuation removal
    text = text.replace("c++",   "cplusplus")
    text = text.replace("c#",    "csharp")
    text = text.replace("ci/cd", "cicd")
    text = text.replace("node.js", "nodejs")
    text = text.replace("asp.net", "aspnet")

    # Remove URLs (http://... or www....)
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)

    # Remove email addresses
    text = re.sub(r"\S+@\S+", " ", text)

    # Remove all punctuation except hyphens (hyphens connect compound words)
    text = re.sub(r"[^\w\s\-]", " ", text)

    # Remove standalone numbers (e.g. "3 years" – "3" adds no signal)
    text = re.sub(r"\b\d+\b", " ", text)

    # Replace multiple spaces / newlines with a single space
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def _build_stop_words() -> list[str]:
    """
    Combine scikit-learn's built-in English stop words with our
    resume-specific extras.

    Returns a flat list of strings (the format TfidfVectorizer expects).
    """
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
    combined = set(ENGLISH_STOP_WORDS) | set(EXTRA_STOP_WORDS)
    return list(combined)