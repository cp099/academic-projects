# Learning Log — Earnings Call Analyser (`ICICIBANK`)

## Concepts Mastered
- **Earnings call anatomy:** Scripted **Prepared Remarks** vs. unscripted **Analyst Q&A**, and why analysts read the tone delta and hedging gap between the two.
- **PDF data hygiene:** Inspecting raw filings first caught a combined BSE/NSE filing (`Q4 FY26`, 47 pp. containing a 17-page Media Call + 29-page Analyst Call) and Safe Harbor disclaimer boilerplate.
- **Regex basics (`re`):** Handling line-wrap hyphenations (`quarter-on-\nquarter`) and minor moderator wording variations (`take our/a/the first question from the line of`).
- **Length normalization:** Scoring per `100 words` (`sentiment`) and per `1,000 words` (`topics`) so ~2.3k-word Prepared Remarks and ~4.0k-word Q&A remain directly comparable.
- **Dual-engine financial NLP:** Pairing a transparent **Loughran–McDonald lexicon baseline** (excluding neutral bank terms like `liability`, `cost`, `tax`, `provision`, `interest`) with **`ProsusAI/finbert`** (context-aware transformer running on Apple Silicon `mps`).
- **Honest model error auditing:** Checking real disagreements between ML and word-counting to verify both wins (`"growth"` + `"losing market share"`) and domain blind spots (`"net additions to gross NPAs"`, smaller `RIDF` book).

## Key Design Decisions
- Selected **ICICI Bank Ltd (`NSE: ICICIBANK`)** across **3 consecutive clean quarters** (`Q3 FY26`, `Q4 FY26`, `Q1 FY27`; `Oct 2025` / `Q2 FY26` transcript unavailable on Screener).
- Excluded `AI Summary` inputs and used only official primary transcripts.
- Chose marker-based isolation (`"earnings conference call -"`) rather than hardcoded page numbers.
- Saved both `sentiment_summary.csv` and `sentence_scores.csv` for full auditability.
- Kept PDF report assembly manual in **Apple Pages** following `REPORT_DESIGN_SYSTEM.md`.

## Bugs & Edge Cases Fixed
1. Chronological sorting bug from Screener filenames (`Q1 FY27` sorted before `Q3 FY26`) → renamed to `ICICIBANK_FY26_Q3.pdf`, `ICICIBANK_FY26_Q4.pdf`, `ICICIBANK_FY27_Q1.pdf`.
2. Combined Q4 Media + Analyst filing → isolated pages 19–47 automatically; verified `"times of india"` absent in `pytest`.
3. `Q4 FY26` Q&A marker wording lacked `"question-and-answer session"` and said `"take a first question"` → regex `take (?:our|a|the) first question from the line of` cleanly caught all 3 quarters.
4. `ModuleNotFoundError: No module named 'src'` when invoking `pytest` directly → verified with `python -m pytest -v` (`9/9` passing).

## Next Step
- Assemble the A4 2-column Executive Brief in **Apple Pages** (`.pages` + `.pdf` in `report/`) using the chat-formatted copy & typeface specs.
- Run `INDUSTRY_AUDIT.md` in a **fresh chat** (strict, read-only), then update `PROJECT_TRACKER.md` and publish LinkedIn post.
