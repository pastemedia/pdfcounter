from dataclasses import dataclass
from typing import Optional

@dataclass
class PDFFileInfo:
    file_name: str
    folder_name: str
    full_path: str
    pages: int = 0
    file_size: int = 0
    status: str = "Pending"
    error_message: str = ""

@dataclass
class FolderSummary:
    folder_name: str
    folder_path: str
    pdf_count: int = 0
    total_pages: int = 0
    error_count: int = 0

    @property
    def average_pages(self) -> float:
        if self.pdf_count == 0:
            return 0.0
        return self.total_pages / self.pdf_count
