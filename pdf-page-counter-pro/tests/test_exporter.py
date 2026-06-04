import os
from app.models import PDFFileInfo, FolderSummary
from app.exporter import export_to_csv, export_to_excel, export_to_pdf

def test_exporters(tmp_path):
    pdf_files = [
        PDFFileInfo("test1.pdf", "folder1", "/path/test1.pdf", 5, 1024, "Success"),
        PDFFileInfo("test2.pdf", "folder2", "/path/test2.pdf", 0, 512, "Error", "Corrupted")
    ]
    folder_summaries = {
        "/path": FolderSummary("folder1", "/path", 1, 5, 0)
    }

    csv_path = tmp_path / "report.csv"
    excel_path = tmp_path / "report.xlsx"
    pdf_path = tmp_path / "report.pdf"

    export_to_csv(pdf_files, folder_summaries, str(csv_path))
    export_to_excel(pdf_files, folder_summaries, str(excel_path))
    export_to_pdf(pdf_files, folder_summaries, str(pdf_path), "/root")

    assert csv_path.exists()
    assert excel_path.exists()
    assert pdf_path.exists()
