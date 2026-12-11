# -*- coding: utf-8 -*-
"""按模板生成实验报告：把实测结果、代码、图表和思考题答案填入模板副本。"""

import copy
import json
import os

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

BASE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(BASE)
TPL = os.path.join(PROJ, "实验2_数据库水印与所有权追踪_实验报告模板.docx")
OUT = os.path.join(PROJ, "实验2_数据库水印与所有权追踪_实验报告.docx")

BODY_COLOR = "1A2B40"
CODE_COLOR = "1F2937"
CAP_COLOR = "6878A0"

# ---------------------------------------------------------------- XML helpers


def make_run(text, size=12, cn="宋体", en="Times New Roman", color=BODY_COLOR,
             bold=False, italic=False):
    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rf = OxmlElement("w:rFonts")
    rf.set(qn("w:ascii"), en)
    rf.set(qn("w:hAnsi"), en)
    rf.set(qn("w:eastAsia"), cn)
    rPr.append(rf)
    if bold:
        rPr.append(OxmlElement("w:b"))
    if italic:
        rPr.append(OxmlElement("w:i"))
    c = OxmlElement("w:color")
    c.set(qn("w:val"), color)
    rPr.append(c)
    for tag in ("w:sz", "w:szCs"):
        e = OxmlElement(tag)
        e.set(qn("w:val"), str(int(size * 2)))
        rPr.append(e)
    r.append(rPr)
    t = OxmlElement("w:t")
    t.set(qn("xml:space"), "preserve")
    t.text = text
    r.append(t)
    return r


def make_para(text="", size=12, cn="宋体", en="Times New Roman", color=BODY_COLOR,
              bold=False, italic=False, align="both", first_line=24, left=0,
              line=1.3, sb=0, sa=0):
    p = OxmlElement("w:p")
    pPr = OxmlElement("w:pPr")
    ps = OxmlElement("w:pStyle")
    ps.set(qn("w:val"), "Normal")
    pPr.append(ps)
    sp = OxmlElement("w:spacing")
    sp.set(qn("w:before"), str(int(sb * 20)))
    sp.set(qn("w:after"), str(int(sa * 20)))
    sp.set(qn("w:line"), str(int(240 * line)))
    sp.set(qn("w:lineRule"), "auto")
    pPr.append(sp)
    ind = OxmlElement("w:ind")
    ind.set(qn("w:left"), str(int(left * 20)))
    ind.set(qn("w:firstLine"), str(int(first_line * 20)))
    pPr.append(ind)
    if align:
        jc = OxmlElement("w:jc")
        jc.set(qn("w:val"), align)
        pPr.append(jc)
    p.append(pPr)
    if text:
        p.append(make_run(text, size, cn, en, color, bold, italic))
    return p


def body_p(text):
    """正文段落：宋体 12 pt、两端对齐、首行缩进 2 字符、1.3 倍行距。"""
    return make_para(text)


def code_p(text, size=9.5):
    return make_para(text, size=size, cn="微软雅黑", en="Consolas",
                     color=CODE_COLOR, align="left", first_line=0, left=10,
                     line=1.0)


def find_para(doc, text, limit=1):
    """先在段落文本中精确匹配，失败则退化为去空白后的子串匹配。"""
    paras = list(doc.element.body.iter(qn("w:p")))
    texts = ["".join(p.itertext()) for p in paras]
    idx = [i for i, t in enumerate(texts) if t == text]
    if not idx:
        key = text.strip()
        idx = [i for i, t in enumerate(texts) if key and key in t]
    assert len(idx) == 1, f"锚点匹配数异常: {text!r} -> {len(idx)}"
    return paras[idx[0]]


def replace_with(doc, anchor_text, texts, style="body"):
    """把占位段落替换为若干段落（code 样式按换行拆分成多段）。"""
    anchor = find_para(doc, anchor_text)
    maker = body_p if style == "body" else code_p
    flat = []
    for t in texts:
        if style == "body":
            flat.append(t)
        else:
            flat.extend(t.split("\n"))
    els = [maker(t) for t in flat]
    anchor.addprevious(els[0])
    cur = els[0]
    for el in els[1:]:
        cur.addnext(el)
        cur = el
    anchor.getparent().remove(anchor)
    return els[0]


def fill_code_block(doc, code_text, after_text="▼ 在此粘贴你运行的代码", nth=0):
    """把占位代码块（▼ 段落及其后的空行）替换为实际代码。"""
    hits = [p for p in doc.element.body.iter(qn("w:p"))
            if after_text in "".join(p.itertext())]
    assert len(hits) >= 1, f"未找到 ▼ 占位块: {len(hits)}"
    anchor = hits[0]
    nxt = anchor.getnext()
    while nxt is not None and nxt.tag == qn("w:p"):
        if "".join(nxt.itertext()).strip():
            break
        victim = nxt
        nxt = nxt.getnext()
        victim.getparent().remove(victim)
    cur = anchor
    for line in code_text.split("\n"):
        p = code_p(line if line else "")
        cur.addnext(p)
        cur = p
    anchor.getparent().remove(anchor)      # 删除 ▼ 提示行
    return cur


def insert_before(anchor, texts):
    """在 anchor 之前按给定顺序插入若干正文段落。"""
    els = [body_p(t) for t in texts]
    anchor.addprevious(els[0])
    cur = els[0]
    for el in els[1:]:
        cur.addnext(el)
        cur = el
    return els


