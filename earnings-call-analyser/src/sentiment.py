"""
src/sentiment.py
----------------
Dual-Engine Financial Sentiment Analyser for ICICI Bank earnings calls:

  1. Baseline Engine:  Loughran-McDonald-style finance lexicon
                       (transparent, auditable word-level counts + uncertainty)
  2. Industry Engine:  ProsusAI/finbert (Transformer ML trained on financial text)
                       (context-aware sentence-level Pos / Neg / Neu probabilities)

Outputs:
  - data/processed/sentiment_summary.csv  (Quarter x Section comparison table)
  - data/processed/sentence_scores.csv    (Sentence-level scores from BOTH engines)
"""

import re
from pathlib import Path

import pandas as pd
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

FINBERT_MODEL_NAME = "ProsusAI/finbert"

# Curated Loughran-McDonald-style financial word sets (lowercase)
POSITIVE_WORDS = {
    "strong", "stronger", "strongest", "strength", "strengthen", "strengthened",
    "resilient", "resilience", "healthy", "robust", "growth", "grew", "growing",
    "improve", "improved", "improving", "improvement", "stable", "stability",
    "record", "momentum", "confident", "confidence", "positive", "outperform",
    "outperformed", "favorable", "favourable", "disciplined", "discipline",
    "efficient", "efficiency", "comfortable", "comfort", "well-positioned",
    "expand", "expanded", "expansion", "accelerate", "accelerated", "pickup",
    "benign", "constructive", "optimistic", "encouraging", "upside",
    "benefit", "benefited", "opportunity", "opportunities", "quality", "gain",
    "gained", "gains", "solid", "steady", "surpass", "surpassed", "progress",
    "progressive", "profit", "profitable", "profitability", "rewarding",
}

NEGATIVE_WORDS = {
    "decline", "declined", "declining", "drop", "dropped", "decrease", "decreased",
    "pressure", "pressures", "pressured", "weak", "weaker", "weakness", "soft",
    "softness", "slow", "slowdown", "slowed", "sluggish", "muted", "modest",
    "deteriorate", "deteriorated", "deterioration", "slippage", "slippages",
    "delinquency", "delinquencies", "stress", "stressed", "headwind", "headwinds",
    "drag", "dragged", "contraction", "compressed", "compression", "deficit",
    "default", "defaults", "loss", "losses", "adverse", "challenging", "challenge",
    "challenges", "concern", "concerns", "disappointing", "downside", "impairment",
    "write-off", "write-offs", "subdued", "elevated", "strain", "strained",
    "erosion", "eroded", "tight", "tightening", "shortfall", "disruption",
    "negative", "worse", "worsen", "worsened", "caution", "cautious",
    "difficult", "difficulty", "fraud", "litigation", "penalty", "penalties",
    "downgrade", "downgraded", "underperform", "underperformed", "volatility",
}

UNCERTAINTY_WORDS = {
    "uncertain", "uncertainty", "uncertainties", "cautiously", "monitor",
    "monitoring", "volatile", "volatility", "depend", "depends", "depending",
    "fluctuate", "fluctuating", "fluctuation", "might", "could", "may",
    "possible", "possibly", "potential", "potentially", "tentative", "evolving",
    "unpredictable", "contingent", "assumption", "assumptions", "approximate",
    "approximately", "roughly", "around", "somewhat", "perhaps", "unclear",
    "variable", "variability", "likely", "unlikely", "indefinite", "pending",
    "subject", "risk", "risks", "risky", "anticipate", "anticipated", "expect",
    "expected", "expectations", "believe", "estimate", "estimated", "estimates",
    "suggest", "appears", "appear", "seem", "seems",
}

# Boilerplate/short fragments to exclude from sentence-level FinBERT scoring
MIN_SENTENCE_WORDS = 5


def tokenize(text: str) -> list[str]:
    """Extract lowercase words (keeping hyphenated terms like 'write-off')."""
    return re.findall(r"[a-z]+(?:-[a-z]+)*", text.lower())


def split_sentences(text: str, min_words: int = MIN_SENTENCE_WORDS) -> list[str]:
    """
    Split cleaned transcript text into sentences, skipping tiny operator cues
    like 'Thank you.' or 'Please go ahead.' so they don't dilute sentiment.
    """
    raw_sentences = re.split(r"(?<=[.!?])\s+", text)
    return [s.strip() for s in raw_sentences if len(s.split()) >= min_words]


def score_lexicon(text: str) -> dict[str, float | int]:
    """Baseline Loughran-McDonald-style word-level sentiment & hedging scores."""
    tokens = tokenize(text)
    total_words = len(tokens)
    if total_words == 0:
        raise ValueError("Cannot score empty text.")

    pos_count = sum(1 for w in tokens if w in POSITIVE_WORDS)
    neg_count = sum(1 for w in tokens if w in NEGATIVE_WORDS)
    unc_count = sum(1 for w in tokens if w in UNCERTAINTY_WORDS)

    pos_pct = (pos_count / total_words) * 100
    neg_pct = (neg_count / total_words) * 100
    unc_pct = (unc_count / total_words) * 100

    return {
        "total_words": total_words,
        "lm_pos_pct": round(pos_pct, 3),
        "lm_neg_pct": round(neg_pct, 3),
        "lm_unc_pct": round(unc_pct, 3),
        "lm_net_tone": round(pos_pct - neg_pct, 3),
    }


