#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""实验三：基于 CRF 的命名实体识别（PER / LOC / ORG）。

在字级 BIO 标注上训练 CRF，按完整实体计算 P/R/F1，
并把错误区分为“边界错误 / 类别错误 / 漏识别 / 误识别”。

输出 ``output/exp3_metrics.json`` 与 ``output/exp3_errors.txt``。

用法::

    python exp3_ner.py
    python exp3_ner.py --train-limit 1500 --test-limit 300 --max-iter 50
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import time
from typing import Dict, List, Sequence, Tuple

import sklearn_crfsuite

import pfr_utils as U
from exp1_preprocess import load_jsonl
from exp2_cws_pos import CRF_PARAMS, MODELS, char_features, train_crf

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUT_DIR = os.path.join(BASE_DIR, "output")


def ner_features(chars: Sequence[str], i: int) -> Dict[str, object]:
    """字级 NER 特征：在分词特征基础上补充句子位置与构词信息。"""
    feats = char_features(chars, i, window=2)
    n = len(chars)
    feats["seg_pos"] = min(i, 3)                     # 句首位置，人名/机构名常出现在固定位置
    feats["dist_end"] = min(n - 1 - i, 3)
    # 姓氏提示：常见单姓集合，仅作弱特征，不引入外部词典
    feats["is_surname"] = 1.0 if chars[i] in "赵钱孙李周吴郑王冯陈褚卫蒋沈韩杨朱秦尤许何吕施张孔曹严华金魏陶姜" else 0.0
    return feats


def sent_to_ner_samples(sent: U.Sentence) -> Tuple[List[Dict[str, object]], List[str]]:
    """把一个句子转换成字级 BIO 样本。"""
    chars = sent.chars
    tags = U.bio_labels(sent)
    return [ner_features(chars, i) for i in range(len(chars))], tags


def error_analysis(gold: List[List[Tuple[str, str, int, int]]],
                   pred: List[List[Tuple[str, str, int, int]]],
                   limit: int = 15) -> Dict[str, object]:
    """把 NER 错误细分为边界错误、类别错误、漏识别与误识别。

    判定规则（以金标准实体为基准）：
    - 存在完全相同的 ``(实体文本, 类别)`` → 正确；
    - 存在跨度完全相同但类别不同 → 类别错误；
    - 存在字符区间有交集且类别相同的预测 → 边界错误；
    - 否则 → 漏识别。多出来的预测实体记为误识别。

    Args:
        gold: 金标准实体列表。
        pred: 预测实体列表。
        limit: 错误样例最大条数。

    Returns:
        含错误计数、样例与实体长度统计的字典。
    """
    counters = collections.Counter()
    examples: List[Dict[str, object]] = []
    gold_len_by_type = collections.defaultdict(collections.Counter)
    recog_len_by_type = collections.defaultdict(collections.Counter)

    for g_ents, p_ents in zip(gold, pred):
        # 按多重集配对，同一句内重复实体也能正确计数
        avail = collections.Counter((e[0], e[1]) for e in p_ents)
        for text, etype, start, end in g_ents:
            gold_len_by_type[etype][min(len(text), 8)] += 1
            if avail[(text, etype)] > 0:
                avail[(text, etype)] -= 1
                counters[f"{etype}_correct"] += 1
                recog_len_by_type[etype][min(len(text), 8)] += 1
                continue
            # 同类且区间相交 → 边界错误；跨度一致但类别不同 → 类别错误
            same_span = [e for e in p_ents if e[2] == start and e[3] == end]
            overlap_same_type = [e for e in p_ents if e[1] == etype and e[2] < end and start < e[3]]
            if overlap_same_type:
                counters[f"{etype}_boundary"] += 1
                kind = "边界错误"
            elif same_span:
                counters[f"{etype}_type_confusion"] += 1
                kind = "类别错误"
            else:
                counters[f"{etype}_miss"] += 1
                kind = "漏识别"
            if len(examples) < limit:
                examples.append({
                    "kind": kind,
                    "type": etype,
                    "gold": text,
                    "pred_candidates": [f"{e[1]}:{e[0]}" for e in p_ents if e[2] < end and start < e[3]],
                })
        for (text, etype), cnt in avail.items():
            if cnt > 0:
                counters[f"{etype}_spurious"] += cnt

    return {
        "counters": dict(counters),
        "examples": examples,
        "gold_entity_length_by_type": {k: dict(v) for k, v in gold_len_by_type.items()},
        "recognized_entity_length_by_type": {k: dict(v) for k, v in recog_len_by_type.items()},
    }


