# -*- coding: utf-8 -*-
"""将实验真实结果填入报告模板，生成 实验1实验报告.docx"""
import shutil
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = r"C:\Users\书衣\Desktop\作业\2026秋冬课程作业\大数据分析与安全（姚中原）\实验1"
TEMPLATE = r"C:\Users\书衣\Desktop\作业\2026秋冬课程作业\大数据分析与安全（姚中原）\实验1_数据脱敏与k-匿名_实验报告模板.docx"
TARGET = BASE + r"\实验1_数据脱敏与k-匿名_实验报告.docx"
FIG = BASE + r"\tradeoff_curve.png"

shutil.copy(TEMPLATE, TARGET)
doc = Document(TARGET)


def set_run_font(run, ascii_font, ea_font, size, bold=False):
    run.font.name = ascii_font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = None  # 继承主题黑
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), ascii_font)
    rFonts.set(qn("w:hAnsi"), ascii_font)
    rFonts.set(qn("w:eastAsia"), ea_font)


def add_body(ph, text, indent=True, bold=False):
    p = ph.insert_paragraph_before("")
    run = p.add_run(text)
    set_run_font(run, "Times New Roman", "宋体", 12, bold)
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(4)
    pf.line_spacing = 1.5
    if indent:
        pf.first_line_indent = Pt(24)
    return p


def add_code(ph, code_text):
    lines = code_text.strip("\n").split("\n")
    for line in lines:
        p = ph.insert_paragraph_before("")
        run = p.add_run(line if line else " ")
        set_run_font(run, "Consolas", "宋体", 9)
        pf = p.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        pf.first_line_indent = Pt(0)
        # 浅灰底纹
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:fill"), "F2F2F2")
        p._p.get_or_add_pPr().append(shd)
    # 代码块后留一点间距
    tail = ph.insert_paragraph_before("")
    tail.paragraph_format.space_after = Pt(4)
    tail.paragraph_format.space_before = Pt(0)
    run = tail.add_run("")
    run.font.size = Pt(4)


def add_out(ph, out_text, note=None):
    add_code(ph, out_text)
    if note:
        add_body(ph, note)


def find_ph(text_startswith):
    for p in doc.paragraphs:
        if p.text.strip().startswith(text_startswith):
            return p
    raise RuntimeError("未找到占位段落: " + text_startswith)


def remove(ph):
    ph._element.getparent().remove(ph._element)


# ---------------- 头部信息表：填提交日期 ----------------
t0 = doc.tables[0]
t0.rows[2].cells[3].text = "2026年11月30日"
for cell in t0.rows[2].cells[3].paragraphs[0].runs:
    set_run_font(cell, "Times New Roman", "宋体", 12)

# ---------------- 二、实验环境 ----------------
ph = find_ph("✎ 操作系统")
add_body(ph, "操作系统：Windows 11 家庭中文版（64 位，内核版本 26200），无独立显卡要求，普通笔记本环境。", indent=False)
remove(ph)

ph = find_ph("✎ Python 版本")
add_body(ph, "Python 版本：Python 3.13.18（pip 26.0）。", indent=False)
remove(ph)

ph = find_ph("✎ 关键库版本")
add_body(ph, "关键库版本（pip freeze 摘要）：pandas==3.1.1、numpy==2.5.5、scipy==1.18.1、matplotlib==3.11.1。", indent=False)
add_body(ph, "数据集：UCI Adult（adult.data），原始 32561 行，去除含缺失值记录后保留 30169 条。income 全局分布：<=50K 占约 76%，>50K 占约 24%。", indent=False)
remove(ph)

