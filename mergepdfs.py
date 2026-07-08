from pathlib import Path
from pypdf import PdfWriter

folder = Path("/Users/sevinjali/Desktop/master-thesis/data/inputs/PKO Bank Polski/2025")
output_file = folder / "merged.pdf"

pdf_files = sorted(folder.glob("*.pdf"))

writer = PdfWriter()

for pdf in pdf_files:
    if pdf.name != output_file.name:
        writer.append(str(pdf))

writer.write(str(output_file))
writer.close()

print(f"Merged {len(pdf_files)} PDFs into: {output_file}")