def main() -> None:
    """命令行入口。"""
    parser = argparse.ArgumentParser(description="实验三：CRF 命名实体识别")
    parser.add_argument("--train-limit", type=int, default=None)
    parser.add_argument("--test-limit", type=int, default=None)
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

    x_train, y_train = [], []
    for sent in train:
        feats, tags = sent_to_ner_samples(sent)
        x_train.append(feats)
        y_train.append(tags)

    x_test = [sent_to_ner_samples(sent)[0] for sent in test]
    y_test = [sent_to_ner_samples(sent)[1] for sent in test]

    model = train_crf(x_train, y_train, "NER")
    start = time.time()
    pred_tags = model.predict(x_test)
    print(f"[NER] 预测完成，耗时 {time.time() - start:.1f}s")

    gold_ents = []
    pred_ents = []
    illegal = 0
    for sent, tags in zip(test, pred_tags):
        chars = sent.chars
        gold_ents.append(U.decode_bio(chars, U.bio_labels(sent)))
        pred_ents.append(U.decode_bio(chars, tags))
        # BIO 合法性：I-X 必须紧跟在 B-X 或 I-X 之后
        prev = "O"
        bad = False
        for tag in tags:
            if tag.startswith("I-") and prev[2:] != tag[2:]:
                bad = True
                break
            prev = tag
        if bad:
            illegal += 1

    metrics = U.evaluate_ner(gold_ents, pred_ents)
    err = error_analysis(gold_ents, pred_ents)

    overall = metrics["overall"]
    print(f"[NER] P={overall['precision']:.4f} R={overall['recall']:.4f} F1={overall['f1']:.4f}")
    for t, v in metrics["per_type"].items():
        print(f"  {t}: P={v['precision']:.4f} R={v['recall']:.4f} F1={v['f1']:.4f} (gold={v['gold']})")

    results: Dict[str, object] = {
        "config": dict(CRF_PARAMS),
        "train_sentences": len(train),
        "test_sentences": len(test),
        "overall": {
            "precision": round(overall["precision"], 4),
            "recall": round(overall["recall"], 4),
            "f1": round(overall["f1"], 4),
            "tp": overall["tp"],
            "fp": overall["fp"],
            "fn": overall["fn"],
        },
        "per_type": {
            t: {k: (round(v[k], 4) if isinstance(v[k], float) else v[k]) for k in
                ("precision", "recall", "f1", "tp", "fp", "fn", "gold")}
            for t, v in metrics["per_type"].items()
        },
        "illegal_label_sentences": illegal,
        "error_analysis": err,
        "predicted_entity_count": sum(len(x) for x in pred_ents),
        "gold_entity_count": sum(len(x) for x in gold_ents),
    }

    with open(os.path.join(OUT_DIR, "exp3_metrics.json"), "w", encoding="utf-8") as fout:
        json.dump(results, fout, ensure_ascii=False, indent=2)

    with open(os.path.join(OUT_DIR, "exp3_errors.txt"), "w", encoding="utf-8") as fout:
        fout.write("NER 错误样例\n" + "=" * 60 + "\n")
        for idx, item in enumerate(err["examples"], 1):
            fout.write(f"{idx}. [{item['kind']}] 类别={item['type']} 金标准={item['gold']} "
                       f"预测={item['pred_candidates']}\n")
        fout.write("\n错误计数\n" + "=" * 60 + "\n")
        for k, v in sorted(err["counters"].items()):
            fout.write(f"  {k}: {v}\n")

    print("已写出 output/exp3_metrics.json 与 output/exp3_errors.txt")
    for path in MODELS:
        try:
            os.remove(path)
        except OSError:
            pass


if __name__ == "__main__":
    main()
