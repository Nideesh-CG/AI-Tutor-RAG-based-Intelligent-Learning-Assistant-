from PyPDF2 import PdfReader
import os

def load_pdfs_from_folder(folder_path):
    texts = []
    if not os.path.exists(folder_path):
        return ""
    for fname in sorted(os.listdir(folder_path)):
        if not fname.lower().endswith(".pdf"):
            continue
        path = os.path.join(folder_path, fname)
        try:
            reader = PdfReader(path)
            pages = []
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    pages.append(text)
            texts.append("\n".join(pages))
        except Exception as e:
            print(f"Failed reading {path}: {e}")
    return "\n\n".join(texts)
