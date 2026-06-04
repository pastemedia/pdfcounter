# PDF Page Counter Pro

PDF Page Counter Pro is a fast, offline Windows desktop utility designed for printing businesses and offices to automatically count PDF files and pages across multiple folders.

## Features
- Recursive folder scanning for PDF files.
- Accurate page counting using PyMuPDF.
- Detailed reports for files and folder-wise summaries.
- Dashboard with grand totals and statistics.
- Search and filtering capabilities.
- Export to Excel (.xlsx), CSV, and PDF.
- Handles password-protected and corrupted files gracefully.

## Installation

1. Ensure you have Python 3.8+ installed.
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the App
Run the following command in your terminal:
```bash
python main.py
```

## Building the EXE
To package the app into a standalone Windows executable, run:
```bash
pyinstaller --noconsole --onefile --name "PDF Page Counter Pro" main.py
```
Or use the provided `build_exe.bat`.

## Troubleshooting
- **Corrupted PDF**: The app marks files that cannot be opened as 'Error' or 'Corrupted'.
- **Password Protected**: Files requiring a password are detected and marked accordingly without crashing.
- **Permission Denied**: Ensure you have read access to the selected folders.
