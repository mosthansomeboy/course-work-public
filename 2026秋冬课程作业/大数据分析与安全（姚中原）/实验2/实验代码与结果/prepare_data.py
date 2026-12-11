"""把 UCI Adult 原始数据整理成本实验使用的 adult.csv（7 列，无表头）。

原始 adult.data 共 15 列，本实验只保留 age、workclass、fnlwgt、education、
capital-gain、income 六个字段，并在首列放一个占位 id（后续由 load_adult 重新编号）。
"""

import numpy as np
import pandas as pd

COLS = ["age", "workclass", "fnlwgt", "education", "education-num",
        "marital-status", "occupation", "relationship", "race", "sex",
        "capital-gain", "capital-loss", "hours-per-week", "native-country",
        "income"]

KEEP = ["age", "workclass", "fnlwgt", "education", "capital-gain", "income"]


def main(raw="adult.data", out="adult.csv"):
    df = pd.read_csv(raw, header=None, names=COLS, skipinitialspace=True)
    print(f"原始记录数: {len(df)}")

    df = df[KEEP]
    # 原始数据里缺失值统一标记为 "?"，直接丢弃含缺失值的行
    n_before = len(df)
    df = df.replace("?", np.nan).dropna()
    print(f"剔除缺失值: {n_before} -> {len(df)}")

    df = df.reset_index(drop=True)
    df.insert(0, "pk", np.arange(1, len(df) + 1))

    df.to_csv(out, index=False, header=False)
    print(f"已写出 {out}: {df.shape[0]} 行 × {df.shape[1]} 列")


if __name__ == "__main__":
    import sys

    main(*sys.argv[1:3])