def load_finbert(model_name: str = FINBERT_MODEL_NAME):
    """Load ProsusAI/finbert tokenizer & model onto Apple Silicon MPS or CPU."""
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSequenceClassification.from_pretrained(model_name)
    model.to(device)
    model.eval()
    return tokenizer, model, device


def score_finbert_sentences(
    sentences: list[str],
    tokenizer,
    model,
    device: str,
    batch_size: int = 32,
) -> list[dict[str, float | str]]:
    """
    Run batched FinBERT inference on a list of sentences.
    Returns probability for positive, negative, neutral, predicted label,
    and polarity = P(positive) - P(negative) in [-1, +1].
    """
    if not sentences:
        return []

    id2label = {k: v.lower() for k, v in model.config.id2label.items()}
    results = []

    with torch.no_grad():
        for i in range(0, len(sentences), batch_size):
            batch = sentences[i : i + batch_size]
            encoded = tokenizer(
                batch,
                padding=True,
                truncation=True,
                max_length=256,
                return_tensors="pt",
            ).to(device)

            logits = model(**encoded).logits
            probs = torch.softmax(logits, dim=-1).cpu().tolist()

            for sent, p in zip(batch, probs):
                score_map = {id2label[idx]: float(prob) for idx, prob in enumerate(p)}
                pos = score_map["positive"]
                neg = score_map["negative"]
                neu = score_map["neutral"]
                label = max(score_map, key=score_map.get)

                results.append(
                    {
                        "sentence": sent,
                        "fb_label": label,
                        "fb_pos": round(pos, 4),
                        "fb_neg": round(neg, 4),
                        "fb_neu": round(neu, 4),
                        "fb_polarity": round(pos - neg, 4),
                    }
                )

    return results


def analyse_processed_dir(processed_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Run BOTH Loughran-McDonald and FinBERT across all processed transcripts."""
    if not processed_dir.exists():
        raise FileNotFoundError(f"Processed directory not found: {processed_dir}")

    prep_files = sorted(processed_dir.glob("*_prepared.txt"))
    if not prep_files:
        raise FileNotFoundError(f"No *_prepared.txt files found in {processed_dir}")

    print(f"Loading {FINBERT_MODEL_NAME} ...")
    tokenizer, model, device = load_finbert()
    print(f"Running on device: {device}\n")

    summary_rows = []
    sentence_rows = []

    for prep_path in prep_files:
        quarter = prep_path.name.replace("_prepared.txt", "")
        qa_path = processed_dir / f"{quarter}_qa.txt"
        if not qa_path.exists():
            raise FileNotFoundError(f"Missing Q&A file for {quarter}: {qa_path}")

        for section_name, path in [("Prepared", prep_path), ("Q&A", qa_path)]:
            text = path.read_text()
            lm = score_lexicon(text)
            sentences = split_sentences(text)
            fb_results = score_finbert_sentences(sentences, tokenizer, model, device)

            # Attach sentence-level LM tag alongside FinBERT to spot disagreements
            for r in fb_results:
                s_lm = score_lexicon(r["sentence"])
                sentence_rows.append(
                    {
                        "quarter": quarter,
                        "section": section_name,
                        "lm_net_tone": s_lm["lm_net_tone"],
                        "lm_unc_pct": s_lm["lm_unc_pct"],
                        **r,
                    }
                )

            fb_df = pd.DataFrame(fb_results)
            summary_rows.append(
                {
                    "quarter": quarter,
                    "section": section_name,
                    "sentences": len(fb_df),
                    "fb_polarity_mean": round(fb_df["fb_polarity"].mean(), 4),
                    "fb_pos_share_pct": round((fb_df["fb_label"] == "positive").mean() * 100, 1),
                    "fb_neg_share_pct": round((fb_df["fb_label"] == "negative").mean() * 100, 1),
                    "fb_neu_share_pct": round((fb_df["fb_label"] == "neutral").mean() * 100, 1),
                    **lm,
                }
            )
            print(
                f"Done: {quarter} [{section_name:8s}] | "
                f"{len(fb_df):3d} sentences | "
                f"FinBERT polarity={summary_rows[-1]['fb_polarity_mean']:+.3f} | "
                f"LM net={lm['lm_net_tone']:+.3f}"
            )

    return pd.DataFrame(summary_rows), pd.DataFrame(sentence_rows)


if __name__ == "__main__":
    base = Path(__file__).resolve().parent.parent
    out_dir = base / "data" / "processed"
    summary_df, sentence_df = analyse_processed_dir(out_dir)

    summary_path = out_dir / "sentiment_summary.csv"
    sentence_path = out_dir / "sentence_scores.csv"
    summary_df.to_csv(summary_path, index=False)
    sentence_df.to_csv(sentence_path, index=False)

    print("\n=== Dual-Engine Summary ===")
    print(summary_df.to_string(index=False))
    print(f"\nSaved -> {summary_path}")
    print(f"Saved -> {sentence_path}")
