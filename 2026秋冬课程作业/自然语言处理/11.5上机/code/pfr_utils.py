#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""人民日报标注语料（PFR 1998）解析、标注体系转换与评价工具。

本模块提供三类能力：
1. 解析 ``词/词性`` 形式的人民日报语料，正确处理复合专名 ``[ 词/性 ... ]nt`` 的括号写法；
2. 把词序列转换为字级 BMES 标签与 BIO 实体标签（以及反向解码）；
3. 分词、词性标注、命名实体识别三套评价函数。

语料格式约定（摘自实验指导书 2.3 节）::

    19980101-01-001-001/m  迈向/v  充满/v  希望/n  的/u  新/a  世纪/n

每个句子占一行，行首 ``19980101-01-001-001/m`` 是句编号，不参与建模。
词形内部可能含斜杠，因此切分时使用 **最后一个** 斜杠。
"""

from __future__ import annotations

import collections
import os
import re
import tempfile
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Sequence, Tuple
# 词性 -> 实体类别；本实验只映射指导书 2.4 节列出的三类实体词性
ENTITY_MAP: Dict[str, str] = {"nr": "PER", "ns": "LOC", "nt": "ORG"}

# 形如 19980101-01-001-001 的句编号
_SENT_ID_RE = re.compile(r"^\d{8}-\d{2}-\d{3}-\d{3}$")

BMES_LABELS = ("B", "M", "E", "S")
BIO_LABELS = ("B-PER", "I-PER", "B-LOC", "I-LOC", "B-ORG", "I-ORG", "O")


@dataclass
class Sentence:
    """一个句子的金标准标注。

    Attributes:
        words: 词序列。
        pos: 与 ``words`` 等长的词性序列。
        ents: 与 ``words`` 等长的实体类别序列，取值为 ``""`` / ``PER`` / ``LOC`` / ``ORG``。
    """

    words: List[str]
    pos: List[str]
    ents: List[str]

    @property
    def chars(self) -> List[str]:
        """返回逐字序列（词内部按字展开）。"""
        return [ch for word in self.words for ch in word]

    def __len__(self) -> int:
        return len(self.words)


@dataclass
class ParseStat:
    """解析过程的统计与异常计数，用于实验一的清洗报告。"""

    total_lines: int = 0
    empty_lines: int = 0
    sentences: int = 0
    tokens: int = 0
    dropped_sent_id: int = 0
    no_slash_tokens: int = 0
    empty_word_tokens: int = 0
    empty_pos_tokens: int = 0
    bracket_groups: int = 0
    bracket_entity_groups: int = 0
    unbalanced_brackets: int = 0
    space_inside_word: int = 0
    abnormal_char_sentences: int = 0

    def as_dict(self) -> Dict[str, int]:
        """转成可直接写入 JSON 的字典。"""
        return {
            "total_lines": self.total_lines,
            "empty_lines": self.empty_lines,
            "sentences": self.sentences,
            "tokens": self.tokens,
            "dropped_sent_id": self.dropped_sent_id,
            "no_slash_tokens": self.no_slash_tokens,
            "empty_word_tokens": self.empty_word_tokens,
            "empty_pos_tokens": self.empty_pos_tokens,
            "bracket_groups": self.bracket_groups,
            "bracket_entity_groups": self.bracket_entity_groups,
            "unbalanced_brackets": self.unbalanced_brackets,
            "space_inside_word": self.space_inside_word,
            "abnormal_char_sentences": self.abnormal_char_sentences,
        }


def _split_word_pos(token: str) -> Tuple[str, str]:
    """按最后一个斜杠切分 ``词/词性``；无斜杠时返回 ``(token, "")``。"""
    if "/" not in token:
        return token, ""
    word, pos = token.rsplit("/", 1)
    return word.strip(), pos.strip()


def parse_line(line: str, stat: ParseStat | None = None) -> Sentence | None:
    """解析一行语料。

    处理要点：
    - 行首句编号 ``19980101-01-001-001/m`` 丢弃；
    - ``[中央/n 电视台/n]nt`` 这类复合专名整体作为 ``ORG`` 实体，
      组内各词保留自身词性，但实体类别统一取括号后的复合标记；
    - 空行、无有效词的句子返回 ``None``。

    Args:
        line: 原始一行文本。
        stat: 可选的统计累加器，传入时会就地累加计数。

    Returns:
        解析成功的 :class:`Sentence`，否则 ``None``。
    """
    toks = line.split()
    if not toks:
        if stat is not None:
            stat.empty_lines += 1
        return None

    words: List[str] = []
    pos: List[str] = []
    ents: List[str] = []
    buffer: List[Tuple[str, str]] = []  # 括号内待提交的 (词, 词性)

    for idx, tok in enumerate(toks):
        word_head = tok.strip("[").split("]")[0]
        if idx == 0 and "/" in tok and _SENT_ID_RE.match(_split_word_pos(word_head)[0]):
            if stat is not None:
                stat.dropped_sent_id += 1
            continue

        if "/" not in tok:
            if stat is not None:
                stat.no_slash_tokens += 1
            continue

        has_open = tok.startswith("[")
        has_close = "]" in tok
        body = tok[1:] if has_open else tok

        if has_close:
            inner, comp_pos = body.split("]", 1)
            comp_pos = comp_pos.strip()
            word, tag = _split_word_pos(inner)
            if not word:
                if stat is not None:
                    stat.empty_word_tokens += 1
                continue
            if not tag:
                if stat is not None:
                    stat.empty_pos_tokens += 1
            buffer.append((word, tag))
            ents_type = ENTITY_MAP.get(comp_pos, "")
            if stat is not None:
                stat.bracket_groups += 1
                if ents_type:
                    stat.bracket_entity_groups += 1
            for bw, bt in buffer:
                words.append(bw)
                pos.append(bt)
                ents.append(ents_type)
            buffer = []
            continue

        word, tag = _split_word_pos(body)
        if not word:
            if stat is not None:
                stat.empty_word_tokens += 1
            continue
        if not tag and stat is not None:
            stat.empty_pos_tokens += 1

        if has_open:
            buffer.append((word, tag))
        elif buffer:
            # 括号组内部的中间词（如 [中央/n 电视台/n ...]nt 中的“电视台/n”）
            buffer.append((word, tag))
        else:
            words.append(word)
            pos.append(tag)
            ents.append(ENTITY_MAP.get(tag, ""))

    if buffer:  # 行尾仍有未闭合的括号
        if stat is not None:
            stat.unbalanced_brackets += 1
        for bw, bt in buffer:
            words.append(bw)
            pos.append(bt)
            ents.append(ENTITY_MAP.get(bt, ""))

    if not words:
        if stat is not None:
            stat.empty_lines += 1
        return None

    if stat is not None:
        stat.sentences += 1
        stat.tokens += len(words)
        if any(any(ch.isspace() for ch in w) for w in words):
            stat.space_inside_word += 1
        if any(any(ord(ch) < 32 for ch in w) for w in words):
            stat.abnormal_char_sentences += 1

    return Sentence(words=words, pos=pos, ents=ents)


def load_corpus(path: str, max_lines: int | None = None) -> Tuple[List[Sentence], ParseStat]:
    """读取整份语料文件。

    Args:
        path: 语料文件路径（UTF-8 编码）。
        max_lines: 只读取前 N 行，便于快速调试；``None`` 表示全量。

    Returns:
        ``(句子列表, 统计对象)``。
    """
    stat = ParseStat()
    corpus: List[Sentence] = []
    with open(path, "r", encoding="utf-8", errors="replace") as fin:
        for line_no, line in enumerate(fin):
            if max_lines is not None and line_no >= max_lines:
                break
            stat.total_lines += 1
            sent = parse_line(line, stat)
            if sent is not None:
                corpus.append(sent)
    return corpus, stat


def bmes_labels(words: Sequence[str]) -> List[str]:
    """把词序列转换成字级 BMES 标签。

    单字词标 ``S``；多字词首字 ``B``、末字 ``E``、中间全为 ``M``。
    """
    labels: List[str] = []
    for word in words:
        n = len(word)
        if n == 0:
            continue
        if n == 1:
            labels.append("S")
        else:
            labels.append("B")
            labels.extend(["M"] * (n - 2))
            labels.append("E")
    return labels


def bio_labels(sent: Sentence) -> List[str]:
    """把词级实体类别转换成字级 BIO 标签。

    相邻且同类型的实体词会被合并成一个实体（人民日报语料中 ``江/nr 泽民/nr``
    这类逐字标注的人名正是靠该规则拼成完整实体）。
    """
    tags: List[str] = []
    prev_type = ""
    for word, ent in zip(sent.words, sent.ents):
        n = len(word)
        if n == 0:
            continue
        if not ent:
            tags.extend(["O"] * n)
            prev_type = ""
        elif ent == prev_type:
            tags.extend([f"I-{ent}"] * n)
        else:
            tags.append(f"B-{ent}")
            tags.extend([f"I-{ent}"] * (n - 1))
            prev_type = ent
    return tags


def decode_bmes(chars: Sequence[str], tags: Sequence[str]) -> List[str]:
    """由 BMES 标签还原词序列。

    对不合法的标签序列（例如句首出现 ``M``）采取容错策略：
    把 ``M``/``E`` 直接接到当前词上，``S`` 强制断开，保证字符不丢失。
    """
    words: List[str] = []
    buf: List[str] = []
    for ch, tag in zip(chars, tags):
        if tag == "S":
            if buf:
                words.append("".join(buf))
                buf = []
            words.append(ch)
        elif tag == "B":
            if buf:
                words.append("".join(buf))
                buf = []
            buf.append(ch)
        elif tag in ("M", "E"):
            buf.append(ch)
            if tag == "E":
                words.append("".join(buf))
                buf = []
        else:  # 未知标签，按断词处理
            if buf:
                words.append("".join(buf))
                buf = []
            words.append(ch)
    if buf:
        words.append("".join(buf))
    return words


def decode_bio(chars: Sequence[str], tags: Sequence[str]) -> List[Tuple[str, str, int, int]]:
    """由 BIO 标签抽取实体。

    Returns:
        列表元素为 ``(实体文本, 类别, 起始字偏移, 结束字偏移(不含))``。
    """
    entities: List[Tuple[str, str, int, int]] = []
    cur_type = ""
    cur_start = 0
    buf: List[str] = []

    def flush(end_idx: int) -> None:
        if cur_type and buf:
            entities.append(("".join(buf), cur_type, cur_start, end_idx))

    for idx, (ch, tag) in enumerate(zip(chars, tags)):
        if tag.startswith("B-"):
            flush(idx)
            cur_type = tag[2:]
            cur_start = idx
            buf = [ch]
        elif tag.startswith("I-"):
            if cur_type == tag[2:]:
                buf.append(ch)
            else:  # I- 出现在新类别之前，按 B- 处理
                flush(idx)
                cur_type = tag[2:]
                cur_start = idx
                buf = [ch]
        else:
            flush(idx)
            cur_type = ""
            buf = []
    flush(len(list(chars)))
    return entities


def evaluate_segmentation(gold: Sequence[Sequence[str]], pred: Sequence[Sequence[str]]) -> Dict[str, float]:
    """按词级对齐计算分词的精确率、召回率与 F1。

    由于金标准与预测覆盖同一串字符，这里用序列对齐（最长公共子序列匹配）
    统计完全相同的词，避免边界计数法把 ``一个词被切错`` 重复计分。

    Args:
        gold: 每个句子的金标准词序列。
        pred: 每个句子的预测词序列。

    Returns:
        含 ``precision`` / ``recall`` / ``f1`` / ``gold_words`` / ``pred_words`` / ``matched`` 的字典。
    """
    matched_total = 0
    gold_total = 0
    pred_total = 0

    for g_words, p_words in zip(gold, pred):
        gold_total += len(g_words)
        pred_total += len(p_words)
        m, n = len(g_words), len(p_words)
        # dp[i][j]：g_words[:i] 与 p_words[:j] 的最大匹配词数
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(1, m + 1):
            row, prev_row = dp[i], dp[i - 1]
            gi = g_words[i - 1]
            for j in range(1, n + 1):
                if gi == p_words[j - 1]:
                    row[j] = prev_row[j - 1] + 1
                else:
                    row[j] = row[j - 1] if row[j - 1] > prev_row[j] else prev_row[j]
        matched_total += dp[m][n]

    precision = matched_total / pred_total if pred_total else 0.0
    recall = matched_total / gold_total if gold_total else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "gold_words": gold_total,
        "pred_words": pred_total,
        "matched": matched_total,
    }


def evaluate_ner(
    gold: Sequence[Sequence[Tuple[str, str, int, int]]],
    pred: Sequence[Sequence[Tuple[str, str, int, int]]],
) -> Dict[str, object]:
    """以完整实体为单位计算 NER 的 P/R/F1（边界与类别都对才算正确）。

    Args:
        gold: 金标准实体列表（每句一个列表）。
        pred: 预测实体列表（每句一个列表）。

    Returns:
        含 ``overall`` 与 ``per_type`` 两级指标的字典。
    """
    types = ("PER", "LOC", "ORG")
    tp = {t: 0 for t in types}
    fp = {t: 0 for t in types}
    fn = {t: 0 for t in types}

    for g_ents, p_ents in zip(gold, pred):
        # 同一句内可能有重复实体（如“中国”出现两次），按多重集配对
        g_cnt = collections.Counter((e[0], e[1]) for e in g_ents)
        p_cnt = collections.Counter((e[0], e[1]) for e in p_ents)
        for key, cnt in p_cnt.items():
            etype = key[1]
            hit = min(cnt, g_cnt.get(key, 0))
            tp[etype] += hit
            fp[etype] += cnt - hit
        for key, cnt in g_cnt.items():
            etype = key[1]
            miss = cnt - min(cnt, p_cnt.get(key, 0))
            fn[etype] += miss

    per_type: Dict[str, Dict[str, float]] = {}
    for t in types:
        p = tp[t] / (tp[t] + fp[t]) if tp[t] + fp[t] else 0.0
        r = tp[t] / (tp[t] + fn[t]) if tp[t] + fn[t] else 0.0
        f = 2 * p * r / (p + r) if p + r else 0.0
        per_type[t] = {
            "precision": p,
            "recall": r,
            "f1": f,
            "tp": tp[t],
            "fp": fp[t],
            "fn": fn[t],
            "gold": tp[t] + fn[t],
        }

    sum_tp = sum(tp.values())
    sum_fp = sum(fp.values())
    sum_fn = sum(fn.values())
    p_all = sum_tp / (sum_tp + sum_fp) if sum_tp + sum_fp else 0.0
    r_all = sum_tp / (sum_tp + sum_fn) if sum_tp + sum_fn else 0.0
    f_all = 2 * p_all * r_all / (p_all + r_all) if p_all + r_all else 0.0
    return {
        "overall": {
            "precision": p_all,
            "recall": r_all,
            "f1": f_all,
            "tp": sum_tp,
            "fp": sum_fp,
            "fn": sum_fn,
        },
        "per_type": per_type,
    }


def alignment_hits(gold: Sequence[str], pred: Sequence[str]) -> List[Tuple[int, int, str]]:
    """回溯分词对齐结果，返回命中的词及其在金标准中的位置。

    Args:
        gold: 金标准词序列。
        pred: 预测词序列。

    Returns:
        ``(gold 下标, pred 下标, 词形)`` 三元组列表，按位置升序。
    """
    m, n = len(gold), len(pred)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if gold[i - 1] == pred[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    hits: List[Tuple[int, int, str]] = []
    i, j = m, n
    while i > 0 and j > 0:
        if gold[i - 1] == pred[j - 1] and dp[i][j] == dp[i - 1][j - 1] + 1:
            hits.append((i - 1, j - 1, gold[i - 1]))
            i -= 1
            j -= 1
        elif dp[i][j] == dp[i - 1][j]:
            i -= 1
        else:
            j -= 1
    hits.reverse()
    return hits


def iter_chars_and_tags(sent: Sentence) -> Iterable[Tuple[str, str, str]]:
    """逐字产出 ``(字, BMES 标签, BIO 标签)``，便于做标签分布统计。"""
    bmes = bmes_labels(sent.words)
    bio = bio_labels(sent)
    chars = sent.chars
    for ch, b_tag, b_label in zip(chars, bmes, bio):
        yield ch, b_tag, b_label


def is_ascii_path(path: str) -> bool:
    """判断路径的绝对形式是否只含 ASCII 字符。"""
    try:
        os.path.abspath(path).encode("ascii")
        return True
    except UnicodeEncodeError:
        return False


def ascii_model_dir() -> str:
    """返回一个纯 ASCII 且可写的目录，用于存放 CRF 模型文件。

    这是 Windows 上的必要处理：python-crfsuite 的 C 层用 ``fopen`` 打开模型路径，
    无法识别含中文的路径（本项目目录含“作业/自然语言处理”等中文字符），
    表现为训练“成功”但模型文件大小为 0、预测时报 ``Invalid model file``。
    因此模型文件必须落到纯 ASCII 目录，而语料与结果文件仍可留在中文目录。

    Returns:
        可写的 ASCII 目录绝对路径。
    """
    candidates = []
    public = os.environ.get("PUBLIC")
    if public:
        candidates.append(os.path.join(public, "pfr_crf_models"))
    # C 盘根目录通常可写（完全访问模式下）；再退一级到任意 ASCII 的系统 temp
    candidates.append(os.path.join(os.environ.get("SystemDrive", "C:"), "pfr_crf_models"))
    tmp = tempfile.gettempdir()
    if is_ascii_path(tmp):
        candidates.append(os.path.join(tmp, "pfr_crf_models"))

    for cand in candidates:
        if not is_ascii_path(cand):
            continue
        try:
            os.makedirs(cand, exist_ok=True)
            probe = os.path.join(cand, ".write_probe")
            with open(probe, "w", encoding="utf-8") as fout:
                fout.write("ok")
            os.remove(probe)
            return cand
        except OSError:
            continue
    raise RuntimeError("找不到可写的纯 ASCII 目录，无法存放 CRF 模型文件")


def bmes_legal(tags: Sequence[str]) -> bool:
    """检查一条 BMES 标签序列是否符合文法。

    合法转移：B→M/E，M→M/E，E→B/S 或句尾，S→B/S 或句尾；句首只能是 B 或 S。
    """
    if not tags:
        return True
    if tags[0] not in ("B", "S"):
        return False
    for prev, cur in zip(tags, tags[1:]):
        if prev in ("B", "M"):
            if cur not in ("M", "E"):
                return False
        else:  # prev in ('E', 'S')
            if cur not in ("B", "S"):
                return False
    return tags[-1] in ("E", "S")
