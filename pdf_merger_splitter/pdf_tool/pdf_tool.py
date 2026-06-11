"""
PDF Merger & Splitter Tool
==========================
An intermediate-level Python project for merging, splitting,
rotating, and managing PDF files with a clean CLI interface.
"""

import os
import sys
import argparse
from pathlib import Path
from datetime import datetime

from pypdf import PdfReader, PdfWriter


# ─────────────────────────────────────────────
# Utility helpers
# ─────────────────────────────────────────────

def validate_pdf(path: str) -> Path:
    """Ensure the file exists and is a PDF."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"File not found: {path}")
    if p.suffix.lower() != ".pdf":
        raise ValueError(f"Not a PDF file: {path}")
    return p


def make_output_path(directory: str, filename: str) -> Path:
    """Create output directory if needed and return full output path."""
    out_dir = Path(directory)
    out_dir.mkdir(parents=True, exist_ok=True)
    return out_dir / filename


def timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def page_count(pdf_path: str) -> int:
    return len(PdfReader(pdf_path).pages)


def print_banner():
    print("=" * 55)
    print("        PDF Merger & Splitter Tool  v1.0")
    print("=" * 55)


def print_success(msg: str):
    print(f"\n✅  {msg}")


def print_info(msg: str):
    print(f"ℹ️   {msg}")


def print_error(msg: str):
    print(f"❌  ERROR: {msg}", file=sys.stderr)


# ─────────────────────────────────────────────
# Core Operations
# ─────────────────────────────────────────────

def merge_pdfs(input_files: list[str], output_dir: str = "output",
               output_name: str = None) -> str:
    """
    Merge multiple PDF files into one.

    Args:
        input_files : List of PDF file paths (in order).
        output_dir  : Directory to save the merged PDF.
        output_name : Optional custom output filename.

    Returns:
        Path string of the merged PDF.
    """
    if len(input_files) < 2:
        raise ValueError("At least 2 PDF files are required to merge.")

    writer = PdfWriter()
    total_pages = 0

    for i, filepath in enumerate(input_files, 1):
        p = validate_pdf(filepath)
        reader = PdfReader(str(p))
        pages = len(reader.pages)
        print_info(f"  [{i}/{len(input_files)}] Adding '{p.name}'  ({pages} pages)")
        for page in reader.pages:
            writer.add_page(page)
        total_pages += pages

    name = output_name or f"merged_{timestamp()}.pdf"
    out_path = make_output_path(output_dir, name)

    with open(out_path, "wb") as f:
        writer.write(f)

    print_success(f"Merged {len(input_files)} files → '{out_path}'  (total {total_pages} pages)")
    return str(out_path)


def split_pdf(input_file: str, output_dir: str = "output",
              page_ranges: list[tuple] = None) -> list[str]:
    """
    Split a PDF into individual pages OR custom page ranges.

    Args:
        input_file  : Source PDF path.
        output_dir  : Directory for split files.
        page_ranges : Optional list of (start, end) 1-based tuples.
                      If None, every page becomes its own PDF.

    Returns:
        List of output file paths.
    """
    p = validate_pdf(input_file)
    reader = PdfReader(str(p))
    total = len(reader.pages)
    print_info(f"Source: '{p.name}'  ({total} pages)")

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = p.stem
    outputs = []

    if page_ranges:
        for idx, (start, end) in enumerate(page_ranges, 1):
            if start < 1 or end > total or start > end:
                raise ValueError(
                    f"Invalid range ({start}-{end}) for a {total}-page PDF."
                )
            writer = PdfWriter()
            for page_num in range(start - 1, end):        # convert to 0-based
                writer.add_page(reader.pages[page_num])

            out_name = f"{stem}_pages_{start}-{end}.pdf"
            out_path = out_dir / out_name
            with open(out_path, "wb") as f:
                writer.write(f)
            outputs.append(str(out_path))
            print_info(f"  Saved pages {start}–{end} → '{out_path}'")
    else:
        # One page per file
        for i, page in enumerate(reader.pages, 1):
            writer = PdfWriter()
            writer.add_page(page)
            out_name = f"{stem}_page_{i:04d}.pdf"
            out_path = out_dir / out_name
            with open(out_path, "wb") as f:
                writer.write(f)
            outputs.append(str(out_path))

        print_info(f"  Split into {total} individual page files.")

    print_success(f"Split complete → {len(outputs)} file(s) in '{out_dir}/'")
    return outputs


def rotate_pages(input_file: str, degrees: int,
                 pages: list[int] = None,
                 output_dir: str = "output",
                 output_name: str = None) -> str:
    """
    Rotate specific (or all) pages of a PDF.

    Args:
        input_file  : Source PDF path.
        degrees     : Rotation in degrees (90, 180, 270).
        pages       : 1-based page numbers to rotate; None = all pages.
        output_dir  : Output directory.
        output_name : Optional custom filename.

    Returns:
        Path of the rotated PDF.
    """
    if degrees not in (90, 180, 270):
        raise ValueError("Rotation must be 90, 180, or 270 degrees.")

    p = validate_pdf(input_file)
    reader = PdfReader(str(p))
    writer = PdfWriter()
    total = len(reader.pages)

    rotate_set = set(pages) if pages else set(range(1, total + 1))

    for i, page in enumerate(reader.pages, 1):
        if i in rotate_set:
            page.rotate(degrees)
        writer.add_page(page)

    name = output_name or f"{p.stem}_rotated_{degrees}deg.pdf"
    out_path = make_output_path(output_dir, name)
    with open(out_path, "wb") as f:
        writer.write(f)

    label = f"pages {sorted(rotate_set)}" if pages else "all pages"
    print_success(f"Rotated {label} by {degrees}° → '{out_path}'")
    return str(out_path)


def extract_pages(input_file: str, page_numbers: list[int],
                  output_dir: str = "output",
                  output_name: str = None) -> str:
    """
    Extract specific pages from a PDF into a new file.

    Args:
        input_file   : Source PDF path.
        page_numbers : 1-based page numbers to extract.
        output_dir   : Output directory.
        output_name  : Optional custom filename.

    Returns:
        Path of the extracted PDF.
    """
    p = validate_pdf(input_file)
    reader = PdfReader(str(p))
    total = len(reader.pages)
    writer = PdfWriter()

    for num in sorted(page_numbers):
        if num < 1 or num > total:
            raise ValueError(f"Page {num} is out of range (1–{total}).")
        writer.add_page(reader.pages[num - 1])

    name = output_name or f"{p.stem}_extracted.pdf"
    out_path = make_output_path(output_dir, name)
    with open(out_path, "wb") as f:
        writer.write(f)

    print_success(
        f"Extracted {len(page_numbers)} page(s) {sorted(page_numbers)} → '{out_path}'"
    )
    return str(out_path)


def pdf_info(input_file: str) -> dict:
    """
    Display metadata and page info for a PDF.

    Returns:
        Dict with file details.
    """
    p = validate_pdf(input_file)
    reader = PdfReader(str(p))
    meta = reader.metadata or {}

    info = {
        "file":    str(p),
        "size_kb": round(p.stat().st_size / 1024, 1),
        "pages":   len(reader.pages),
        "title":   meta.get("/Title", "—"),
        "author":  meta.get("/Author", "—"),
        "subject": meta.get("/Subject", "—"),
        "creator": meta.get("/Creator", "—"),
    }

    print(f"\n{'─'*45}")
    print(f"  File    : {info['file']}")
    print(f"  Size    : {info['size_kb']} KB")
    print(f"  Pages   : {info['pages']}")
    print(f"  Title   : {info['title']}")
    print(f"  Author  : {info['author']}")
    print(f"  Subject : {info['subject']}")
    print(f"  Creator : {info['creator']}")
    print(f"{'─'*45}\n")
    return info


def add_password(input_file: str, user_password: str,
                 owner_password: str = None,
                 output_dir: str = "output",
                 output_name: str = None) -> str:
    """
    Encrypt a PDF with a password.

    Args:
        input_file     : Source PDF path.
        user_password  : Password required to open the PDF.
        owner_password : (Optional) Owner/permissions password.
        output_dir     : Output directory.
        output_name    : Optional custom filename.

    Returns:
        Path of the encrypted PDF.
    """
    p = validate_pdf(input_file)
    reader = PdfReader(str(p))
    writer = PdfWriter()

    for page in reader.pages:
        writer.add_page(page)

    writer.encrypt(user_password, owner_password or user_password)

    name = output_name or f"{p.stem}_protected.pdf"
    out_path = make_output_path(output_dir, name)
    with open(out_path, "wb") as f:
        writer.write(f)

    print_success(f"Password-protected PDF saved → '{out_path}'")
    return str(out_path)


def remove_password(input_file: str, password: str,
                    output_dir: str = "output",
                    output_name: str = None) -> str:
    """
    Decrypt a password-protected PDF.

    Args:
        input_file : Encrypted PDF path.
        password   : Password to decrypt.
        output_dir : Output directory.
        output_name: Optional custom filename.

    Returns:
        Path of the decrypted PDF.
    """
    p = validate_pdf(input_file)
    reader = PdfReader(str(p))

    if reader.is_encrypted:
        result = reader.decrypt(password)
        if result == 0:
            raise ValueError("Incorrect password.")
    else:
        print_info("File is not encrypted — copying as-is.")

    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)

    name = output_name or f"{p.stem}_decrypted.pdf"
    out_path = make_output_path(output_dir, name)
    with open(out_path, "wb") as f:
        writer.write(f)

    print_success(f"Decrypted PDF saved → '{out_path}'")
    return str(out_path)


# ─────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────

def parse_page_ranges(raw: str) -> list[tuple]:
    """Parse '1-3,5-7' → [(1,3),(5,7)]"""
    ranges = []
    for part in raw.split(","):
        part = part.strip()
        if "-" in part:
            s, e = part.split("-", 1)
            ranges.append((int(s), int(e)))
        else:
            n = int(part)
            ranges.append((n, n))
    return ranges


def parse_pages(raw: str) -> list[int]:
    """Parse '1,3,5' or '2-6' → [1,3,5] or [2,3,4,5,6]"""
    pages = []
    for part in raw.split(","):
        part = part.strip()
        if "-" in part:
            s, e = part.split("-", 1)
            pages.extend(range(int(s), int(e) + 1))
        else:
            pages.append(int(part))
    return sorted(set(pages))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pdf_tool",
        description="PDF Merger & Splitter — intermediate Python project",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument("-o", "--output-dir", default="output",
                        help="Output directory (default: output/)")
    parser.add_argument("-n", "--output-name",
                        help="Custom output filename (optional)")

    sub = parser.add_subparsers(dest="command", required=True)

    # merge
    m = sub.add_parser("merge", help="Merge multiple PDFs into one")
    m.add_argument("files", nargs="+", help="PDF files to merge (in order)")

    # split
    s = sub.add_parser("split", help="Split a PDF into pages or ranges")
    s.add_argument("file", help="Source PDF")
    s.add_argument("-r", "--ranges",
                   help="Page ranges to extract, e.g. '1-3,5-7'")

    # rotate
    r = sub.add_parser("rotate", help="Rotate pages in a PDF")
    r.add_argument("file", help="Source PDF")
    r.add_argument("degrees", type=int, choices=[90, 180, 270],
                   help="Rotation angle")
    r.add_argument("-p", "--pages",
                   help="Pages to rotate, e.g. '1,3,5' (default: all)")

    # extract
    e = sub.add_parser("extract", help="Extract specific pages into a new PDF")
    e.add_argument("file", help="Source PDF")
    e.add_argument("pages", help="Pages to extract, e.g. '2,4,6-8'")

    # info
    i = sub.add_parser("info", help="Show PDF metadata and page count")
    i.add_argument("file", help="Source PDF")

    # protect
    pw = sub.add_parser("protect", help="Password-protect a PDF")
    pw.add_argument("file", help="Source PDF")
    pw.add_argument("password", help="User password")
    pw.add_argument("--owner-password", help="Owner password (optional)")

    # unlock
    ul = sub.add_parser("unlock", help="Remove password from a PDF")
    ul.add_argument("file", help="Encrypted PDF")
    ul.add_argument("password", help="Current password")

    return parser


def main():
    print_banner()
    parser = build_parser()
    args = parser.parse_args()

    out_dir  = args.output_dir
    out_name = args.output_name

    try:
        if args.command == "merge":
            merge_pdfs(args.files, out_dir, out_name)

        elif args.command == "split":
            ranges = parse_page_ranges(args.ranges) if args.ranges else None
            split_pdf(args.file, out_dir, ranges)

        elif args.command == "rotate":
            pages = parse_pages(args.pages) if args.pages else None
            rotate_pages(args.file, args.degrees, pages, out_dir, out_name)

        elif args.command == "extract":
            pages = parse_pages(args.pages)
            extract_pages(args.file, pages, out_dir, out_name)

        elif args.command == "info":
            pdf_info(args.file)

        elif args.command == "protect":
            add_password(args.file, args.password,
                         args.owner_password, out_dir, out_name)

        elif args.command == "unlock":
            remove_password(args.file, args.password, out_dir, out_name)

    except (FileNotFoundError, ValueError) as exc:
        print_error(str(exc))
        sys.exit(1)
    except Exception as exc:
        print_error(f"Unexpected error: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
