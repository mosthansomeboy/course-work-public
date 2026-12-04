#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成实验报告用的图表（matplotlib）。

读取 ``output/exp2_metrics.json`` 与 ``output/exp3_metrics.json``，输出：
- 图1 流水线示意图  ``output/fig1_pipeline.png``
- 图2 分词与 NER 指标对比  ``output/fig2_metrics.png``
- 图3 NER 错误类型构成  ``output/fig3_ner_errors.png``
"""

from __future__ import annotations

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE_DIR, "output")

# 中文字体与统一配色
plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

ACCENT = "#2F6B5E"      # 主色（低饱和墨绿）
ACCENT_LIGHT = "#8FB3A8"
GREY = "#595959"
BAR_COLORS = ["#2F6B5E", "#8FB3A8", "#C9C9C9"]


def load_json(name: str) -> dict:
    """读取 output 目录下的 JSON 结果。"""
    with open(os.path.join(OUT_DIR, name), "r", encoding="utf-8") as fin:
        return json.load(fin)


def draw_pipeline(path: str) -> None:
    """绘制“语料 → 预处理 → 三任务建模 → 评价”的流程示意图。"""
    fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")

    def box(x, y, w, h, text, face="#F2F2F2", edge=GREY, fontsize=9):
        patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.15",
                               linewidth=1.0, edgecolor=edge, facecolor=face)
        ax.add_patch(patch)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=fontsize, color="#262626", linespacing=1.5)

    def arrow(x1, y1, x2, y2):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                     mutation_scale=11, linewidth=1.0, color=GREY))

    box(0.2, 3.5, 1.9, 1.0, "人民日报语料\n199801.txt（UTF-8）")
    box(2.5, 3.5, 1.9, 1.0, "解析与清洗\n词/词性 切分、括号专名")
    box(4.8, 3.5, 1.9, 1.0, "标签转换\nBMES / BIO")
    box(7.1, 3.5, 2.0, 1.0, "固定种子 8:2\n训练集 / 测试集")

    box(1.5, 1.5, 2.1, 1.1, "实验二 分词\n字级 CRF（BMES）", face="#E8F0EE", edge=ACCENT)
    box(4.0, 1.5, 2.1, 1.1, "实验二 词性标注\n词级 CRF", face="#E8F0EE", edge=ACCENT)
    box(6.5, 1.5, 2.3, 1.1, "实验三 NER\n字级 BIO CRF", face="#E8F0EE", edge=ACCENT)
    box(2.3, 0.15, 5.2, 0.85, "评价：词级 P/R/F1、逐词准确率、实体级 P/R/F1",
        face="#FFFFFF", edge=ACCENT, fontsize=8)

    for x in (2.1, 4.4, 6.7):
        arrow(x, 4.0, x + 0.4, 4.0)
    arrow(8.1, 3.45, 2.55, 2.65)
    arrow(8.1, 3.45, 5.05, 2.65)
    arrow(8.1, 3.45, 7.65, 2.65)
    arrow(2.55, 1.45, 3.3, 1.02)
    arrow(5.05, 1.45, 4.9, 1.02)
    arrow(7.65, 1.45, 6.5, 1.02)

    plt.tight_layout()
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw_metrics(exp2: dict, exp3: dict, path: str) -> None:
    """绘制分词三方案与 NER 三类实体的 P/R/F1 对比。"""
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.3), dpi=300,
                             gridspec_kw={"width_ratios": [1.35, 1]})

    # 左图：分词
    ax = axes[0]
    labels = ["CRF(±2 特征)", "CRF(±1 特征)", "jieba"]
    groups = [
        (exp2["segmentation_extended"]["precision"], exp2["segmentation_extended"]["recall"],
         exp2["segmentation_extended"]["f1"]),
        (exp2["segmentation_base"]["precision"], exp2["segmentation_base"]["recall"],
         exp2["segmentation_base"]["f1"]),
        (exp2["segmentation_jieba"]["precision"], exp2["segmentation_jieba"]["recall"],
         exp2["segmentation_jieba"]["f1"]),
    ]
    metrics = ["P", "R", "F1"]
    width = 0.26
    for gi, (group, lab) in enumerate(zip(groups, labels)):
        for mi, value in enumerate(group):
            ax.bar(gi + (mi - 1) * width, value, width * 0.9, color=BAR_COLORS[mi],
                   edgecolor="white", linewidth=0.4)
            ax.text(gi + (mi - 1) * width, value + 0.012, f"{value:.3f}",
                    ha="center", va="bottom", fontsize=6.4, color="#333333")
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_ylim(0.70, 1.02)
    ax.set_ylabel("分值", fontsize=8.5)
    ax.set_title("中文分词（测试集 %d 词次）" % exp2["segmentation_extended"]["gold_words"],
                 fontsize=9.5, color="#262626")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(facecolor=BAR_COLORS[i], label=metrics[i]) for i in range(3)],
              fontsize=7.5, frameon=False, ncol=3, loc="upper center",
              bbox_to_anchor=(0.5, -0.16))

    # 右图：NER 分类型
    ax = axes[1]
    names = ["PER", "LOC", "ORG"]
    width = 0.24
    for gi, name in enumerate(names):
        per = exp3["per_type"][name]
        for mi, key in enumerate(("precision", "recall", "f1")):
            ax.bar(gi + (mi - 1) * width, per[key], width * 0.9, color=BAR_COLORS[mi],
                   edgecolor="white", linewidth=0.4)
            ax.text(gi + (mi - 1) * width, per[key] + 0.008, f"{per[key]:.3f}",
                    ha="center", va="bottom", fontsize=6.4, color="#333333")
    overall = exp3["overall"]["f1"]
    ax.axhline(overall, color=ACCENT, linestyle="--", linewidth=0.9,
               label=f"总体 F1 = {overall:.3f}")
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(names, fontsize=8.5)
    ax.set_ylim(0.80, 1.00)
    ax.set_title("命名实体识别（%d 个测试实体）"
                 % sum(exp3["per_type"][n]["gold"] for n in names),
                 fontsize=9.5, color="#262626")
    ax.legend(fontsize=7.2, frameon=False, loc="upper center",
              bbox_to_anchor=(0.5, -0.16))

    for ax in axes:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.tick_params(labelsize=8)
        ax.grid(axis="y", color="#E6E6E6", linewidth=0.6)
        ax.set_axisbelow(True)

    plt.tight_layout()
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw_ner_errors(exp3: dict, path: str) -> None:
    """绘制 NER 四类错误的分布（正确部分绝对值过大，单独放在表9中）。"""
    counters = exp3["error_analysis"]["counters"]
    names = ["PER", "LOC", "ORG"]
    kinds = [("boundary", "边界错误"), ("type_confusion", "类别错误"),
             ("miss", "漏识别"), ("spurious", "误识别")]
    colors = ["#2F6B5E", "#D9B26A", "#8FB3A8", "#9A9A9A"]

    fig, ax = plt.subplots(figsize=(4.6, 2.9), dpi=300)
    width = 0.2
    for ki, ((key, lab), color) in enumerate(zip(kinds, colors)):
        values = [counters.get(f"{n}_{key}", 0) for n in names]
        xs = [i + (ki - 1.5) * width for i in range(len(names))]
        ax.bar(xs, values, width * 0.92, color=color, edgecolor="white",
               linewidth=0.4, label=lab)
        for x, v in zip(xs, values):
            ax.text(x, v + 5, str(v), ha="center", va="bottom", fontsize=6.4,
                    color="#333333")

    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(names, fontsize=8.5)
    ax.set_ylabel("错误实体个数", fontsize=8)
    ax.set_ylim(0, 400)
    ax.set_title("NER 错误类型分布（不含识别正确部分）", fontsize=9.5, color="#262626")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=8)
    ax.grid(axis="y", color="#E6E6E6", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.legend(fontsize=7.2, frameon=False, ncol=4, loc="upper center",
              bbox_to_anchor=(0.5, -0.14))
    plt.tight_layout()
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> None:
    """入口：生成三张图。"""
    exp2 = load_json("exp2_metrics.json")
    exp3 = load_json("exp3_metrics.json")
    draw_pipeline(os.path.join(OUT_DIR, "fig1_pipeline.png"))
    draw_metrics(exp2, exp3, os.path.join(OUT_DIR, "fig2_metrics.png"))
    draw_ner_errors(exp3, os.path.join(OUT_DIR, "fig3_ner_errors.png"))
    print("图已生成：fig1_pipeline.png / fig2_metrics.png / fig3_ner_errors.png")


if __name__ == "__main__":
    main()
