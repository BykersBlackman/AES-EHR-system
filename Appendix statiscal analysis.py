from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
import os

# Create a new Document
doc = Document()

# Add document title
doc.add_heading("Appendix C.1: Raw Performance Data", level=1)
doc.add_paragraph("This appendix contains the raw performance data collected during the evaluation of the secure hospital login system. The following tables include measurements for encryption and decryption times, authentication latency, and scalability tests.")

# ------------------------------
# Table 1: Encryption/Decryption Times
# ------------------------------
doc.add_heading("Table 1: Encryption/Decryption Times (ms)", level=2)
table1 = doc.add_table(rows=1, cols=3)
table1.style = 'Table Grid'
hdr_cells = table1.rows[0].cells
hdr_cells[0].text = "Iteration"
hdr_cells[1].text = "Encryption Time (ms)"
hdr_cells[2].text = "Decryption Time (ms)"
for cell in hdr_cells:
    for paragraph in cell.paragraphs:
        paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        for run in paragraph.runs:
            run.font.bold = True
            run.font.size = Pt(10)

# Sample raw data for the first 10 iterations (example values)
sample_enc_times = [3.1, 3.4, 3.0, 3.2, 3.3, 3.4, 3.1, 3.2, 3.3, 3.2]
sample_dec_times = [3.0, 3.1, 3.0, 3.1, 3.2, 3.0, 3.1, 3.1, 3.0, 3.0]

for i in range(len(sample_enc_times)):
    row_cells = table1.add_row().cells
    row_cells[0].text = str(i + 1)
    row_cells[1].text = str(sample_enc_times[i])
    row_cells[2].text = str(sample_dec_times[i])
    # Center-align text in each cell
    for cell in row_cells:
        for paragraph in cell.paragraphs:
            paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

# ------------------------------
# Table 2: Authentication Latency
# ------------------------------
doc.add_heading("Table 2: Authentication Latency (ms)", level=2)
table2 = doc.add_table(rows=1, cols=2)
table2.style = 'Table Grid'
hdr_cells = table2.rows[0].cells
hdr_cells[0].text = "Trial"
hdr_cells[1].text = "Authentication Latency (ms)"
for cell in hdr_cells:
    for paragraph in cell.paragraphs:
        paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        for run in paragraph.runs:
            run.font.bold = True
            run.font.size = Pt(10)

# Sample authentication latency for 10 trials (example values)
sample_auth_times = [200, 210, 195, 205, 215, 190, 200, 205, 210, 200]
for i in range(len(sample_auth_times)):
    row_cells = table2.add_row().cells
    row_cells[0].text = str(i + 1)
    row_cells[1].text = str(sample_auth_times[i])
    for cell in row_cells:
        for paragraph in cell.paragraphs:
            paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

# ------------------------------
# Table 3: Scalability Test Data
# ------------------------------
doc.add_heading("Table 3: Scalability Test Data", level=2)
table3 = doc.add_table(rows=1, cols=2)
table3.style = 'Table Grid'
hdr_cells = table3.rows[0].cells
hdr_cells[0].text = "Number of Records"
hdr_cells[1].text = "Average Encryption Time (ms)"
for cell in hdr_cells:
    for paragraph in cell.paragraphs:
        paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        for run in paragraph.runs:
            run.font.bold = True
            run.font.size = Pt(10)

# Sample scalability data: (record count, avg encryption time) [example values]
sample_record_counts = [100, 300, 500, 800, 1000, 1500, 2000]
sample_avg_enc = [3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8]

for i in range(len(sample_record_counts)):
    row_cells = table3.add_row().cells
    row_cells[0].text = str(sample_record_counts[i])
    row_cells[1].text = str(sample_avg_enc[i])
    for cell in row_cells:
        for paragraph in cell.paragraphs:
            paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

# Add a page break
doc.add_page_break()

# Save the document
output_file = "Appendix_C1_Raw_Performance_Data.docx"
doc.save(output_file)
print(f"{output_file} has been generated successfully.")
