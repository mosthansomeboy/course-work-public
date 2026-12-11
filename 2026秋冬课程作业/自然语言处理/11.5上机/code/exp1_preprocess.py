#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""实验一：人民日报语料预处理。

完成句子切分、词与词性抽取、词表与标签集统计、BMES/BIO 转换与训练/测试划分，
统计结果写入 ``output/exp1_stats.json`` 与 ``output/exp1_summary.txt``，
划分后的数据写入 ``data/train.jsonl`` 与 ``data/test.jsonl``。

用法::

    python exp1_preprocess.py
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import random
from typing import Dict, List, Tuple

import pfr_utils as U

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_CORPUS = os.path.join(BASE_DIR, "data", "pfr_raw", "199801", "199801.txt")
DATA_DIR = os.path.join(BASE_DIR, "data")
OUT_DIR = os.path.join(BASE_DIR, "output")

# 常见的异常字符：控制字符、零宽字符、全角空格等
ABNORMAL_CHARS = {
    "\u3000": "全角空格",
    "\ufeff": "BOM",
    "\u200b": "零宽空格",
    "\ufffd": "替换符",
    "\u00a0": "不断行空格",
}


def build_stats(corpus: List[U.Sentence], stat: U.ParseStat, seed: int, ratio: float,
                limit: int | None) -> Tuple[Dict[str, object], List[U.Sentence], List[U.Sentence]]:
    """统计语料规模、词表、词性分布、标签分布，并按比例划分数据集。

    Args:
        corpus: 解析后的句子列表。
        stat: 解析统计对象。
        seed: 随机种子，保证划分可复现。
        ratio: 训练集占比。
        limit: 若不为 None，只使用前 limit 个句子（用于快速调试）。

    Returns:
        ``(统计字典, 训练集, 测试集)``。
    """
    if limit:
        corpus = corpus[:limit]

    word_counter: collections.Counter = collections.Counter()
    pos_counter: collections.Counter = collections.Counter()
    bmes_counter: collections.Counter = collections.Counter()
    bio_counter: collections.Counter = collections.Counter()
    ent_counter: collections.Counter = collections.Counter()
    ent_len_counter: collections.Counter = collections.Counter()
    char_counter: collections.Counter = collections.Counter()

    char_total = 0
    max_sent_words = 0
    max_sent_text = ""
    bmes_roundtrip_ok = 0
    length_mismatch = 0
    abnormal_hit: Dict[str, int] = collections.Counter()

    for sent in corpus:
        word_counter.update(sent.words)
        pos_counter.update(sent.pos)
        chars = sent.chars
        char_total += len(chars)
        char_counter.update(chars)
        if len(sent.words) > max_sent_words:
            max_sent_words = len(sent.words)
            max_sent_text = "".join(sent.words)

        bmes = U.bmes_labels(sent.words)
        bio = U.bio_labels(sent)
        if not (len(chars) == len(bmes) == len(bio)):  # 字序列与标签序列必须等长
            length_mismatch += 1
        bmes_counter.update(bmes)
        bio_counter.update(bio)

        if U.decode_bmes(chars, bmes) == list(sent.words):
            bmes_roundtrip_ok += 1

        for text, etype, _, _ in U.decode_bio(chars, bio):
            ent_counter[etype] += 1
            ent_len_counter[min(len(text), 6)] += 1

        for ch in chars:
            if ch in ABNORMAL_CHARS:
                abnormal_hit[ABNORMAL_CHARS[ch]] += 1

    rng = random.Random(seed)
    indices = list(range(len(corpus)))
    rng.shuffle(indices)
    cut = int(len(indices) * ratio)
    train_idx = sorted(indices[:cut])
    test_idx = sorted(indices[cut:])
    train = [corpus[i] for i in train_idx]
    test = [corpus[i] for i in test_idx]

    train_vocab = {w for s in train for w in s.words}
    test_tokens = [w for s in test for w in s.words]
    oov_tokens = sum(1 for w in test_tokens if w not in train_vocab)

    stats: Dict[str, object] = {
        "corpus_file": os.path.basename(DEFAULT_CORPUS),
        "parse": stat.as_dict(),
        "scale": {
            "sentences": len(corpus),
            "tokens": sum(len(s.words) for s in corpus),
            "chars": char_total,
            "avg_words_per_sentence": round(sum(len(s.words) for s in corpus) / len(corpus), 2),
            "avg_chars_per_word": round(char_total / sum(len(s.words) for s in corpus), 3),
            "max_words_per_sentence": max_sent_words,
            "max_sentence_head": max_sent_text[:80],
        },
        "vocab": {
            "word_types": len(word_counter),
            "char_types": len(char_counter),
            "pos_tags": len(pos_counter),
            "hapax_words": sum(1 for _, c in word_counter.items() if c == 1),
        },
        "pos_distribution": pos_counter.most_common(30),
        "bmes_distribution": dict(bmes_counter),
        "bio_distribution": dict(bio_counter),
        "entity_count": dict(ent_counter),
        "entity_length_distribution": {
            ("6+" if k == 6 else str(k)): v for k, v in sorted(ent_len_counter.items())
        },
        "top_words": [[w, c] for w, c in word_counter.most_common(30)],
        "check": {
            "bmes_roundtrip_ok_sentences": bmes_roundtrip_ok,
            "length_mismatch_sentences": length_mismatch,
            "abnormal_char_hits": dict(abnormal_hit),
        },
        "split": {
            "seed": seed,
            "ratio": ratio,
            "train_sentences": len(train),
            "test_sentences": len(test),
            "train_tokens": sum(len(s.words) for s in train),
            "test_tokens": sum(len(s.words) for s in test),
            "test_oov_token_rate": round(oov_tokens / len(test_tokens), 4) if test_tokens else 0.0,
            "test_oov_types": sum(1 for w in set(test_tokens) if w not in train_vocab),
        },
    }
    return stats, train, test


