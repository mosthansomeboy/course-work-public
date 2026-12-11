"""实验一：bert-base-chinese 电影评论情感分类（微调）。

与 `exp1_baseline_tfidf.py` 使用完全相同的切分与测试集，结果可直接对比。

用法：
    python exp1_bert_sentiment.py            # 完整训练（默认 3 epoch）
    python exp1_bert_sentiment.py --epochs 1 --limit 2000   # 快速冒烟测试

产出：
    outputs/exp1_bert_metrics.json        每个 epoch 的 loss/acc/F1 与测试集指标
    outputs/exp1_bert_curve.png           训练曲线
    outputs/exp1_bert_test_pred.csv       测试集逐条预测（含置信度）
    outputs/exp1_bert_samples.json        若干条新评论的预测样例
    models/bert-sentiment/                保存的模型与 tokenizer
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import random
import time

os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from torch.utils.data import DataLoader, Dataset
from transformers import AutoModelForSequenceClassification, AutoTokenizer

ROOT = pathlib.Path(__file__).parent
DATA = ROOT / "data"
OUT = ROOT / "outputs"
MODELS = ROOT / "models"
OUT.mkdir(exist_ok=True)
MODELS.mkdir(exist_ok=True)

MODEL_ID = "bert-base-chinese"
# 优先用本地权重（离线更快）；不存在再回落到 hub id
MODEL_NAME = str(MODELS / "bert-base-chinese") if (MODELS / "bert-base-chinese" / "config.json").exists() else MODEL_ID
MAX_LEN = 128
LABEL_NAMES = ["负面", "正面"]


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


class SentimentDataset(Dataset):
    """预分词数据集：把 text 编码成 input_ids / attention_mask / label。"""

    def __init__(self, texts: list[str], labels: list[int], tokenizer, max_len: int = MAX_LEN):
        self.enc = tokenizer(
            texts,
            truncation=True,
            max_length=max_len,
            padding="max_length",
            return_tensors="pt",
        )
        self.labels = torch.tensor(labels, dtype=torch.long)

    def __len__(self) -> int:
        return self.labels.size(0)

    def __getitem__(self, idx: int) -> dict[str, torch.Tensor]:
        return {
            "input_ids": self.enc["input_ids"][idx],
            "attention_mask": self.enc["attention_mask"][idx],
            "labels": self.labels[idx],
        }


@torch.no_grad()
def evaluate(model, loader, device) -> tuple[float, np.ndarray, np.ndarray]:
    """返回 (平均交叉熵, 预测标签, 真实标签)，并切回 eval 模式。"""
    model.eval()
    losses, preds, golds = [], [], []
    for batch in loader:
        batch = {k: v.to(device) for k, v in batch.items()}
        out = model(**batch)
        losses.append(out.loss.item())
        preds.append(out.logits.argmax(-1).cpu().numpy())
        golds.append(batch["labels"].cpu().numpy())
    model.train()
    return float(np.mean(losses)), np.concatenate(preds), np.concatenate(golds)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--limit", type=int, default=0, help="只取前 N 条训练样本，用于冒烟测试")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    set_seed(args.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"device = {device}  ({torch.cuda.get_device_name(0) if device.type == 'cuda' else 'CPU'})")

    # ---------- 数据 ----------
    train_df = pd.read_csv(DATA / "sentiment_train.csv")
    valid_df = pd.read_csv(DATA / "sentiment_valid.csv")
    test_df = pd.read_csv(DATA / "sentiment_test.csv")
    if args.limit:
        train_df = train_df.groupby("label", group_keys=False).head(args.limit // 2)
    print(f"train={len(train_df)} valid={len(valid_df)} test={len(test_df)}")

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    train_ds = SentimentDataset(train_df["text"].tolist(), train_df["label"].tolist(), tokenizer)
    valid_ds = SentimentDataset(valid_df["text"].tolist(), valid_df["label"].tolist(), tokenizer)
    test_ds = SentimentDataset(test_df["text"].tolist(), test_df["label"].tolist(), tokenizer)

    train_loader = DataLoader(train_ds, batch_size=args.batch_size, shuffle=True, num_workers=0)
    valid_loader = DataLoader(valid_ds, batch_size=args.batch_size * 2, shuffle=False)
    test_loader = DataLoader(test_ds, batch_size=args.batch_size * 2, shuffle=False)

    # ---------- 模型 ----------
    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_NAME, num_labels=2, id2label={0: "负面", 1: "正面"}, label2id={"负面": 0, "正面": 1},
        use_kernels=False,  # 关闭 hub kernel 解析，避免联网校验
    ).to(device)

    no_decay = ["bias", "LayerNorm.weight"]
    grouped = [
        {"params": [p for n, p in model.named_parameters() if not any(nd in n for nd in no_decay)], "weight_decay": 0.01},
        {"params": [p for n, p in model.named_parameters() if any(nd in n for nd in no_decay)], "weight_decay": 0.0},
    ]
    optimizer = torch.optim.AdamW(grouped, lr=args.lr)

    # 线性 warmup + 线性衰减，是 BERT 微调的常用做法
    total_steps = max(1, len(train_loader) * args.epochs)
    warmup = max(1, int(total_steps * 0.1))

    def lr_lambda(step: int) -> float:
        if step < warmup:
            return step / warmup
        return max(0.0, (total_steps - step) / max(1, total_steps - warmup))

    scheduler = torch.optim.lr_scheduler.LambdaLR(optimizer, lr_lambda)
    scaler = torch.amp.GradScaler("cuda", enabled=device.type == "cuda")

    # ---------- 训练 ----------
    history, best_f1 = [], -1.0
    t0 = time.time()
    for epoch in range(1, args.epochs + 1):
        model.train()
        running = 0.0
        for step, batch in enumerate(train_loader, 1):
            batch = {k: v.to(device, non_blocking=True) for k, v in batch.items()}
            optimizer.zero_grad(set_to_none=True)
            with torch.autocast(device_type=device.type, dtype=torch.float16, enabled=device.type == "cuda"):
                out = model(**batch)
                loss = out.loss
            scaler.scale(loss).backward()
            scaler.unscale_(optimizer)
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(optimizer)
            scaler.update()
            scheduler.step()
            running += loss.item()
            if step % 50 == 0 or step == len(train_loader):
                print(f"  epoch {epoch} step {step}/{len(train_loader)} loss={running / step:.4f} "
                      f"lr={scheduler.get_last_lr()[0]:.2e}")

        v_loss, v_pred, v_gold = evaluate(model, valid_loader, device)
        v_acc = accuracy_score(v_gold, v_pred)
        v_f1 = f1_score(v_gold, v_pred, average="macro")
        history.append({"epoch": epoch, "train_loss": running / len(train_loader),
                        "valid_loss": v_loss, "valid_acc": v_acc, "valid_f1_macro": v_f1})
        print(f"[epoch {epoch}] train_loss={running / len(train_loader):.4f} "
              f"valid_loss={v_loss:.4f} valid_acc={v_acc:.4f} valid_F1={v_f1:.4f}")

        if v_f1 > best_f1:
            best_f1 = v_f1
            model.save_pretrained(MODELS / "bert-sentiment")
            tokenizer.save_pretrained(MODELS / "bert-sentiment")

    train_time = time.time() - t0

    # ---------- 测试集评估（用验证集上最好的 checkpoint） ----------
    best_model = AutoModelForSequenceClassification.from_pretrained(
        MODELS / "bert-sentiment", use_kernels=False).to(device)
    test_loss, test_pred, test_gold = evaluate(best_model, test_loader, device)

    # 逐条置信度（softmax 概率）
    confidences = []
    best_model.eval()
    with torch.no_grad():
        for batch in test_loader:
            batch = {k: v.to(device) for k, v in batch.items()}
            probs = torch.softmax(best_model(**batch).logits.float(), dim=-1)
            confidences.extend(probs.max(-1).values.cpu().tolist())

    metrics = {
        "model": MODEL_ID,
        "device": str(device),
        "gpu": torch.cuda.get_device_name(0) if device.type == "cuda" else None,
        "train_size": len(train_df), "valid_size": len(valid_df), "test_size": len(test_df),
        "epochs": args.epochs, "batch_size": args.batch_size, "lr": args.lr,
        "max_len": MAX_LEN, "train_seconds": round(train_time, 1),
        "history": history,
        "test_loss": test_loss,
        "test_acc": accuracy_score(test_gold, test_pred),
        "test_f1_macro": f1_score(test_gold, test_pred, average="macro"),
        "test_f1_weighted": f1_score(test_gold, test_pred, average="weighted"),
        "confusion_matrix": confusion_matrix(test_gold, test_pred).tolist(),
        "classification_report": classification_report(test_gold, test_pred, target_names=LABEL_NAMES, digits=4),
    }
    (OUT / "exp1_bert_metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")

    pd.DataFrame({
        "text": test_df["text"], "label": test_gold, "pred": test_pred, "confidence": confidences,
    }).to_csv(OUT / "exp1_bert_test_pred.csv", index=False, encoding="utf-8-sig")

    # ---------- 训练曲线 ----------
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
    plt.rcParams["axes.unicode_minus"] = False
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    ep = [h["epoch"] for h in history]
    axes[0].plot(ep, [h["train_loss"] for h in history], "o-", label="训练损失")
    axes[0].plot(ep, [h["valid_loss"] for h in history], "s-", label="验证损失")
    axes[0].set_xlabel("epoch"); axes[0].set_ylabel("loss"); axes[0].legend(); axes[0].set_title("损失曲线")
    axes[1].plot(ep, [h["valid_acc"] for h in history], "o-", label="验证准确率")
    axes[1].plot(ep, [h["valid_f1_macro"] for h in history], "s-", label="验证 F1(macro)")
    for ax in axes:
        ax.set_xticks(ep)
        ax.grid(alpha=0.25, linestyle="--")
    axes[1].set_xlabel("epoch"); axes[1].set_ylim(0.7, 1.0); axes[1].legend(); axes[1].set_title("验证指标")
    fig.tight_layout()
    fig.savefig(OUT / "exp1_bert_curve.png", dpi=150)

    # ---------- 新评论预测样例 ----------
    samples = [
        "剧情拖沓，演员演技尴尬，看了半小时就看不下去了。",
        "这部电影节奏紧凑，配乐出彩，结尾非常动人，值得二刷。",
        "特效还行，但是故事逻辑混乱，人物动机站不住脚。",
        "虽然是老片子，但台词和表演都很扎实，看完回味了很久。",
        "不好看，浪费时间。",
        "出人意料的惊喜，小成本却有真感情。",
    ]
    best_model.eval()
    sample_out = []
    enc = tokenizer(samples, truncation=True, max_length=MAX_LEN, padding=True, return_tensors="pt").to(device)
    with torch.no_grad():
        probs = torch.softmax(best_model(**enc).logits.float(), dim=-1).cpu()
    for text, p in zip(samples, probs):
        pred = int(p.argmax())
        sample_out.append({"text": text, "pred": LABEL_NAMES[pred],
                           "prob_负面": round(float(p[0]), 4), "prob_正面": round(float(p[1]), 4)})
    (OUT / "exp1_bert_samples.json").write_text(json.dumps(sample_out, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"\n测试集: acc={metrics['test_acc']:.4f} F1_macro={metrics['test_f1_macro']:.4f} "
          f"F1_weighted={metrics['test_f1_weighted']:.4f}  用时 {train_time:.0f}s")
    print(metrics["classification_report"])


if __name__ == "__main__":
    main()


