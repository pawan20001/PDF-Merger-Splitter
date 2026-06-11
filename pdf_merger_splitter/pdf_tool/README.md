# PDF Merger & Splitter Tool

An **intermediate-level Python** command-line project for merging, splitting,
rotating, extracting, and password-protecting PDF files.

---

## Features

| Command    | What it does                                      |
|------------|---------------------------------------------------|
| `merge`    | Combine multiple PDFs into one                    |
| `split`    | Split into individual pages or custom page ranges |
| `rotate`   | Rotate all or selected pages (90 / 180 / 270°)   |
| `extract`  | Pull specific pages into a new PDF                |
| `info`     | Show metadata, page count, file size              |
| `protect`  | Add a user/owner password                         |
| `unlock`   | Remove a password from an encrypted PDF           |

---

## Installation

```bash
pip install -r requirements.txt
```

---

## Quick Start

```bash
# Generate sample PDFs for testing
python generate_samples.py

# Run the full demo
python demo.py
```

---

## Usage Examples

### Merge
```bash
python pdf_tool.py merge file1.pdf file2.pdf file3.pdf
python pdf_tool.py -n combined.pdf merge a.pdf b.pdf c.pdf
```

### Split
```bash
# Every page as its own file
python pdf_tool.py split report.pdf

# Custom page ranges
python pdf_tool.py split report.pdf -r "1-3,5-7"
```

### Rotate
```bash
# Rotate all pages 90°
python pdf_tool.py rotate document.pdf 90

# Rotate only pages 1 and 3
python pdf_tool.py rotate document.pdf 180 -p "1,3"
```

### Extract
```bash
python pdf_tool.py extract document.pdf "2,4,6-8"
```

### Info
```bash
python pdf_tool.py info document.pdf
```

### Protect & Unlock
```bash
python pdf_tool.py protect document.pdf mypassword
python pdf_tool.py unlock protected.pdf mypassword
```

---

## Global Options

| Flag              | Description                         |
|-------------------|-------------------------------------|
| `-o / --output-dir`  | Output directory (default: `output/`) |
| `-n / --output-name` | Custom output filename              |

---

## Project Structure

```
pdf_tool/
├── pdf_tool.py          # Main application (all 7 operations)
├── generate_samples.py  # Creates sample PDFs for testing
├── demo.py              # Runs every feature automatically
├── requirements.txt
└── README.md
```

---

## Technologies

- **[pypdf](https://pypdf.readthedocs.io/)** — Core PDF manipulation
- **[reportlab](https://www.reportlab.com/)** — Sample PDF generation
- **argparse** — CLI argument parsing (stdlib)
- **pathlib** — Modern path handling (stdlib)