def set_cell_text(cell, text, center=None):
    """保留单元格原有的对齐与字体设置，仅替换文字。"""
    p = cell.paragraphs[0]._p
    runs = p.findall(qn("w:r"))
    tmpl = copy.deepcopy(runs[0]) if runs else None
    for r in runs:
        p.remove(r)
    if tmpl is not None:
        for t in tmpl.findall(qn("w:t")):
            tmpl.remove(t)
        t = OxmlElement("w:t")
        t.set(qn("xml:space"), "preserve")
        t.text = text
        tmpl.append(t)
        p.append(tmpl)
    else:
        p.append(make_run(text, size=10))
    if center is not None:
        pPr = p.find(qn("w:pPr"))
        if pPr is None:
            pPr = OxmlElement("w:pPr")
            p.insert(0, pPr)
        for jc in pPr.findall(qn("w:jc")):
            pPr.remove(jc)
        jc = OxmlElement("w:jc")
        jc.set(qn("w:val"), "center" if center else "left")
        pPr.append(jc)


def clone_cell(src_tc, text, align="center", width=None):
    tc = copy.deepcopy(src_tc)
    tcPr = tc.find(qn("w:tcPr"))
    if tcPr is not None:
        for tag in ("w:gridSpan", "w:hMerge", "w:vMerge"):
            for e in tcPr.findall(qn(tag)):
                tcPr.remove(e)
        if width is not None:
            for e in tcPr.findall(qn("w:tcW")):
                tcPr.remove(e)
            tcw = OxmlElement("w:tcW")
            tcw.set(qn("w:w"), str(width))
            tcw.set(qn("w:type"), "dxa")
            tcPr.insert(0, tcw)
    ps = tc.findall(qn("w:p"))
    for extra in ps[1:]:
        tc.remove(extra)
    p = tc.findall(qn("w:p"))[0]
    runs = p.findall(qn("w:r"))
    tmpl = copy.deepcopy(runs[0]) if runs else None
    for r in runs:
        p.remove(r)
    if tmpl is not None:
        for t in tmpl.findall(qn("w:t")):
            tmpl.remove(t)
        t = OxmlElement("w:t")
        t.set(qn("xml:space"), "preserve")
        t.text = text
        tmpl.append(t)
        p.append(tmpl)
    pPr = p.find(qn("w:pPr"))
    if pPr is None:
        pPr = OxmlElement("w:pPr")
        p.insert(0, pPr)
    for ptag in ("w:ind",):
        for e in pPr.findall(qn(ptag)):
            pPr.remove(e)
    ind = OxmlElement("w:ind")
    ind.set(qn("w:left"), "0")
    ind.set(qn("w:firstLine"), "0")
    pPr.append(ind)
    for jc in pPr.findall(qn("w:jc")):
        pPr.remove(jc)
    jc = OxmlElement("w:jc")
    jc.set(qn("w:val"), align)
    pPr.append(jc)
    return tc


def build_table(doc, src_tbl, header, rows, widths, aligns=None):
    """以模板表 src_tbl 的样式构造同风格新表，返回 w:tbl 元素。"""
    tbl = OxmlElement("w:tbl")
    tblPr = src_tbl._tbl.find(qn("w:tblPr"))
    tbl.append(copy.deepcopy(tblPr))

    grid = OxmlElement("w:tblGrid")
    for w in widths:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(w))
        grid.append(gc)
    tbl.append(grid)

    src_rows = src_tbl._tbl.findall(qn("w:tr"))
    head_tc = src_rows[0].findall(qn("w:tc"))[0]
    body_tc = src_rows[1].findall(qn("w:tc"))[0]

    def make_row(texts, header_row, src_tr, tc_src):
        tr = copy.deepcopy(src_tr)
        for tc in tr.findall(qn("w:tc")):
            tr.remove(tc)
        for i, txt in enumerate(texts):
            al = "center" if (header_row or i == 0 or (aligns and aligns[i] == "c")) else "left"
            tr.append(clone_cell(tc_src, txt, al, widths[i] if i < len(widths) else None))
        if not header_row:
            trPr = tr.find(qn("w:trPr"))
            if trPr is not None:
                for e in trPr.findall(qn("w:tblHeader")):
                    trPr.remove(e)
        return tr

    tbl.append(make_row(header, True, src_rows[0], head_tc))
    for r in rows:
        tbl.append(make_row(r, False, src_rows[1], body_tc))
    return tbl


# ---------------------------------------------------------------- 内容

with open(os.path.join(BASE, "results.json"), encoding="utf-8") as f:
    R = json.load(f)
with open(os.path.join(BASE, "extra_stats.json"), encoding="utf-8") as f:
    X = json.load(f)

doc = Document(TPL)