# ---------------- 三、实验步骤 ----------------
# 3.1
CODE1 = '''
import pandas as pd
import numpy as np

# 加载数据集（UCI Adult，" ?"标记缺失值）
df = pd.read_csv("adult.data", skipinitialspace=True, na_values=["?"], header=None)
df.columns = ["age", "workclass", "fnlwgt", "education", "education-num",
              "marital-status", "occupation", "relationship", "race", "sex",
              "capital-gain", "capital-loss", "hours-per-week", "native-country", "income"]
df = df[["age", "workclass", "education", "native-country", "income"]].copy()
df = df.dropna().reset_index(drop=True)          # 去除含缺失值记录
df.insert(0, "id", np.arange(1, len(df) + 1))     # 自增主键

# 简化分类取值，便于设计泛化层级
df["workclass"] = df["workclass"].replace({
    "Self-emp-not-inc": "Self-emp", "Self-emp-inc": "Self-emp",
    "Federal-gov": "Gov", "Local-gov": "Gov", "State-gov": "Gov"})
df["education"] = df["education"].replace({
    "HS-grad": "HS", "11th": "HS", "12th": "HS", "9th": "HS", "10th": "HS",
    "7th-8th": "HS", "5th-6th": "HS", "1st-4th": "HS", "Preschool": "HS",
    "Some-college": "College", "Assoc-voc": "College", "Assoc-acdm": "College",
    "Bachelors": "Bachelor", "Masters": "Master", "Prof-school": "Master",
    "Doctorate": "Doctorate"})
df["native-country"] = df["native-country"].replace({
    "United-States": "North-America", "Mexico": "North-America", "Canada": "North-America",
    "Philippines": "Asia", "India": "Asia", "China": "Asia", "Japan": "Asia",
    "Germany": "Europe", "England": "Europe", "Italy": "Europe"}).fillna("Other")

print(f"数据集规模: {len(df)} 条")
print(df.head())
'''
ph = find_ph("▼ 在此粘贴你运行的代码")  # 第一个（3.1）
add_code(ph, CODE1)
remove(ph)

OUT1 = '''
数据集规模: 30169 条
   id  age workclass education native-country income
0   1   39       Gov  Bachelor  North-America  <=50K
1   2   50  Self-emp  Bachelor  North-America  <=50K
2   3   38   Private        HS  North-America  <=50K
3   4   53   Private        HS  North-America  <=50K
4   5   28   Private  Bachelor           Cuba  <=50K
'''
ph = find_ph("✎ 实验结果输出（数据集规模、前 5 行预览）")
add_out(ph, OUT1, "检查点通过：数据集规模 30169 条（>30000），前 5 行正确显示简化后的 workclass、education 与 native-country 取值；income 为二元敏感属性。")
remove(ph)

# 3.2
CODE2 = '''
def generalize_age(age, level):
    """age 泛化：L0 原值 / L1 十岁区间 / L2 二十岁区间 / L3 [<=40],[40+] / L4 *"""
    if level == 0: return age
    if level == 1: return f"[{(age // 10) * 10}-{(age // 10) * 10 + 9}]"
    if level == 2: return f"[{(age // 20) * 20}-{(age // 20) * 20 + 19}]"
    if level == 3: return "[<=40]" if age <= 40 else "[40+]"
    return "*"

def generalize_value(val, attr, level):
    """分类属性泛化：L1 部分取值合并，最大层级收束为 *"""
    if attr == "age": return generalize_age(val, level)
    if level == 0: return val
    if attr == "workclass" and level == 1:
        return "Non-private" if val in ("Gov", "Self-emp") else val
    if attr == "education" and level == 1:
        return "Postgrad" if val in ("Master", "Doctorate") else val
    if attr == "education" and level == 2:
        return "Higher-ed" if val in ("Bachelor", "Postgrad") else val
    if attr == "native-country" and level == 1:
        return "International" if val in ("Asia", "Europe", "Other") else val
    return "*"

def apply_anonymization(df, qi_attrs, levels):
    """按 levels 对各准标识符整体泛化"""
    df_anon = df.copy()
    for attr, lvl in zip(qi_attrs, levels):
        df_anon[attr] = df_anon[attr].apply(lambda v: generalize_value(v, attr, lvl))
    return df_anon

def check_k_anonymity(df_anon, qi_attrs, k):
    groups = df_anon.groupby(qi_attrs, observed=True).size()
    return groups.min() >= k, groups

# 检查点：仅对 age 泛化到层级 1，检验是否满足 k=5
QI = ["age", "workclass", "education", "native-country"]
df_chk = apply_anonymization(df, QI, [1, 0, 0, 0])
ok, groups = check_k_anonymity(df_chk, QI, 5)
print(f"满足 k=5? {ok}; 最小等价类大小: {groups.min()}")
'''
ph = find_ph("▼ 在此粘贴你运行的代码")
add_code(ph, CODE2)
remove(ph)

