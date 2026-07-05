# AI Document Processing Assistant

Extracts structured data (invoice number, date, vendor, total) from
unstructured PDF invoices using an LLM, and consolidates results into
a CSV report via pandas.

## Setup
```bash
pip install -r requirements.txt
python make_sample_pdfs.py     # generates 3 sample invoice PDFs
```

## Run
```bash
export ANTHROPIC_API_KEY=your_key_here   # optional
python main.py
```

- With `ANTHROPIC_API_KEY` set: fields are extracted using Claude.
- Without it: the script automatically falls back to a regex-based
  offline extractor, so the pipeline still runs end-to-end.

Output: `extracted_invoices.csv` with one row per invoice.

## What this demonstrates
- PDF text extraction (pypdf)
- LLM API integration with structured JSON output
- Error handling / graceful fallback
- pandas for consolidating and exporting results