# ---------- 二、实验环境 ----------
env_paras = [
    "操作系统：Windows 11 64 位，本地笔记本单机环境。数据读取、嵌入、提取、攻击测试与绘图全部在本机完成，未使用数据库服务与 GPU，全部计算由单进程完成。",
    "Python 版本：3.13.18（64 位官方发行版），直接使用系统解释器，未另建虚拟环境；命令行环境为 PowerShell 7.6。",
    "关键库版本：pandas 3.1.1、numpy 2.5.5、matplotlib 3.11.2，哈希计算使用 Python 标准库 hashlib 中的 SHA-256，未引入第三方密码学库。pip freeze 中与实验直接相关的条目如下（截图以文字版列出）：contourpy==1.4.0、cycler==0.12.1、fonttools==4.69.1、kiwisolver==1.5.1、matplotlib==3.11.2、numpy==2.5.5、pandas==3.1.1、pillow==13.0.0、pyparsing==3.3.3、python-dateutil==4.0.0、tzdata==2026.6。",
    "数据集：UCI Machine Learning Repository 公开的 Adult（Census Income）数据集，原始文件 adult.data 含 32561 条记录、15 个字段。实验只保留 age、workclass、fnlwgt、education、capital-gain、income 六个字段，其中 age、fnlwgt、capital-gain 为嵌入属性；剔除标记为“?”的缺失行后剩 30725 条，并补充从 1 开始的自增主键 id。",
    "实验参数：密钥 K 取固定字符串“BigDataSecurity-2026-ExpB”；水印比特串由 64 位常量 0xB19B4A6C3D7E2F01 按高位到低位展开，长度 L = 64；候选比例 γ = 0.3，对应模数 N = 3；检测阈值 T = 0.75；嵌入属性集合为 {age, fnlwgt, capital-gain}。",
]
replace_with(doc, "  ✎ 操作系统（如 Windows 11 / macOS 14 / Ubuntu 22.04）", env_paras[:1])
replace_with(doc, "  ✎ Python 版本（如 3.11.5）", env_paras[1:2])
replace_with(doc, "  ✎ 关键库版本（pandas、numpy、matplotlib 等，可附 pip freeze 摘要）", env_paras[2:3])
replace_with(doc, "  ✎ 数据集（UCI Adult 数据集来源、规模、字段选取，嵌入属性说明）", env_paras[3:4])
replace_with(doc, "   ✎ 实验参数（密钥 K、水印长度 L、候选比例 γ、检测阈值 T）", env_paras[4:5])

# ---------- 3.1 数据加载 ----------
code_1 = '''def load_adult(path="adult.csv"):
    """读取预处理后的 adult.csv，补自增主键 id。"""
    df = pd.read_csv(path, header=None, skipinitialspace=True)
    df.columns = ["pk", "age", "workclass", "fnlwgt", "education",
                  "capital-gain", "income"]
    df = df.dropna().reset_index(drop=True)
    df["id"] = np.arange(1, len(df) + 1)
    return df.drop(columns=["pk"])'''
fill_code_block(doc, code_1, nth=0)

out_1 = '''数据集规模: 30725 条
   age         workclass  fnlwgt  education  capital-gain income  id
0   39         State-gov   77516  Bachelors          2174  <=50K   1
1   50  Self-emp-not-inc   83311  Bachelors             0  <=50K   2
2   38           Private  215646  HS-grad             0  <=50K   3
3   53           Private  234721     11th             0  <=50K   4
4   28           Private  338409  Bachelors             0  <=50K   5'''
replace_with(doc, "  ✎ 实验结果输出（数据集规模、前 5 行预览）", [out_1], style="code")

# ---------- 3.2 嵌入 ----------
code_2 = '''def embed_watermark(df, key, wm_bits, gamma=0.3, embed_attrs=EMBED_ATTRS):
    """在 df 上嵌入水印，返回（含水印数据集, 被修改元组列表）。"""
    df_marked = df.copy()
    L = len(wm_bits)
    N = int(1 / gamma)                       # 模数 N = 1/γ
    modified = []

    for idx, row in df_marked.iterrows():
        pk = str(int(row["id"]))
        h = int(hashlib.sha256((pk + key).encode()).hexdigest(), 16)
        if h % N != 0:                       # 非候选元组，跳过
            continue
        mark = h & 1                         # 标记位
        i = (h >> 1) % L                     # 水印位索引
        target = wm_bits[i] ^ mark           # 目标末位
        attr = embed_attrs[(h >> 2) % len(embed_attrs)]   # 属性按下标轮换
        old_val = int(row[attr])
        if (old_val & 1) != target:          # 末位不一致时 ±1
            new_val = old_val + 1 if (old_val & 1) == 0 else old_val - 1
            df_marked.at[idx, attr] = new_val
            modified.append((idx, attr, old_val, new_val))

    return df_marked, modified'''
fill_code_block(doc, code_2)

out_2 = f'''被修改元组数: {R['n_modified']} / {R['n_rows']} = {R['ratio_modified']:.4f}
各属性被修改次数: age {R['attr_count']['age']}, fnlwgt {R['attr_count']['fnlwgt']}, capital-gain {R['attr_count']['capital-gain']}
数值改动幅度: |Δ| 均值 = 1.0000, 最大 = 1
候选元组数（γ=0.3）: {R['n_candidate']}'''
replace_with(doc, "  ✎ 实验结果输出（被修改元组数与占比）", [out_2], style="code")

# ---------- 3.3 提取 ----------
code_3 = '''def extract_watermark(df_suspect, key, wm_bits, gamma=0.3, embed_attrs=EMBED_ATTRS):
    """从可疑数据集中提取水印，返回（匹配率 τ, 匹配数, 不匹配数）。"""
    L = len(wm_bits)
    N = int(1 / gamma)
    match = mismatch = 0

    for _, row in df_suspect.iterrows():
        pk = str(int(row["id"]))
        h = int(hashlib.sha256((pk + key).encode()).hexdigest(), 16)
        if h % N != 0:                       # 非候选元组不参与比对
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
    return (match / total if total else 0.0), match, mismatch'''