OUT2 = '''
满足 k=5? False; 最小等价类大小: 1
'''
ph = find_ph("✎实验结果输出（最小等价类大小、是否满足 k=5）")
add_out(ph, OUT2,
    "仅将 age 泛化到十岁区间时最小等价类仍为 1，不满足 k=5。因此本实验采用泛化与抑制相结合的策略："
    "枚举全部 180 种层级组合（age 5 级 × workclass 3 级 × education 4 级 × native-country 3 级），"
    "对每种组合抑制所有大小小于 k 的等价类，以总信息损失 GL′ 最小为目标为每个 k 选取方案（见步骤三）。")
remove(ph)

# 3.3
CODE3 = '''
def generalization_loss(df_orig, df_anon, qi_attrs):
    """GL：数值属性按区间宽度/全域宽度；分类属性：* 记 1，部分合并记 0.5，原值记 0"""
    total_loss, n = 0.0, len(df_orig)
    for attr in qi_attrs:
        if attr == "age":
            orig_range = df_orig[attr].max() - df_orig[attr].min()
            for av in df_anon[attr]:
                if av == "*": total_loss += 1.0
                elif isinstance(av, str) and av.startswith("["):
                    # 解析 [lo-hi] / [<=40] / [40+] 三种区间并计算宽度占比
                    ...
                else: total_loss += 0.0
        else:
            for av in df_anon[attr]:
                if av == "*": total_loss += 1.0
                elif av in ("Non-private", "Postgrad", "Higher-ed", "International"):
                    total_loss += 0.5
                else: total_loss += 0.0
    return total_loss / (n * len(qi_attrs))

def discernibility_metric(df_anon, qi_attrs):
    """DM：每条记录的代价 = 其所属等价类大小"""
    groups = df_anon.groupby(qi_attrs, observed=True).size()
    return int(sum(size * size for size in groups))

# 泛化 + 抑制联合寻优：k=2/5/10/20/50
for k in [2, 5, 10, 20, 50]:
    best, best_glp = None, None
    for levels in itertools.product(*level_options):        # 180 种组合
        df_anon = apply_anonymization(df, QI, list(levels))
        sizes = df_anon.groupby(QI, observed=True).size()
        gl_raw = generalization_loss(df, df_anon, QI) * len(df) * len(QI)
        kept = sizes[sizes >= k]                            # 保留大小>=k 的等价类
        supp_n = len(df) - int(kept.sum())                  # 被抑制记录数
        glp = (gl_raw + supp_n * len(QI)) / (len(df) * len(QI))  # 含抑制损失
        if best_glp is None or glp < best_glp:
            best, best_glp = (levels, kept, df_anon), glp
    # 对最优方案输出 GL′/DM 及后续攻击与多样性指标
'''
ph = find_ph("▼ 在此粘贴你运行的代码")
add_code(ph, CODE3)
remove(ph)

OUT3 = '''
k=2  | 方案层级 [0, 0, 0, 0] | 抑制率 4.08% | 发布 28937 条 / 1055 组 | GL'=4.08%  DM=3,845,567
k=5  | 方案层级 [1, 0, 0, 0] | 抑制率 3.14% | 发布 29221 条 / 196 组  | GL'=6.57%  DM=34,928,293
k=10 | 方案层级 [1, 0, 0, 0] | 抑制率 4.52% | 发布 28805 条 / 130 组  | GL'=7.95%  DM=34,925,547
k=20 | 方案层级 [1, 0, 0, 1] | 抑制率 5.73% | 发布 28439 条 / 91 组   | GL'=9.45%  DM=34,928,271
k=50 | 方案层级 [1, 0, 0, 0] | 抑制率 9.14% | 发布 27413 条 / 60 组   | GL'=12.56% DM=34,891,775
'''
ph = find_ph("✎ 实验结果输出（不同 k 值下的 GL 与 DM）")
add_out(ph, OUT3,
    "检查点基本吻合：GL′ 随 k 增大从 4.08% 单调上升至 12.56%，k=5 时 GL′=6.57% 落在指导书预期的 5%–15% 区间。"
    "k=2 时无需泛化、仅靠抑制即可满足，故等价类保持细粒度，DM 最小；k≥5 后 age 泛化到十岁区间，等价类数量级收缩，"
    "DM 跳升约一个数量级；k=20 时单纯加大抑制已不划算，寻优改为将 native-country 泛化到层级 1（合并为 International）。")
