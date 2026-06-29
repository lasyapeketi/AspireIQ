"""
pdf_loader.py
─────────────────────────────────────────────
AspireIQ › modules › resume › pdf_loader.py

RESPONSIBILITY:
  • Accept an uploaded PDF file object (from Streamlit's file_uploader)
  • Read it using PyPDF2
  • Extract all text from every page
  • Return the combined text as a single string

HOW IT CONNECTS:
  resume_page.py  →  calls load_pdf(uploaded_file)
                          │
                          ▼
                   returns raw_text (str)
                          │
                          ▼
  resume_page.py  →  passes raw_text to extract_skills(raw_text)
"""

import io                    # lets us treat uploaded bytes as a file-like object
import PyPDF2                # the PDF reading library


def load_pdf(uploaded_file) -> str:
    """
    Extract and return all text from an uploaded PDF file.

    Parameters
    ----------
    uploaded_file : file-like object
        The object returned by Streamlit's st.file_uploader()

    Returns
    -------
    str
        All text found in the PDF, page by page, joined with newlines.
        Returns an empty string if no text could be extracted.

    Raises
    ------
    ValueError
        If the uploaded_file is None or not a valid PDF.
    """

    if uploaded_file is None:
        raise ValueError("No file was provided. Please upload a PDF resume.")

    # Read the raw bytes from the uploaded file and wrap them in a BytesIO
    # object so PyPDF2 can seek through it like a real file on disk.
    pdf_bytes = uploaded_file.read()
    pdf_stream = io.BytesIO(pdf_bytes)

    extracted_pages: list[str] = []

    try:
        # PdfReader is the main class in PyPDF2 for reading PDF files.
        reader = PyPDF2.PdfReader(pdf_stream)

        total_pages = len(reader.pages)

        if total_pages == 0:
            return ""   # PDF exists but has no pages

        for page_number in range(total_pages):
            page = reader.pages[page_number]

            # extract_text() returns a string with all text on that page.
            # It may return None for image-only pages, so we guard with `or ""`
            page_text = page.extract_text() or ""

            # Strip leading/trailing whitespace from each page before adding
            page_text = page_text.strip()

            if page_text:
                extracted_pages.append(page_text)

    except PyPDF2.errors.PdfReadError as exc:
        raise ValueError(
            f"Could not read the PDF file. It may be corrupted or password-protected.\n"
            f"Details: {exc}"
        ) from exc

    # Join every page's text with a double newline so sections stay separated
    full_text = "\n\n".join(extracted_pages)
    return full_text


def get_page_count(uploaded_file) -> int:
    """
    Return the number of pages in the PDF without extracting text.
    Useful for showing a quick file summary in the UI.

    Parameters
    ----------
    uploaded_file : file-like object

    Returns
    -------
    int  – number of pages, or 0 on failure
    """
    try:
        pdf_bytes = uploaded_file.read()
        pdf_stream = io.BytesIO(pdf_bytes)
        reader = PyPDF2.PdfReader(pdf_stream)
        return len(reader.pages)
    except Exception:
        return 0
