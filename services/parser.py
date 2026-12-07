import io
import os
from pypdf import PdfReader
from docx import Document
from PIL import Image

try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract raw text from PDF bytes."""
    try:
        reader = PdfReader(io.BytesIO(file_bytes))
        text = []
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text.append(page_text)
        return "\n".join(text)
    except Exception as e:
        raise ValueError(f"Failed to parse PDF file: {str(e)}")

def extract_text_from_word(file_bytes: bytes) -> str:
    """Extract raw text from Word Document (.docx) bytes."""
    try:
        doc = Document(io.BytesIO(file_bytes))
        text = []
        for paragraph in doc.paragraphs:
            if paragraph.text:
                text.append(paragraph.text)
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text:
                        text.append(cell.text)
        return "\n".join(text)
    except Exception as e:
        raise ValueError(f"Failed to parse Word document: {str(e)}")

def extract_text_from_image(file_bytes: bytes) -> str:
    """Extract text from image bytes using OCR."""
    if not TESSERACT_AVAILABLE:
        raise RuntimeError(
            "Image OCR engine (pytesseract) is not installed in the python environment. "
            "Please install pytesseract to support images."
        )
    try:
        img = Image.open(io.BytesIO(file_bytes))
        text = pytesseract.image_to_string(img)
        return text
    except Exception as e:
        err_str = str(e)
        if "tesseract is not installed" in err_str.lower() or "no such file or directory" in err_str.lower():
            raise RuntimeError(
                "Tesseract OCR system binary was not found on your operating system. "
                "To parse images or resume screenshots, please download and install Tesseract OCR "
                "from https://github.com/UB-Mannheim/tesseract/wiki and add it to your system PATH."
            )
        raise ValueError(f"OCR image extraction failed: {err_str}")

def extract_text_from_file(file_bytes: bytes, filename: str) -> str:
    """Identify file extension and extract text accordingly."""
    ext = os.path.splitext(filename.lower())[1]
    
    if ext == ".pdf":
        return extract_text_from_pdf(file_bytes)
    elif ext in [".docx", ".doc"]:
        return extract_text_from_word(file_bytes)
    elif ext in [".jpg", ".jpeg", ".png"]:
        return extract_text_from_image(file_bytes)
    else:
        try:
            return file_bytes.decode("utf-8")
        except UnicodeDecodeError:
            try:
                return file_bytes.decode("latin-1")
            except Exception as e:
                raise ValueError(f"Unsupported file format or invalid encoding for {filename}: {str(e)}")
