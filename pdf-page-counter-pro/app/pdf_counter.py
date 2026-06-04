import fitz  # PyMuPDF
import os
from .models import PDFFileInfo

def count_pdf_pages(file_path: str) -> PDFFileInfo:
    file_name = os.path.basename(file_path)
    folder_name = os.path.basename(os.path.dirname(file_path))

    info = PDFFileInfo(
        file_name=file_name,
        folder_name=folder_name,
        full_path=file_path
    )

    try:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        file_size = os.path.getsize(file_path)
        info.file_size = file_size

        doc = fitz.open(file_path)
        if doc.is_encrypted:
            info.status = "Password Protected"
            info.pages = 0
        else:
            info.pages = doc.page_count
            info.status = "Success"
        doc.close()
    except Exception as e:
        info.status = "Error"
        info.error_message = str(e)
        if "password" in str(e).lower():
            info.status = "Password Protected"

    return info