remove(ph)

# 3.4
CODE4 = '''
def check_l_diversity(df_anon, qi_attrs, sa, l):
    """检查每个等价类 SA 取值数是否 >= l，返回是否满足与违反等价类比例"""
    groups = df_anon.groupby(qi_attrs, observed=True)
    violated = sum(1 for _, g in groups if g[sa].nunique() < l)
    return violated == 0, violated / len(groups)

# 在 k=5 的发布数据集上检验 l=2, 3, 5
for l in [2, 3, 5]:
    ok_l, v_ratio = check_l_diversity(df_pub5, QI, "income", l)
    print(f"l={l}: 满足? {ok_l}; 违反等价类比例: {v_ratio*100:.2f}%")
'''
ph = find_ph("▼ 在此粘贴你运行的代码")
add_code(ph, CODE4)
remove(ph)

OUT4 = '''
l=2: 满足? False; 违反等价类比例: 26.53%
l=3: 满足? False; 违反等价类比例: 100.00%
l=5: 满足? False; 违反等价类比例: 100.00%
'''
ph = find_ph("✎ 实验结果输出（l=2/3/5 的违反等价类比例）")
add_out(ph, OUT4,
    "满足 k-匿名不等于满足 l-多样性：k=5 方案中仍有 26.53% 的等价类 income 取值唯一，构成同质组。"
    "l=3 与 l=5 全部违反，原因在于 income 只有两个取值（>50K / <=50K），l>2 在数学上不可能满足——"
    "这说明 l-多样性对低基数敏感属性存在天然局限，若要演示更高 l 值需换用高基数敏感属性（如 occupation）。")
remove(ph)

# 3.5
CODE5 = '''
from scipy.stats import wasserstein_distance

def check_t_closeness(df_anon, qi_attrs, sa, t):
    """检查每个等价类 SA 分布与全局分布的 EMD 是否 <= t"""
    global_dist = df_anon[sa].value_counts(normalize=True).to_dict()
    all_values = list(global_dist.keys())
    g_global = np.array([global_dist[v] for v in all_values])
    groups = df_anon.groupby(qi_attrs, observed=True)
    n_satisfy, max_emd = 0, 0.0
    for _, g in groups:
        counts = g[sa].value_counts(normalize=True).to_dict()
        g_dist = np.array([counts.get(v, 0.0) for v in all_values])  # 补齐缺失取值
        emd = wasserstein_distance(g_global, g_dist)
        if emd <= t: n_satisfy += 1
        max_emd = max(max_emd, emd)
    return n_satisfy / len(groups), max_emd

for t in [0.1, 0.2, 0.3]:
    ratio, max_emd = check_t_closeness(df_pub5, QI, "income", t)
    print(f"t={t}: 满足比例 {ratio*100:.2f}%; 最大 EMD = {max_emd:.4f}")
'''
ph = find_ph("▼ 在此粘贴你运行的代码")
add_code(ph, CODE5)
remove(ph)

OUT5 = '''
t=0.1: 满足比例 36.22%; 最大 EMD = 0.2514
t=0.2: 满足比例 63.78%; 最大 EMD = 0.2514
t=0.3: 满足比例 100.00%; 最大 EMD = 0.2514
'''
ph = find_ph("✎实验结果输出（t=0.1/0.2/0.3 的满足比例与最大 EMD）")
add_out(ph, OUT5,
    "t 越小约束越严格：t=0.1 时仅 36.22% 的等价类满足，t=0.3 时全部满足，最大 EMD 为 0.2514。"
    "income 只有二元取值，分布空间仅一维，等价类分布与全局分布的 EMD 上界天然受限，因此 t-接近性比高基数敏感属性更容易满足；"
    "这也解释了为什么大量等价类在 t=0.2 时即可通过检验。")
