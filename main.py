"""
AI Document Processing Assistant
---------------------------------
Reads unstructured invoice PDFs, extracts key fields (invoice number,
date, vendor, total) using an LLM, and consolidates the results into
a pandas DataFrame / CSV report.

Usage:
    python main.py                     # process all PDFs in sample_invoices/
    python main.py --input <folder>    # process PDFs in a custom folder

If ANTHROPIC_API_KEY is set in the environment, real LLM extraction is
used. Otherwise the script falls back to a regex-based "offline mode"
extractor so the pipeline still runs end-to-end for demo/testing.
"""
import os
import re
import json
import glob
import argparse
import pandas as pd
from pypdf import PdfReader
import requests

ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"
MODEL = "claude-sonnet-5"

FIELDS_PROMPT = """You are a data-extraction engine. Read the invoice text
below and return ONLY a JSON object (no markdown, no commentary) with
these exact keys:
- invoice_number
- date
- vendor
- total_due

If a field is missing, use null.

Invoice text:
---
{text}
---
"""


def extract_text_from_pdf(path: str) -> str:
    reader = PdfReader(path)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def extract_fields_llm(text: str, api_key: str) -> dict:
    """Calls the Anthropic API to extract structured fields as JSON."""
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    payload = {
        "model": MODEL,
        "max_tokens": 300,
        "messages": [{"role": "user", "content": FIELDS_PROMPT.format(text=text)}],
    }
    resp = requests.post(ANTHROPIC_API_URL, headers=headers, json=payload, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    raw_text = "".join(
        block.get("text", "") for block in data.get("content", []) if block.get("type") == "text"
    )
    cleaned = raw_text.replace("```json", "").replace("```", "").strip()
    return json.loads(cleaned)


def extract_fields_offline(text: str) -> dict:
    """Regex-based fallback extractor used when no API key is configured.
    Lets the pipeline be tested end-to-end without network access."""
    def find(pattern, default=None):
        m = re.search(pattern, text, re.IGNORECASE)
        return m.group(1).strip() if m else default

    return {
        "invoice_number": find(r"Invoice Number:\s*(\S+)"),
        "date": find(r"Date:\s*([\d\-/]+)"),
        "vendor": find(r"Vendor:\s*(.+)"),
        "total_due": find(r"Total Due:\s*([\d.,]+\s*\w+)"),
    }


def process_folder(folder: str) -> pd.DataFrame:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    mode = "LLM" if api_key else "OFFLINE (regex fallback, no API key found)"
    print(f"Running extraction in {mode} mode...")

    rows = []
    for pdf_path in sorted(glob.glob(os.path.join(folder, "*.pdf"))):
        text = extract_text_from_pdf(pdf_path)
        try:
            if api_key:
                fields = extract_fields_llm(text, api_key)
            else:
                fields = extract_fields_offline(text)
        except Exception as e:
            print(f"  ! Failed to process {pdf_path}: {e}. Falling back to offline extractor.")
            fields = extract_fields_offline(text)

        fields["source_file"] = os.path.basename(pdf_path)
        rows.append(fields)
        print(f"  Processed {os.path.basename(pdf_path)} -> {fields}")

    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description="AI Document Processing Assistant")
    parser.add_argument(
        "--input", default=os.path.join(os.path.dirname(__file__), "sample_invoices"),
        help="Folder containing PDF invoices to process",
    )
    parser.add_argument(
        "--output", default=os.path.join(os.path.dirname(__file__), "extracted_invoices.csv"),
        help="Path to write the resulting CSV report",
    )
    args = parser.parse_args()

    df = process_folder(args.input)
    df.to_csv(args.output, index=False)
    print(f"\nSaved {len(df)} rows to {args.output}")


if __name__ == "__main__":
    main()
