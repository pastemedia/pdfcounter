import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import datetime

def export_to_csv(pdf_files, folder_summaries, output_path):
    data = []
    for info in pdf_files:
        data.append({
            "File Name": info.file_name,
            "Folder Name": info.folder_name,
            "Full Path": info.full_path,
            "Pages": info.pages,
            "File Size (Bytes)": info.file_size,
            "Status": info.status,
            "Error Message": info.error_message
        })
    df = pd.DataFrame(data)
    df.to_csv(output_path, index=False)

def export_to_excel(pdf_files, folder_summaries, output_path):
    # Sheet 1: PDF File Details
    file_data = []
    for info in pdf_files:
        file_data.append({
            "File Name": info.file_name,
            "Folder Name": info.folder_name,
            "Full Path": info.full_path,
            "Pages": info.pages,
            "File Size (Bytes)": info.file_size,
            "Status": info.status,
            "Error Message": info.error_message
        })
    df_files = pd.DataFrame(file_data)

    # Sheet 2: Folder Summary
    folder_data = []
    for path, summary in folder_summaries.items():
        folder_data.append({
            "Folder Name": summary.folder_name,
            "Folder Path": summary.folder_path,
            "PDF Files Count": summary.pdf_count,
            "Total Pages": summary.total_pages,
            "Average Pages Per File": summary.average_pages,
            "Error Files": summary.error_count
        })
    df_folders = pd.DataFrame(folder_data)

    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        df_files.to_excel(writer, sheet_name='PDF File Details', index=False)
        df_folders.to_excel(writer, sheet_name='Folder Summary', index=False)

def export_to_pdf(pdf_files, folder_summaries, output_path, root_folder):
    doc = SimpleDocTemplate(output_path, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = []

    # Title
    elements.append(Paragraph("PDF Page Counter Pro - Report", styles['Title']))
    elements.append(Spacer(1, 12))

    # Meta
    elements.append(Paragraph(f"Selected Folder: {root_folder}", styles['Normal']))
    elements.append(Paragraph(f"Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
    elements.append(Spacer(1, 12))

    # Grand Summary
    total_files = len(pdf_files)
    total_pages = sum(f.pages for f in pdf_files)
    elements.append(Paragraph("Grand Summary", styles['Heading2']))
    summary_data = [
        ["Total PDF Files", str(total_files)],
        ["Total Pages", str(total_pages)],
        ["Folders Scanned", str(len(folder_summaries))]
    ]
    summary_table = Table(summary_data)
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.grey),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 12))

    # Detailed List
    elements.append(Paragraph("Detailed File List", styles['Heading2']))
    header = ["File Name", "Pages", "Status"]
    table_data = [header]
    for info in pdf_files:
        table_data.append([info.file_name[:40], str(info.pages), info.status])

    file_table = Table(table_data, repeatRows=1)
    file_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTSIZE', (0, 0), (-1, -1), 8)
    ]))
    elements.append(file_table)
    elements.append(Spacer(1, 12))

    # Folder Summary
    elements.append(Paragraph("Folder-wise Summary", styles['Heading2']))
    f_header = ["Folder Name", "Files", "Total Pages", "Errors"]
    f_data = [f_header]
    for path, summ in folder_summaries.items():
        f_data.append([summ.folder_name[:40], str(summ.pdf_count), str(summ.total_pages), str(summ.error_count)])

    f_table = Table(f_data, repeatRows=1)
    f_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTSIZE', (0, 0), (-1, -1), 8)
    ]))
    elements.append(f_table)

    doc.build(elements)