remove(ph)

# ---------------- 四、实验结果表格 ----------------
t1 = doc.tables[1]
assert "k 值" in t1.rows[0].cells[0].text
T1 = [
    ["2", "4.08", "3,845,567", "9.41", "38.07", "否（违反 33.27%）"],
    ["5", "6.57", "34,928,293", "2.82", "41.58", "否（违反 26.53%）"],
    ["10", "7.95", "34,925,547", "2.16", "41.35", "否（违反 14.62%）"],
    ["20", "9.45", "34,928,271", "1.61", "41.00", "否（违反 6.59%）"],
    ["50", "12.56", "34,891,775", "1.07", "41.31", "否（违反 1.67%）"],
]
for r, vals in zip(t1.rows[1:], T1):
    for c, v in zip(r.cells, vals):
        c.text = v
        for p in c.paragraphs:
            p.paragraph_format.first_line_indent = Pt(0)
            for run in p.runs:
                set_run_font(run, "Times New Roman", "宋体", 10.5)

t2 = doc.tables[2]
assert "攻击类型" in t2.rows[0].cells[0].text
T2 = [
    ["重标识攻击", "定位个体", "0.00%（≤1/k=20%）", "≤1/k", "≤1/k"],
    ["同质组攻击", "推断 SA", "2.82%（k=5），9.41%（k=2）", "≤1/l=1/2", "≤1/l=1/2"],
    ["背景知识攻击", "推断 SA", "41.58%（涉及记录比例）", "仍可成功（不约束分布）", "低（约束分布偏移）"],
]
for r, vals in zip(t2.rows[1:], T2):
    for c, v in zip(r.cells, vals):
        c.text = v
        for p in c.paragraphs:
            p.paragraph_format.first_line_indent = Pt(0)
            for run in p.runs:
                set_run_font(run, "Times New Roman", "宋体", 10.5)

# ---------------- 图 1 + 攻击一结果（插入在“五、讨论与分析”标题前）----------------
ph = None
for p in doc.paragraphs:
    if p.text.strip().startswith("五、讨论与分析"):
        ph = p
        break
assert ph is not None

add_body(ph, "攻击一（重标识攻击）：在 k=5 方案上以 5000 条模拟选民数据（含姓名、年龄、国籍）实施链接攻击，"
             "脱敏数据集上成功率为 0.00%，低于理论上限 1/k=20%；对照组（未脱敏原始数据）成功率为 1.38%。"
             "说明 k-匿名有效抵御了链接攻击。")
add_body(ph, "将不同 k 值下的信息损失（GL′）、重标识风险（1/k）与攻击成功率汇总为隐私-效用权衡曲线，如图 1 所示。")

pic_p = ph.insert_paragraph_before("")
pic_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
pic_p.add_run().add_picture(FIG, width=Cm(15.5))

cap = ph.insert_paragraph_before("")
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = cap.add_run("图 1  不同 k 值下的隐私-效用权衡曲线与攻击成功率变化")
set_run_font(r, "Times New Roman", "宋体", 10.5)
cap.paragraph_format.space_before = Pt(4)
cap.paragraph_format.space_after = Pt(8)

# ---------------- 五、讨论与分析 ----------------
ph = find_ph("✎ 对比 k=5/10/20/50")
add_body(ph, "从表 4.1 与图 1 可以得出三组趋势。其一，隐私-效用权衡清晰可见：k 从 2 增大到 50 时，"
             "重标识风险上限 1/k 从 50% 降到 2%，而信息损失 GL′ 从 4.08% 上升到 12.56%，两条曲线此消彼长；"
             "k=2 时仅靠抑制 4.08% 的记录即可满足，DM 仅 385 万，等价类保持细粒度；k≥5 后必须将 age 泛化到十岁区间，"
             "等价类数从 1055 组骤减到 196 组，DM 跳升一个数量级。k=20 时寻优结果转向泛化 native-country（层级 1），"
             "说明抑制与泛化的成本在此处发生切换。")