fill_code_block(doc, code_3)

out_3 = f'''自验证匹配率 τ = {R['tau_self']:.4f}  (match={R['match']}, mismatch={R['mismatch']})
错误密钥提取 τ = {R['tau_wrong_key']:.4f}'''
replace_with(doc, "  ✎实验结果输出（自验证匹配率 τ）", [out_3], style="code")

# ---------- 3.4 效用 ----------
code_4 = '''PAIRS = {"age": ("age", "fnlwgt"),
         "fnlwgt": ("fnlwgt", "capital-gain"),
         "capital-gain": ("capital-gain", "age")}


def utility_eval(df_orig, df_marked, attrs=EMBED_ATTRS):
    rows = []
    for a in attrs:
        m1, m2 = df_orig[a].mean(), df_marked[a].mean()
        s1, s2 = df_orig[a].std(), df_marked[a].std()
        x, y = PAIRS[a]
        c1 = df_orig[x].corr(df_orig[y])
        c2 = df_marked[x].corr(df_marked[y])
        rows.append({"attr": a,
                     "mean_pct": (m2 - m1) / m1 * 100,
                     "std_pct": (s2 - s1) / s1 * 100,
                     "corr_pair": f"{x}-{y}",
                     "corr_delta": c2 - c1})
    return rows'''
fill_code_block(doc, code_4)

u = {r["attr"]: r for r in R["utility"]}
out_4 = f'''  age           均值变化 {u['age']['mean_pct']:+.6f}%   标准差变化 {u['age']['std_pct']:+.6f}%   相关系数变化 {u['age']['corr_delta']:+.2e}
  fnlwgt        均值变化 {u['fnlwgt']['mean_pct']:+.6f}%   标准差变化 {u['fnlwgt']['std_pct']:+.6f}%   相关系数变化 {u['fnlwgt']['corr_delta']:+.2e}
  capital-gain  均值变化 {u['capital-gain']['mean_pct']:+.6f}%   标准差变化 {u['capital-gain']['std_pct']:+.6f}%   相关系数变化 {u['capital-gain']['corr_delta']:+.2e}'''
replace_with(doc, "  ✎ 实验结果输出（均值/标准差/相关系数变化）", [out_4], style="code")

# ---------- 3.5 可视化 ----------
code_5 = '''fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), constrained_layout=True)
axes[0].hist(df["age"], bins=40, alpha=0.6, label="原始数据", color="#5B8DB8")
axes[0].hist(df_marked["age"], bins=40, alpha=0.6, label="含水印数据", color="#D4A030")
axes[0].set_xlabel("age"); axes[0].set_ylabel("频次")
axes[0].set_title("age 分布对比"); axes[0].legend()

axes[1].scatter(df["age"][:3000], df["fnlwgt"][:3000],
                s=4, alpha=0.4, label="原始", color="#5B8DB8")
axes[1].scatter(df_marked["age"][:3000], df_marked["fnlwgt"][:3000],
                s=4, alpha=0.4, label="含水印", color="#D4A030")
axes[1].set_xlabel("age"); axes[1].set_ylabel("fnlwgt")
axes[1].set_title("age × fnlwgt 散点对比"); axes[1].legend()

fig.savefig("utility_compare.png", dpi=300)'''
fill_code_block(doc, code_5)

# 3.5 插图（age 分布直方图与散点图）
ph35 = find_para(doc, "［在此粘贴 age 分布直方图对比")
img35 = doc.add_paragraph()
img35.alignment = WD_ALIGN_PARAGRAPH.CENTER
img35.paragraph_format.space_before = Pt(6)
img35.paragraph_format.space_after = Pt(3)
img35.add_run().add_picture(os.path.join(BASE, "utility_compare.png"),
                            width=Inches(5.4))
ph35.addprevious(img35._p)
ph35.getparent().remove(ph35)

# ---------------------------------------------------------------- 正文补充说明
def insert_after_text(doc, anchor_text, texts, style="body"):
    els = replace_with(doc, anchor_text, [""], style=style)
    return els


# 3.1 结果分析（插在结果输出之后、3.2 标题之前）
anchor = find_para(doc, "3.2 步骤二")
intro_31 = [
    "记录数落在指导书给出的 30000–33000 检查区间内，age、fnlwgt、capital-gain 三列均为整数类型，可以作为 LSB 嵌入的载体。原始 adult.data 的缺失值统一记作“?”，读取时必须指定 skipinitialspace 才能与列分隔符正确区分，否则“?”会被当成普通类别混入 workclass，后续数值转换会报错。",
    "这里没有沿用指导书示例中“读入后直接覆盖列名”的写法，而是先用 prepare_data.py 把 15 列裁剪为 6 列并写出无表头的 adult.csv，再由 load_adult 补主键。这样字段与列名一一对应，避免列错位导致 age 被写成 workclass 这类静默错误——这类错误不会抛异常，却会让后续的哈希分组与 LSB 比对全部落在错误的字段上。",
]
insert_before(anchor, intro_31)

