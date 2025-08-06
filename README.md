# PDF Extractor 🧾

Hi there! This is a simple Python tool I built to extract structured data from PDF invoices and convert it into clean, readable JSON. It’s designed to help automate data collection from documents — especially useful for analytics, reporting, or integrating with backend systems.

---

## 🔍 What It Does

- Reads PDF files and pulls out key information like invoice number, date, vendor, and item details
- Supports both native PDFs and scanned ones using OCR (via Tesseract)
- Outputs the extracted data as structured JSON
- Accepts command-line arguments for flexible input/output handling

---

## 🧰 Tech Stack

Built with:

- Python 3.x
- `pdfplumber` for table and text extraction
- `PyMuPDF` (`fitz`) for layout-aware parsing
- `pytesseract` for OCR on scanned documents
- `argparse` for command-line flexibility

---

## ⚙️ How to Use

First, install the required libraries:

````bash
pip install pdfplumber pymupdf pytesseract
- `argparse`
- `json`

---

## 📦 Installation

```bash
pip install pdfplumber pymupdf pytesseract
````
