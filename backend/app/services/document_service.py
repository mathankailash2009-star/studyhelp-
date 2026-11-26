import io
from pypdf import PdfReader
from PIL import Image

from app.config import get_settings


def extract_text_from_pdf(file_bytes: bytes) -> tuple[str, str]:
    """Extract embedded text from a PDF document using pypdf."""
    reader = PdfReader(io.BytesIO(file_bytes))
    chunks = []
    for idx, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            chunks.append(f"--- Page {idx} ---\n{text}")
    combined = "\n\n".join(chunks).strip()
    return combined, "pypdf"


def try_local_tesseract_ocr(file_bytes: bytes) -> tuple[str, str]:
    """Attempt local OCR via pytesseract if the Tesseract binary is installed."""
    settings = get_settings()
    try:
        import pytesseract

        if settings.tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd
        image = Image.open(io.BytesIO(file_bytes))
        text = pytesseract.image_to_string(image).strip()
        return text, "pytesseract"
    except Exception:
        return "", "unavailable"
