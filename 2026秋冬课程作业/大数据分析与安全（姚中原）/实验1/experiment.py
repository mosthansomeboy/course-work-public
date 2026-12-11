# -*- coding: utf-8 -*-
"""
实验1：数据脱敏与 k-匿名 —— 完整实验脚本
大数据分析与安全 课程
基于 UCI Adult 数据集：k-匿名化、l-多样性、t-接近性、三类攻击与信息损失评估
"""
import json
import numpy as np
import pandas as pd
from scipy.stats import wasserstein_distance

RESULT = {}  # 汇总所有实验结果，最后导出为 JSON

# ---------- 步骤一：数据加载与预处理 ----------
def load_adult(path):
    df = pd.read_csv(path, skipinitialspace=True, na_values=["?"], header=None)
    df.columns = ["age", "workclass", "fnlwgt", "education", "education-num",
                  "marital-status", "occupation", "relationship", "race", "sex",
                  "capital-gain", "capital-loss", "hours-per-week",
                  "native-country", "income"]
    df = df[["age", "workclass", "education", "native-country", "income"]].copy()
    df = df.dropna().reset_index(drop=True)
    df.insert(0, "id", np.arange(1, len(df) + 1))
    df["workclass"] = df["workclass"].replace({
        "Self-emp-not-inc": "Self-emp", "Self-emp-inc": "Self-emp",
        "Federal-gov": "Gov", "Local-gov": "Gov", "State-gov": "Gov"})
    df["education"] = df["education"].replace({
        "HS-grad": "HS", "11th": "HS", "12th": "HS", "9th": "HS", "10th": "HS",
        "7th-8th": "HS", "5th-6th": "HS", "1st-4th": "HS", "Preschool": "HS",
        "Some-college": "College", "Assoc-voc": "College", "Assoc-acdm": "College",
        "Bachelors": "Bachelor",
        "Masters": "Master", "Prof-school": "Master", "Doctorate": "Doctorate"})
    df["native-country"] = df["native-country"].replace({
        "United-States": "North-America", "Mexico": "North-America", "Canada": "North-America",
        "Philippines": "Asia", "India": "Asia", "China": "Asia", "Japan": "Asia",
        "Germany": "Europe", "England": "Europe", "Italy": "Europe"})
    df["native-country"] = df["native-country"].fillna("Other")
    return df

# ---------- 泛化层级 ----------
# age: L0 原值 / L1 10岁区间 / L2 20岁区间 / L3 [<=40],[40+] / L4 *
# workclass: L0 {Private,Gov,Self-emp} / L1 {Gov+Self-emp→Non-private} / L2 *
# education: L0 {HS,College,Bachelor,Master,Doctorate} / L1 {Master+Doctorate→Postgrad}
#            / L2 {Bachelor+Postgrad→Higher-ed} / L3 *
# native-country: L0 {North-America,Asia,Europe,Other} / L1 {Asia+Europe+Other→International} / L2 *
MAX_LVL = {"age": 4, "workclass": 2, "education": 3, "native-country": 2}

def generalize_age(age, level):
    if level == 0:
        return age
    if level == 1:
        return f"[{(age // 10) * 10}-{(age // 10) * 10 + 9}]"
    if level == 2:
        return f"[{(age // 20) * 20}-{(age // 20) * 20 + 19}]"
    if level == 3:
        return "[<=40]" if age <= 40 else "[40+]"
    return "*"

def generalize_value(val, attr, level):
    if attr == "age":
        return generalize_age(val, level)
    if level == 0:
        return val
    if attr == "workclass" and level == 1:
        return "Non-private" if val in ("Gov", "Self-emp") else val
    if attr == "education" and level == 1:
        return "Postgrad" if val in ("Master", "Doctorate") else val
    if attr == "education" and level == 2:
        return "Higher-ed" if val in ("Bachelor", "Postgrad") else val
    if attr == "native-country" and level == 1:
        return "International" if val in ("Asia", "Europe", "Other") else val
    return "*"  # 各属性最大层级均收束为 *

def apply_anonymization(df, qi_attrs, levels):
    df_anon = df.copy()
    for attr, lvl in zip(qi_attrs, levels):
        df_anon[attr] = df_anon[attr].apply(lambda v: generalize_value(v, attr, lvl))
    return df_anon

