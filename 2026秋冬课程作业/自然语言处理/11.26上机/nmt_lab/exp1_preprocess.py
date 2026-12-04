# -*- coding: utf-8 -*-
"""实验一：平行语料预处理。

读取「中文<Tab>英文」平行语料，中文用 jieba 分词、英文小写后按规则切分，
构建词表（含 PAD/UNK/BOS/EOS），把句子转成数值序列并封装为 DataLoader。

运行: python exp1_preprocess.py --min_freq 1 --batch_size 128
输出: outputs/preprocess/ 下的词表 JSON、统计信息与一个批次的样例
"""
import argparse
import json
import logging
import re
import unicodedata
from collections import Counter
from pathlib import Path

import jieba
import torch
from torch.utils.data import DataLoader, Dataset

PAD, UNK, BOS, EOS = "<pad>", "<unk>", "<bos>", "<eos>"
SPECIALS = [PAD, UNK, BOS, EOS]
PAD_ID = SPECIALS.index(PAD)
UNK_ID = SPECIALS.index(UNK)
BOS_ID = SPECIALS.index(BOS)
EOS_ID = SPECIALS.index(EOS)

# 英文分词规则：字母数字串（允许 don't / it's 这类撇号缩写）或单个标点
EN_TOKEN_RE = re.compile(r"[a-z0-9]+(?:'[a-z]+)?|[^\sa-z0-9]")

jieba.setLogLevel(logging.ERROR)  # 关闭 jieba 的初始化提示


def tokenize_zh(text: str) -> list[str]:
    """中文分词：jieba 精确模式，丢弃纯空白片段。"""
    return [token for token in jieba.lcut(text.strip()) if token.strip()]


def tokenize_en(text: str) -> list[str]:
    """英文分词：NFKC 归一化、弯撇号转直撇号、转小写、标点与单词分离。"""
    text = unicodedata.normalize("NFKC", text).replace("\u2019", "'").lower()
    return EN_TOKEN_RE.findall(text)


def read_pairs(path: Path) -> list[tuple[list[str], list[str]]]:
    """按行读取「中文<Tab>英文」，返回已分词的 (中文 tokens, 英文 tokens)。"""
    pairs = []
    with open(path, encoding="utf-8") as file:
        for line in file:
            parts = line.rstrip("\n").split("\t")
            if len(parts) != 2 or not parts[0].strip() or not parts[1].strip():
                continue  # 跳过空行与格式不完整的行
            pairs.append((tokenize_zh(parts[0]), tokenize_en(parts[1])))
    return pairs


class Vocab:
    """词表：特殊符号固定在前 4 个 id，其余词按词频降序排列。"""

    def __init__(self, counter: Counter, min_freq: int = 1) -> None:
        kept = sorted(
            (token for token, freq in counter.items() if freq >= min_freq),
            key=lambda token: (-counter[token], token),
        )
        self.itos: list[str] = SPECIALS + kept
        self.stoi: dict[str, int] = {token: idx for idx, token in enumerate(self.itos)}
        self.min_freq = min_freq

    def __len__(self) -> int:
        """词表大小（含特殊符号）。"""
        return len(self.itos)

    def encode(self, tokens: list[str], add_bos: bool = True, add_eos: bool = True) -> list[int]:
        """token 列表 -> id 列表，默认首尾添加 BOS 与 EOS。"""
        ids = [self.stoi.get(token, self.stoi[UNK]) for token in tokens]
        if add_bos:
            ids = [BOS_ID] + ids
        if add_eos:
            ids = ids + [EOS_ID]
        return ids

    def decode(self, ids: list[int], strip_special: bool = True) -> list[str]:
        """id 列表 -> token 列表，可选去掉特殊符号。"""
        tokens = [self.itos[int(idx)] for idx in ids]
        if strip_special:
            tokens = [token for token in tokens if token not in SPECIALS]
        return tokens

    def unk_rate(self, token_lists: list[list[str]]) -> float:
        """统计一批句子中查不到词表（会映射为 UNK）的 token 占比。"""
        total = sum(len(tokens) for tokens in token_lists)
        unknown = sum(1 for tokens in token_lists for token in tokens if token not in self.stoi)
        return unknown / total if total else 0.0

    def save(self, path: Path) -> None:
        """保存为 JSON（按 id 顺序的 token 列表）。"""
        with open(path, "w", encoding="utf-8") as file:
            json.dump({"min_freq": self.min_freq, "tokens": self.itos}, file, ensure_ascii=False)

    @classmethod
    def load(cls, path: Path) -> "Vocab":
        """从 JSON 恢复词表。"""
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
        vocab = cls(Counter(), data["min_freq"])
        vocab.itos = data["tokens"]
        vocab.stoi = {token: idx for idx, token in enumerate(vocab.itos)}
        return vocab


class ParallelDataset(Dataset):
    """平行语料数据集：每条样本是 (源序列, 目标序列)，均已加 BOS/EOS。"""

    def __init__(self, pairs: list[tuple[list[str], list[str]]], src_vocab: Vocab, tgt_vocab: Vocab) -> None:
        self.src = [src_vocab.encode(zh) for zh, _ in pairs]
        self.tgt = [tgt_vocab.encode(en) for _, en in pairs]

    def __len__(self) -> int:
        """样本条数。"""
        return len(self.src)

    def __getitem__(self, index: int) -> tuple[list[int], list[int]]:
        """返回第 index 条 (源序列, 目标序列)。"""
        return self.src[index], self.tgt[index]


