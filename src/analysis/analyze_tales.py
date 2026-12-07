"""Corpus statistics and readability-feature analysis of the cleaned tales.

Usage:
    python src/analysis/analyze_tales.py

Reads  data/processed/tales.jsonl
Writes results/features.csv                 readability features per text
       results/tables/corpus_stats.md       texts / words / sentences per source
       results/tables/split_counts.md       texts per label and split
       results/tables/feature_by_label.md   mean (sd) of each feature per label
       results/figures/text_length.png      text length per source
       results/figures/features_by_label.png  feature distributions per label
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from readability.features import FEATURES, extract_features  # noqa: E402

RESULTS = ROOT / "results"
LABEL_ORDER = ["folk", "children", "adult"]
COLORS = {"folk": "#2a78d6", "children": "#eb6834", "adult": "#1baf7a"}  # fixed categorical order
FEATURE_NAMES = {
    "avg_sentence_len": "Words per sentence",
    "avg_word_syll": "Syllables per word",
    "avg_word_chars": "Letters per word",
    "long_word_share": "Share of 4+ syllable words",
    "lix": "LIX",
}

plt.rcParams.update({
    "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#9a9a95", "axes.labelcolor": "#333", "xtick.color": "#555", "ytick.color": "#555",
    "axes.grid": True, "grid.color": "#e6e5e0", "grid.linewidth": 0.6, "axes.axisbelow": True,
})


def load() -> pd.DataFrame:
    df = pd.read_json(ROOT / "data" / "processed" / "tales.jsonl", lines=True)
    feats = pd.DataFrame([extract_features(t) for t in df["text"]])
    df = pd.concat([df.drop(columns=["text", "n_words"]), feats], axis=1)
    df["label"] = pd.Categorical(df["label"], LABEL_ORDER, ordered=True)
    return df


def tables(df: pd.DataFrame):
    out = RESULTS / "tables"
    out.mkdir(parents=True, exist_ok=True)

    stats = (df.groupby(["source", "label"], observed=True)
               .agg(texts=("id", "count"), words=("n_words", "sum"), median_words=("n_words", "median"),
                    sentences=("n_sentences", "sum"))
               .reset_index().sort_values("label"))
    total = pd.DataFrame([{"source": "**total**", "label": "", "texts": stats.texts.sum(), "words": stats.words.sum(),
                           "median_words": df.n_words.median(), "sentences": stats.sentences.sum()}])
    stats = pd.concat([stats, total]).astype({"median_words": int})
    (out / "corpus_stats.md").write_text(stats.to_markdown(index=False) + "\n", encoding="utf-8")

    splits = pd.crosstab(df["label"], df["split"], margins=True, margins_name="total")[["train", "val", "test", "total"]]
    (out / "split_counts.md").write_text(splits.to_markdown() + "\n", encoding="utf-8")

    g = df.groupby("label", observed=True)[FEATURES]
    feat = g.mean().round(2).astype(str) + " (" + g.std().round(2).astype(str) + ")"
    feat.columns = [FEATURE_NAMES[c] for c in feat.columns]
    (out / "feature_by_label.md").write_text(
        "Mean (standard deviation) per text.\n\n" + feat.T.to_markdown() + "\n", encoding="utf-8")
    return stats, splits, feat


def fig_lengths(df: pd.DataFrame):
    order = df.sort_values("label")[["source", "label"]].drop_duplicates()
    fig, ax = plt.subplots(figsize=(7, 3.2))
    for i, (src, label) in enumerate(order.itertuples(index=False)):
        vals = df.loc[df.source == src, "n_words"]
        jitter = (pd.Series(range(len(vals))) % 7 - 3) * 0.04
        ax.scatter(vals, i + jitter.values, s=16, color=COLORS[label], alpha=0.75, linewidths=0)
        ax.plot([vals.median()] * 2, [i - 0.3, i + 0.3], color="#333", lw=2)
    ax.set_yticks(range(len(order)), [f"{s}\n({l})" for s, l in order.itertuples(index=False)])
    ax.set_xscale("log")
    ax.set_xlabel("Words per text (log scale); black bar = median")
    ax.grid(axis="y", visible=False)
    ax.set_title("Text length by source", loc="left", fontsize=11)
    fig.tight_layout()
    fig.savefig(RESULTS / "figures" / "text_length.png", dpi=200)
    plt.close(fig)


def fig_features(df: pd.DataFrame):
    feats = ["avg_sentence_len", "avg_word_syll", "long_word_share", "lix"]
    fig, axes = plt.subplots(1, len(feats), figsize=(10, 3.2))
    labels = [l for l in LABEL_ORDER if (df.label == l).any()]
    for ax, f in zip(axes, feats):
        data = [df.loc[df.label == l, f] for l in labels]
        bp = ax.boxplot(data, widths=0.55, patch_artist=True, showfliers=False,
                        medianprops={"color": "#222", "lw": 1.5}, whiskerprops={"color": "#777"},
                        capprops={"color": "#777"}, boxprops={"lw": 0})
        for patch, l in zip(bp["boxes"], labels):
            patch.set_facecolor(COLORS[l]); patch.set_alpha(0.35)
        for i, (vals, l) in enumerate(zip(data, labels), start=1):
            x = i + ((pd.Series(range(len(vals))) % 9 - 4) * 0.035).values
            ax.scatter(x, vals, s=9, color=COLORS[l], alpha=0.8, linewidths=0, zorder=3)
        ax.set_xticks(range(1, len(labels) + 1), labels)
        ax.set_title(FEATURE_NAMES[f], fontsize=10, loc="left")
        ax.grid(axis="x", visible=False)
    fig.suptitle("Readability features by label (one dot per text)", x=0.01, ha="left", fontsize=11)
    fig.tight_layout()
    fig.savefig(RESULTS / "figures" / "features_by_label.png", dpi=200)
    plt.close(fig)


def main():
    (RESULTS / "figures").mkdir(parents=True, exist_ok=True)
    df = load()
    df.to_csv(RESULTS / "features.csv", index=False)
    stats, splits, feat = tables(df)
    fig_lengths(df)
    fig_features(df)
    print(stats.to_string(index=False), "\n")
    print(splits, "\n")
    print(feat.T)


if __name__ == "__main__":
    main()
