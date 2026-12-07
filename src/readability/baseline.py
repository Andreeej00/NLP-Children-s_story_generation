"""Readability baseline: can simple readability features tell child-directed texts from adult texts?

This is a first sanity check for the main RQ, run on the Wikisource tales. The age-group
predictor (3-5 / 6-8 / 9-11) needs the team's own rated stories and comes later.

Task:    child-directed (folk + children) vs adult
Models:  majority class | logistic regression on LIX only | logistic regression on all features
Eval:    test split (accuracy, macro-F1) + 5-fold stratified CV on train+val (mean ± sd)

Usage:
    python src/analysis/analyze_tales.py     # writes results/features.csv first
    python src/readability/baseline.py
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from readability.features import FEATURES  # noqa: E402

SEED = 42


def models() -> dict:
    lr = lambda: make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=1000))
    return {
        "Majority class": (DummyClassifier(strategy="most_frequent"), FEATURES),
        "LogReg: LIX only": (lr(), ["lix"]),
        "LogReg: all features": (lr(), FEATURES),
    }


def main():
    df = pd.read_csv(ROOT / "results" / "features.csv")
    df["y"] = np.where(df["label"] == "adult", "adult", "child")
    dev, test = df[df.split != "test"], df[df.split == "test"]
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)

    rows, fitted, preds = [], {}, {}
    for name, (model, cols) in models().items():
        scores = cross_validate(model, dev[cols], dev.y, cv=cv, scoring=["accuracy", "f1_macro"])
        model.fit(dev[cols], dev.y)
        pred = model.predict(test[cols])
        fitted[name], preds[name] = model, pred
        rows.append({
            "Model": name,
            "CV accuracy": f"{scores['test_accuracy'].mean():.2f} ± {scores['test_accuracy'].std():.2f}",
            "CV macro-F1": f"{scores['test_f1_macro'].mean():.2f} ± {scores['test_f1_macro'].std():.2f}",
            "Test accuracy": f"{accuracy_score(test.y, pred):.2f}",
            "Test macro-F1": f"{f1_score(test.y, pred, average='macro'):.2f}",
        })

    table = pd.DataFrame(rows)
    best = fitted["LogReg: all features"][-1]
    coefs = pd.Series(best.coef_[0], index=FEATURES).sort_values()
    # accuracy per source shows whether errors concentrate in one author/collection
    per_source = (test.assign(correct=preds["LogReg: all features"] == test.y)
                      .groupby("source").correct.agg(["count", "mean"])
                      .rename(columns={"count": "test texts", "mean": "accuracy"}).round(2))
    md = [
        "# Readability baseline: child-directed vs adult texts",
        "",
        f"Train+val: {len(dev)} texts ({(dev.y == 'child').sum()} child, {(dev.y == 'adult').sum()} adult) - "
        f"test: {len(test)} texts ({(test.y == 'child').sum()} child, {(test.y == 'adult').sum()} adult).",
        "",
        table.to_markdown(index=False),
        "",
        "Test accuracy of 'LogReg: all features' per source:",
        "",
        per_source.to_markdown(),
        "",
        f"Logistic-regression coefficients (standardised features; positive = more '{best.classes_[1]}'). "
        "The features are strongly correlated, so read the signs with care; "
        "`feature_by_label.md` shows the per-feature differences.",
        "",
        coefs.round(2).to_frame("coef").to_markdown(),
        "",
    ]
    out = ROOT / "results" / "tables" / "baseline.md"
    out.write_text("\n".join(md), encoding="utf-8")
    print(table.to_string(index=False), "\n")
    print(per_source, "\n")
    print(coefs.round(2), "\n")
    print(classification_report(test.y, preds["LogReg: all features"], zero_division=0))
    print(f"written to {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
