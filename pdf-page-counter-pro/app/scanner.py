import os
from PySide6.QtCore import QThread, Signal
from .pdf_counter import count_pdf_pages
from .models import PDFFileInfo, FolderSummary

class ScanWorker(QThread):
    progress_signal = Signal(int, int, str)  # processed, total, current_file
    result_signal = Signal(PDFFileInfo)
    finished_signal = Signal(list, dict)  # list of PDFFileInfo, dict of FolderSummary

    def __init__(self, root_folder, include_subfolders=True, ignore_hidden=True):
        super().__init__()
        self.root_folder = root_folder
        self.include_subfolders = include_subfolders
        self.ignore_hidden = ignore_hidden
        self.is_cancelled = False

    def run(self):
        pdf_files = []
        folder_summaries = {}

        # First, collect all PDF paths
        all_paths = []
        if self.include_subfolders:
            for root, dirs, files in os.walk(self.root_folder):
                if self.is_cancelled:
                    return

                if self.ignore_hidden:
                    dirs[:] = [d for d in dirs if not d.startswith('.')]

                for file in files:
                    if file.lower().endswith('.pdf'):
                        if self.ignore_hidden and file.startswith('.'):
                            continue
                        all_paths.append(os.path.join(root, file))
        else:
            for file in os.listdir(self.root_folder):
                if file.lower().endswith('.pdf'):
                    if self.ignore_hidden and file.startswith('.'):
                        continue
                    all_paths.append(os.path.join(self.root_folder, file))

        total_files = len(all_paths)

        # Now process each file
        for i, path in enumerate(all_paths):
            if self.is_cancelled:
                break

            self.progress_signal.emit(i + 1, total_files, path)

            info = count_pdf_pages(path)
            pdf_files.append(info)
            self.result_signal.emit(info)

            # Update folder summary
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
            else:
                summary.error_count += 1

        self.finished_signal.emit(pdf_files, folder_summaries)

    def cancel(self):
        self.is_cancelled = True