add_body(ph, "其二，三类模型的递进关系在攻击数据上得到验证。重标识攻击在 k=5 方案上成功率为 0.00%，"
             "验证 k-匿名抵御链接攻击的能力；但同质组攻击仍有 2.82%（k=2 时高达 9.41%）的记录被精确推断，"
             "且 l=2 始终存在违反——这构成引入 l-多样性的直接动机。l=3、l=5 因 income 只有二元取值全部违反，"
             "暴露 l-多样性对低基数敏感属性的局限。更关键的是，即使 k=50、l=2 违反率降到 1.67%，"
             "背景知识攻击涉及的记录比例仍稳定在 41% 左右：等价类内 >50K 的占比一旦显著超过全局 24%（判定阈值 0.7），"
             "攻击者即可做出高置信推断，而 k-匿名与 l-多样性均不约束这种分布偏移——这正是 t-接近性被提出的动机。"
             "实验中 t=0.1 时仅 36.22% 的等价类满足、t=0.3 时 100% 满足，证明 t-接近性把防线从"
             "“取值个数”推进到了“取值分布”，三种模型形成“定位个体→同质推断→分布偏移”的完整递进链条。")
remove(ph)

# ---------------- 六、思考题 ----------------
ph = find_ph("✎ 请在此回答思考题 1")
add_body(ph, "三种技术虽然都服务于数据安全流通，但处于完全不同的问题空间，对比见下表。")
# 插入对比表
tbl = doc.add_table(rows=6, cols=4)
try:
    tbl.style = "Table Grid"
except Exception:
    pass
Q1T = [
    ["维度", "数据脱敏（k-匿名）", "数据库水印", "差分隐私"],
    ["保护对象", "数据内容：防个体被重标识、敏感值被推断", "数据集本身的版权与来源完整性", "查询/统计输出中的个体信息"],
    ["信任假设", "数据发布后不可信，防接收方关联重标识", "发布方可信，防接收方盗用或未授权再分发", "发布方可信，防接收方通过查询结果反推个体"],
    ["是否可逆", "删除/替换类操作不可逆；替换、加密类可逆", "不可逆，但可通过提取水印自证来源", "不可逆，仅在统计意义上给出 (ε, δ) 保证"],
    ["攻击模型", "链接攻击、同质组攻击、背景知识攻击", "非法复制、再分发、版权盗用", "任意背景知识下的差分攻击（最坏情形）"],
    ["数据效用影响", "中等：泛化/抑制造成信息损失（本实验 GL′ 4%–13%）", "极小：嵌入少量冗余位或扰动", "可控且可证明：由隐私预算 ε 调节噪声量"],
]
for i, row_vals in enumerate(Q1T):
    for j, v in enumerate(row_vals):
        cell = tbl.rows[i].cells[j]
        cell.text = v
        for p in cell.paragraphs:
            p.paragraph_format.first_line_indent = Pt(0)
            for run in p.runs:
                set_run_font(run, "Times New Roman", "宋体", 10.5, bold=(i == 0))
# 把表移动到思考题1答案段之后
anchor_p = None
for p in doc.paragraphs:
    if p.text.strip().startswith("三种技术虽然都服务于"):
        anchor_p = p
        break
anchor_p._p.addnext(tbl._tbl)
add_body(ph, "适用场景总结：脱敏面向“数据要发布但个体不可被识别”的共享与科研场景；水印面向“数据已被授权分发，"
             "需要事后追溯泄露源头与证明版权”的场景，它不保护个体而保护数据资产本身；差分隐私面向"
             "“发布统计结果而非原始数据”的场景，以数学可证明的方式抵御任意背景知识，代价是结果含噪声。"
             "三者正好对应大数据流通中的三类风险：隐私泄露风险、数据权属与溯源风险、统计推断风险。"
             "课程将三者设计为连续序列，正是让我们从“数据不出门”（脱敏）、“数据可追踪”（水印）到"
             "“结果可证明”（差分隐私）完整体验数据安全发布体系的不同层次。")
