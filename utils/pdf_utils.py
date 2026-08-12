"""
utils/pdf_utils.py
--------------------
Utilities for extracting text content from uploaded PDF files.
"""

import io

from pypdf import PdfReader

from config import MAX_PDF_PAGES


def extract_text_from_pdf(uploaded_file) -> str:
    """
    Extract plain text from an uploaded PDF file (a Streamlit UploadedFile).

    Args:
        uploaded_file: file-like object returned by st.file_uploader.

    Returns:
        Extracted text as a single string. Returns an empty string if the
        PDF has no extractable text.

    Raises:
        RuntimeError: if the file cannot be parsed as a PDF.
    """
    if uploaded_file is None:
        return ""

    try:
        file_bytes = uploaded_file.getvalue()
        reader = PdfReader(io.BytesIO(file_bytes))

        text_chunks = []
        num_pages = min(len(reader.pages), MAX_PDF_PAGES)

        for i in range(num_pages):
            page = reader.pages[i]
            page_text = page.extract_text() or ""
            if page_text.strip():
                text_chunks.append(page_text.strip())

        return "\n\n".join(text_chunks).strip()

    except Exception as exc:
        raise RuntimeError(f"Failed to extract text from PDF: {exc}") from exc


def get_pdf_page_count(uploaded_file) -> int:
    """Return the number of pages in an uploaded PDF (0 if unreadable)."""
    try:
        file_bytes = uploaded_file.getvalue()
        reader = PdfReader(io.BytesIO(file_bytes))
        return len(reader.pages)
    except Exception:
        return 0


def truncate_text(text: str, max_chars: int) -> str:
    """Truncate text to a maximum number of characters, keeping it readable."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "\n\n...[content truncated for length]..."
