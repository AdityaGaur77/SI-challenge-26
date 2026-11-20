"""Render the built PDF to PNGs for visual QA and print the page count."""
import pypdfium2 as pdfium
from pypdf import PdfReader

from config import REPORT

PDF = REPORT / "Outage_Ahead_submission.pdf"
print("pages:", len(PdfReader(str(PDF)).pages))
doc = pdfium.PdfDocument(str(PDF))
for i, page in enumerate(doc):
    img = page.render(scale=1.35).to_pil()
    img.save(str(REPORT / f"_qa_p{i + 1}.png"))
print("rendered", len(doc), "QA images")
