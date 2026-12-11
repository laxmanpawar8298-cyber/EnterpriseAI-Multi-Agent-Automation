from pathlib import Path
from pypdf import PdfReader
from docx import Document

def extract_text(path: str) -> str:
    file = Path(path)
    extension = file.suffix.lower()

    if extension == ".txt":
        return file.read_text(encoding="utf-8", errors="replace")

    if extension == ".pdf":
        reader = PdfReader(str(file))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    if extension == ".docx":
        document = Document(str(file))
        return "\n".join(paragraph.text for paragraph in document.paragraphs)

    raise ValueError("Supported document types: TXT, PDF, DOCX")
