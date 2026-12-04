#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""实验二：基于 CRF 的中文分词与词性标注。

分词：字级 BMES 标注 + CRF；词性：词级标注 + CRF。
输出 ``output/exp2_metrics.json`` 与 ``output/exp2_errors.txt``。

用法::

    python exp2_cws_pos.py                    # 全量训练
    python exp2_cws_pos.py --train-limit 2000 # 只取前 2000 句，快速验证
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import time
from typing import Dict, List, Sequence, Tuple

import sklearn_crfsuite
from sklearn_crfsuite import metrics as crf_metrics

import pfr_utils as U
from exp1_preprocess import load_jsonl

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUT_DIR = os.path.join(BASE_DIR, "output")

CRF_PARAMS = {
    "algorithm": "lbfgs",
    "c1": 0.1,              # L1 正则，抑制稀疏特征
    "c2": 0.1,              # L2 正则
    "max_iterations": 100,
    "all_possible_transitions": True,
}

MODELS: List[str] = []  # 记录已生成的模型文件，结束时统一清理


# ---------------------------------------------------------------- 特征工程
def char_type(ch: str) -> str:
    """返回字符的粗粒度类型，帮助模型区分数字、字母、标点与汉字。"""
    if ch.isdigit():
        return "DIGIT"
    if ch.isalpha() and not ("\u4e00" <= ch <= "\u9fff"):
        return "ALPHA"
    if "\u4e00" <= ch <= "\u9fff":
        return "HAN"
    if ch.isspace():
        return "SPACE"
    return "PUNCT"


def char_features(chars: Sequence[str], i: int, window: int = 2) -> Dict[str, object]:
    """抽取第 i 个字的 CRF 特征。

    Args:
        chars: 句子字序列。
        i: 当前字下标。
        window: 上下文窗口半径，1 表示只看前后各一个字。

    Returns:
        特征字典。
    """
    n = len(chars)
    c0 = chars[i]
    feats: Dict[str, object] = {
        "bias": 1.0,
        "c0": c0,
        "type0": char_type(c0),
    }
    # 左右各一个字：词边界最主要的证据来源
    feats["c-1"] = chars[i - 1] if i > 0 else "_BOS_"
    feats["c1"] = chars[i + 1] if i + 1 < n else "_EOS_"
    # 相邻二元组：捕捉“的/了”等高频搭配
    feats["c-1c0"] = (chars[i - 1] if i > 0 else "_BOS_") + c0
    feats["c0c1"] = c0 + (chars[i + 1] if i + 1 < n else "_EOS_")
    if window >= 2:
        feats["c-2"] = chars[i - 2] if i > 1 else "_BOS2_"
        feats["c2"] = chars[i + 2] if i + 2 < n else "_EOS2_"
        feats["type-1"] = char_type(chars[i - 1]) if i > 0 else "_BOS_"
        feats["type1"] = char_type(chars[i + 1]) if i + 1 < n else "_EOS_"
        feats["repeat"] = 1.0 if i > 0 and chars[i - 1] == c0 else 0.0
        feats["c-2c-1"] = (chars[i - 2] if i > 1 else "_BOS2_") + \
                          (chars[i - 1] if i > 0 else "_BOS_")
        feats["c1c2"] = (chars[i + 1] if i + 1 < n else "_EOS_") + \
                        (chars[i + 2] if i + 2 < n else "_EOS2_")
    return feats


def sent_to_char_samples(sent: U.Sentence, window: int = 2) -> Tuple[List[Dict[str, object]], List[str]]:
    """把一个句子转换成 CRF 的字级样本（特征序列 + BMES 标签序列）。"""
    chars = sent.chars
    tags = U.bmes_labels(sent.words)
    feats = [char_features(chars, i, window) for i in range(len(chars))]
    return feats, tags


