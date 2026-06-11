"""
demo.py  —  Runs every pdf_tool feature automatically.
Run this after generate_samples.py to see all operations in action.
"""

import subprocess
import sys
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

PY = sys.executable

def run(label: str, *args):
    print(f"\n{'─'*55}")
    print(f"  DEMO: {label}")
    print(f"{'─'*55}")
    cmd = [PY, "pdf_tool.py"] + list(args)
    subprocess.run(cmd, check=True)


def main():
    # 0. Generate sample PDFs
    print("\n>>> Generating sample PDFs …")
    subprocess.run([PY, "generate_samples.py"], check=True)

    # 1. Info
    run("PDF Info",
        "info", "sample_pdfs/report_4pages.pdf")

    # 2. Merge
    run("Merge 3 PDFs",
        "-n", "merged_all.pdf",
        "merge",
        "sample_pdfs/report_4pages.pdf",
        "sample_pdfs/invoice_3pages.pdf",
        "sample_pdfs/newsletter_2pages.pdf")

    # 3. Split — every page
    run("Split invoice into individual pages",
        "split", "sample_pdfs/invoice_3pages.pdf")

    # 4. Split — custom ranges
    run("Split report into ranges (1-2 and 3-4)",
        "split", "sample_pdfs/report_4pages.pdf",
        "-r", "1-2,3-4")

    # 5. Rotate
    run("Rotate page 1 of newsletter 90°",
        "-n", "newsletter_rotated.pdf",
        "rotate", "sample_pdfs/newsletter_2pages.pdf",
        "90", "-p", "1")

    # 6. Extract
    run("Extract pages 2 & 4 from report",
        "-n", "report_extract.pdf",
        "extract", "sample_pdfs/report_4pages.pdf", "2,4")

    # 7. Password protect
    run("Password-protect the merged PDF",
        "-n", "merged_protected.pdf",
        "protect", "output/merged_all.pdf", "secret123")

    # 8. Unlock
    run("Unlock the protected PDF",
        "-n", "merged_unlocked.pdf",
        "unlock", "output/merged_protected.pdf", "secret123")

    print(f"\n{'='*55}")
    print("  ALL DEMO OPERATIONS COMPLETE")
    print(f"  Check the output/ directory for results.")
    print(f"{'='*55}\n")


if __name__ == "__main__":
    main()
