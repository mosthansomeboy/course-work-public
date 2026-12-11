"""CB 哈希分组水印：嵌入、提取、三类攻击、数据效用评估与可视化。

对应《实验2 数据库水印与所有权追踪》指导书第四章与第五章。
运行方式：python watermark.py
输出：控制台日志、results.json、鲁棒性曲线 robustness.png、效用对比 utility_compare.png
"""

import hashlib
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ---------- 中文字体（Windows） ----------
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

KEY = "BigDataSecurity-2026-ExpB"
GAMMA = 0.3
T_DETECT = 0.75
EMBED_ATTRS = ("age", "fnlwgt", "capital-gain")


# ---------- 步骤一：数据加载与预处理 ----------
def load_adult(path="adult.csv"):
    """读取预处理后的 adult.csv，补自增主键 id。"""
    df = pd.read_csv(path, header=None, skipinitialspace=True)
    df.columns = ["pk", "age", "workclass", "fnlwgt", "education",
                  "capital-gain", "income"]
    df = df.dropna().reset_index(drop=True)
    df["id"] = np.arange(1, len(df) + 1)
    df = df.drop(columns=["pk"])
    return df


# ---------- 步骤二：水印嵌入 ----------
def embed_watermark(df, key, wm_bits, gamma=0.3, embed_attrs=EMBED_ATTRS):
    """在 df 上嵌入水印，返回（含水印数据集, 被修改元组列表）。

    与提取侧的约定：候选元组的 LSB 一律被置为该元组对应的水印位 wm[i]，
    提取时直接比较 LSB 与 wm[i] 即可判定匹配。若只做"翻转 LSB"而不看目标值，
    提取端的比较关系会与嵌入端错位，自验证匹配率会退化到 0.5 附近。
    """
    df_marked = df.copy()
    L = len(wm_bits)
    N = int(1 / gamma)                       # 模数 N = 1/γ
    modified = []

    for idx, row in df_marked.iterrows():
        pk = str(int(row["id"]))
        h = int(hashlib.sha256((pk + key).encode()).hexdigest(), 16)
        if h % N != 0:                       # 非候选元组，跳过
            continue
        mark = h & 1                         # 标记位（用于区分同一水印位的多条元组）
        i = (h >> 1) % L                     # 对应的水印位索引
        target = wm_bits[i] ^ mark           # 标记位参与翻转，等效于 wm[i] 的随机化版本
        # 属性下标不能用 h % len，因为候选元组满足 h % N == 0，N 恰为属性个数时会被锁死
        attr = embed_attrs[(h >> 2) % len(embed_attrs)]
        old_val = int(row[attr])
        if (old_val & 1) != target:          # 只在 LSB 与目标不一致时改动 ±1
            new_val = old_val + 1 if (old_val & 1) == 0 else old_val - 1
            df_marked.at[idx, attr] = new_val
            modified.append((idx, attr, old_val, new_val))

    return df_marked, modified


# ---------- 步骤三：水印提取与验证 ----------
def extract_watermark(df_suspect, key, wm_bits, gamma=0.3, embed_attrs=EMBED_ATTRS):
    """从可疑数据集中提取水印，返回（匹配率 τ, 匹配数, 不匹配数）。"""
    L = len(wm_bits)
    N = int(1 / gamma)
    match = mismatch = 0

    for _, row in df_suspect.iterrows():
        pk = str(int(row["id"]))
        h = int(hashlib.sha256((pk + key).encode()).hexdigest(), 16)
        if h % N != 0:                       # 非候选元组，不参与比对
            continue
        mark = h & 1
        i = (h >> 1) % L
        target = wm_bits[i] ^ mark
        attr = embed_attrs[(h >> 2) % len(embed_attrs)]
        if (int(row[attr]) & 1) == target:
            match += 1
        else:
            mismatch += 1

    total = match + mismatch
    return (match / total if total else 0.0), match, mismatch


# ---------- 三类攻击 ----------
def attack_subset_delete(df, ratio, seed=42):
    rng = np.random.RandomState(seed)
    drop_idx = rng.choice(df.index, size=int(len(df) * ratio), replace=False)
    return df.drop(index=drop_idx).reset_index(drop=True)


