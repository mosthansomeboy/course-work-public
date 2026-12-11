"""实验二：中文文本摘要（t5-base-chinese 零样本推理 + 小规模微调对比）。

流程：
    1) 零样本：直接把「摘要：+原文」喂给预训练模型，用束搜索生成摘要；
    2) 微调：在 LCSTS 小规模平行数据上微调 2 个 epoch；
    3) 评测：零样本 vs 微调后，在同一个测试子集上计算 ROUGE-1/2/L；
    4) 解码参数扫描：num_beams ∈ {1,3,5}，观察摘要质量变化。

用法：
    python exp2_summarization.py                # 完整流程
    python exp2_summarization.py --smoke        # 极小规模冒烟测试

产出：
    outputs/exp2_metrics.json        各阶段 ROUGE 与耗时
    outputs/exp2_samples.json        逐条样例（原文/参考摘要/零样本输出/微调后输出）
    outputs/exp2_beam_scan.csv       不同束宽的 ROUGE 对比
    models/t5-summary/               微调后的模型
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import random
import time

os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

import numpy as np
import torch
from datasets import Dataset
from torch.utils.data import DataLoader
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer, DataCollatorForSeq2Seq

ROOT = pathlib.Path(__file__).parent
DATA = ROOT / "data"
OUT = ROOT / "outputs"
MODELS = ROOT / "models"
OUT.mkdir(exist_ok=True)
MODELS.mkdir(exist_ok=True)

MODEL_ID = "google/mt5-base"
# 优先用本地权重（离线更快）；不存在再回落到 hub id
for _cand in ("mt5-base", "t5-base-chinese"):
    if (MODELS / _cand / "config.json").exists():
        MODEL_NAME = str(MODELS / _cand)
        break
else:
    MODEL_NAME = MODEL_ID

# mT5 是多语言 T5，原文直接喂入即可；UER 的中文 T5 用中文任务前缀更稳
PROMPT = "" if "mt5" in MODEL_NAME.lower() else "摘要："
MAX_IN = 512
MAX_OUT = 64


# ---------------- ROUGE（中文按字切分） ----------------
def build_rouge():
    """rouge_score 默认按空格切词，中文必须换成按字/词切分，否则 ROUGE 会严重偏高。"""
    from rouge_score import rouge_scorer
    import jieba

    class CharTokenizer:
        def tokenize(self, text: str) -> list[str]:
            return [t for t in jieba.lcut(text) if t.strip()]

    return rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], tokenizer=CharTokenizer(), use_stemmer=False)


def compute_rouge(scorer, preds: list[str], refs: list[str]) -> dict[str, float]:
    agg = {"rouge1": 0.0, "rouge2": 0.0, "rougeL": 0.0}
    for p, r in zip(preds, refs):
        s = scorer.score(r, p)
        for k in agg:
            agg[k] += s[k].fmeasure
    return {k: v / max(1, len(preds)) for k, v in agg.items()}


# ---------------- 数据 ----------------
def load_jsonl(path: pathlib.Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--train-n", type=int, default=1200)
    ap.add_argument("--eval-n", type=int, default=200)
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--batch-size", type=int, default=8)
    ap.add_argument("--lr", type=float, default=3e-4)
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    if args.smoke:
        args.train_n, args.eval_n, args.epochs, args.eval_n = 100, 8, 1, 8

    random.seed(42)
    np.random.seed(42)
    torch.manual_seed(42)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"device = {device}")

    train_all = load_jsonl(DATA / "summary_train.jsonl")
    test_all = load_jsonl(DATA / "summary_test.jsonl")
    train_rows = train_all[: args.train_n]
    eval_rows = test_all[: args.eval_n]
    print(f"微调集 {len(train_rows)} 条，评测集 {len(eval_rows)} 条")

    # use_fast=False：mT5 的 spiece 词表需要慢速 tokenizer（依赖 sentencepiece + protobuf）
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, use_fast=False)
    model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME, use_kernels=False)
    vocab_rows = model.get_input_embeddings().weight.size(0)
    # 只有「词表尾部正好留出 100 个哨兵位」的 Bert 词表 T5（如 UER 中文 T5）才需要补注册；
    # mT5 的 spiece 词表本就自带 <extra_id_*>，硬加会触发 resize，导致随机初始化的 lm_head 让 loss 爆炸
    if "<extra_id_0>" not in tokenizer.get_vocab() and vocab_rows - len(tokenizer) >= 100:
        tokenizer.add_tokens([f"<extra_id_{i}>" for i in range(100)], special_tokens=True)
    if len(tokenizer) > vocab_rows:
        model.resize_token_embeddings(len(tokenizer))
    model = model.to(device)
    scorer = build_rouge()

    # ---------------- 阶段 1：零样本 ----------------
    def generate_batch(texts: list[str], num_beams: int, max_new_tokens: int, bs: int = 8) -> list[str]:
        outs = []
        model.eval()
        for i in range(0, len(texts), bs):
            chunk = texts[i:i + bs]
            # T5 不接受 token_type_ids（该中文权重用的是 Bert 词表 tokenizer）
            enc = tokenizer([PROMPT + t for t in chunk], truncation=True, max_length=MAX_IN,
                            padding=True, return_tensors="pt", return_token_type_ids=False).to(device)
            with torch.no_grad():
                gen = model.generate(**enc, num_beams=num_beams, max_new_tokens=max_new_tokens,
                                     no_repeat_ngram_size=3, early_stopping=True)
            outs.extend(tokenizer.batch_decode(gen, skip_special_tokens=True))
        return outs

    texts = [r["text"] for r in eval_rows]
    refs = [r["summary"] for r in eval_rows]

    t0 = time.time()
    zero_preds = generate_batch(texts, num_beams=4, max_new_tokens=MAX_OUT)
    zero_secs = time.time() - t0
    zero_rouge = compute_rouge(scorer, zero_preds, refs)
    print(f"[zero-shot] ROUGE {zero_rouge}  {zero_secs:.1f}s")

    # ---------------- 阶段 2：微调 ----------------
    def preprocess(batch):
        enc = tokenizer([PROMPT + t for t in batch["text"]], truncation=True, max_length=MAX_IN,
                        return_token_type_ids=False)
        labels = tokenizer(batch["summary"], truncation=True, max_length=MAX_OUT,
                           return_token_type_ids=False)["input_ids"]
        enc["labels"] = labels
        return enc

    ds = Dataset.from_list([{"text": r["text"], "summary": r["summary"]} for r in train_rows])
    ds = ds.map(preprocess, batched=True, remove_columns=ds.column_names)
    collator = DataCollatorForSeq2Seq(tokenizer, model=model, padding=True)
    loader = DataLoader(ds, batch_size=args.batch_size, shuffle=True, collate_fn=collator)

    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
    total = max(1, len(loader) * args.epochs)
    scheduler = torch.optim.lr_scheduler.LambdaLR(
        optimizer, lambda s: min(1.0, (s + 1) / max(1, int(total * 0.1))) * max(0.0, (total - s) / total)
    )
    # mT5 在 fp16 下极易溢出（GradScaler 会静默跳过所有 step），统一用 bf16
    use_bf16 = device.type == "cuda" and torch.cuda.is_bf16_supported()
    amp_dtype = torch.bfloat16 if use_bf16 else torch.float32

    t0 = time.time()
    for epoch in range(1, args.epochs + 1):
        model.train()
        run = 0.0
        for step, batch in enumerate(loader, 1):
            batch = {k: v.to(device) for k, v in batch.items()}
            optimizer.zero_grad(set_to_none=True)
            with torch.autocast(device_type=device.type, dtype=amp_dtype, enabled=use_bf16):
                loss = model(**batch).loss
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            scheduler.step()
            run += loss.item()
            if step % 20 == 0 or step == len(loader):
                print(f"  epoch {epoch} step {step}/{len(loader)} loss={run / step:.4f}")
        print(f"[epoch {epoch}] loss={run / len(loader):.4f}")
    ft_secs = time.time() - t0
    model.save_pretrained(MODELS / "t5-summary")
    tokenizer.save_pretrained(MODELS / "t5-summary")

    # ---------------- 阶段 3：微调后评测 ----------------
    t0 = time.time()
    ft_preds = generate_batch(texts, num_beams=4, max_new_tokens=MAX_OUT)
    ft_gen_secs = time.time() - t0
    ft_rouge = compute_rouge(scorer, ft_preds, refs)
    print(f"[fine-tuned] ROUGE {ft_rouge}  {ft_gen_secs:.1f}s")

    # ---------------- 阶段 4：解码参数扫描 ----------------
    scan = []
    scan_texts, scan_refs = texts[: min(60, len(texts))], refs[: min(60, len(refs))]
    for beams in (1, 3, 5):
        for max_new in (32, 64):
            preds = generate_batch(scan_texts, num_beams=beams, max_new_tokens=max_new)
            r = compute_rouge(scorer, preds, scan_refs)
            avg_len = float(np.mean([len(p) for p in preds]))
            scan.append({"num_beams": beams, "max_new_tokens": max_new,
                         "avg_len": round(avg_len, 1), **{k: round(v, 4) for k, v in r.items()}})
            print(f"  beams={beams} max_new={max_new} avg_len={avg_len:.1f} ROUGE-L={r['rougeL']:.4f}")

    import pandas as pd
    pd.DataFrame(scan).to_csv(OUT / "exp2_beam_scan.csv", index=False, encoding="utf-8-sig")

    metrics = {
        "model": MODEL_ID, "prompt": PROMPT or "(原始文本，无前缀)",
        "device": str(device),
        "train_size": len(train_rows), "eval_size": len(eval_rows),
        "epochs": args.epochs, "batch_size": args.batch_size, "lr": args.lr,
        "max_input_len": MAX_IN, "max_new_tokens": MAX_OUT,
        "zero_shot": {**{k: round(v, 4) for k, v in zero_rouge.items()}, "seconds": round(zero_secs, 1)},
        "fine_tuned": {**{k: round(v, 4) for k, v in ft_rouge.items()}, "seconds": round(ft_gen_secs, 1),
                       "train_seconds": round(ft_secs, 1)},
        "avg_len": {"reference": round(float(np.mean([len(r) for r in refs])), 1),
                    "zero_shot": round(float(np.mean([len(p) for p in zero_preds])), 1),
                    "fine_tuned": round(float(np.mean([len(p) for p in ft_preds])), 1)},
    }
    (OUT / "exp2_metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")

    samples = [{"text": t, "reference": r, "zero_shot": z, "fine_tuned": f}
               for t, r, z, f in zip(texts, refs, zero_preds, ft_preds)]
    (OUT / "exp2_samples.json").write_text(json.dumps(samples, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n=== 汇总 ===")
    print(json.dumps({k: metrics[k] for k in ("zero_shot", "fine_tuned", "avg_len")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()