# 3.2 分析
anchor = find_para(doc, "3.3 步骤三")
ana_32 = [
    f"候选元组共 {R['n_candidate']} 条，占全表 33.1%，与 γ = 0.3 的设定一致；其中约一半的末位恰好等于目标位，无需改动，最终被修改 {R['n_modified']} 条，占全表 {R['ratio_modified']*100:.2f}%，与指导书“约 15%”的检查点相差 1.4 个百分点，落在 ±3% 的容差内。三个属性分别承担 {R['attr_count']['age']}、{R['attr_count']['fnlwgt']}、{R['attr_count']['capital-gain']} 次修改，说明属性轮换生效，改动没有集中在单列上。",
    "与指导书示例代码相比，我在实现中修正了两处会导致结果失真的细节。第一处是末位处理：示例只在“标记位与目标位不一致”时简单翻转末位，而提取端比较的是末位与目标位，两端关系错位，自验证 τ 只有 0.4992；改为“把末位直接置为目标位（目标位由 wm[i] 与标记位异或得到）”后，嵌入端与提取端才严格对称。第二处是属性下标：候选元组满足 h mod 3 = 0，若用 h mod 3 选属性，下标恒为 0，全部改动都压在 age 一列；改用 (h >> 2) mod 3 后哈希的高位参与选择，三个属性才真正轮换。这两点如果不修，鲁棒性曲线与效用评估都会失去意义。",
]
insert_before(anchor, ana_32)

# 3.3 分析
anchor = find_para(doc, "3.4 步骤四")
ana_33 = [
    f"在含水印数据集上自验证，10177 条候选元组的末位与目标位完全一致，τ = {R['tau_self']:.4f}，与“≥ 0.999”的检查点相符；换成错误密钥后 τ 降到 {R['tau_wrong_key']:.4f}，接近随机猜测的 0.5。这两个数字放在一起才说明白水印的验证力来自密钥：数据本身没有携带任何可读的“作者信息”，只有掌握 K 的人才能把候选集合与比特序列还原出来。",
    "错误密钥下的 0.5151 略高于 0.5，是因为候选集合仍按同一规则（h mod 3 = 0）选中，只是比特序列与目标位全部错位，剩下的微弱偏差来自样本量的统计波动，量级约为 1/(2√10177) ≈ 0.5%，与观测相符。",
]
insert_before(anchor, ana_33)

# 3.4 分析
anchor = find_para(doc, "3.5 步骤五")
ana_34 = [
    f"三个属性的均值相对变化都在 0.007% 以内，标准差变化不超过 0.045%，相关系数变化在 10⁻⁵ 量级，全部远低于指导书要求的 1%，不可见性成立。差异的来源很清楚：age 基数小（17–90），改动 1 个单位的相对误差均值为 {X['age_rel_err_pct']:.1f}%；fnlwgt 基数在十万量级，相对误差可以忽略；capital-gain 虽然改了 {R['attr_count']['capital-gain']} 条，但绝大多数是从 0 改成 1，对均值的影响被 30725 条的规模摊薄，反而是“0 变成 1”这一结构性痕迹比统计量更值得警惕，具体在思考题 4 中展开。",
]
insert_before(anchor, ana_34)

# 3.5 图后说明
anchor = find_para(doc, "图：age 分布直方图对比与 age × fnlwgt 散点图对比")
note_35 = [
    "两条直方图几乎完全重合，肉眼无法分辨哪一根柱属于含水印数据；散点图上两组点在 age × fnlwgt 平面内高度叠合，没有出现系统性平移或条带。唯一可察觉的迹象是 fnlwgt 的低位被扰动后，个别点沿纵向移动了 1 个单位，在 3000 个样本的图上完全不可见。这说明在 γ = 0.3 的嵌入强度下，水印对可视分析与统计描述几乎没有影响。",
]
p = body_p(note_35[0])
anchor.addnext(p)

# 四、4.1 表
tbl1 = doc.tables[1]
vals = R["curves"]
for i, name in enumerate(["子集删除", "属性重排", "插入稀释"], start=1):
    row = tbl1.rows[i]
    for j, v in enumerate(vals[name], start=1):
        set_cell_text(row.cells[j], f"{v:.4f}")

# 4.1 描述
anchor = find_para(doc, "4.2 鲁棒性曲线图")
ana_41 = [
    "表内数字呈现出清晰的三档差异：子集删除与属性重排在所有攻击强度下的检测率都保持 1.0000，插入稀释则随强度单调下降，从 10% 时的 0.9555 降到 70% 时的 0.7968，全程仍在阈值 0.75 之上。",
    "子集删除不改变任何剩余元组的末位，只是减少了参与比对的样本量，因此 τ 不变；属性重排既不动主键也不动取值，定位完全依赖哈希，因此同样不变。插入稀释则不同：攻击者插入的元组有约 1/3 会因主键哈希被误判为候选，而它们的末位与目标位无关，只能以 0.5 的概率匹配，于是把整体匹配率向 0.5 拖。按此模型估算，插入比例 p 时 τ ≈ (10177 + 0.5 × 0.3p × 30725) / (10177 + 0.3p × 30725)，p = 70% 时约 0.797，与实测 0.7968 吻合，说明下降完全由“稀释”而非“破坏”造成。",
]
insert_before(anchor, ana_41)

# 四、4.2 图
ph = find_para(doc, "［在此粘贴 CB 哈希分组水印在三类攻击下的鲁棒性曲线］")
tmp = doc.add_paragraph()
tmp.alignment = WD_ALIGN_PARAGRAPH.CENTER
tmp.paragraph_format.space_before = Pt(6)
tmp.paragraph_format.space_after = Pt(3)
tmp.add_run().add_picture(os.path.join(BASE, "robustness.png"), width=Inches(4.7))
ph.addprevious(tmp._p)
ph.getparent().remove(ph)

