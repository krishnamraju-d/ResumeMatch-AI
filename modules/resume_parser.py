
from pathlib import Path
from io import BytesIO
import unicodedata
import re

import pymupdf
from docx import Document


def clean_resume_text(text):

    # Normalize Unicode characters and ligatures
    text = unicodedata.normalize("NFKC", text)

    # Replace corrupted contact icons
    replacements = {
        "\u0083": "",
        "ï linkedin.com": "linkedin.com",
        "# ": "",
        "\u200b": "",
        "\ufeff": "",
        "\u00a0": " ",
        "\ufffd": "",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    # Remove non-printable control characters
    text = "".join(
        char for char in text
        if char.isprintable() or char == "\n"
    )

    # Remove excessive spaces
    text = re.sub(r"[ \t]+", " ", text)

    # Remove unnecessary blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Clean each line
    text = "\n".join(
        line.strip() for line in text.splitlines()
    )

    return text.strip()


def extract_pdf(file_bytes):

    pages = []

    with pymupdf.open(
        stream=file_bytes,
        filetype="pdf"
    ) as document:

        for page in document:
            pages.append(page.get_text(sort=True))

    return "\n".join(pages)


def extract_docx(file_bytes):

    document = Document(BytesIO(file_bytes))

    paragraphs = [
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]

    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    paragraphs.append(cell.text)

    return "\n".join(paragraphs)


def extract_resume(uploaded_file):

    extension = Path(uploaded_file.name).suffix.lower()
    file_bytes = uploaded_file.getvalue()

    if extension == ".pdf":
        text = extract_pdf(file_bytes)

    elif extension == ".docx":
        text = extract_docx(file_bytes)

    else:
        raise ValueError("Unsupported file format.")

    text = clean_resume_text(text)
    text = merge_wrapped_bullets(text)

    if not text.strip():
        raise ValueError("No readable text found.")

    return text

def merge_wrapped_bullets(text):

    merged = []

    for line in text.splitlines():

        line = line.strip()

        if not line:
            merged.append("")
            continue

        if (
            merged
            and merged[-1].startswith(("•", "- ", "* "))
            and not line.startswith(("•", "- ", "* "))
            and line[0].islower()
            and not merged[-1].endswith((".", "!", "?"))
        ):

            merged[-1] += " " + line

        else:

            merged.append(line)

    return "\n".join(merged)
