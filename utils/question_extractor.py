import os
from PyPDF2 import PdfReader
from utils.image_loader import ocr_image_file

def extract_text_from_upload(file_path):
    """
    Extracts text from an uploaded file (image or PDF).
    Returns extracted text or empty string.
    """
    ext = os.path.splitext(file_path)[1].lower()
    text = ""
    try:
        if ext in [".png", ".jpg", ".jpeg"]:
            text = ocr_image_file(file_path)
        elif ext == ".pdf":
            reader = PdfReader(file_path)
            for page in reader.pages:
                t = page.extract_text()
                if t:
                    text += t + "\n"
        else:
            print("Unsupported file type for question extraction:", ext)
    except Exception as e:
        print("Error reading uploaded question file:", e)
    return text.strip()
