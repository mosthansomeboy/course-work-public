"""数据准备：情感分类（ChnSentiCorp）与中文摘要（LCSTS 子集）。

用法：
    python prepare_data.py

产出（全部落在 ./data 下）：
    sentiment_train.csv / sentiment_valid.csv / sentiment_test.csv   text,label
    summary_train.jsonl / summary_test.jsonl                         text,summary
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import urllib.request

# 国内网络无法直连 huggingface.co，统一走镜像站
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

DATA_DIR = pathlib.Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

HF = os.environ["HF_ENDPOINT"]


def prepare_sentiment() -> None:
    """下载 ChnSentiCorp 并导出为三个 CSV（其官方划分正好是 8:1:1）。"""
    import pandas as pd
    from datasets import load_dataset

    ds = load_dataset("lansinuote/ChnSentiCorp")
    for split, fname in (
        ("train", "sentiment_train.csv"),
        ("validation", "sentiment_valid.csv"),
        ("test", "sentiment_test.csv"),
    ):
        df = ds[split].to_pandas()[["text", "label"]]
        df = df.dropna().drop_duplicates(subset=["text"]).reset_index(drop=True)
        out = DATA_DIR / fname
        df.to_csv(out, index=False, encoding="utf-8")
        print(f"[sentiment] {split}: {len(df)} 条 -> {out.name}，"
              f"正例占比 {df['label'].mean():.3f}")


def _download(url: str, dst: pathlib.Path) -> pathlib.Path:
    if dst.exists() and dst.stat().st_size > 0:
        print(f"[skip] 已存在 {dst.name}")
        return dst
    print(f"[download] {url}")
    tmp = dst.with_suffix(dst.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})  # 镜像站会拒绝无 UA 的请求
    with urllib.request.urlopen(req, timeout=60) as resp, tmp.open("wb") as f:
        while chunk := resp.read(1 << 20):
            f.write(chunk)
    tmp.replace(dst)
    return dst


def prepare_summary() -> None:
    """准备中文摘要平行数据。

    LCSTS 的 test_public 只有原文、没有参考摘要（无法算 ROUGE），因此改用 valid 子集
    （8 千余条带参考摘要）按 8:1.1:1.1 的方式切出小规模微调集与评测集：
        summary_train.jsonl  前 1500 条 -> 微调
        summary_test.jsonl   紧接着 200 条 -> 评测（带参考摘要）
    """
    import random

    src = _download(f"{HF}/datasets/hugcyp/LCSTS/resolve/main/valid.jsonl", DATA_DIR / "_lcsts_valid_raw.jsonl")

    rows = []
    with src.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            text = (obj.get("text") or "").strip()
            summary = (obj.get("summary") or "").strip()
            if text and summary and 40 <= len(text) <= 512 and len(summary) <= 64:
                rows.append({"text": text, "summary": summary})

    random.Random(42).shuffle(rows)
    splits = {"summary_train.jsonl": rows[:1500], "summary_test.jsonl": rows[1500:1700]}
    for name, part in splits.items():
        with (DATA_DIR / name).open("w", encoding="utf-8") as f:
            for r in part:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(f"[summary] {name}: {len(part)} 条（候选池 {len(rows)} 条，原文均长 "
              f"{sum(len(r['text']) for r in part) / max(1, len(part)):.0f} 字）")


if __name__ == "__main__":
    try:
        prepare_sentiment()
        prepare_summary()
    except Exception as exc:  # noqa: BLE001
        print(f"数据准备失败：{type(exc).__name__}: {exc}", file=sys.stderr)
        raise
