import io
import os

from docx import Document
from pypdf import PdfReader


def extract_text(uploaded):
    """Return the plain text of an uploaded PDF, DOCX or TXT file."""
    ext = os.path.splitext(uploaded.name)[1].lower()
    data = uploaded.read()

    if ext == ".pdf":
        reader = PdfReader(io.BytesIO(data))
        return "\n".join((page.extract_text() or "") for page in reader.pages)

    if ext == ".docx":
        doc = Document(io.BytesIO(data))
        parts = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                parts.extend(cell.text for cell in row.cells)
        return "\n".join(parts)

    if ext == ".txt":
        return data.decode("utf-8", errors="ignore")

    raise ValueError("Unsupported file type")