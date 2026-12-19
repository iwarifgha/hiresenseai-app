import io
from pathlib import Path

import fitz
from docx import Document


SUPPORTED_EXTENSIONS = {".pdf", ".docx"}


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract readable text from a PDF document."""

    try:
        pdf_document = fitz.open(
            stream=file_bytes,
            filetype="pdf",
        )

        try:
            extracted_pages = []

            for page in pdf_document:
                extracted_pages.append(page.get_text())

            return "\n".join(extracted_pages).strip()

        finally:
            pdf_document.close()

    except Exception as error:
        raise ValueError("Unable to read this PDF document.") from error


def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extract readable text from a DOCX document."""

    try:
        document = Document(io.BytesIO(file_bytes))

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        # Also extract text from tables, which often contain CV details.
        table_text = []

        for table in document.tables:
            for row in table.rows:
                cells = [
                    cell.text.strip()
                    for cell in row.cells
                    if cell.text.strip()
                ]

                if cells:
                    table_text.append(" | ".join(cells))

        all_text = paragraphs + table_text

        return "\n".join(all_text).strip()

    except Exception as error:
        raise ValueError("Unable to read this DOCX document.") from error


def extract_text(filename: str, file_bytes: bytes) -> str:
    """Choose the correct parser based on the file extension."""

    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            "Unsupported file format. Upload a PDF or DOCX file."
        )

    if not file_bytes:
        raise ValueError("The uploaded document is empty.")

    if extension == ".pdf":
        text = extract_text_from_pdf(file_bytes)

    else:
        text = extract_text_from_docx(file_bytes)

    if not text.strip():
        raise ValueError(
            "No readable text was found. The document may be scanned or image-based."
        )

    return text