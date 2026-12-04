# -*- coding: utf-8 -*-
"""绘制隐私-效用权衡曲线与攻击成功率图（图1、图2）"""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

with open(r"C:\Users\书衣\Desktop\作业\2026秋冬课程作业\大数据分析与安全（姚中原）\实验1\results.json",
          encoding="utf-8") as f:
    R = json.load(f)

t = R["k_table"]
ks = [r["k"] for r in t]
gl = [r["glp_pct"] for r in t]
risk = [100 / k for k in ks]                 # 重标识风险上限 1/k
homo = [r["homo_pct"] for r in t]
bg = [r["bg_record_pct"] for r in t]
l2v = [r["l2_viol_pct"] for r in t]

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))

# 左图：隐私-效用权衡曲线
ax = axes[0]
ax.plot(ks, gl, "o-", color="#c0392b", label="信息损失 GL′ (%)", linewidth=2)
ax.set_xscale("log")
ax.set_xlabel("k 值（对数刻度）")
ax.set_ylabel("信息损失 GL′ (%)", color="#c0392b")
ax2 = ax.twinx()
ax2.plot(ks, risk, "s--", color="#2980b9", label="重标识风险上限 1/k (%)", linewidth=2)
ax2.set_ylabel("重标识风险上限 1/k (%)", color="#2980b9")
for x, y in zip(ks, gl):
    ax.annotate(f"{y:.1f}", (x, y), textcoords="offset points", xytext=(0, 8),
                fontsize=8, color="#c0392b")
lines = ax.get_legend_handles_labels() + ax2.get_legend_handles_labels()
ax.legend(lines[0] + lines[2], lines[1] + lines[3], loc="upper left", fontsize=8)
ax.set_title("(a) 隐私-效用权衡曲线")
ax.grid(alpha=0.3)

# 右图：攻击成功率随 k 变化
ax = axes[1]
ax.plot(ks, l2v, "^-", color="#8e44ad", label="l=2 违反等价类比例 (%)")
ax.plot(ks, homo, "o-", color="#e67e22", label="同质组攻击成功率 (%)")
ax.plot(ks, bg, "s-", color="#16a085", label="背景知识攻击涉及记录比例 (%)")
ax.set_xscale("log")
ax.set_xlabel("k 值（对数刻度）")
ax.set_ylabel("百分比 (%)")
ax.set_title("(b) 攻击成功率随 k 的变化（仅 k-匿名防护）")
ax.legend(fontsize=8)
ax.grid(alpha=0.3)

plt.tight_layout()
out = r"C:\Users\书衣\Desktop\作业\2026秋冬课程作业\大数据分析与安全（姚中原）\实验1\tradeoff_curve.png"
fig.savefig(out, dpi=200, bbox_inches="tight")
print("saved:", out)
