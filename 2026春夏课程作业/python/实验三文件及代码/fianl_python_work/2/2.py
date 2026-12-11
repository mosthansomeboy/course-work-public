import pandas as pd
import os

file_path = "users.csv"
print("当前工作目录：", os.getcwd())

# 读取数据
df = pd.read_csv(file_path)
print("=== 数据前5行 ===")
print(df.head())

# 按职业分组求平均年龄
print("\n=== 各职业平均年龄 ===")
avg_age = df.groupby("occupation")["age"].mean()
print(avg_age)

# 各职业男性占比（升序）
df["is_male"] = (df["gender"] == "M")
male_ratio = df.groupby("occupation")["is_male"].mean().sort_values()
print("\n=== 各职业男性占比 ===")
print(male_ratio)

# 各职业最大/最小年龄
age_stats = df.groupby("occupation")["age"].agg(["min", "max"])
print("\n=== 各职业年龄极值 ===")
print(age_stats)