remove(ph)

ph = find_ph("✎ 请在此回答思考题 2")
add_body(ph, "（1）k=2：低风险、高可用性场景，如企业内部数据分析、课堂演示或已签严格保密协议的小范围数据交换；"
             "k=10：常规对外数据发布，如向科研机构提供脱敏后的问卷微数据；k=100：高敏感场景，"
             "如人口普查细粒度统计或医疗记录公开，个体隐私优先于分析精度。")
add_body(ph, "（2）1000 条记录取 k=100 不合理。等价类平均只能容纳 10 条记录，准标识符空间会被压缩到极粗粒度"
             "（大量属性必须泛化为 *），或需要抑制大量记录，效用损失远超可接受范围；同时小数据集重标识价值有限，"
             "1/10 的风险水平对多数场景已足够，应取 k 明显小于数据规模的量级，如 k=5~10。")
add_body(ph, "（3）需要先澄清事实：HIPAA 隐私规则本身并不规定通用 k 值，HHS 官方去标识化指引明确指出"
             "“OCR 不指定适用于所有场景的 k 值”，k 应依据预期接收方的重识别风险确定。k≥11 的惯例来自医疗数据"
             "发布机构的实践：如 AHRQ 的 HCUP 数据使用协议要求公开表格单元格数不少于 11，CMS 部分公共使用文件"
             "强制 k=11 匿名。选取 11 的原因是把单条记录的重标识风险上界压到 1/11≈9.1%，落在业界普遍接受的"
             "10% 风险阈值之下，同时保留可用的统计粒度，是风险与效用的经验平衡点。")
add_body(ph, "（4）攻击者背景知识越强，能够排除的等价类越多，有效的 k 越小。此时不应只调大 k，"
             "而应组合防御：k 至少取 20~100，并叠加 l-多样性、t-接近性约束敏感属性分布；"
             "若对抗“任意背景知识”，k-匿名框架理论上不再充分，应转向差分隐私等可证明机制，"
             "或评估最坏情况下的联合攻击风险后再定参数。")
remove(ph)

ph = find_ph("✎ 请在此回答思考题 3")
add_body(ph, "（1）本质原因：k-匿名只约束准标识符上等价类的大小，即“个体藏在 k 个人里”，"
             "但对敏感属性的取值与分布不做任何约束。于是同质组攻击利用“类内 SA 全部相同”——定位到类即可 100% 推断；"
             "背景知识攻击利用“类内 SA 分布偏离全局”——先验知识可放大推断置信度。二者本质都是"
             "“存在性保护不等于取值保护”。")
add_body(ph, "（2）不能完全抵御。l-多样性只约束取值个数，不约束概率分布。例如某等价类满足 l=2，"
             "但 income 中 >50K 占 95%、<=50K 仅 5%，攻击者结合“该类以高收入者为主”的背景即可把置信度"
             "从 1/2 抬到 0.95。本实验中 k=5 方案被背景知识攻击命中的记录约 41.58%，即为实证。")
add_body(ph, "（3）EMD 是真正的度量：对称、满足三角不等式，并且对敏感取值之间的“地面距离”（语义相近程度）敏感；"
             "KL 散度不对称、无上界，且当等价类中某取值概率为 0 而全局非 0 时发散，会过度惩罚新增取值而忽略语义距离，"
             "不适合作为分布接近性的判定标准。")
add_body(ph, "（4）存在局限。Li 等人在提出 t-接近性的论文中即指出其无法抵御相似性攻击（similarity attack）："
             "等价类内 SA 取值虽然多样且分布接近全局，但语义高度相近（如均为心脏类疾病），仍会泄露超出全局信息的个体隐私；"
             "此外当全局分布本身高度敏感（如某群体患病率极端化）时，“贴近全局”反而放大泄露，"
             "且强制贴近全局也限制了数据集的分析效用。后续工作提出了基于嵌套划分等更强的模型应对这些场景。")
remove(ph)

