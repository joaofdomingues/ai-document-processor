"""
Generates a few fake invoice PDFs into sample_invoices/ so the
document processor has something realistic to extract from.
Run once: python make_sample_pdfs.py
"""
from reportlab.pdfgen import canvas
import os

OUT_DIR = os.path.join(os.path.dirname(__file__), "sample_invoices")
os.makedirs(OUT_DIR, exist_ok=True)

INVOICES = [
    {
        "file": "invoice_1001.pdf",
        "lines": [
            "INVOICE",
            "Invoice Number: INV-1001",
            "Date: 2026-05-14",
            "Vendor: NorthWind Supplies Lda.",
            "Bill To: InovaRia Engineering",
            "Description: Structural steel beams (x40)",
            "Subtotal: 12,400.00 EUR",
            "Tax (23%): 2,852.00 EUR",
            "Total Due: 15,252.00 EUR",
            "Payment Terms: Net 30",
        ],
    },
    {
        "file": "invoice_1002.pdf",
        "lines": [
            "INVOICE",
            "Invoice Number: INV-1002",
            "Date: 2026-05-22",
            "Vendor: Aveiro Concrete Works",
            "Bill To: InovaRia Engineering",
            "Description: Ready-mix concrete delivery",
            "Subtotal: 3,100.50 EUR",
            "Tax (23%): 713.12 EUR",
            "Total Due: 3,813.62 EUR",
            "Payment Terms: Net 15",
        ],
    },
    {
        "file": "invoice_1003.pdf",
        "lines": [
            "INVOICE",
            "Invoice Number: INV-1003",
            "Date: 2026-06-01",
            "Vendor: Lisboa Electrical Systems",
            "Bill To: InovaRia Engineering",
            "Description: Site electrical wiring and fittings",
            "Subtotal: 8,750.00 EUR",
            "Tax (23%): 2,012.50 EUR",
            "Total Due: 10,762.50 EUR",
            "Payment Terms: Net 30",
        ],
    },
]

for inv in INVOICES:
    path = os.path.join(OUT_DIR, inv["file"])
    c = canvas.Canvas(path)
    y = 800
    for line in inv["lines"]:
        c.drawString(72, y, line)
        y -= 20
    c.save()
    print(f"Created {path}")

print("Done. Sample PDFs are in sample_invoices/")