def attack_attr_resort(df, seed=42):
    rng = np.random.RandomState(seed)
    cols = [c for c in df.columns if c != "id"]
    rng.shuffle(cols)
    return df[["id"] + cols].sample(frac=1, random_state=seed).reset_index(drop=True)


def attack_insert(df, ratio, seed=42):
    rng = np.random.RandomState(seed)
    n = int(len(df) * ratio)
    max_id = int(df["id"].max())
    rows = [{
        "id": max_id + 1 + i,
        "age": rng.randint(17, 90),
        "workclass": "Private",
        "fnlwgt": rng.randint(10000, 500000),
        "education": "HS-grad",
        "capital-gain": rng.choice([0, 2174, 5178, 7688]),
        "income": "<=50K",
    } for i in range(n)]
    return pd.concat([df, pd.DataFrame(rows)], ignore_index=True)


# ---------- 步骤四：数据效用评估 ----------
PAIRS = {
    "age": ("age", "fnlwgt"),
    "fnlwgt": ("fnlwgt", "capital-gain"),
    "capital-gain": ("capital-gain", "age"),
}


def utility_eval(df_orig, df_marked, attrs=EMBED_ATTRS):
    """均值、标准差按属性统计；相关系数取一个包含该属性的属性对。"""
    rows = []
    for a in attrs:
        m1, m2 = df_orig[a].mean(), df_marked[a].mean()
        s1, s2 = df_orig[a].std(), df_marked[a].std()
        x, y = PAIRS[a]
        c1 = df_orig[x].corr(df_orig[y])
        c2 = df_marked[x].corr(df_marked[y])
        rows.append({
            "attr": a,
            "mean_pct": (m2 - m1) / m1 * 100,
            "std_pct": (s2 - s1) / s1 * 100,
            "corr_pair": f"{x}-{y}",
            "corr_before": c1,
            "corr_after": c2,
            "corr_delta": c2 - c1,
        })
    return rows


# ---------- 步骤五：可视化 ----------
def plot_utility(df, df_marked, out="utility_compare.png"):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), constrained_layout=True)
    axes[0].hist(df["age"], bins=40, alpha=0.6, label="原始数据", color="#5B8DB8")
    axes[0].hist(df_marked["age"], bins=40, alpha=0.6, label="含水印数据", color="#D4A030")
    axes[0].set_xlabel("age")
    axes[0].set_ylabel("频次")
    axes[0].set_title("age 分布对比")
    axes[0].legend()

    axes[1].scatter(df["age"][:3000], df["fnlwgt"][:3000],
                    s=4, alpha=0.4, label="原始", color="#5B8DB8")
    axes[1].scatter(df_marked["age"][:3000], df_marked["fnlwgt"][:3000],
                    s=4, alpha=0.4, label="含水印", color="#D4A030")
    axes[1].set_xlabel("age")
    axes[1].set_ylabel("fnlwgt")
    axes[1].set_title("age × fnlwgt 散点对比")
    axes[1].legend()

    fig.savefig(out, dpi=300)
    plt.close(fig)


def plot_robustness(ratios, curves, out="robustness.png"):
    fig, ax = plt.subplots(figsize=(7.2, 4.4), constrained_layout=True)
    styles = {"子集删除": ("-", "o"), "属性重排": ("-", "s"), "插入稀释": ("-", "^")}
    for name, vals in curves.items():
        ls, mk = styles[name]
        ax.plot([r * 100 for r in ratios], vals, ls, marker=mk,
                linewidth=1.8, markersize=5, label=name)
    ax.axhline(T_DETECT, color="#B03A2E", linestyle="--", linewidth=1.2,
               label="检测阈值 T=0.75")
    ax.set_xlabel("攻击强度 (%)")
    ax.set_ylabel("水印检测率 τ")
    ax.set_title("CB 哈希分组水印在三类攻击下的鲁棒性曲线")
    ax.set_ylim(0.3, 1.02)
    ax.grid(alpha=0.25, linestyle=":")
    ax.legend(loc="lower left")
    fig.savefig(out, dpi=300)
    plt.close(fig)


