import pandas as pd
from datetime import datetime

# 读取成绩单数据
df_score = pd.read_csv("score.csv")

# (1) 计算每个学生总分（英语+高数+计算机）
df_score["总分"] = df_score["高数"] + df_score["英语"] + df_score["计算机"]
print("=== 1. 含总分的成绩单 ===")
print(df_score[["姓名", "高数", "英语", "计算机", "总分"]])

# (2) 按总分划分等级
def get_level(total):
    if total >= 240:
        return "优秀"
    elif total >= 180:
        return "良好"
    else:
        return "一般"

df_score["等级"] = df_score["总分"].apply(get_level)
print("\n=== 2. 成绩等级 ===")
print(df_score[["姓名", "总分", "等级"]])

# (3) 计算年龄（基于当前日期）
today = datetime.now()
def calc_age(birth_str):
    birth = datetime.strptime(birth_str, "%Y/%m/%d")
    age = today.year - birth.year
    return age

df_score["年龄"] = df_score["出生日期"].apply(calc_age)
print("\n=== 3. 学生年龄 ===")
print(df_score[["姓名", "出生日期", "年龄"]])

# (4) 按班级汇总各科平均分
print("\n=== 4. 各班各科平均分 ===")
class_avg = df_score.groupby("班级")[["高数", "英语", "计算机"]].mean()
print(class_avg)

# (5) 每科整体：平均分、最高分、最低分
print("\n=== 5. 各科整体统计 ===")
subjects = ["高数", "英语", "计算机"]
for sub in subjects:
    avg = df_score[sub].mean()
    max_s = df_score[sub].max()
    min_s = df_score[sub].min()
    print(f"{sub}：平均分={avg:.2f} 最高分={max_s} 最低分={min_s}")