def check_k_anonymity(df_anon, qi_attrs, k):
    groups = df_anon.groupby(qi_attrs, observed=True).size()
    return groups.min() >= k, groups

# ---------- 信息损失 ----------
def generalization_loss(df_orig, df_anon, qi_attrs):
    """GL：数值属性按区间宽度/全域宽度；分类属性：* 记 1，单层合并记 0.5，原值记 0"""
    total_loss, n = 0.0, len(df_orig)
    for attr in qi_attrs:
        if attr == "age":
            orig_range = df_orig[attr].max() - df_orig[attr].min()
            for av in df_anon[attr]:
                if av == "*":
                    total_loss += 1.0
                elif isinstance(av, str) and av.startswith("["):
                    try:
                        s = av.strip("[]")
                        if s.startswith("<="):
                            lo, hi = 17, 40          # age 最小值 17
                        elif s.endswith("+"):
                            lo, hi = 41, 90          # age 最大值 90
                        else:
                            parts = s.split("-")
                            lo, hi = int(parts[0]), int(parts[1])
                        total_loss += (hi - lo + 1) / orig_range
                    except Exception:
                        total_loss += 1.0
                else:
                    total_loss += 0.0
        else:
            for av in df_anon[attr]:
                if av == "*":
                    total_loss += 1.0
                elif av in ("Non-private", "Postgrad", "Higher-ed", "International"):
                    total_loss += 0.5   # 部分泛化，记录部分损失
                else:
                    total_loss += 0.0
    return total_loss / (n * len(qi_attrs))

def discernibility_metric(df_anon, qi_attrs):
    groups = df_anon.groupby(qi_attrs, observed=True).size()
    return int(sum(size * size for size in groups))

# ---------- l-多样性 / t-接近性 ----------
def check_l_diversity(df_anon, qi_attrs, sa, l):
    groups = df_anon.groupby(qi_attrs, observed=True)
    total = len(groups)
    violated = sum(1 for _, g in groups if g[sa].nunique() < l)
    return violated == 0, violated / total

def check_t_closeness(df_anon, qi_attrs, sa, t):
    global_dist = df_anon[sa].value_counts(normalize=True).to_dict()
    all_values = list(global_dist.keys())
    g_global = np.array([global_dist[v] for v in all_values])
    groups = df_anon.groupby(qi_attrs, observed=True)
    n_satisfy, max_emd = 0, 0.0
    for _, g in groups:
        counts = g[sa].value_counts(normalize=True).to_dict()
        g_dist = np.array([counts.get(v, 0.0) for v in all_values])
        emd = wasserstein_distance(g_global, g_dist)
        if emd <= t:
            n_satisfy += 1
        if emd > max_emd:
            max_emd = emd
    return n_satisfy / len(groups), max_emd

# ---------- 三类攻击 ----------
def homogeneity_attack(df_anon, qi_attrs, sa):
    groups = df_anon.groupby(qi_attrs, observed=True)
    inferred = sum(len(g) for _, g in groups if g[sa].nunique() == 1)
    return inferred / len(df_anon)

def background_knowledge_attack(df_anon, qi_attrs, sa, threshold=0.7):
    global_ratio = df_anon[sa].value_counts(normalize=True).max()
    groups = df_anon.groupby(qi_attrs, observed=True)
    n_atk_groups, n_atk_records = 0, 0
    for _, g in groups:
        ratio = g[sa].value_counts(normalize=True).max()
        if ratio >= threshold and ratio > global_ratio + 0.1:
            n_atk_groups += 1
            n_atk_records += len(g)
    return n_atk_groups / len(groups), n_atk_records / len(df_anon)

def simulate_voter_data(df, n=5000, seed=42):
    rng = np.random.RandomState(seed)
    sample = df.sample(n=n, random_state=seed).copy()
    first_names = ["张", "王", "李", "赵", "刘", "陈", "杨", "黄", "周", "吴"]
    last_names = ["伟", "芳", "娜", "敏", "静", "强", "磊", "军", "洋", "勇"]
    sample["name"] = [rng.choice(first_names) + rng.choice(last_names) for _ in range(n)]
    sample["gender"] = rng.choice(["M", "F"], size=n)
    return sample[["name", "age", "gender", "native-country"]].reset_index(drop=True)

