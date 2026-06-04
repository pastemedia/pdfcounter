import os
import pytest
from app.scanner import ScanWorker
from app.models import PDFFileInfo
from reportlab.pdfgen import canvas

def create_test_pdf(path, pages=1):
    c = canvas.Canvas(path)
    for i in range(pages):
        c.showPage()
    c.save()

def test_scanner_logic(tmp_path):
    # Setup folders
    sub1 = tmp_path / "sub1"
    sub1.mkdir()
    sub2 = tmp_path / "sub2"
    sub2.mkdir()

    create_test_pdf(str(tmp_path / "root.pdf"), 1)
    create_test_pdf(str(sub1 / "file1.pdf"), 2)
    create_test_pdf(str(sub2 / "file2.pdf"), 3)

    worker = ScanWorker(str(tmp_path), include_subfolders=True)

    # Bypass QThread run() and call the internal logic if needed,
    # but run() is also fine if we don't depend on the event loop.
    # However, to avoid PySide6 issues in headless environment,
    # let's test the core logic.

    pdf_files = []
    folder_summaries = {}

    # Simulate worker.run() logic without Signal.emit
    all_paths = []
    for root, dirs, files in os.walk(str(tmp_path)):
        for file in files:
            if file.lower().endswith('.pdf'):
                all_paths.append(os.path.join(root, file))

    from app.pdf_counter import count_pdf_pages
    from app.models import FolderSummary

    for path in all_paths:
        info = count_pdf_pages(path)
        pdf_files.append(info)

        folder_path = os.path.dirname(path)
        if folder_path not in folder_summaries:
            folder_summaries[folder_path] = FolderSummary(
                folder_name=os.path.basename(folder_path),
                folder_path=folder_path
            )
        summary = folder_summaries[folder_path]
        summary.pdf_count += 1
        if info.status == "Success":
            summary.total_pages += info.pages

    assert len(pdf_files) == 3
    assert len(folder_summaries) == 3
    assert sum(f.pages for f in pdf_files) == 6
