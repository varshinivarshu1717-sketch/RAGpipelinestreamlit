from PyPDF2 import PdfReader

def extract_text_from_pdf(pdf_path):
    """Extract all text from a PDF file"""
    text = ""
    try:
        reader = PdfReader(pdf_path)
        for page in reader.pages:
            text += page.extract_text() or ""
    except Exception as e:
        print(f"❌ Error reading {pdf_path}: {e}")
    return text
