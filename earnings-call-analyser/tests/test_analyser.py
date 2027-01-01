"""
tests/test_analyser.py
----------------------
Automated pytest suite validating parsing, dual-engine sentiment scoring,
banking topic extraction, edge cases, and processed output integrity.
"""

from pathlib import Path
import pandas as pd
import pytest

from src.parser import clean_text, split_prepared_and_qa, parse_transcript
from src.sentiment import score_lexicon, split_sentences, tokenize
from src.topics import BANKING_THEMES, count_theme_mentions

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


def test_clean_text_fixes_hyphen_line_breaks():
    raw = "Core operating profit grew quarter-on-\nquarter with   strong\n\nmomentum."
    assert clean_text(raw) == "Core operating profit grew quarter-on-quarter with strong momentum."


def test_split_prepared_and_qa_handles_moderator_variants():
    for phrase in ("take our first question", "take a first question", "take the first question"):
        sample = f"CEO remarks here. Moderator: We'll {phrase} from the line of Analyst A."
        prep, qa = split_prepared_and_qa(sample)
        assert "CEO remarks" in prep
        assert qa.lower().startswith(phrase)
        assert "CEO remarks" not in qa


def test_split_prepared_and_qa_raises_when_marker_missing():
    with pytest.raises(ValueError, match="Q&A start marker"):
        split_prepared_and_qa("Just prepared remarks with no question session.")


def test_score_lexicon_positive_vs_negative_and_empty():
    pos = score_lexicon("Strong, resilient, healthy profit growth and improved discipline.")
    neg = score_lexicon("Weak slowdown with elevated slippages, pressure, and adverse headwinds.")
    assert pos["lm_net_tone"] > 0
    assert neg["lm_net_tone"] < 0

    with pytest.raises(ValueError, match="empty"):
        score_lexicon("   !!!   ")


def test_banking_neutral_terms_not_flagged_negative():
    neutral_bank = "The bank holds liability deposits, capital provision, tax, cost, and interest."
    res = score_lexicon(neutral_bank)
    assert res["lm_neg_pct"] == 0.0


def test_split_sentences_filters_short_cues():
    text = "Thank you. Good evening. Our core operating profit grew strongly by 15 percent this quarter."
    sents = split_sentences(text)
    assert len(sents) == 1
    assert "core operating profit" in sents[0]


def test_count_theme_mentions_matches_banking_keywords():
    sample = "NIM remained stable while net interest margin and cost of funds were discussed."
    assert count_theme_mentions(sample, BANKING_THEMES["NIM & Margins"]) == 3


def test_processed_outputs_exist_and_reconcile():
    if not PROCESSED_DIR.exists():
        pytest.skip("Processed outputs not generated yet.")

    summary_path = PROCESSED_DIR / "sentiment_summary.csv"
    sentence_path = PROCESSED_DIR / "sentence_scores.csv"
    topics_path = PROCESSED_DIR / "topic_mentions.csv"

    assert summary_path.exists(), "Run src/sentiment.py first."
    assert sentence_path.exists(), "Run src/sentiment.py first."
    assert topics_path.exists(), "Run src/topics.py first."

    summary = pd.read_csv(summary_path)
    sentences = pd.read_csv(sentence_path)
    topics = pd.read_csv(topics_path)

    # 3 quarters x 2 sections = 6 rows
    assert len(summary) == 6
    assert set(summary["section"]) == {"Prepared", "Q&A"}
    assert (summary["fb_polarity_mean"].between(-1, 1)).all()
    assert int(summary["sentences"].sum()) == len(sentences)

    # 3 quarters x 2 sections x 5 themes = 30 rows
    assert len(topics) == 30
    assert (topics["mentions_per_1k"] >= 0).all()


def test_q4_combined_filing_isolates_analyst_call():
    q4_pdf = RAW_DIR / "ICICIBANK_FY26_Q4.pdf"
    if not q4_pdf.exists():
        pytest.skip("Raw Q4 FY26 PDF not present.")

    parsed = parse_transcript(q4_pdf)
    # Media call journalists (e.g., 'Times of India') must NOT appear in Analyst Q&A
    assert "times of india" not in parsed["qa_section"].lower()
    assert "times of india" not in parsed["prepared_remarks"].lower()
    # Real Analyst Q&A should start with Axis Capital
    assert "axis capital" in parsed["qa_section"][:200].lower()
