"""
src/topics.py
-------------
Banking KPI & Topic Frequency Tracker for ICICI Bank earnings calls.

Measures how often management (Prepared Remarks) and analysts (Q&A) discuss
five core banking themes across quarters, normalized per 1,000 words so
sections of different lengths stay directly comparable.

Outputs:
  - data/processed/topic_mentions.csv  (Quarter x Section x Theme counts + per-1k rates)
"""

import re
from pathlib import Path
import pandas as pd

# Core banking themes tailored to ICICI Bank (regex patterns, case-insensitive)
BANKING_THEMES: dict[str, list[str]] = {
    "NIM & Margins": [
        r"\bnim\b", r"\bnet interest margin\b", r"\bmargin[s]?\b",
        r"\byield[s]?\b", r"\bcost of funds\b", r"\bcost of deposits\b",
        r"\brepric(?:e|ing|ed)\b", r"\bspread[s]?\b",
    ],
    "Deposits & Liquidity": [
        r"\bdeposit[s]?\b", r"\bcasa\b", r"\bliquidity\b",
        r"\bterm deposit[s]?\b", r"\blcr\b", r"\bcredit[- ]to[- ]deposit\b",
        r"\bcd ratio\b",
    ],
    "Loan Growth & Credit": [
        r"\badvances?\b", r"\bloan[s]?\b", r"\bcredit growth\b",
        r"\bmortgage[s]?\b", r"\bunsecured\b", r"\bpersonal loan[s]?\b",
        r"\bcredit card[s]?\b", r"\bbusiness banking\b", r"\bdisbursement[s]?\b",
    ],
    "Asset Quality & Credit Cost": [
        r"\bnpa[s]?\b", r"\bgnpa\b", r"\bnnpa\b", r"\bslippage[s]?\b",
        r"\bprovision[s]?\b", r"\bcredit cost[s]?\b", r"\basset quality\b",
        r"\bwrite[- ]off[s]?\b", r"\brecover(?:y|ies)\b", r"\brestructur(?:e|ing|ed)\b",
    ],
    "OpEx, Digital & Capital": [
        r"\bopex\b", r"\boperating expense[s]?\b", r"\bcost[- ]to[- ]income\b",
        r"\bemployee cost[s]?\b", r"\bbranch(?:es)?\b", r"\bdigital\b",
        r"\btechnology\b", r"\bcet[- ]?1\b", r"\bcapital adequacy\b",
    ],
}


def count_theme_mentions(text: str, patterns: list[str]) -> int:
    """Count total regex matches for a theme's keywords in text."""
    combined = re.compile("|".join(patterns), re.IGNORECASE)
    return len(combined.findall(text))


def analyse_topics(processed_dir: Path) -> pd.DataFrame:
    """Compute raw and per-1,000-word theme frequencies across all quarters & sections."""
    if not processed_dir.exists():
        raise FileNotFoundError(f"Processed directory not found: {processed_dir}")

    rows = []
    for prep_path in sorted(processed_dir.glob("*_prepared.txt")):
        quarter = prep_path.name.replace("_prepared.txt", "")
        qa_path = processed_dir / f"{quarter}_qa.txt"
        if not qa_path.exists():
            raise FileNotFoundError(f"Missing Q&A file for {quarter}: {qa_path}")

        for section_name, path in [("Prepared", prep_path), ("Q&A", qa_path)]:
            text = path.read_text()
            total_words = len(text.split())
            if total_words == 0:
                raise ValueError(f"Empty transcript file: {path}")

            for theme, patterns in BANKING_THEMES.items():
                count = count_theme_mentions(text, patterns)
                rows.append(
                    {
                        "quarter": quarter,
                        "section": section_name,
                        "theme": theme,
                        "total_words": total_words,
                        "mentions": count,
                        "mentions_per_1k": round((count / total_words) * 1000, 2),
                    }
                )

    return pd.DataFrame(rows)


if __name__ == "__main__":
    base = Path(__file__).resolve().parent.parent
    out_dir = base / "data" / "processed"
    df = analyse_topics(out_dir)
    out_path = out_dir / "topic_mentions.csv"
    df.to_csv(out_path, index=False)

    pivot = df.pivot_table(
        index=["theme"],
        columns=["quarter", "section"],
        values="mentions_per_1k",
    )
    print("=== Theme Mentions per 1,000 Words ===")
    print(pivot.to_string())
    print(f"\nSaved -> {out_path}")
