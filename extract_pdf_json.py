import fitz  # PyMuPDF
import pdfplumber
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
import re
import json
from datetime import datetime
from typing import List, Optional, Union
from pydantic import BaseModel

# -------------------- Pydantic Models --------------------

class Table(BaseModel):
    table_name: str
    columns: List[str]
    rows: List[List[Union[str, int, float]]]

class Page(BaseModel):
    page_number: int
    text: str
    title: Optional[str]
    tables: List[Table]

class Document(BaseModel):
    document_title: str
    author: Optional[str]
    date: Optional[datetime]
    pages: List[Page]

# -------------------- Utility Functions --------------------

def clean_text(text: str) -> str:
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'Page \d+', '', text)
    return text.strip()

def extract_text_from_pdf(pdf_path: str) -> List[str]:
    doc = fitz.open(pdf_path)
    return [clean_text(page.get_text()) for page in doc]

def extract_text_with_ocr(pdf_path: str) -> List[str]:
    images = convert_from_path(pdf_path)
    texts = []
    for img in images:
        text = pytesseract.image_to_string(img)
        texts.append(clean_text(text))
    return texts

def smart_text_extraction(pdf_path: str) -> List[str]:
    native_texts = extract_text_from_pdf(pdf_path)
    if all(len(text.strip()) == 0 for text in native_texts):
        print("No native text found. Using OCR...")
        return extract_text_with_ocr(pdf_path)
    return native_texts

def extract_tables_from_pdf(pdf_path: str) -> List[List[dict]]:
    tables_per_page = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            parsed_tables = []
            for table in tables:
                if table:
                    columns = [col if col is not None else "" for col in table[0]]
                    rows = []
                    for row in table[1:]:
                        clean_row = [cell if cell is not None else "" for cell in row]
                        rows.append(clean_row)
                    parsed_tables.append({
                        "table_name": "Extracted Table",
                        "columns": columns,
                        "rows": rows
                    })
            tables_per_page.append(parsed_tables)
    return tables_per_page

def extract_metadata(text: str) -> dict:
    title_match = re.search(r'Invoice Number: (\S+)', text)
    date_match = re.search(r'Date: (\d{4}-\d{2}-\d{2})', text)
    author_match = re.search(r'Author: (.+)', text)

    return {
        "document_title": f"Invoice {title_match.group(1)}" if title_match else "Untitled Document",
        "date": datetime.strptime(date_match.group(1), "%Y-%m-%d") if date_match else None,
        "author": author_match.group(1) if author_match else None
    }

# -------------------- Main JSON Builder --------------------

def build_json(pdf_path: str) -> Document:
    texts = smart_text_extraction(pdf_path)
    tables = extract_tables_from_pdf(pdf_path)
    metadata = extract_metadata(texts[0])

    pages = []
    for i, text in enumerate(texts):
        page_tables = tables[i] if i < len(tables) else []
        table_models = [Table(**tbl) for tbl in page_tables]
        pages.append(Page(
            page_number=i + 1,
            text=text,
            title="Invoice Data" if "Item" in text else None,
            tables=table_models
        ))

    return Document(
        document_title=metadata["document_title"],
        author=metadata["author"],
        date=metadata["date"],
        pages=pages
    )

# -------------------- Entry Point --------------------
import argparse

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--pdf', required=True, help='Path to the PDF file')
    args = parser.parse_args()

    pdf_path = args.pdf
    document = build_json(pdf_path)
    print(json.dumps(document.model_dump(), indent=2, default=str))