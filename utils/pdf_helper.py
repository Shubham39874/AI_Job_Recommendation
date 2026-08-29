import PyPDF2
import io
from utils.logger import logger

def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """Extracts raw text from an uploaded PDF file in memory."""
    try:
        reader = PyPDF2.PdfReader(io.BytesIO(pdf_bytes))
        text = ""
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
        return text
    except Exception as e:
        logger.error(f"Failed to parse PDF: {e}")
        return ""