def word_features(words: Sequence[str], i: int) -> Dict[str, object]:
    """抽取第 i 个词用于词性标注的 CRF 特征。"""
    n = len(words)
    w0 = words[i]
    feats: Dict[str, object] = {
        "bias": 1.0,
        "w0": w0,
        "w-1": words[i - 1] if i > 0 else "_BOS_",
        "w1": words[i + 1] if i + 1 < n else "_EOS_",
        "w-2": words[i - 2] if i > 1 else "_BOS2_",
        "w2": words[i + 2] if i + 2 < n else "_EOS2_",
        "w-1w0": (words[i - 1] if i > 0 else "_BOS_") + "|" + w0,
        "w0w1": w0 + "|" + (words[i + 1] if i + 1 < n else "_EOS_"),
        "len": min(len(w0), 5),
        "pre1": w0[:1],
        "pre2": w0[:2],
        "suf1": w0[-1:],
        "suf2": w0[-2:],
        "all_digit": 1.0 if w0.isdigit() else 0.0,
        "has_digit": 1.0 if any(ch.isdigit() for ch in w0) else 0.0,
    }
    # 中文前后缀：对“性/化/者”这类派生词性判断很有用
    if len(w0) >= 3:
        feats["pre3"] = w0[:3]
        feats["suf3"] = w0[-3:]
    return feats


def sent_to_word_samples(sent: U.Sentence) -> Tuple[List[Dict[str, object]], List[str]]:
    """把一个句子转换成 CRF 的词级样本。"""
    words = list(sent.words)
    feats = [word_features(words, i) for i in range(len(words))]
    return feats, list(sent.pos)


# ---------------------------------------------------------------- 训练与评价
def train_crf(x_train: List[List[Dict[str, object]]], y_train: List[List[str]], tag: str) -> sklearn_crfsuite.CRF:
    """训练 CRF 模型并打印耗时。

    模型文件写到纯 ASCII 目录：python-crfsuite 的 C 层无法打开含中文的路径，
    详见 :func:`pfr_utils.ascii_model_dir` 的说明。
    """
    model_path = os.path.join(U.ascii_model_dir(), f"{tag}_{int(time.time() * 1000)}.crfsuite")
    MODELS.append(model_path)
    crf = sklearn_crfsuite.CRF(model_filename=model_path, **CRF_PARAMS)
    start = time.time()
    crf.fit(x_train, y_train)
    print(f"[{tag}] 训练完成，耗时 {time.time() - start:.1f}s")
    return crf


def segmentation_f1(gold: List[List[str]], pred: List[List[str]]) -> Dict[str, float]:
    """包装分词评价，便于统一打印。"""
    return U.evaluate_segmentation(gold, pred)


def pos_metrics(gold: List[List[str]], pred: List[List[str]]) -> Dict[str, object]:
    """计算词性标注整体准确率与各词性 F1。"""
    total = correct = 0
    per_tag = collections.defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0})
    confusion: collections.Counter = collections.Counter()
    for g_seq, p_seq in zip(gold, pred):
        for g, p in zip(g_seq, p_seq):
            total += 1
            if g == p:
                correct += 1
                per_tag[g]["tp"] += 1
            else:
                per_tag[g]["fn"] += 1
                per_tag[p]["fp"] += 1
                confusion[(g, p)] += 1
    per_tag_out: Dict[str, Dict[str, float]] = {}
    for tag, c in per_tag.items():
        prec = c["tp"] / (c["tp"] + c["fp"]) if c["tp"] + c["fp"] else 0.0
        rec = c["tp"] / (c["tp"] + c["fn"]) if c["tp"] + c["fn"] else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        per_tag_out[tag] = {"precision": round(prec, 4), "recall": round(rec, 4),
                            "f1": round(f1, 4), "support": c["tp"] + c["fn"]}
    return {
        "accuracy": correct / total if total else 0.0,
        "total_tokens": total,
        "correct": correct,
        "per_tag": per_tag_out,
        "top_confusions": [{"gold": g, "pred": p, "count": c} for (g, p), c in confusion.most_common(10)],
    }