def linkage_attack(voter_df, df_anon, age_level, qi_attrs):
    """对每条选民记录，在脱敏数据集中寻找泛化后 QI 匹配的等价类；唯一命中即重标识成功"""
    # 建立脱敏数据集的 (age_bin, country) → 等价类大小 索引（选民数据仅含 age/country）
    key = df_anon.groupby(
        [df_anon["age"].astype(str), df_anon["native-country"]], observed=True).size()
    success, unique = 0, 0
    for _, voter in voter_df.iterrows():
        age_bin = generalize_age(voter["age"], age_level)
        k = (str(age_bin), voter["native-country"])
        size = key.get(k, 0)
        if size == 1:
            unique += 1
            success += 1
        elif size == 0:
            # country 被泛化为 International/* 时，在粗粒度上匹配
            size_all = key[key.index.map(lambda idx: idx[0] == str(age_bin))].sum()
            if size_all == 1:
                success += 1
    return success / len(voter_df)

# ================= 主程序 =================
if __name__ == "__main__":
    import itertools, io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        data_path = r"C:\Users\书衣\AppData\Local\Temp\adult\adult.data"
        df = load_adult(data_path)
        print(f"步骤一 | 数据集规模: {len(df)} 条")
        print(df.head().to_string())
        RESULT["n_records"] = int(len(df))
        RESULT["head"] = df.head().to_dict("records")
        RESULT["income_dist"] = df["income"].value_counts(normalize=True).round(4).to_dict()

        QI = ["age", "workclass", "education", "native-country"]
        SA = "income"

        # ---- 步骤二：k-匿名化（检查点：仅 age 层级1）----
        df_chk = apply_anonymization(df, QI, [1, 0, 0, 0])
        ok, groups = check_k_anonymity(df_chk, QI, 5)
        print(f"\n步骤二检查点 | 仅 age 泛化到层级1: 满足 k=5? {ok}; 最小等价类 = {groups.min()}")
        RESULT["chk_min_group_lvl1"] = int(groups.min())

        # ---- 泛化 + 抑制联合搜索 ----
        # 对每种层级组合（age 0-4，workclass 0-2，education 0-3，country 0-2，共 180 种）：
        #   1) 泛化后按 QI 分组，抑制所有大小 < k 的等价类（被抑制记录的 4 个 QI 计为全损失）
        #   2) GL' = (泛化损失 + 抑制损失) / (n * |QI|)，为每个 k 选择 GL' 最小的方案
        level_options = [range(MAX_LVL[a] + 1) for a in QI]
        combos = []
        for levels in itertools.product(*level_options):
            df_anon = apply_anonymization(df, QI, list(levels))
            sizes = df_anon.groupby(QI, observed=True).size()
            gl_raw = generalization_loss(df, df_anon, QI) * len(df) * len(QI)
            combos.append({"levels": list(levels), "sizes": sizes,
                           "n_groups": int(len(sizes)), "gl_raw": gl_raw, "df_anon": df_anon})
        print(f"共枚举 {len(combos)} 种泛化方案（泛化+抑制联合寻优）")

        k_values = [2, 5, 10, 20, 50]
        table_rows = []
        chosen = {}
        for k in k_values:
            best, best_glp, best_kept = None, None, None
            for c in combos:
                kept = c["sizes"][c["sizes"] >= k]
                supp_n = len(df) - int(kept.sum())
                glp = (c["gl_raw"] + supp_n * len(QI)) / (len(df) * len(QI))
                if best_glp is None or glp < best_glp:
                    best, best_glp, best_kept = c, glp, kept
            # 构造发布数据集：抑制大小 < k 的等价类
            df_anon = best["df_anon"]
            df_pub = df_anon.set_index(QI).loc[best_kept.index].reset_index()
            dm = discernibility_metric(df_pub, QI)
            supp_rate = 1 - len(df_pub) / len(df)
            ok_l2, viol2 = check_l_diversity(df_pub, QI, SA, 2)
            homo = homogeneity_attack(df_pub, QI, SA)
            bg_g, bg_r = background_knowledge_attack(df_pub, QI, SA)
            _, viol3 = check_l_diversity(df_pub, QI, SA, 3)
            _, max_emd = check_t_closeness(df_pub, QI, SA, 0.3)
            print(f"\nk={k} | 方案层级 {best['levels']} | 抑制率 {supp_rate*100:.2f}% | "
                  f"发布 {len(df_pub)} 条 / {best['n_groups']} 组中的 {len(best_kept)} 组")
            print(f"  GL'={best_glp*100:.2f}%  DM={dm}  l=2 满足? {ok_l2} "
                  f"(违反 {viol2*100:.2f}%)  l=3 违反 {viol3*100:.2f}%  最大EMD={max_emd:.4f}")
            print(f"  同质组攻击={homo*100:.2f}%  背景知识攻击(等价类/记录)="
                  f"{bg_g*100:.2f}%/{bg_r*100:.2f}%")
            table_rows.append({
                "k": k, "levels": best["levels"], "glp_pct": round(best_glp*100, 2),
                "supp_rate_pct": round(supp_rate*100, 2), "n_pub": int(len(df_pub)),
                "n_groups": int(len(best_kept)), "dm": dm,
                "l2_ok": bool(ok_l2), "l2_viol_pct": round(viol2*100, 2),
                "l3_viol_pct": round(viol3*100, 2), "max_emd": round(max_emd, 4),
                "homo_pct": round(homo*100, 2), "bg_group_pct": round(bg_g*100, 2),
                "bg_record_pct": round(bg_r*100, 2)})
            chosen[k] = (df_pub, best["levels"])
        RESULT["k_table"] = table_rows

        # ---- 步骤四：l-多样性检验（在 k=5 方案上，l=2/3/5）----
        df_pub5, lvl5 = chosen[5]
        print("\n步骤四 | 在 k=5 方案上检验 l-多样性")
        l_rows = []
        for l in [2, 3, 5]:
            ok_l, v_ratio = check_l_diversity(df_pub5, QI, SA, l)
            print(f"  l={l}: 满足? {ok_l}; 违反等价类比例: {v_ratio*100:.2f}%")
            l_rows.append({"l": l, "ok": bool(ok_l), "viol_pct": round(v_ratio*100, 2)})
        RESULT["l_rows"] = l_rows

        # ---- 步骤五：t-接近性检验（在 k=5 方案上，t=0.1/0.2/0.3）----
        print("\n步骤五 | 在 k=5 方案上检验 t-接近性")
        t_rows = []
        for t in [0.1, 0.2, 0.3]:
            ratio, max_emd = check_t_closeness(df_pub5, QI, SA, t)
            print(f"  t={t}: 满足比例 {ratio*100:.2f}%; 最大 EMD = {max_emd:.4f}")
            t_rows.append({"t": t, "satisfy_pct": round(ratio*100, 2),
                           "max_emd": round(max_emd, 4)})
        RESULT["t_rows"] = t_rows

        # ---- 攻击一：重标识攻击（在 k=5 方案上）----
        voter_df = simulate_voter_data(df, n=5000, seed=42)
        rate = linkage_attack(voter_df, df_pub5, lvl5[0], QI)
        print(f"\n攻击一 | 重标识攻击（在 k=5 方案上, 5000条模拟选民数据）: "
              f"成功率 {rate*100:.2f}%（理论上限 1/k = {100/5:.0f}%）")
        RESULT["linkage_pct"] = round(rate*100, 2)

        # 对照组：对未脱敏数据做同样的链接攻击
        rate_orig = linkage_attack(voter_df, df, 0, QI)
        print(f"       对照组（未脱敏数据）: 成功率 {rate_orig*100:.2f}%")
        RESULT["linkage_orig_pct"] = round(rate_orig*100, 2)

    print(buf.getvalue())
    out_log = r"C:\Users\书衣\Desktop\作业\2026秋冬课程作业\大数据分析与安全（姚中原）\实验1\run_output.txt"
    with open(out_log, "w", encoding="utf-8") as f:
        f.write(buf.getvalue())
    with open(r"C:\Users\书衣\Desktop\作业\2026秋冬课程作业\大数据分析与安全（姚中原）\实验1\results.json", "w", encoding="utf-8") as f:
        json.dump(RESULT, f, ensure_ascii=False, indent=2, default=str)
    print("结果已保存")