def make_collate_fn(pad_id: int = PAD_ID):
    """返回 collate_fn：把一个批次的序列补齐到批内最大长度。

    返回 (src, tgt_in, tgt_out)：
      src     编码器输入
      tgt_in  解码器输入 = 目标序列右移一位（以 BOS 开头）
      tgt_out 解码器需要预测的标签 = 目标序列左移一位（以 EOS 结尾）
    """

    def collate(batch: list[tuple[list[int], list[int]]]) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        src_list, tgt_list = zip(*batch)
        batch_size = len(batch)
        src = torch.full((batch_size, max(len(seq) for seq in src_list)), pad_id, dtype=torch.long)
        tgt = torch.full((batch_size, max(len(seq) for seq in tgt_list)), pad_id, dtype=torch.long)
        for row, (src_seq, tgt_seq) in enumerate(batch):
            src[row, : len(src_seq)] = torch.tensor(src_seq)
            tgt[row, : len(tgt_seq)] = torch.tensor(tgt_seq)
        return src, tgt[:, :-1], tgt[:, 1:]

    return collate


def build_loader(dataset: Dataset, batch_size: int, shuffle: bool) -> DataLoader:
    """用 collate_fn 组装 DataLoader。"""
    return DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=shuffle,
        collate_fn=make_collate_fn(),
        num_workers=0,  # Windows 下多进程开销大，数据量小直接主进程加载
    )


def main() -> None:
    """执行预处理并把统计结果写入 outputs/preprocess/。"""
    parser = argparse.ArgumentParser(description="实验一：平行语料预处理")
    parser.add_argument("--data_dir", type=Path, default=Path(__file__).resolve().parent / "data")
    parser.add_argument("--out_dir", type=Path, default=Path(__file__).resolve().parent / "outputs" / "preprocess")
    parser.add_argument("--min_freq", type=int, default=1, help="进入词表的最低词频")
    parser.add_argument("--batch_size", type=int, default=128)
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    # 1. 读取并分词
    train_pairs = read_pairs(args.data_dir / "train.txt")
    dev_pairs = read_pairs(args.data_dir / "dev.txt")
    test_pairs = read_pairs(args.data_dir / "test.txt")

    # 2. 只用训练集统计词频，避免验证/测试信息泄露到词表
    zh_counter = Counter(token for zh, _ in train_pairs for token in zh)
    en_counter = Counter(token for _, en in train_pairs for token in en)

    zh_vocab = Vocab(zh_counter, args.min_freq)
    en_vocab = Vocab(en_counter, args.min_freq)
    zh_vocab.save(args.out_dir / "zh_vocab.json")
    en_vocab.save(args.out_dir / "en_vocab.json")

    # 3. 打印 min_freq 对词表大小和 UNK 占比的影响
    lines: list[str] = []

    def log(text: str = "") -> None:
        """同时写到终端和统计文件。"""
        print(text)
        lines.append(text)

    log("== 语料规模 ==")
    log(f"训练集 {len(train_pairs)} 句对，验证集 {len(dev_pairs)} 句对，测试集 {len(test_pairs)} 句对")
    zh_tok_train = sum(len(zh) for zh, _ in train_pairs)
    en_tok_train = sum(len(en) for _, en in train_pairs)
    log(f"训练集中文 token 总数 {zh_tok_train}，平均句长 {zh_tok_train / len(train_pairs):.2f}")
    log(f"训练集英文 token 总数 {en_tok_train}，平均句长 {en_tok_train / len(train_pairs):.2f}")
    log(f"中文不同词数 {len(zh_counter)}，英文不同词数 {len(en_counter)}")

    log("")
    log("== min_freq 对词表的影响 ==")
    log("min_freq | 中文词表 | 英文词表 | 训练集UNK率(中/英) | 测试集UNK率(中/英)")
    for min_freq in range(1, 6):
        zh_v = Vocab(zh_counter, min_freq)
        en_v = Vocab(en_counter, min_freq)
        log(
            f"{min_freq:>8} | {len(zh_v):>8} | {len(en_v):>8} | "
            f"{zh_v.unk_rate([zh for zh, _ in train_pairs]):.2%} / "
            f"{en_v.unk_rate([en for _, en in train_pairs]):.2%} | "
            f"{zh_v.unk_rate([zh for zh, _ in test_pairs]):.2%} / "
            f"{en_v.unk_rate([en for _, en in test_pairs]):.2%}"
        )
    log(f"（本次实验采用 min_freq={args.min_freq}）")

    log("")
    log("== 分词与数值序列样例 ==")
    for zh, en in train_pairs[:3]:
        log(f"中文: {' '.join(zh)}")
        log(f"  -> ids: {zh_vocab.encode(zh)}")
        log(f"英文: {' '.join(en)}")
        log(f"  -> ids: {en_vocab.encode(en)}")

    log("")
    log("== DataLoader 批次样例 ==")
    dataset = ParallelDataset(train_pairs[:8], zh_vocab, en_vocab)
    src, tgt_in, tgt_out = next(iter(build_loader(dataset, batch_size=4, shuffle=False)))
    log(f"src shape={tuple(src.shape)}, tgt_in shape={tuple(tgt_in.shape)}, tgt_out shape={tuple(tgt_out.shape)}")
    log(f"src[0]     = {src[0].tolist()}")
    log(f"tgt_in[0]  = {tgt_in[0].tolist()}")
    log(f"tgt_out[0] = {tgt_out[0].tolist()}")
    log(f"（PAD={PAD_ID}, UNK={UNK_ID}, BOS={BOS_ID}, EOS={EOS_ID}）")

    with open(args.out_dir / "stats_preprocess.txt", "w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
