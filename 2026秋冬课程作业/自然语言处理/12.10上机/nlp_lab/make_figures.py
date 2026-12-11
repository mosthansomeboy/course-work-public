"""根据 outputs 下的指标文件生成实验报告用图：
    fig1_training_curve.png   BERT 微调损失与验证指标
    fig2_model_compare.png    BERT vs TF-IDF 基线
    fig3_beam_scan.png        束宽/生成长度对 ROUGE 的影响

用法：python make_figures.py
"""
from __future__ import annotations

import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

OUT = pathlib.Path(__file__).parent / "outputs"
FIG = OUT / "fig"
FIG.mkdir(exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 160


def fig_training() -> None:
    m = json.loads((OUT / "exp1_bert_metrics.json").read_text(encoding="utf-8"))
    h = m["history"]
    ep = [x["epoch"] for x in h]

    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.6))
    axes[0].plot(ep, [x["train_loss"] for x in h], "o-", color="#2f5f9e", label="训练损失")
    axes[0].plot(ep, [x["valid_loss"] for x in h], "s-", color="#d9822b", label="验证损失")
    axes[0].set_xlabel("训练轮次（epoch）")
    axes[0].set_ylabel("交叉熵损失")
    axes[0].set_title("损失曲线")
    axes[1].plot(ep, [x["valid_acc"] for x in h], "o-", color="#2f5f9e", label="验证准确率")
    axes[1].plot(ep, [x["valid_f1_macro"] for x in h], "s-", color="#d9822b", label="验证 F1（macro）")
    axes[1].set_xlabel("训练轮次（epoch）")
    axes[1].set_ylim(0.85, 0.97)
    axes[1].set_title("验证集指标")
    for ax in axes:
        ax.set_xticks(ep)
        ax.grid(alpha=0.25, linestyle="--")
        ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIG / "fig1_training_curve.png")
    plt.close(fig)


def fig_compare() -> None:
    bert = json.loads((OUT / "exp1_bert_metrics.json").read_text(encoding="utf-8"))
    base = json.loads((OUT / "exp1_baseline_metrics.json").read_text(encoding="utf-8"))

    labels = ["准确率", "macro-F1", "weighted-F1"]
    b = [bert["test_acc"], bert["test_f1_macro"], bert["test_f1_weighted"]]
    t = [base["test_acc"], base["test_f1_macro"], base["test_f1_weighted"]]

    x = np.arange(len(labels))
    w = 0.34
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    r1 = ax.bar(x - w / 2, b, w, label="BERT 微调", color="#2f5f9e")
    r2 = ax.bar(x + w / 2, t, w, label="TF-IDF + 逻辑回归", color="#9aa7b8")
    ax.set_ylim(0.85, 1.0)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("测试集得分")
    ax.set_title("两种方法在情感分类测试集上的对比")
    ax.bar_label(r1, fmt="%.3f", fontsize=9)
    ax.bar_label(r2, fmt="%.3f", fontsize=9)
    ax.grid(axis="y", alpha=0.25, linestyle="--")
    ax.legend(frameon=False, ncol=2, loc="lower center")
    ax.set_position([0.09, 0.16, 0.89, 0.78])
    fig.savefig(FIG / "fig2_model_compare.png")
    plt.close(fig)


def fig_beam() -> None:
    df = pd.read_csv(OUT / "exp2_beam_scan.csv")
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    for max_new, style in ((32, "o-"), (64, "s--")):
        sub = df[df["max_new_tokens"] == max_new]
        ax.plot(sub["num_beams"], sub["rougeL"], style, label=f"max_new_tokens={max_new}")
    ax.set_xlabel("束搜索宽度 num_beams")
    ax.set_ylabel("ROUGE-L")
    ax.set_xticks(sorted(df["num_beams"].unique()))
    ax.set_title("解码参数对摘要质量的影响（微调后模型，60 条测试样本）")
    ax.grid(alpha=0.25, linestyle="--")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIG / "fig3_beam_scan.png")
    plt.close(fig)


if __name__ == "__main__":
    fig_training()
    fig_compare()
    if (OUT / "exp2_beam_scan.csv").exists():
        fig_beam()
    print("图表已生成：", sorted(p.name for p in FIG.iterdir()))
