import os
import pytest
from reportlab.pdfgen import canvas
from app.pdf_counter import count_pdf_pages

def create_test_pdf(path, pages=1):
    c = canvas.Canvas(path)
    for i in range(pages):
        c.drawString(100, 750, f"Page {i+1}")
        c.showPage()
    c.save()

def test_count_pdf_pages(tmp_path):
    pdf_path = os.path.join(tmp_path, "test.pdf")
    create_test_pdf(pdf_path, pages=3)

    info = count_pdf_pages(pdf_path)

    assert info.file_name == "test.pdf"
    assert info.pages == 3
    assert info.status == "Success"
    assert info.file_size > 0

def test_count_pdf_pages_invalid():
    info = count_pdf_pages("non_existent.pdf")
    assert info.status == "Error"