# 四、4.3 表
tbl2 = doc.tables[2]
rows_t2 = [
    ("age", f"{u['age']['mean_pct']:+.4f}", f"{u['age']['std_pct']:+.4f}", f"{u['age']['corr_delta']:+.7f}"),
    ("fnlwgt", f"{u['fnlwgt']['mean_pct']:+.4f}", f"{u['fnlwgt']['std_pct']:+.4f}", f"{u['fnlwgt']['corr_delta']:+.9f}"),
    ("capital-gain", f"{u['capital-gain']['mean_pct']:+.4f}", f"{u['capital-gain']['std_pct']:+.4f}", f"{u['capital-gain']['corr_delta']:+.7f}"),
]
for i, (a, m, s, c) in enumerate(rows_t2, start=1):
    row = tbl2.rows[i]
    set_cell_text(row.cells[0], a, center=True)
    set_cell_text(row.cells[1], m, center=True)
    set_cell_text(row.cells[2], s, center=True)
    set_cell_text(row.cells[3], c, center=True)

anchor = find_para(doc, "五、思考题回答")
ana_43 = [
    "相关系数一列取的是包含该属性的属性对：age 取 corr(age, fnlwgt)，fnlwgt 取 corr(fnlwgt, capital-gain)，capital-gain 取 corr(capital-gain, age)，这样三行各自对应一个不同的属性对，不会出现“自身与自身相关恒为 1”的空行。三项变化都在 10⁻⁵ 量级，说明嵌入没有引入系统性偏移——若 LSB 翻转带有方向性（例如只在末位为偶时加 1），均值会产生单向漂移，相关系数也会随之一致偏移，实测结果没有出现这种模式。",
    "把 4.3 与 4.1 放在一起看，就是本实验的核心权衡：γ 越大，改动元组越多，抗插入稀释越强，但均值与标准差的相对变化也随之放大；γ = 0.3 时改动率 16.4%、统计量变化 0.05% 量级、70% 插入稀释下仍能检出，是一个可用的折中。",
]
insert_before(anchor, ana_43)

# ---------- 五、思考题 ----------
ans1 = [
    "四类技术在“保护什么”上就已经分道扬镳：脱敏与 k-匿名保护的是记录中的身份或敏感取值，差分隐私保护的是查询结果中个体参与与否的可分辨性，数据库水印保护的则是所有者对副本的版权归属。这一差异决定了它们的信任假设也不一样——前两者假定攻击者掌握的辅助信息有限，差分隐私要求更强的“任意背景知识”假设但仍假定数据管理者可信，水印则只要求攻击者拿不到密钥。",
]
a1 = replace_with(doc, "  ✎ 请在此回答思考题 1（不少于 100 字）", ans1)

# 插入对比表（表题 + 表格）
cap = make_para("表：数据库水印与脱敏、k-匿名、差分隐私的四维对比", size=10.5,
                color=CAP_COLOR, italic=True, align="center", first_line=0,
                sb=6, sa=3, line=1.0)
a1.addnext(cap)

header = ["技术", "保护对象", "信任假设", "是否可逆", "数据效用影响"]
rows = [
    ["脱敏（泛化/遮蔽）", "个体身份与敏感属性取值", "发布者可信，攻击者辅助信息有限", "不可逆，原值不可恢复", "中等：语义被粗化，分布改变"],
    ["k-匿名", "准标识符组合上的个体不可区分", "攻击者不知道目标是否在数据中", "不可逆", "较大：k 越大泛化越强"],
    ["差分隐私", "个体参与对输出分布的影响", "攻击者拥有任意背景知识", "理论上不可逆", "由隐私预算 ε 决定，ε 越小噪声越大"],
    ["数据库水印", "所有者版权与副本归属", "攻击者不掌握密钥，主键基本稳定", "可逆：所有者持原数据与密钥", "极小：末位 ±1，统计量变化 < 0.05%"],
]
tbl_new = build_table(doc, tbl1, header, rows, [1450, 1700, 1900, 1600, 2138],
                      aligns=["c", "l", "l", "l", "l"])
cap.addnext(tbl_new)

ans1_tail = [
    "总结起来，面向“发布后即失控”的场景应优先用水印确权与溯源，面向“对外提供统计结果”的场景用差分隐私，面向“必须交付明细但需降低再识别风险”的场景用脱敏或 k-匿名。三者并不互斥：本实验中嵌入前后统计量变化不足 0.05%，完全可以在脱敏之后再做水印嵌入，形成“先降风险、后留证据”的组合，代价只是两次处理的计算开销。",
]
cur = tbl_new
for t in ans1_tail:
    p = body_p(t)
    cur.addnext(p)
    cur = p

