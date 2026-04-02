import io
import fitz
from docx import Document


def extract_pdf(buffer: bytes) -> str:
    try:
        doc = fitz.open(stream=buffer, filetype="pdf")
    except fitz.FileDataError:
        raise ValueError("This PDF is password protected. Please upload an unlocked version.")

    text = "\n".join(page.get_text() for page in doc)
    doc.close()
    return text.strip()


def extract_docx(buffer: bytes) -> str:
    doc = Document(io.BytesIO(buffer))
    text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    return text.strip()


def extract_text(file_bytes: bytes, file_name: str) -> str:
    ext = file_name.rsplit(".", 1)[-1].lower()
    if ext == "pdf":
        return extract_pdf(file_bytes)
    if ext == "docx":
        return extract_docx(file_bytes)
    raise ValueError(f"Unsupported file type: .{ext}")