def collect_seg_errors(gold_sents: List[U.Sentence], pred_words: List[List[str]], limit: int = 12) -> List[Dict[str, object]]:
    """挑出分词完全错误/边界错误的句子，供错误分析使用。"""
    examples: List[Dict[str, object]] = []
    for sent, p_words in zip(gold_sents, pred_words):
        if list(sent.words) == list(p_words):
            continue
        hits = U.alignment_hits(sent.words, p_words)
        wrong_gold = len(sent.words) - len(hits)
        examples.append({
            "text": "".join(sent.words)[:120],
            "gold": "/".join(sent.words)[:200],
            "pred": "/".join(p_words)[:200],
            "wrong_gold_words": wrong_gold,
        })
        if len(examples) >= limit:
            break
    return examples


def main() -> None:
    """命令行入口。"""
    parser = argparse.ArgumentParser(description="实验二：CRF 分词与词性标注")
    parser.add_argument("--train-limit", type=int, default=None, help="训练集只取前 N 句")
    parser.add_argument("--test-limit", type=int, default=None, help="测试集只取前 N 句")
    parser.add_argument("--max-iter", type=int, default=CRF_PARAMS["max_iterations"])
    args = parser.parse_args()

    CRF_PARAMS["max_iterations"] = args.max_iter

    os.makedirs(OUT_DIR, exist_ok=True)
    train = load_jsonl(os.path.join(DATA_DIR, "train.jsonl"))
    test = load_jsonl(os.path.join(DATA_DIR, "test.jsonl"))
    if args.train_limit:
        train = train[: args.train_limit]
    if args.test_limit:
        test = test[: args.test_limit]
    print(f"训练集 {len(train)} 句，测试集 {len(test)} 句")

    results: Dict[str, object] = {
        "config": dict(CRF_PARAMS),
        "train_sentences": len(train),
        "test_sentences": len(test),
    }

    # ---------- 1. 分词：字级 BMES ----------
    x_train, y_train = [], []
    for sent in train:
        feats, tags = sent_to_char_samples(sent, window=2)
        x_train.append(feats)
        y_train.append(tags)
    x_test, y_test = [], []
    for sent in test:
        feats, tags = sent_to_char_samples(sent, window=2)
        x_test.append(feats)
        y_test.append(tags)

    cws_model = train_crf(x_train, y_train, "CWS")
    start = time.time()
    pred_tags = cws_model.predict(x_test)
    print(f"[CWS] 预测完成，耗时 {time.time() - start:.1f}s")

    pred_words = [U.decode_bmes(sent.chars, tags) for sent, tags in zip(test, pred_tags)]
    gold_words = [list(sent.words) for sent in test]
    seg = segmentation_f1(gold_words, pred_words)
    print(f"[CWS] P={seg['precision']:.4f} R={seg['recall']:.4f} F1={seg['f1']:.4f}")
    results["segmentation_extended"] = {
        "precision": round(seg["precision"], 4),
        "recall": round(seg["recall"], 4),
        "f1": round(seg["f1"], 4),
        "gold_words": seg["gold_words"],
        "pred_words": seg["pred_words"],
        "matched": seg["matched"],
        "illegal_label_sentences": sum(1 for t in pred_tags if not U.bmes_legal(t)),
    }

    # 标签序列合法性：统计出现非法转移（B 后接 M 之外的乱序）的句子比例
    results["segmentation_extended"]["gold_label_seq_accuracy"] = round(
        crf_metrics.flat_accuracy_score(y_test, pred_tags), 4)

    results["segmentation_errors"] = collect_seg_errors(test, pred_words, limit=12)

    # ---------- 2. 分词消融：只用 ±1 窗口 ----------
    ab_start = time.time()
    x_train_b, y_train_b = [], []
    for sent in train:
        feats, tags = sent_to_char_samples(sent, window=1)
        x_train_b.append(feats)
        y_train_b.append(tags)
    x_test_b = [sent_to_char_samples(sent, window=1)[0] for sent in test]
    cws_base = train_crf(x_train_b, y_train_b, "CWS-base")
    pred_b = cws_base.predict(x_test_b)
    pred_words_b = [U.decode_bmes(sent.chars, tags) for sent, tags in zip(test, pred_b)]
    seg_b = U.evaluate_segmentation(gold_words, pred_words_b)
    print(f"[CWS-base] P={seg_b['precision']:.4f} R={seg_b['recall']:.4f} F1={seg_b['f1']:.4f}")
    results["segmentation_base"] = {
        "feature_set": "c-1/c0/c1 + bias",
        "precision": round(seg_b["precision"], 4),
        "recall": round(seg_b["recall"], 4),
        "f1": round(seg_b["f1"], 4),
        "train_seconds": round(time.time() - ab_start, 1),
    }

    # ---------- 3. jieba 对比（可选基线） ----------
    try:
        import jieba
        jieba.setLogLevel(20)
        start = time.time()
        jieba_pred = [list(jieba.cut("".join(sent.words), HMM=True)) for sent in test]
        seg_j = U.evaluate_segmentation(gold_words, jieba_pred)
        print(f"[jieba] P={seg_j['precision']:.4f} R={seg_j['recall']:.4f} F1={seg_j['f1']:.4f}")
        results["segmentation_jieba"] = {
            "precision": round(seg_j["precision"], 4),
            "recall": round(seg_j["recall"], 4),
            "f1": round(seg_j["f1"], 4),
            "seconds": round(time.time() - start, 1),
        }
    except Exception as exc:  # noqa: BLE001 - 对比实验失败不应中断主流程
        print(f"[jieba] 跳过：{exc}")

    # ---------- 4. 词性标注：词级 ----------
    px_train, py_train = [], []
    for sent in train:
        feats, tags = sent_to_word_samples(sent)
        px_train.append(feats)
        py_train.append(tags)
    px_test, py_test = [], []
    for sent in test:
        feats, tags = sent_to_word_samples(sent)
        px_test.append(feats)
        py_test.append(tags)

    pos_model = train_crf(px_train, py_train, "POS")
    pred_pos = pos_model.predict(px_test)
    pos_res = pos_metrics([list(s.pos) for s in test], pred_pos)
    print(f"[POS] accuracy={pos_res['accuracy']:.4f}")
    results["pos"] = {
        "accuracy": round(pos_res["accuracy"], 4),
        "total_tokens": pos_res["total_tokens"],
        "correct": pos_res["correct"],
        "top_confusions": pos_res["top_confusions"],
        "per_tag": {k: v for k, v in sorted(pos_res["per_tag"].items(), key=lambda kv: -kv[1]["support"])[:20]},
    }

    with open(os.path.join(OUT_DIR, "exp2_metrics.json"), "w", encoding="utf-8") as fout:
        json.dump(results, fout, ensure_ascii=False, indent=2)

    with open(os.path.join(OUT_DIR, "exp2_errors.txt"), "w", encoding="utf-8") as fout:
        fout.write("分词错误样例（金标准 / 预测）\n" + "=" * 60 + "\n")
        for idx, item in enumerate(results["segmentation_errors"], 1):
            fout.write(f"{idx}. {item['text']}\n   金: {item['gold']}\n   预: {item['pred']}\n")
        fout.write("\n词性混淆 Top10（金 -> 预）\n" + "=" * 60 + "\n")
        for item in pos_res["top_confusions"]:
            fout.write(f"  {item['gold']} -> {item['pred']}  : {item['count']}\n")

    print("已写出 output/exp2_metrics.json 与 output/exp2_errors.txt")
    for path in MODELS:
        try:
            os.remove(path)
        except OSError:
            pass


if __name__ == "__main__":
    main()
