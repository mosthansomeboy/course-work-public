# -*- coding: utf-8 -*-
"""根据训练日志绘制训练损失 / 验证损失 / 验证 BLEU 曲线，以及多组实验的 BLEU 对比。

运行: python plot_curves.py --runs baseline no_posenc small_dmodel
输出: outputs/figures/<run>_curves.png、outputs/figures/bleu_compare.png
"""
import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # 无界面后端，直接写文件
import matplotlib.pyplot as plt

LABELS = {
    "baseline": "基线模型",
    "no_posenc": "去掉位置编码",
    "small_dmodel": "d_model=128",
}
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]  # 中文字体
plt.rcParams["axes.unicode_minus"] = False


def read_log(run_dir: Path) -> dict[str, list[float]]:
    """读取 loss_log.csv，返回各列的浮点列表。"""
    columns: dict[str, list[float]] = {}
    with open(run_dir / "loss_log.csv", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            for key, value in row.items():
                columns.setdefault(key, []).append(float(value))
    return columns


def plot_single(log: dict[str, list[float]], title: str, out_path: Path) -> None:
    """单个实验：左图损失曲线，右图验证 BLEU 曲线。"""
    epochs = log["epoch"]
    fig, (ax_loss, ax_bleu) = plt.subplots(1, 2, figsize=(10, 3.8))
    ax_loss.plot(epochs, log["train_loss"], marker="o", markersize=3, label="训练损失")
    ax_loss.plot(epochs, log["dev_loss"], marker="s", markersize=3, label="验证损失")
    ax_loss.set_xlabel("epoch")
    ax_loss.set_ylabel("交叉熵损失 / (token)")
    ax_loss.set_title(f"{title}：损失曲线")
    ax_loss.grid(alpha=0.3)
    ax_loss.legend()

    ax_bleu.plot(epochs, log["dev_bleu"], marker="^", markersize=3, color="#c0392b", label="验证集 BLEU")
    ax_bleu.set_xlabel("epoch")
    ax_bleu.set_ylabel("BLEU")
    ax_bleu.set_title(f"{title}：验证集 BLEU 曲线")
    ax_bleu.grid(alpha=0.3)
    ax_bleu.legend()

    fig.tight_layout()
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    print("saved", out_path)


def plot_compare(logs: dict[str, dict[str, list[float]]], out_path: Path) -> None:
    """多组实验的验证 BLEU 对比图。"""
    fig, ax = plt.subplots(figsize=(6, 4))
    for run_name, log in logs.items():
        ax.plot(log["epoch"], log["dev_bleu"], marker="o", markersize=3, label=LABELS.get(run_name, run_name))
    ax.set_xlabel("epoch")
    ax.set_ylabel("验证集 BLEU")
    ax.set_title("不同设置下验证集 BLEU 对比")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    print("saved", out_path)


def main() -> None:
    """绘图入口。"""
    base_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="绘制训练曲线")
    parser.add_argument("--runs", nargs="+", default=["baseline"])
    parser.add_argument("--fig_dir", type=Path, default=base_dir / "outputs" / "figures")
    args = parser.parse_args()
    args.fig_dir.mkdir(parents=True, exist_ok=True)

    logs = {name: read_log(base_dir / "outputs" / name) for name in args.runs}
    for name, log in logs.items():
        plot_single(log, LABELS.get(name, name), args.fig_dir / f"{name}_curves.png")
    if len(logs) > 1:
        plot_compare(logs, args.fig_dir / "bleu_compare.png")


if __name__ == "__main__":
    main()
