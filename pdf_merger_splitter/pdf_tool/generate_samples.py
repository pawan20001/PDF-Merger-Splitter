"""
generate_samples.py
───────────────────
Creates sample PDFs so you can test every pdf_tool feature
without needing real PDF files.
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, PageBreak, HRFlowable,
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas
from pathlib import Path


SAMPLE_DIR = Path("sample_pdfs")
SAMPLE_DIR.mkdir(exist_ok=True)


def make_doc_a(path: str):
    """A 4-page report-style PDF."""
    doc = SimpleDocTemplate(str(path), pagesize=letter,
                            title="Annual Report 2024",
                            author="PDF Tool Demo")
    styles = getSampleStyleSheet()
    story  = []

    heading = ParagraphStyle("heading", parent=styles["Heading1"],
                              textColor=colors.HexColor("#1a3a5c"))

    # Page 1
    story.append(Paragraph("Annual Report 2024", heading))
    story.append(Spacer(1, 0.3 * inch))
    story.append(HRFlowable(width="100%", thickness=2,
                            color=colors.HexColor("#1a3a5c")))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph(
        "This is a sample PDF generated for testing the PDF Merger & Splitter "
        "tool. It contains four pages with various content including text, "
        "tables, and structured layouts.", styles["Normal"]
    ))
    story.append(Spacer(1, 0.3 * inch))

    # Simple table
    data = [
        ["Quarter", "Revenue ($)", "Expenses ($)", "Profit ($)"],
        ["Q1",       "120,000",    "85,000",        "35,000"],
        ["Q2",       "145,000",    "92,000",        "53,000"],
        ["Q3",       "132,000",    "88,000",        "44,000"],
        ["Q4",       "178,000",    "98,000",        "80,000"],
        ["Total",    "575,000",   "363,000",       "212,000"],
    ]
    t = Table(data, colWidths=[1.2*inch, 1.4*inch, 1.4*inch, 1.2*inch])
    t.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (-1, 0), colors.HexColor("#1a3a5c")),
        ("TEXTCOLOR",   (0, 0), (-1, 0), colors.white),
        ("FONTNAME",    (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN",       (1, 0), (-1, -1), "RIGHT"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.HexColor("#f0f4f8"), colors.white]),
        ("GRID",        (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ("FONTNAME",    (0, -1), (-1, -1), "Helvetica-Bold"),
    ]))
    story.append(t)
    story.append(PageBreak())

    # Pages 2-4
    for pg_num, title in enumerate(
        ["Executive Summary", "Market Analysis", "Conclusions"], 2
    ):
        story.append(Paragraph(f"Chapter {pg_num - 1}: {title}", heading))
        story.append(Spacer(1, 0.2 * inch))
        body = (
            f"This is page {pg_num} of the sample document — the {title} section. "
            "Lorem ipsum dolor sit amet, consectetur adipiscing elit. "
            "Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. "
            "Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris. "
        ) * 3
        story.append(Paragraph(body, styles["Normal"]))
        if pg_num < 4:
            story.append(PageBreak())

    doc.build(story)
    print(f"  ✔ Created {path}")


def make_doc_b(path: str):
    """A 3-page invoice-style PDF."""
    c = canvas.Canvas(str(path), pagesize=letter)
    w, h = letter

    for page_num in range(1, 4):
        # Header bar
        c.setFillColor(colors.HexColor("#2e7d32"))
        c.rect(0, h - 70, w, 70, fill=True, stroke=False)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 22)
        c.drawString(40, h - 44, f"INVOICE #2024-{page_num:03d}")

        # Body
        c.setFillColor(colors.black)
        c.setFont("Helvetica", 12)
        c.drawString(40, h - 110, f"Page {page_num} of 3  |  Date: 2024-12-{page_num:02d}")

        y = h - 150
        for i in range(1, 8):
            c.drawString(60,  y, f"Item {i:02d}")
            c.drawString(300, y, f"${i * 49}.00")
            c.drawString(430, y, f"Qty: {i}")
            c.drawString(520, y, f"${i * i * 49}.00")
            y -= 22

        # Footer
        c.setFont("Helvetica-Oblique", 9)
        c.setFillColor(colors.grey)
        c.drawString(40, 30, "Thank you for your business — pdf_tool demo document")

        c.showPage()

    c.save()
    print(f"  ✔ Created {path}")


def make_doc_c(path: str):
    """A 2-page newsletter-style PDF."""
    doc = SimpleDocTemplate(str(path), pagesize=A4,
                            title="Monthly Newsletter",
                            leftMargin=0.6*inch, rightMargin=0.6*inch)
    styles = getSampleStyleSheet()
    story  = []

    nl_title = ParagraphStyle("nl_title", parent=styles["Title"],
                               textColor=colors.HexColor("#b71c1c"),
                               fontSize=26)
    sub = ParagraphStyle("sub", parent=styles["Normal"],
                          textColor=colors.HexColor("#555555"),
                          spaceAfter=12)

    story.append(Paragraph("The Monthly Newsletter", nl_title))
    story.append(Paragraph("Issue 12 • December 2024", sub))
    story.append(HRFlowable(width="100%", thickness=2,
                            color=colors.HexColor("#b71c1c")))
    story.append(Spacer(1, 0.2 * inch))

    for section in ["Top Story", "Community Update", "Upcoming Events",
                    "Featured Article"]:
        story.append(Paragraph(section, styles["Heading2"]))
        story.append(Paragraph(
            "Sed ut perspiciatis unde omnis iste natus error sit voluptatem "
            "accusantium doloremque laudantium, totam rem aperiam eaque ipsa "
            "quae ab illo inventore veritatis et quasi architecto beatae vitae "
            "dicta sunt explicabo. " * 2,
            styles["Normal"]
        ))
        story.append(Spacer(1, 0.15 * inch))

    story.append(PageBreak())
    story.append(Paragraph("Letters to the Editor", styles["Heading1"]))
    story.append(Paragraph(
        "Reader feedback and community responses for December 2024. "
        "We appreciate all the thoughtful letters sent in this month. " * 6,
        styles["Normal"]
    ))

    doc.build(story)
    print(f"  ✔ Created {path}")


if __name__ == "__main__":
    print("\nGenerating sample PDFs …\n")
    make_doc_a(SAMPLE_DIR / "report_4pages.pdf")
    make_doc_b(SAMPLE_DIR / "invoice_3pages.pdf")
    make_doc_c(SAMPLE_DIR / "newsletter_2pages.pdf")
    print("\nDone! Files are in sample_pdfs/\n")
