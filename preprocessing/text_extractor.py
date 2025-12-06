import docx
from pdf2image import convert_from_path
import pytesseract
import fitz
import hashlib

# Creating Hash of file to detect duplicate
def hash_file(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        h.update(f.read())
    return h.hexdigest()

# For PDFs
def extract_text_pdf(pdf_path):
    try:
        doc = fitz.open(pdf_path)
        full_text = ""
        # Go through each page
        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()
            full_text += text + "\n"

        # Close the PDF file
        doc.close()
        return full_text
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return None

# For OCR (Images)
def extract_text_pdf_ocr(path):
    try:
        images = convert_from_path(path)
        text = ""
        for img in images:
            text += pytesseract.image_to_string(img)
        return text.strip()
    except:
        return None

# For Documents
def extract_text_docx(path):
    try:
        doc = docx.Document(path)
        return "\n".join([p.text for p in doc.paragraphs]).strip()
    except:
        return None