# Earnings Call Analyser — ICICI Bank Ltd (`NSE: ICICIBANK`)

A reproducible, dual-engine **financial NLP pipeline** that parses official **ICICI Bank Ltd** quarterly earnings call transcripts (`Q3 FY26 → Q1 FY27`), isolates Analyst Q&A from combined BSE/NSE filings, scores management tone using **both** an industry-grade financial transformer (**`ProsusAI/finbert`**) and a transparent **Loughran–McDonald lexicon baseline**, tracks **5 core banking KPI themes**, and surfaces honest model error audits.

---

## Problem Statement

Sell-side and buy-side analysts don't just read quarterly numbers — they listen for **tone shifts between scripted Prepared Remarks and unscripted Analyst Q&A**, **hedging language**, and **topic gaps** (what management emphasizes vs. what analysts press on). Generic English sentiment dictionaries fail on bank calls because everyday banking words (`liability`, `cost`, `tax`, `provision`, `interest`) are neutral, not negative.

## Architecture

```text
data/raw/*.pdf  ──►  src/parser.py  ──►  data/processed/*_{prepared,qa}.txt
                     (Isolates Analyst        │
                      Call; strips Safe       ├──►  src/sentiment.py  ──►  sentiment_summary.csv
                      Harbor & Media call)    │     (FinBERT + LM)         sentence_scores.csv
                                              │
                                              └──►  src/topics.py     ──►  topic_mentions.csv
                                                    (5 banking themes)            │
                                                                                  ▼
                                              tests/test_analyser.py  ◄──  src/charts.py
                                              (9/9 pytest passing)         (charts/01..03.png)
```

## Key Data Hygiene Catch

`ICICIBANK_FY26_Q4.pdf` (47 pages) is a **combined BSE/NSE filing**:
- **Page 1:** Cover letter
- **Pages 2–18:** Media conference call (journalists — **excluded**)
- **Pages 19–47:** Analyst earnings call (**isolated automatically** via marker search, not hardcoded page numbers)

## Stack

- **Python 3.13** (`venv`)
- **PDF & Text Parsing:** `pypdf==7.4.2`, `re`
- **Dual-Engine NLP:** `torch==2.16.0` (Apple Silicon `mps`), `transformers==5.27.1` (`ProsusAI/finbert`), Loughran–McDonald-style lexicon
- **Data & Charts:** `pandas==3.1.2`, `numpy==2.6.0`, `matplotlib==3.11.2` (`REPORT_DESIGN_SYSTEM.md` palette)
- **Verification:** `pytest==9.2.0` (`9/9` passing)

## Setup & Usage

```bash
cd earnings-call-analyser
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 1. Parse raw PDFs into clean Prepared Remarks & Q&A text
python3 -m src.parser

# 2. Run dual-engine sentiment (FinBERT + Loughran–McDonald)
python3 -m src.sentiment

# 3. Run 5-theme banking KPI tracker
python3 -m src.topics

# 4. Generate REPORT_DESIGN_SYSTEM.md charts
python3 -m src.charts

# 5. Run automated pytest verification
python3 -m pytest -v
```

## Key Results (`Q3 FY26 → Q1 FY27`, 1,021 Sentences)

| Quarter | Section | Sentences | `FinBERT` Polarity | `FinBERT` Pos / Neg / Neu | `LM` Net Tone *(per 100w)* | `LM` Hedging *(per 100w)* |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Q3 FY26** | Prepared | 120 | `+0.052` | 32.5% / 30.8% / 36.7% | `+2.282` | `0.172%` |
| **Q3 FY26** | Q&A | 235 | `+0.126` | 23.8% / 11.1% / 65.1% | `+1.515` | `0.529%` |
| **Q4 FY26** | Prepared | 113 | `+0.159` | 39.8% / 26.5% / 33.6% | `+2.850` | `0.145%` |
| **Q4 FY26** | Q&A | 236 | `+0.140` | 27.1% / 10.6% / 62.3% | `+1.721` | `0.884%` |
| **Q1 FY27** | Prepared | 110 | `+0.144` | 39.1% / 27.3% / 33.6% | `+2.584` | `0.051%` |
| **Q1 FY27** | Q&A | 207 | `+0.196` | 23.7% / 5.3% / 71.0% | `+2.118` | `0.780%` |

1. **Tone improved nearly 3× since Q3 FY26:** Prepared Remarks `FinBERT` polarity rose from `+0.052` (Q3 FY26, RBI supervisory review provision quarter) to `+0.144` (Q1 FY27); negative Q&A sentence share fell **>50%** (`11.1% → 5.3%`).
2. **Hedging spikes off-script:** Uncertainty words jumped **3.1× to 15.3× higher in Q&A** than Prepared Remarks, peaking at `0.884%` in Q4 FY26 Q&A.
3. **Narrative gap:** Analysts pressed **`NIM & Margins`** `1.1×–3.5×` harder in Q&A (`3.27–4.10`/1k) than management scripted (`1.18–3.05`/1k; `3.5×` Q3 FY26, `1.1×` Q4 FY26, `2.0×` Q1 FY27), and Q4 FY26 saw a **4.2× spike** in `Asset Quality` Q&A mentions (`1.45 → 6.08`/1k).

### Honest Error Audit (`FinBERT` vs. `Loughran–McDonald`)

- **Where `FinBERT` wins:** *"Deposits still seems to be slightly slower compared to the loan growth and we have losing the market share."* → `LM` fooled by `"growth"` (`+5.3`), **`FinBERT` nailed it (`-0.93`)**.
- **Known banking blind spot:** *"During the quarter, there were net additions of 20.74 billion Rupees to gross NPAs..."* → `FinBERT` read `"additions"` as positive (`+0.64`), proving domain-aware human review remains essential.

## Visuals

![FinBERT Sentiment Trend](charts/01_finbert_sentiment_trend.png)
![Negative Share and Hedging Rate](charts/02_hedging_and_neg_share.png)
![Banking Topic Focus Heatmap](charts/03_topic_focus_heatmap.png)

## Folder Structure

```text
earnings-call-analyser/
├── charts/                  # 3 REPORT_DESIGN_SYSTEM.md PNG visuals
├── data/
│   ├── raw/                 # Official ICICI Bank BSE/NSE PDF transcripts
│   └── processed/           # Cleaned text + sentiment/topic CSV outputs
├── report/                  # User-assembled Apple Pages (.pages + .pdf) brief
├── src/
│   ├── parser.py            # PDF extraction, Analyst Call isolation & Q&A split
│   ├── sentiment.py         # Dual-engine FinBERT + Loughran–McDonald scorer
│   ├── topics.py            # 5-theme banking KPI tracker (per 1,000 words)
│   └── charts.py            # REPORT_DESIGN_SYSTEM.md matplotlib generator
├── tests/
│   └── test_analyser.py     # 9 automated pytest validation tests
├── LEARNING_LOG.md
├── README.md
└── requirements.txt
```

## Learnings

- **Inspect raw filings before coding:** Caught a combined Media + Analyst BSE/NSE filing (`Q4 FY26`, 47 pp.) that would have contaminated Q&A metrics if left unfiltered.
- **Normalize by length:** Comparing raw word counts between ~2,200-word Prepared Remarks and ~4,000-word Q&A distorts findings; per-100-word / per-1,000-word normalization keeps comparisons fair.
- **Never trust one model blindly:** Pairing `FinBERT` with a transparent lexicon surfaced both keyword-trap wins *and* real Indian-banking transformer blind spots.

## Disclaimer

This project is strictly for educational and portfolio demonstration purposes and does not constitute investment advice.