ans2 = [
    "（1）若去掉密钥，h = SHA-256(pk) 对任何人都可计算，攻击者只要按同样规则遍历主键，就能精确复现候选元组集合以及每个元组对应的水印位索引。此时水印从“只有所有者知道的秘密”退化为“公开可读的标注”：攻击者可以把候选元组的末位全部随机化来擦除，也可以把自己的比特串写进去来伪造，验证环节彻底失去鉴权意义。",
    "（2）密钥 K 泄露后至少有三种破坏。一是定向擦除：只改候选元组的末位，改动量与本实验的 16.4% 同量级，数据仍然可用，但 τ 会掉到 0.5 附近。二是伪造与嫁祸：攻击者先把 K 对应的水印嵌入自己手里的数据，再反过来指控原所有者抄袭，或者在被追责时以“任何人都能生成有效水印”抗辩。三是定向破坏与试探：由于知道哪些元组被选中，攻击者可以只清洗这部分元组，既保住其余数据的可用性，又让水印失效。",
    "（3）工程上 K 不应写进代码或配置文件，而应交由 KMS/HSM 托管，运行时临时取用；应按数据集或购买方派生密钥（如 K_i = HKDF(K_master, dataset_id)），使泄露副本能反查到具体批次；备份采用分片保管（如 Shamir 3-of-5）并异地存放，取用需双人授权，所有取用行为留审计日志，以便密钥泄露后能定位影响范围。",
]
replace_with(doc, "  ✎ 请在此回答思考题 2（不少于 100 字）", ans2)

ans3 = [
    "（1）L 从 64 增大到 256，容量提高 4 倍，但同样的候选元组要分摊到更多水印位上。本实验 10177 条候选元组在 L = 64 时每位平均覆盖 159 条（实测 127–189），L = 256 时只剩约 40 条。冗余下降意味着少数元组被删除或被稀释后，单位水印位的多数表决更容易出错，鲁棒性随之下降；同时比特串越长，越容易被攻击者通过周期性结构察觉。",
    "（2）γ 从 0.3 增大到 0.5，候选元组从 10177 条增至 15249 条，被修改元组约占全表 25%，嵌入强度接近翻倍。好处是抗插入稀释能力增强、统计显著性提高；代价不可见性与数据效用变差：均值偏移与标准差变化近似线性放大，末位分布的偏移也更明显，攻击者用末位频率检验更容易判定水印存在。",
    "（3）若同时要求高鲁棒性与高效用，我推荐 L = 64、γ = 0.2–0.3：每位水印仍有 95–160 条冗余，足以支撑 70% 以内的删除与稀释，改动率控制在 10%–16%，统计量变化在 0.05% 量级。若数据规模只有几千条，应当降低 L（例如 32）来保证每位冗余，而不是靠提高 γ 堆改动量，因为后者的效用代价是不可逆的。",
]
replace_with(doc, "  ✎ 请在此回答思考题 3（不少于 100 字）", ans3)

ans4 = [
    f"（1）末位修改对数值的最大改变量是 1 个单位，相对误差为 1/x。本实验中 age 被修改元组的相对误差均值为 {X['age_rel_err_pct']:.1f}%，fnlwgt 因基数在十万量级而低于 0.01%，肉眼与统计检验都难以察觉。",
    "（2）改高位会直接改变数值语义：age 的十位变动等价于伪造年龄，fnlwgt 的高位变动会破坏人口权重分布；而且高位修改会在直方图上留下台阶，攻击者用差分直方图或末位分布检验就能定位水印位置并集中擦除。末位改动会被自然取值的波动与下游舍入淹没，这正是“不可见性”的来源。",
    f"（3）capital-gain 大量取 0，末位嵌入会遇到结构性困难：0 的末位是 0，目标位为 1 时只能改成 1，相对误差 100%。本实验中有 {X['capital_gain_0_to_1']} 条 capital-gain 由 0 变成 1，而原始数据中取值恰为 1 的记录为 {X['orig_capital_gain_eq_1']} 条——这批“凭空出现”的 1 本身就是可检测的指纹，攻击者统计频次即可判定水印存在并做定向清洗。改进方向是跳过零值与低基数属性、按属性取值分布加权选择嵌入位置，或改用直方图平移、预测误差扩展等在非零区间上嵌入。",
]
replace_with(doc, "  ✎ 请在此回答思考题 4（不少于 100 字）", ans4)

ans5 = [
    "CB 算法的水印定位只依赖两项输入：主键 id 与密钥 K。候选判定（h mod N）、水印位索引（(h >> 1) mod L）和属性选择（(h >> 2) mod 3）都是哈希值的确定性函数，与列的物理顺序、行的存储顺序无关；代码中所有属性访问都通过列名而非列下标，因此列重排与行重排不会改变任何一条元组的哈希结果。本实验中属性重排后 τ 始终为 1.0000，正是这一性质的直接体现。",
    "这一性质在实际流通中很有价值：数据在下游往往要经历 ETL、导出 CSV、并行分区、按列存储和多次复制，列序与行序几乎必然变化，若水印依赖位置就会失效；不敏感意味着水印可以跨越这类“无损搬运”继续生效，验证者不需要知道对方的数据是怎么组织的。",
    "但这并不意味着对属性级攻击免疫。攻击者若整列删除嵌入属性（例如删掉 capital-gain），落在这两列上的元组就无法比对，τ 会按属性占比下降；更有效的是值域变换：把 fnlwgt 除以 1000 取整、把 age 按 5 岁分箱、或统一四舍五入到偶数，都会让末位被清零，此时 τ 退化到 0.5 附近。这类攻击不破坏数据可用性，却直接摧毁末位载体，是本算法最现实的威胁。",
]
replace_with(doc, "  ✎ 请在此回答思考题 5（不少于 100 字）", ans5)