ph = find_ph("✎ 请在此回答思考题 4")
add_body(ph, "（1）法律地位差别极大：GDPR 在序言 26 明确，匿名化后“不能或不再能以一切合理可能手段识别数据主体”"
             "的数据不属于个人数据，完全不适用 GDPR；而假名化数据（第 4(5) 条定义）仍属个人数据，仅作为"
             "降低风险的技术措施（第 32 条）。对应本实验：仅删除姓名、id 等直接标识符约等于假名化；"
             "对准标识符泛化到不可逆并满足抗重标识要求，才接近 GDPR 意义上的匿名化。")
add_body(ph, "（2）不能简单视为匿名化。GDPR 采用“考虑到一切可用技术和合理可能手段”的相对标准，"
             "取决于攻击者可获得的辅助数据；k=5 仅保证重标识概率不超过 1/5=20%，在小群体、强背景知识下"
             "仍可能被成功重标识。欧洲数据保护机构的普遍立场是完全匿名化门槛极高，k=5 的脱敏数据"
             "至多算“强化假名化”，仍应按个人数据履行合规义务。")
add_body(ph, "（3）《个人信息保护法》第 13–16 条主要规范知情同意链条：处理需具备合法性基础并充分告知（第 13 条）；"
             "同意须在充分知情前提下自愿、明确作出（第 14 条）；个人有权撤回同意，处理者应提供便捷方式（第 15 条）；"
             "不得以个人不同意或撤回同意为由拒绝提供产品或服务（第 16 条）。本实验的脱敏技术可以帮助企业："
             "发布前完成 k-匿名+多样性检验，使发布数据不再具有可识别性，从而减少对单独同意的依赖、"
             "落实“最小必要”原则，并作为第 51 条要求的安全技术措施之一。")
add_body(ph, "（4）需要承担责任。若公司仅做浅层脱敏（删除直接标识符而未有效泛化准标识符），数据在法律上仍属个人信息，"
             "被重标识即构成信息泄露，公司违反安全保障义务；依 PIPL 可被行政处罚，且第 69 条对损害赔偿实行过错推定。"
             "GDPR 下同理，违反第 5(1)(f) 原则与第 32 条安全保障义务，可能依第 83 条被处以高额罚款。"
             "除非公司能证明其已采取与当时技术水平相称的、达到匿名化标准的完整技术措施，否则难以免责。")
remove(ph)

# ---------------- 七、实验总结 ----------------
ph = find_ph("✎ 总结收获")
add_body(ph, "本次实验最大的收获是把课堂上抽象的三个模型落成了可运行的代码和可比较的数字。"
             "通过亲手实现泛化层级、等价类划分与 EMD 计算，我真正理解了 k-匿名“只保存在性、不保取值”的缺陷，"
             "也直观看到 l=2 违反率随 k 增大从 33% 降到 1.7% 却始终不为零，以及背景知识攻击约 41% 的记录"
             "被命中——三组数据比任何定义都更能说明模型递进的必要性。")
add_body(ph, "遇到的困难与解决：一是初版泛化层级设计过粗，k=10/20/50 的寻优结果完全相同，权衡曲线失去区分度，"
             "引入“泛化+抑制”联合寻优并把被抑制记录的损失计入 GL′ 后才得到平滑单调的结果；"
             "二是 income 只有二元取值导致 l=3 全部违反，查阅附录 C 后理解这是低基数敏感属性的固有现象；"
             "三是 matplotlib 中文乱码，显式指定 Microsoft YaHei 字体解决；四是计算 EMD 时等价类存在缺失取值，"
             "需要以 0 补齐分布向量。")
add_body(ph, "改进设想：一是用 Mondrian 多维自适应划分替代“全属性统一泛化”，只对密度低的区域做局部泛化，"
             "在同等隐私强度下显著降低信息损失；二是设计更细的泛化层级以获得更平滑的效用曲线；"
             "三是 k-匿名终究无法抵御任意背景知识，可在匿名化之上叠加差分隐私（对等价类计数加噪），"
             "获得可证明的隐私保证；四是抑制记录会造成发布集偏差，可研究以“泛化优先、抑制兜底”的加权目标函数替代纯 GL′ 最小化。")
remove(ph)

doc.save(TARGET)
print("已生成:", TARGET)