def main():
    log = []
    log.append(f"数据集加载")
    df = load_adult("adult.csv")
    log.append(f"数据集规模: {len(df)} 条，字段: {list(df.columns)}")
    log.append(df.head().to_string())

    wm_int = 0xB19B4A6C3D7E2F01
    wm_bits = [(wm_int >> (63 - i)) & 1 for i in range(64)]

    # 嵌入
    df_marked, modified = embed_watermark(df, KEY, wm_bits, gamma=GAMMA)
    ratio_mod = len(modified) / len(df)
    log.append(f"被修改元组数: {len(modified)} / {len(df)} = {ratio_mod:.4f}")
    attr_count = pd.Series([m[1] for m in modified]).value_counts().to_dict()
    log.append(f"各属性被修改次数: {attr_count}")
    delta = pd.Series([m[3] - m[2] for m in modified])
    log.append(f"数值改动幅度: |Δ| 均值 = {delta.abs().mean():.4f}, 最大 = {delta.abs().max()}")

    # 自验证
    tau, m, mm = extract_watermark(df_marked, KEY, wm_bits, gamma=GAMMA)
    log.append(f"自验证匹配率 τ = {tau:.4f}  (match={m}, mismatch={mm})")

    # 负样本对照：无密钥提取
    tau_wrong, _, _ = extract_watermark(df_marked, "WrongKey", wm_bits, gamma=GAMMA)
    log.append(f"错误密钥提取 τ = {tau_wrong:.4f}")

    # 数据效用
    util = utility_eval(df, df_marked)
    log.append("数据效用评估:")
    for r in util:
        log.append(f"  {r['attr']:<14}均值变化 {r['mean_pct']:+.6f}%   "
                   f"标准差变化 {r['std_pct']:+.6f}%   "
                   f"corr({r['corr_pair']}) {r['corr_before']:.6f}→{r['corr_after']:.6f} "
                   f"(Δ={r['corr_delta']:+.2e})")

    # 三类攻击
    ratios = [0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70]
    curves = {"子集删除": [], "属性重排": [], "插入稀释": []}
    detail = {"子集删除": [], "属性重排": [], "插入稀释": []}

    for r in ratios:
        d = attack_subset_delete(df_marked, r)
        t, mm_, mmm_ = extract_watermark(d, KEY, wm_bits, gamma=GAMMA)
        curves["子集删除"].append(t)
        detail["子集删除"].append({"ratio": r, "n": len(d), "tau": t,
                                   "match": mm_, "mismatch": mmm_})

    d = attack_attr_resort(df_marked)
    t, mm_, mmm_ = extract_watermark(d, KEY, wm_bits, gamma=GAMMA)
    for r in ratios:
        curves["属性重排"].append(t)
        detail["属性重排"].append({"ratio": r, "n": len(d), "tau": t,
                                   "match": mm_, "mismatch": mmm_})

    for r in ratios:
        d = attack_insert(df_marked, r)
        t, mm_, mmm_ = extract_watermark(d, KEY, wm_bits, gamma=GAMMA)
        curves["插入稀释"].append(t)
        detail["插入稀释"].append({"ratio": r, "n": len(d), "tau": t,
                                   "match": mm_, "mismatch": mmm_})

    log.append("三类攻击检测结果:")
    for name, vals in curves.items():
        log.append(f"  {name}: " + ", ".join(f"{r*100:.0f}%→{v:.4f}" for r, v in zip(ratios, vals)))

    # 候选元组规模（用于解释统计波动）
    N = int(1 / GAMMA)
    n_cand = sum(1 for i in range(1, len(df) + 1)
                 if int(hashlib.sha256((str(i) + KEY).encode()).hexdigest(), 16) % N == 0)
    log.append(f"候选元组数（γ=0.3）: {n_cand}")

    plot_utility(df, df_marked)
    plot_robustness(ratios, curves)

    result = {
        "n_rows": len(df),
        "n_modified": len(modified),
        "ratio_modified": ratio_mod,
        "attr_count": attr_count,
        "tau_self": tau, "match": m, "mismatch": mm,
        "tau_wrong_key": tau_wrong,
        "n_candidate": n_cand,
        "utility": util,
        "ratios": ratios,
        "curves": curves,
        "detail": detail,
    }
    with open("results.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    with open("运行输出.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(log))
    print("\n".join(log))


if __name__ == "__main__":
    main()
