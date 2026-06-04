import sys
import os
from datetime import datetime
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QPushButton, QLabel, QTableWidget,
                             QTableWidgetItem, QTabWidget, QFileDialog,
                             QProgressBar, QLineEdit, QCheckBox, QFrame,
                             QHeaderView, QMessageBox, QSpinBox, QComboBox)
from PySide6.QtCore import Qt, Slot
from PySide6.QtGui import QFont, QIcon

from .scanner import ScanWorker
from .exporter import export_to_csv, export_to_excel, export_to_pdf
from .utils import format_size
from .models import PDFFileInfo, FolderSummary

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PDF Page Counter Pro")
        self.resize(1000, 700)

        self.pdf_files = []
        self.folder_summaries = {}
        self.root_folder = ""
        self.scan_worker = None

        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Top Bar
        top_bar = QHBoxLayout()
        self.select_btn = QPushButton("Select Folder")
        self.select_btn.clicked.connect(self.select_folder)
        self.select_btn.setStyleSheet("padding: 10px; font-weight: bold;")

        self.folder_label = QLabel("No folder selected")
        self.folder_label.setStyleSheet("color: #666; margin-left: 10px;")

        top_bar.addWidget(self.select_btn)
        top_bar.addWidget(self.folder_label)
        top_bar.addStretch()

        main_layout.addLayout(top_bar)

        # Tabs
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)

        self.setup_dashboard_tab()
        self.setup_details_tab()
        self.setup_folder_summary_tab()
        self.setup_error_tab()
        self.setup_settings_tab()

        # Bottom Bar
        bottom_bar = QHBoxLayout()
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.status_label = QLabel("Ready")

        self.export_csv_btn = QPushButton("Export CSV")
        self.export_excel_btn = QPushButton("Export Excel")
        self.export_pdf_btn = QPushButton("Export PDF")

        self.export_csv_btn.clicked.connect(lambda: self.export("csv"))
        self.export_excel_btn.clicked.connect(lambda: self.export("excel"))
        self.export_pdf_btn.clicked.connect(lambda: self.export("pdf"))

        self.cancel_btn = QPushButton("Cancel Scan")
        self.cancel_btn.setVisible(False)
        self.cancel_btn.clicked.connect(self.cancel_scan)

        bottom_bar.addWidget(self.status_label)
        bottom_bar.addWidget(self.progress_bar)
        bottom_bar.addWidget(self.cancel_btn)
        bottom_bar.addStretch()
        bottom_bar.addWidget(self.export_csv_btn)
        bottom_bar.addWidget(self.export_excel_btn)
        bottom_bar.addWidget(self.export_pdf_btn)

        main_layout.addLayout(bottom_bar)

    def setup_dashboard_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        grid_layout = QHBoxLayout() # simplified for summary cards

        self.card_total_files = self.create_summary_card("Total PDF Files", "0")
        self.card_total_pages = self.create_summary_card("Total Pages", "0")
        self.card_total_folders = self.create_summary_card("Folders Scanned", "0")
        self.card_success = self.create_summary_card("Successful Files", "0")
        self.card_errors = self.create_summary_card("Errors/Locked", "0")

        grid_layout.addWidget(self.card_total_files)
        grid_layout.addWidget(self.card_total_pages)
        grid_layout.addWidget(self.card_total_folders)
        grid_layout.addWidget(self.card_success)
        grid_layout.addWidget(self.card_errors)

        layout.addLayout(grid_layout)

        self.scan_info_label = QLabel("Scan details will appear here.")
        layout.addWidget(self.scan_info_label)
        layout.addStretch()

        self.tabs.addTab(tab, "Dashboard")

    def create_summary_card(self, title, value):
        frame = QFrame()
        frame.setFrameShape(QFrame.StyledPanel)
        frame.setStyleSheet("background-color: #f0f0f0; border-radius: 5px; padding: 10px;")
        layout = QVBoxLayout(frame)

        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("font-size: 12px; color: #555;")
        value_lbl = QLabel(value)
        value_lbl.setStyleSheet("font-size: 24px; font-weight: bold; color: #333;")
        value_lbl.setObjectName("value_label")

        layout.addWidget(title_lbl)
        layout.addWidget(value_lbl)
        return frame

    def setup_details_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        filter_group = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search file name...")
        self.search_input.textChanged.connect(self.apply_filters)
        filter_group.addWidget(QLabel("Search:"))
        filter_group.addWidget(self.search_input)

        self.min_pages = QSpinBox()
        self.min_pages.setRange(0, 100000)
        self.min_pages.valueChanged.connect(self.apply_filters)
        filter_group.addWidget(QLabel("Min Pages:"))
        filter_group.addWidget(self.min_pages)

        self.max_pages = QSpinBox()
        self.max_pages.setRange(0, 100000)
        self.max_pages.setValue(100000)
        self.max_pages.valueChanged.connect(self.apply_filters)
        filter_group.addWidget(QLabel("Max Pages:"))
        filter_group.addWidget(self.max_pages)

        self.folder_filter = QComboBox()
        self.folder_filter.addItem("All Folders")
        self.folder_filter.currentIndexChanged.connect(self.apply_filters)
        filter_group.addWidget(QLabel("Folder:"))
        filter_group.addWidget(self.folder_filter)

        self.status_filter = QComboBox()
        self.status_filter.addItems(["All", "Success", "Error", "Password Protected"])
        self.status_filter.currentIndexChanged.connect(self.apply_filters)
        filter_group.addWidget(QLabel("Status:"))
        filter_group.addWidget(self.status_filter)

        layout.addLayout(filter_group)

        self.details_table = QTableWidget()
        self.details_table.setColumnCount(8)
        self.details_table.setHorizontalHeaderLabels([
            "Sl. No.", "File Name", "Folder Name", "Full Path", "Pages", "File Size", "Status", "Error Message"
        ])
        self.details_table.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        layout.addWidget(self.details_table)

        self.tabs.addTab(tab, "PDF File Details")

    def setup_folder_summary_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        self.folder_table = QTableWidget()
        self.folder_table.setColumnCount(7)
        self.folder_table.setHorizontalHeaderLabels([
            "Sl. No.", "Folder Name", "Folder Path", "PDF Files Count", "Total Pages", "Avg Pages", "Error Files"
        ])
        layout.addWidget(self.folder_table)

        self.tabs.addTab(tab, "Folder Summary")

    def setup_error_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        self.error_table = QTableWidget()
        self.error_table.setColumnCount(5)
        self.error_table.setHorizontalHeaderLabels([
            "Sl. No.", "File Name", "Full Path", "Status", "Error Message"
        ])
        layout.addWidget(self.error_table)

        self.tabs.addTab(tab, "Error Files")

    def setup_settings_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        self.setting_subfolders = QCheckBox("Include subfolders")
        self.setting_subfolders.setChecked(True)

        self.setting_hidden = QCheckBox("Ignore hidden folders")
        self.setting_hidden.setChecked(True)

        self.setting_show_full_path = QCheckBox("Show full path in details")
        self.setting_show_full_path.setChecked(True)

        self.setting_auto_export = QCheckBox("Auto export Excel after scan")

        layout.addWidget(self.setting_subfolders)
        layout.addWidget(self.setting_hidden)
        layout.addWidget(self.setting_show_full_path)
        layout.addWidget(self.setting_auto_export)

        layout.addSpacing(10)
        layout.addWidget(QLabel("Default Export Folder:"))
        export_loc_layout = QHBoxLayout()
        self.export_path_input = QLineEdit()
        self.export_path_btn = QPushButton("Browse")
        self.export_path_btn.clicked.connect(self.select_export_folder)
        export_loc_layout.addWidget(self.export_path_input)
        export_loc_layout.addWidget(self.export_path_btn)
        layout.addLayout(export_loc_layout)

        layout.addStretch()

        self.tabs.addTab(tab, "Settings")

    def select_export_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Default Export Folder")
        if folder:
            self.export_path_input.setText(folder)

    def select_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Folder")
        if folder:
            self.root_folder = folder
            self.folder_label.setText(folder)
            self.start_scan()

    def start_scan(self):
        self.pdf_files = []
        self.folder_summaries = {}
        self.details_table.setRowCount(0)
        self.folder_table.setRowCount(0)
        self.error_table.setRowCount(0)

        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.cancel_btn.setVisible(True)
        self.select_btn.setEnabled(False)
        self.status_label.setText("Scanning...")

        self.scan_worker = ScanWorker(
            self.root_folder,
            include_subfolders=self.setting_subfolders.isChecked(),
            ignore_hidden=self.setting_hidden.isChecked()
        )
        self.scan_worker.progress_signal.connect(self.update_progress)
        self.scan_worker.result_signal.connect(self.add_pdf_result)
        self.scan_worker.finished_signal.connect(self.scan_finished)
        self.scan_worker.start()

    def update_progress(self, processed, total, current_file):
        self.progress_bar.setMaximum(total)
        self.progress_bar.setValue(processed)
        self.status_label.setText(f"Scanning: {os.path.basename(current_file)}")

    def add_pdf_result(self, info: PDFFileInfo):
        self.pdf_files.append(info)

        # Update Details Table
        row = self.details_table.rowCount()
        self.details_table.insertRow(row)
        self.details_table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
        self.details_table.setItem(row, 1, QTableWidgetItem(info.file_name))
        self.details_table.setItem(row, 2, QTableWidgetItem(info.folder_name))
        path_item = QTableWidgetItem(info.full_path)
        if not self.setting_show_full_path.isChecked():
            path_item.setText(info.file_name)
        self.details_table.setItem(row, 3, path_item)
        self.details_table.setItem(row, 4, QTableWidgetItem(str(info.pages)))
        self.details_table.setItem(row, 5, QTableWidgetItem(format_size(info.file_size)))
        self.details_table.setItem(row, 6, QTableWidgetItem(info.status))
        self.details_table.setItem(row, 7, QTableWidgetItem(info.error_message))

        # Update Error Table if needed
        if info.status != "Success":
            e_row = self.error_table.rowCount()
            self.error_table.insertRow(e_row)
            self.error_table.setItem(e_row, 0, QTableWidgetItem(str(e_row + 1)))
            self.error_table.setItem(e_row, 1, QTableWidgetItem(info.file_name))
            self.error_table.setItem(e_row, 2, QTableWidgetItem(info.full_path))
            self.error_table.setItem(e_row, 3, QTableWidgetItem(info.status))
            self.error_table.setItem(e_row, 4, QTableWidgetItem(info.error_message))

    def scan_finished(self, pdf_files, folder_summaries):
        self.pdf_files = pdf_files
        self.folder_summaries = folder_summaries

        if self.setting_auto_export.isChecked():
            def_path = self.export_path_input.text()
            if not def_path:
                def_path = os.path.expanduser("~")
            filename = f"PDF_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            export_to_excel(pdf_files, folder_summaries, os.path.join(def_path, filename))

        # Populate Folder Filter
        self.folder_filter.clear()
        self.folder_filter.addItem("All Folders")
        folders = sorted(list(set(f.folder_name for f in pdf_files)))
        self.folder_filter.addItems(folders)

        self.progress_bar.setVisible(False)
        self.cancel_btn.setVisible(False)
        self.select_btn.setEnabled(True)
        self.status_label.setText("Scan Complete")

        # Update Folder Summary Table
        for path, summary in folder_summaries.items():
            row = self.folder_table.rowCount()
            self.folder_table.insertRow(row)
            self.folder_table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
            self.folder_table.setItem(row, 1, QTableWidgetItem(summary.folder_name))
            self.folder_table.setItem(row, 2, QTableWidgetItem(summary.folder_path))
            self.folder_table.setItem(row, 3, QTableWidgetItem(str(summary.pdf_count)))
            self.folder_table.setItem(row, 4, QTableWidgetItem(str(summary.total_pages)))
            self.folder_table.setItem(row, 5, QTableWidgetItem(f"{summary.average_pages:.2f}"))
            self.folder_table.setItem(row, 6, QTableWidgetItem(str(summary.error_count)))

        self.update_dashboard()

    def update_dashboard(self):
        total_files = len(self.pdf_files)
        total_pages = sum(f.pages for f in self.pdf_files)
        total_folders = len(self.folder_summaries)
        success_files = sum(1 for f in self.pdf_files if f.status == "Success")
        error_files = total_files - success_files

        self.card_total_files.findChild(QLabel, "value_label").setText(str(total_files))
        self.card_total_pages.findChild(QLabel, "value_label").setText(str(total_pages))
        self.card_total_folders.findChild(QLabel, "value_label").setText(str(total_folders))
        self.card_success.findChild(QLabel, "value_label").setText(str(success_files))
        self.card_errors.findChild(QLabel, "value_label").setText(str(error_files))

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        info_text = f"Scan completed at: {now}\n"
        if self.pdf_files:
            pages = [f.pages for f in self.pdf_files if f.status == "Success"]
            if pages:
                info_text += f"Largest PDF: {max(pages)} pages\n"
                info_text += f"Smallest PDF: {min(pages)} pages\n"
                info_text += f"Average Pages: {sum(pages)/len(pages):.2f}\n"

            total_size = sum(f.file_size for f in self.pdf_files)
            info_text += f"Total File Size: {format_size(total_size)}"

        self.scan_info_label.setText(info_text)

    def cancel_scan(self):
        if self.scan_worker:
            self.scan_worker.cancel()
            self.status_label.setText("Scan Cancelled")

    def apply_filters(self):
        search_text = self.search_input.text().lower()
        min_p = self.min_pages.value()
        max_p = self.max_pages.value()
        folder_f = self.folder_filter.currentText()
        status_f = self.status_filter.currentText()

        for i in range(self.details_table.rowCount()):
            name_item = self.details_table.item(i, 1)
            folder_item = self.details_table.item(i, 2)
            pages_item = self.details_table.item(i, 4)
            status_item = self.details_table.item(i, 6)

            if not name_item or not folder_item or not pages_item or not status_item:
                continue

            name = name_item.text().lower()
            folder = folder_item.text()
            try:
                pages = int(pages_item.text())
            except ValueError:
                pages = 0
            status = status_item.text()

            show = True
            if search_text and search_text not in name:
                show = False
            if pages < min_p or pages > max_p:
                show = False
            if folder_f != "All Folders" and folder_f != folder:
                show = False
            if status_f != "All" and status_f != status:
                show = False

            self.details_table.setRowHidden(i, not show)

    def export(self, format):
        if not self.pdf_files:
            QMessageBox.warning(self, "No Data", "Please scan a folder first.")
            return

        file_filter = f"{format.upper()} Files (*.{format})"
        output_path, _ = QFileDialog.getSaveFileName(self, f"Export {format.upper()}", "", file_filter)

        if output_path:
            try:
                if format == "csv":
                    export_to_csv(self.pdf_files, self.folder_summaries, output_path)
                elif format == "excel":
                    export_to_excel(self.pdf_files, self.folder_summaries, output_path)
                elif format == "pdf":
                    export_to_pdf(self.pdf_files, self.folder_summaries, output_path, self.root_folder)
                QMessageBox.information(self, "Success", f"Report exported to {output_path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to export: {str(e)}")