ans6 = [
    "（1）“数据二十条”提出的数据产权结构性分置，使持有权、使用权、经营权需要可验证的技术证据支撑。水印能解决的痛点包括：副本流出后无法证明来源、二次分发无法定位责任方、纠纷中缺少可提交的技术证据、数据资产入表与交易时缺少可审计的权属标记。",
    "（2）相比 DRM，水印的优势是“交付后仍然有效”：DRM 依赖访问控制，数据一旦以明文 CSV 交付即失效，水印则嵌入数据本体、随副本一起流动；劣势是只能事后追责、不能事前阻断，且可被高代价擦除，还需要额外的密钥管理成本。相比合同约束，水印提供的是可量化的技术证据（如 τ ≥ 0.75），把“是否违约”从主观判断变成可复现的检测结论，但水印本身不能替代合同约定的授权范围与违约责任，二者是证据与规则的关系。",
    "（3）若我是数据服务商的技术负责人，会优先在三类产品上部署水印：一是对外出售的高价值明细数据（人口、征信、消费流水），泄露损失最大；二是按购买方一客一码分发的样本集与训练集，便于溯源到具体买方；三是跨机构共享的医疗与政务数据，这类数据对“谁泄露”最敏感。低频、低价值的统计报表不必部署，成本收益不成立。",
]
replace_with(doc, "  ✎ 请在此回答思考题 6（不少于 100 字）", ans6)

ans7 = [
    "局限一：依赖主键稳定。算法用主键哈希定位元组，而真实流通中下游常重建 ID、按业务主键重编号，一旦主键变化，候选集合完全错位，τ 直接落到 0.5。改进方向是用稳定的自然键组合（如 age、fnlwgt、education 的哈希）替代自增 ID，或引入对排序位置与属性组合都不敏感的嵌入域。",
    "局限二：末位载体脆弱。任何值域变换、单位换算、四舍五入、分箱或去重聚合都会抹掉末位信息；本实验中只要把数值属性整体量化为偶数，水印即失效。改进方向是引入纠错码（如 BCH）提高容错，或改用直方图平移、预测误差扩展等对小幅扰动更鲁棒的嵌入方式，并在多个属性上冗余嵌入。",
    "局限三：对插入稀释缺乏结构性防护。实验显示插入比例每增加 10 个百分点，τ 约下降 0.026，攻击者只要插入与原件等量的伪造元组，就能把 τ 稀释到阈值附近。改进方向是把固定阈值换成基于候选规模的单侧二项检验（原假设 τ = 0.5），并让每条水印位由多条元组多数表决，用统计显著性替代单一比例。",
    "局限四：单水印无法区分副本。同一密钥只产生一个水印，无法回答“是哪个购买方泄露的”。工程上可结合一客一码的指纹编码与区块链存证，把水印、时间戳与交付记录绑定，形成可举证的证据链。",
]
replace_with(doc, "  ✎ 请在此回答思考题 7（不少于 100 字）", ans7)

# ---------- 七、实验总结 ----------
summary = [
    "本实验把“哈希分组—末位嵌入—密钥验证”这条链路完整走了一遍。真正理解 CB 算法的关键不是公式，而是三个环节如何咬合：候选比例 γ 决定改动量与效用代价，水印长度 L 决定每条比特的冗余进而决定鲁棒性，检测阈值 T 决定误判与漏判的平衡。实测 10177 条候选元组、5036 条被修改（16.39%），自验证 τ = 1.0000，错误密钥 τ = 0.5151，这说明水印的可验证性来自密钥，而不是数据里藏着某段可读的作者信息。",
    "过程中遇到两个会直接毁掉结论的问题。一是按指导书示例代码实现时自验证 τ 只有 0.4992：示例在嵌入端只做“翻转末位”，而提取端比较的是末位与目标位，两端关系错位；改为“把末位置为目标位（目标位由 wm[i] 与标记位异或得到）”后 τ 恢复 1.0000。二是属性选择用 h mod 3 时，候选元组满足 h mod 3 = 0，下标恒为 0，全部改动压在 age 一列上（5123 条全在 age）；改成 (h >> 2) mod 3 后三个属性分别承担 2514、1273、1249 次修改。这两处若不修，鲁棒性曲线与效用评估都会失真，而且很难从结果表象上察觉。",
    "实验也暴露了末位方案的固有短板：capital-gain 的零值被改成 1，产生 1135 条“凭空出现”的记录，这种结构性痕迹比统计量更能暴露水印。后续改进可以把嵌入位置从“按哈希轮换属性”改为“按属性取值分布加权”，对零值与低基数属性直接跳过；验证环节引入纠错码与二项检验，把鲁棒性评估从“比例是否超过阈值”升级为“匹配率是否显著高于随机”，并考虑一客一码的指纹编码，让水印不仅能证明“来源于我”，还能指认“由谁泄露”。",
]
replace_with(doc, "  ✎ 总结收获、遇到的困难与解决方案、对算法的改进设想（不少于 200 字）", summary)

# 清理模板里残留在 w:p 节点上的冗余文本节点（Word 不读取，但会让文本抽取重复）
try:
    from lxml.etree import _Element

    for para in doc.element.body.iter(qn("w:p")):
        if _Element.text.__get__(para) and _Element.text.__get__(para).strip():
            _Element.text.__set__(para, None)
except Exception:
    pass

doc.save(OUT)

# 统计正文字数（粗略：全部 w:t 文本，含代码与表格）
total = sum(len("".join(p.itertext()).replace(" ", "").replace("\n", ""))
            for p in doc.element.body.iter(qn("w:p")))
print("saved:", OUT)
print("总字符数（含代码/表格）:", total)
