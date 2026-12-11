"""补充统计：用于报告中的若干定量描述。"""

import hashlib
import json

import pandas as pd

from watermark import KEY, GAMMA, EMBED_ATTRS, load_adult, embed_watermark

wm_int = 0xB19B4A6C3D7E2F01
wm_bits = [(wm_int >> (63 - i)) & 1 for i in range(64)]

df = load_adult("adult.csv")
df_marked, modified = embed_watermark(df, KEY, wm_bits, gamma=GAMMA)

mods = pd.DataFrame(modified, columns=["idx", "attr", "old", "new"])
cg = mods[mods.attr == "capital-gain"]
zero_to_one = int(((cg.old == 0) & (cg.new == 1)).sum())

# 原始数据中 capital-gain == 1 的条数
orig_one = int((df["capital-gain"] == 1).sum())

# 每个水印位平均被多少候选元组覆盖
N = int(1 / GAMMA)
cand = [int(hashlib.sha256((str(i) + KEY).encode()).hexdigest(), 16)
        for i in range(1, len(df) + 1)]
cand = [h for h in cand if h % N == 0]
per_bit = len(cand) / len(wm_bits)
bit_counts = [0] * len(wm_bits)
for h in cand:
    bit_counts[(h >> 1) % len(wm_bits)] += 1

# age 被修改 1 个单位的相对误差
age_mod = mods[mods.attr == "age"]
rel = ((age_mod.new - age_mod.old).abs() / age_mod.old).mean() * 100

out = {
    "capital_gain_0_to_1": zero_to_one,
    "orig_capital_gain_eq_1": orig_one,
    "cand_total": len(cand),
    "per_bit": per_bit,
    "bit_counts_min": min(bit_counts),
    "bit_counts_max": max(bit_counts),
    "age_rel_err_pct": rel,
    "gamma_05_cand": sum(1 for i in range(1, len(df) + 1)
                         if int(hashlib.sha256((str(i) + KEY).encode()).hexdigest(), 16) % 2 == 0),
}
print(json.dumps(out, ensure_ascii=False, indent=2))
with open("extra_stats.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
