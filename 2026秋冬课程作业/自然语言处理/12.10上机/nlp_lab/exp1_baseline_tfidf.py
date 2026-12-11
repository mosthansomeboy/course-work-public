"""实验一基线：TF-IDF + 逻辑回归（与 BERT 微调使用同一份数据切分和测试集）。

用法：
    python exp1_baseline_tfidf.py

产出：
    outputs/exp1_baseline_metrics.json
"""
from __future__ import annotations

import json
import pathlib

import jieba
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression

ROOT = pathlib.Path(__file__).parent
DATA = ROOT / "data"
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

LABEL_NAMES = ["负面", "正面"]


def cut(text: str) -> str:
    """结巴分词后用空格拼接；TfidfVectorizer 的默认 token_pattern 依赖空白分词。"""
    return " ".join(jieba.cut(text))


def main() -> None:
    train = pd.read_csv(DATA / "sentiment_train.csv")
    test = pd.read_csv(DATA / "sentiment_test.csv")

    print("jieba 分词中……")
    train["cut"] = train["text"].map(cut)
    test["cut"] = test["text"].map(cut)

    # 结巴分词后的词级 1-2gram：保留词序搭配信息，max_features 限幅控制内存
    pipe = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_features=500_000, sublinear_tf=True)),
        ("clf", LogisticRegression(max_iter=1000, C=5.0, solver="liblinear")),
    ])
    pipe.fit(train["cut"], train["label"])
    pred = pipe.predict(test["cut"])
    gold = test["label"].to_numpy()

    metrics = {
        "model": "TF-IDF(word 1-2gram) + LogisticRegression(C=5.0)",
        "train_size": len(train), "test_size": len(test),
        "n_features": int(len(pipe.named_steps["tfidf"].vocabulary_)),
        "test_acc": accuracy_score(gold, pred),
        "test_f1_macro": f1_score(gold, pred, average="macro"),
        "test_f1_weighted": f1_score(gold, pred, average="weighted"),
        "confusion_matrix": confusion_matrix(gold, pred).tolist(),
        "classification_report": classification_report(gold, pred, target_names=LABEL_NAMES, digits=4),
    }
    (OUT / "exp1_baseline_metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    print(metrics["classification_report"])


if __name__ == "__main__":
    main()