def dump_jsonl(path: str, sents: List[U.Sentence]) -> None:
    """把句子列表写成 JSONL，供后续实验直接复用（避免重复解析）。"""
    with open(path, "w", encoding="utf-8") as fout:
        for sent in sents:
            fout.write(json.dumps(
                {"words": sent.words, "pos": sent.pos, "ents": sent.ents},
                ensure_ascii=False,
            ) + "\n")


def load_jsonl(path: str) -> List[U.Sentence]:
    """读取 JSONL 形式的句子列表。"""
    sents: List[U.Sentence] = []
    with open(path, "r", encoding="utf-8") as fin:
        for line in fin:
            obj = json.loads(line)
            sents.append(U.Sentence(obj["words"], obj["pos"], obj["ents"]))
    return sents


def write_summary(path: str, stats: Dict[str, object]) -> None:
    """把关键统计写成便于粘贴进实验报告的纯文本摘要。"""
    scale = stats["scale"]
    vocab = stats["vocab"]
    split = stats["split"]
    check = stats["check"]
    parse = stats["parse"]
    lines = [
        "实验一 语料预处理关键统计",
        "=" * 46,
        f"句子数            : {scale['sentences']}",
        f"词次（token）      : {scale['tokens']}",
        f"字数              : {scale['chars']}",
        f"平均每句词数      : {scale['avg_words_per_sentence']}",
        f"平均词长（字）    : {scale['avg_chars_per_word']}",
        f"最长句词数        : {scale['max_words_per_sentence']}",
        f"词表大小（类型）  : {vocab['word_types']}",
        f"字表大小（类型）  : {vocab['char_types']}",
        f"词性标记数        : {vocab['pos_tags']}",
        f"仅出现一次的词    : {vocab['hapax_words']}",
        "",
        "数据清洗：",
        f"- 跳过空行        : {parse['empty_lines']}",
        f"- 丢弃句编号      : {parse['dropped_sent_id']}",
        f"- 无斜杠 token    : {parse['no_slash_tokens']}",
        f"- 空词形          : {parse['empty_word_tokens']}",
        f"- 空词性          : {parse['empty_pos_tokens']}",
        f"- 复合专名括号组  : {parse['bracket_groups']}（其中实体 {parse['bracket_entity_groups']}）",
        f"- 括号不闭合      : {parse['unbalanced_brackets']}",
        "",
        "一致性检查：",
        f"- BMES 可无损还原句子数 : {check['bmes_roundtrip_ok_sentences']}/{scale['sentences']}",
        f"- 字序列与标签不等长句数 : {check['length_mismatch_sentences']}",
        f"- 异常字符命中           : {check['abnormal_char_hits']}",
        "",
        "数据划分：",
        f"- 随机种子        : {split['seed']}",
        f"- 训练集句子/词次 : {split['train_sentences']} / {split['train_tokens']}",
        f"- 测试集句子/词次 : {split['test_sentences']} / {split['test_tokens']}",
        f"- 测试集未登录词率: {split['test_oov_token_rate']:.2%}",
        "",
        "词性分布（前 15）：",
    ]
    for tag, cnt in stats["pos_distribution"][:15]:
        lines.append(f"  {tag:<6}{cnt:>9}")
    lines.append("")
    lines.append("实体统计：")
    for k, v in stats["entity_count"].items():
        lines.append(f"  {k:<6}{v:>8}")
    with open(path, "w", encoding="utf-8") as fout:
        fout.write("\n".join(lines) + "\n")


def main() -> None:
    """命令行入口。"""
    parser = argparse.ArgumentParser(description="实验一：人民日报语料预处理")
    parser.add_argument("--corpus", default=DEFAULT_CORPUS, help="语料文件路径")
    parser.add_argument("--limit", type=int, default=None, help="只读前 N 行，用于快速调试")
    args = parser.parse_args()

    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(DATA_DIR, exist_ok=True)

    corpus, stat = U.load_corpus(args.corpus, max_lines=args.limit)
    print(f"解析完成：{len(corpus)} 句 / {stat.tokens} 词次")

    stats, train, test = build_stats(corpus, stat, seed=42, ratio=0.8, limit=None)
    dump_jsonl(os.path.join(DATA_DIR, "train.jsonl"), train)
    dump_jsonl(os.path.join(DATA_DIR, "test.jsonl"), test)

    with open(os.path.join(OUT_DIR, "exp1_stats.json"), "w", encoding="utf-8") as fout:
        json.dump(stats, fout, ensure_ascii=False, indent=2)
    write_summary(os.path.join(OUT_DIR, "exp1_summary.txt"), stats)

    print(json.dumps(stats["scale"], ensure_ascii=False))
    print(json.dumps(stats["vocab"], ensure_ascii=False))
    print(json.dumps(stats["split"], ensure_ascii=False))
    print(json.dumps(stats["check"], ensure_ascii=False))


if __name__ == "__main__":
    main()
