"""
src/parser.py
-------------
Extracts clean text from ICICI Bank quarterly earnings call PDFs,
isolates the Analyst Earnings Call (dropping any combined Media call
and the Page 1 Safe Harbor disclaimer), and splits each transcript into:
  1. prepared_remarks
  2. qa_section
"""

import re
from pathlib import Path
from pypdf import PdfReader

ANALYST_CALL_MARKER = "earnings conference call -"

QA_START_PATTERN = re.compile(
    r"take (?:our|a|the) first question from the line of",
    re.IGNORECASE,
)


def extract_analyst_pages(pdf_path: Path) -> list[str]:
    """Read a PDF and return only the Analyst Call body pages (skipping Safe Harbor)."""
    if not pdf_path.exists():
        raise FileNotFoundError(f"Transcript not found: {pdf_path}")

    reader = PdfReader(pdf_path)
    pages_text = [page.extract_text() or "" for page in reader.pages]

    start_idx = None
    for i, text in enumerate(pages_text):
        if ANALYST_CALL_MARKER in text.lower():
            start_idx = i
            break

    if start_idx is None:
        raise ValueError(f"Could not find Analyst Call marker in {pdf_path.name}")

    return pages_text[start_idx + 1:]


def clean_text(raw_text: str) -> str:
    """Normalize PDF quirks (weird line breaks, hyphenated words, extra spaces)."""
    text = re.sub(r"\s*-\s*\n\s*", "-", raw_text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def split_prepared_and_qa(full_text: str) -> tuple[str, str]:
    """Split cleaned transcript text into (prepared_remarks, qa_section)."""
    match = QA_START_PATTERN.search(full_text)
    if match is None:
        raise ValueError("Could not find Q&A start marker in transcript.")

    prepared = full_text[:match.start()].strip()
    qa = full_text[match.start():].strip()
    return prepared, qa


def parse_transcript(pdf_path: Path) -> dict[str, str]:
    """End-to-end parser for a single earnings call PDF."""
    pages = extract_analyst_pages(pdf_path)
    full_text = clean_text("\n".join(pages))
    prepared, qa = split_prepared_and_qa(full_text)

    return {
        "quarter": pdf_path.stem,  
        "prepared_remarks": prepared,
        "qa_section": qa,
    }


if __name__ == "__main__":
    raw_dir = Path(__file__).resolve().parent.parent / "data" / "raw"
    out_dir = Path(__file__).resolve().parent.parent / "data" / "processed"
    out_dir.mkdir(parents=True, exist_ok=True)

    for pdf in sorted(raw_dir.glob("*.pdf")):
        result = parse_transcript(pdf)
        (out_dir / f"{result['quarter']}_prepared.txt").write_text(result["prepared_remarks"])
        (out_dir / f"{result['quarter']}_qa.txt").write_text(result["qa_section"])
        print(
            f"{result['quarter']}: "
            f"Prepared={len(result['prepared_remarks'].split()):,} words | "
            f"Q&A={len(result['qa_section'].split()):,} words"
        )
