# -*- coding: utf-8 -*-
"""整理 Tatoeba 中英句对为「中文<Tab>英文」格式（实验一输入文件）。

输入: data/cmn-eng.zip 中的 cmn.txt（英文<Tab>中文<Tab>署名）
输出: data/train.txt / data/dev.txt / data/test.txt（每行: 中文<Tab>英文）
"""
import random
import zipfile
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
ZIP_PATH = DATA_DIR / "cmn-eng.zip"
MAX_EN_TOKENS = 12      # 过滤过长英文句，控制训练显存与收敛时间
MAX_ZH_CHARS = 20       # 过滤过长中文句
SEED = 42


def load_pairs() -> list[tuple[str, str]]:
    """读取并清洗句对：去空行、去重、繁转简、按长度过滤。"""
    try:
        from opencc import OpenCC
    except ImportError:
        t2s = None
    else:
        t2s = OpenCC("t2s")

    with zipfile.ZipFile(ZIP_PATH) as archive:
        raw = archive.read("cmn.txt").decode("utf-8")

    pairs, seen = [], set()
    for line in raw.splitlines():
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        en, zh = parts[0].strip(), parts[1].strip()
        if not en or not zh:
            continue
        if t2s is not None:
            zh = t2s.convert(zh)
        if len(en.split()) > MAX_EN_TOKENS or len(zh) > MAX_ZH_CHARS:
            continue
        key = (zh, en)
        if key in seen:
            continue
        seen.add(key)
        pairs.append(key)
    return pairs


def main() -> None:
    """划分训练/验证/测试集并落盘。"""
    pairs = load_pairs()
    random.Random(SEED).shuffle(pairs)

    n_total = len(pairs)
    n_test = 1000
    n_dev = 1000
    splits = {
        "train.txt": pairs[: n_total - n_dev - n_test],
        "dev.txt": pairs[n_total - n_dev - n_test: n_total - n_test],
        "test.txt": pairs[n_total - n_test:],
    }
    for name, rows in splits.items():
        out_path = DATA_DIR / name
        with open(out_path, "w", encoding="utf-8") as file:
            for zh, en in rows:
                file.write(f"{zh}\t{en}\n")
        print(f"{name}: {len(rows)} pairs")

    print("train samples:")
    for zh, en in splits["train.txt"][:5]:
        print(f"  {zh}\t{en}")


if __name__ == "__main__":
    main()
