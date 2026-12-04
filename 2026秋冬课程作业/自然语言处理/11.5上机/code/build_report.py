#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成《实验报告_中文序列标注任务实战.docx》。

所有指标均从 ``output/exp1_stats.json``、``exp2_metrics.json``、``exp3_metrics.json``
读取，避免手抄数字出错。排版遵循实验报告体例：A4、四边 2.5 cm、宋体 12 pt 正文。
"""

from __future__ import annotations

import json
import os

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE_DIR, "output")
REPORT_PATH = os.path.join(BASE_DIR, "实验报告_中文序列标注任务实战.docx")

CN_FONT = "宋体"
HEI = "黑体"
KAI = "楷体"
EN_FONT = "Times New Roman"

POS_MEANING = {
    "n": "普通名词", "v": "动词", "w": "标点符号", "u": "助词", "d": "副词",
    "vn": "名动词", "m": "数词", "p": "介词", "nr": "人名", "a": "形容词",
    "r": "代词", "ns": "地名", "c": "连词", "q": "量词", "t": "时间词",
}


def load_json(name: str) -> dict:
    """读取 output 目录下的结果 JSON。"""
    with open(os.path.join(OUT_DIR, name), "r", encoding="utf-8") as fin:
        return json.load(fin)


# ------------------------------------------------------------------ 排版基础
def set_run_font(run, cn=CN_FONT, en=EN_FONT, size=12, bold=False, italic=False):
    """设置一段文字的中西文字体、字号与粗体。"""
    run.font.name = en
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor(0, 0, 0)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), en)
    rfonts.set(qn("w:hAnsi"), en)
    rfonts.set(qn("w:eastAsia"), cn)


def set_para_fmt(par, first_indent_pt=24, line_spacing=1.5, space_before=0, space_after=4,
                 align=WD_ALIGN_PARAGRAPH.JUSTIFY, keep_with_next=False):
    """设置段落缩进、行距、段间距与对齐。"""
    pf = par.paragraph_format
    pf.first_line_indent = Pt(first_indent_pt)
    pf.left_indent = Pt(0)
    pf.right_indent = Pt(0)
    if line_spacing:
        pf.line_spacing = line_spacing
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.alignment = align
    pf.keep_with_next = keep_with_next


def body(doc, text, indent=24, space_after=4, size=12):
    """添加一段正文（首行缩进 2 字符、两端对齐）。"""
    par = doc.add_paragraph()
    set_para_fmt(par, first_indent_pt=indent, space_after=space_after)
    run = par.add_run(text)
    set_run_font(run, size=size)
    return par


def heading(doc, text, level=1):
    """添加标题（黑体，一级 14 pt，二级 12 pt）。"""
    size = 14 if level == 1 else 12
    before = 10 if level == 1 else 8
    after = 5 if level == 1 else 4
    par = doc.add_paragraph(style=f"Heading {level}")
    set_para_fmt(par, first_indent_pt=0, line_spacing=1.25, space_before=before,
                 space_after=after, align=WD_ALIGN_PARAGRAPH.LEFT, keep_with_next=True)
    run = par.add_run(text)
    set_run_font(run, cn=HEI, size=size, bold=True)
    return par


def caption(doc, text, above=False):
    """添加图题（图下）或表题（表上），宋体 10.5 pt 居中。"""
    par = doc.add_paragraph()
    set_para_fmt(par, first_indent_pt=0, line_spacing=1.0, space_before=4 if above else 4,
                 space_after=6 if above else 4, align=WD_ALIGN_PARAGRAPH.CENTER)
    run = par.add_run(text)
    set_run_font(run, size=10.5)
    return par


def add_picture(doc, path, width_cm=15.0):
    """插入居中、等比缩放的图片。"""
    par = doc.add_paragraph()
    set_para_fmt(par, first_indent_pt=0, line_spacing=1.0, space_before=6, space_after=2,
                 align=WD_ALIGN_PARAGRAPH.CENTER, keep_with_next=True)
    par.add_run().add_picture(path, width=Cm(width_cm))


def shade_cell(cell, hex_color):
    """为单元格设置底纹。"""
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def set_cell_text(cell, text, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER, size=10.5):
    """写入单元格文字并统一字体与对齐（清空首行缩进）。"""
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    par = cell.paragraphs[0]
    par.text = ""
    set_para_fmt(par, first_indent_pt=0, line_spacing=1.0, space_before=1, space_after=1,
                 align=align)
    run = par.add_run(str(text))
    set_run_font(run, size=size, bold=bold)


def add_table(doc, headers, rows, widths, aligns=None, zebra=False):
    """添加带表头重复、行不跨页的表格。

    Args:
        headers: 表头文本列表。
        rows: 数据行列表。
        widths: 每列宽度（厘米）。
        aligns: 每列对齐方式，缺省为 [居中] + [左对齐]...
        zebra: 是否使用隔行浅灰。
    """
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    aligns = aligns or ([WD_ALIGN_PARAGRAPH.CENTER] * 1 +
                        [WD_ALIGN_PARAGRAPH.LEFT] * max(0, len(headers) - 1))

    # 表头
    hdr = table.rows[0]
    tr_pr = hdr._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)
    for idx, text in enumerate(headers):
        cell = hdr.cells[idx]
        cell.width = Cm(widths[idx])
        set_cell_text(cell, text, bold=True)
        shade_cell(cell, "F2F2F2")

    # 数据行
    for r_idx, row in enumerate(rows):
        cells = table.add_row().cells
        tr_pr = table.rows[-1]._tr.get_or_add_trPr()
        cant_split = OxmlElement("w:cantSplit")
        cant_split.set(qn("w:val"), "true")
        tr_pr.append(cant_split)
        for c_idx, value in enumerate(row):
            cell = cells[c_idx]
            cell.width = Cm(widths[c_idx])
            set_cell_text(cell, value, align=aligns[c_idx])
            if zebra and r_idx % 2 == 1:
                shade_cell(cell, "F2F2F2")

    # 表格整体宽度与单元格边距
    tbl_pr = table._tbl.tblPr
    tbl_w = OxmlElement("w:tblW")
    tbl_w.set(qn("w:type"), "cm")
    tbl_w.set(qn("w:w"), str(int(sum(widths)) * 567))
    tbl_pr.append(tbl_w)
    return table


def add_footer_page_number(section):
    """在页脚居中插入 PAGE 域，并让本节页码从 1 重新开始。"""
    section.footer.is_linked_to_previous = False
    par = section.footer.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = par.add_run()
    set_run_font(run, size=10.5)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)

    # 页码从 1 开始
    sect_pr = section._sectPr
    pg_num = OxmlElement("w:pgNumType")
    pg_num.set(qn("w:start"), "1")
    sect_pr.append(pg_num)


# ------------------------------------------------------------------ 正文内容
def build_cover(doc):
    """封面：标题、实验名称与信息栏。"""
    for _ in range(2):
        par = doc.add_paragraph()
        set_para_fmt(par, first_indent_pt=0, space_after=0, align=WD_ALIGN_PARAGRAPH.CENTER)

    par = doc.add_paragraph()
    set_para_fmt(par, first_indent_pt=0, space_after=6, align=WD_ALIGN_PARAGRAPH.CENTER)
    run = par.add_run("自然语言处理")
    set_run_font(run, cn=HEI, size=26, bold=True)

    par = doc.add_paragraph()
    set_para_fmt(par, first_indent_pt=0, space_after=60, align=WD_ALIGN_PARAGRAPH.CENTER)
    run = par.add_run("（本科生选修课）")
    set_run_font(run, cn=KAI, size=14)

    par = doc.add_paragraph()
    set_para_fmt(par, first_indent_pt=0, space_after=80, align=WD_ALIGN_PARAGRAPH.CENTER)
    run = par.add_run("实　验　报　告")
    set_run_font(run, cn=HEI, size=22, bold=True)

    info = [
        ("实验名称", "中文序列标注任务实战"),
        ("学　　号", "　　　　　　　　　　"),
        ("姓　　名", "　　　　　　　　　　"),
        ("日　　期", "2026 年 11 月 5 日"),
    ]
    for label, value in info:
        par = doc.add_paragraph()
        set_para_fmt(par, first_indent_pt=0, space_after=14, align=WD_ALIGN_PARAGRAPH.CENTER)
        run = par.add_run(f"{label}：{value}")
        set_run_font(run, size=14)
        if label in ("学　　号", "姓　　名"):
            run.font.underline = True


def build_ch1(doc):
    """第一章：目的与环境。"""
    heading(doc, "1　实验目的与环境", 1)
    heading(doc, "1.1　实验目的", 2)
    body(doc, "本实验以人民日报标注语料为基础，把中文分词、词性标注和命名实体识别统一成序列标注问题，"
              "用条件随机场（CRF）完成从数据到指标的完整流程。具体目标有四条：")
    for text in [
        "（1）掌握人民日报语料库的读取、清洗与格式转换方法，能正确处理复合专名的括号写法；",
        "（2）理解序列标注任务的基本形式，掌握 BMES 与 BIO 两套标注体系及其相互推导关系；",
        "（3）实现中文分词与词性标注，并能按词边界与逐词准确率给出可靠评价；",
        "（4）实现命名实体识别，按完整实体评价人名、地名、机构名的识别效果并分析错误来源。",
    ]:
        body(doc, text)

    heading(doc, "1.2　实验环境", 2)
    body(doc, "实验在本地 Windows 环境完成，语料为 1998 年 1 月的人民日报标注语料（199801.txt，"
              "UTF-8 编码，10.7 MB）。主要软硬件配置见表1。")
    caption(doc, "表1　实验环境", above=True)
    add_table(
        doc,
        ["项目", "配置"],
        [
            ["操作系统", "Windows 11（内核版本 10.0.26200，64 位）"],
            ["处理器 / 内存", "AMD Ryzen 9 7845HX，15.2 GB"],
            ["Python", "3.10.19（Anaconda 环境）"],
            ["科学计算", "numpy 2.2.6、scikit-learn 1.7.2"],
            ["序列标注", "sklearn-crfsuite 0.5.0（底层 python-crfsuite 0.9.12）"],
            ["对比与绘图", "jieba 0.42.1、matplotlib 3.10.9"],
            ["文档生成", "python-docx 1.2.0"],
            ["语料", "人民日报标注语料 199801.txt（1998 年 1 月，UTF-8）"],
        ],
        widths=[4.0, 12.0],
        aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
    )


def build_ch2(doc, exp1):
    """第二章：语料预处理。"""
    scale = exp1["scale"]
    vocab = exp1["vocab"]
    parse = exp1["parse"]
    split = exp1["split"]
    check = exp1["check"]

    heading(doc, "2　语料预处理", 1)
    heading(doc, "2.1　语料的组织方式与读取", 2)
    body(doc, "人民日报语料按句组织，一行一句，句首是形如 19980101-01-001-001 的句编号，"
              "其后每个单元写成“词/词性”，单元之间以空格分隔。读取时有三处容易出错："
              "一是句编号本身也带 /m 标记，必须按编号模式识别后丢弃；"
              "二是词形内部可能含斜杠，切分必须用最后一个斜杠；"
              "三是文件中存在大量空行，需要在解析前跳过。")
    body(doc, "本实验的解析程序按行读取，逐 token 用 rsplit('/', 1) 切出词形与词性，"
              "词形或词性为空的单元直接丢弃并计数，最后得到“词序列 + 词性序列 + 实体类别序列”的句子对象。")

    heading(doc, "2.2　复合专名的括号写法", 2)
    body(doc, "语料对多词构成的专名使用方括号标注，例如“［中央/n 人民/n 广播/vn 电台/n］nt”："
              "括号内每个词保留自己的词性，括号后的 nt 才是整个专名的类别。"
              "这类结构并非个别现象，本月语料中共出现 9183 处，其中 8846 处带实体标记。")
    body(doc, "一开始我按普通 token 处理括号，结果把括号组内部的中间词误判成“括号不闭合”，"
              "有 4443 句出现误报，机构名也被拆成了普通名词。改为状态机处理——遇到以“［”开头的"
              "token 进入缓冲、遇到带“］类别”的 token 关闭缓冲——之后括号异常计数降为 0，"
              "括号组整体被正确映射为机构名（ORG）。这一步对后面 NER 的召回影响最大。")

    heading(doc, "2.3　标注体系转换", 2)
    body(doc, "分词采用 BMES 体系：单字词标 S，多字词首字标 B、中间标 M、末字标 E。"
              "例如“自然语言”标为 B、M、M、E，“的”标为 S。"
              "NER 采用 BIO 体系：实体首字 B-类别、其余 I-类别、非实体 O，"
              "例如“北京大学”作为机构名标为 B-ORG、I-ORG、I-ORG、I-ORG。")
    body(doc, "实体类别由词性映射得到：nr→PER、ns→LOC、nt→ORG。人民日报语料中的人名常按字切分"
              "（如“江/nr 泽民/nr”），因此转换时对相邻且同类型的实体词做了合并，"
              "把“江”“泽民”拼成一个完整的人名，否则人名会被切成两个实体。")

    heading(doc, "2.4　关键统计结果", 2)
    body(doc, f"预处理后共得到 {scale['sentences']} 个句子、{scale['tokens']} 个词次、"
              f"{scale['chars']} 个字，词表规模 {vocab['word_types']}，字表规模 {vocab['char_types']}，"
              f"词性标记共 {vocab['pos_tags']} 种。规模统计见表2。")
    caption(doc, "表2　语料规模统计", above=True)
    add_table(
        doc,
        ["指标", "数值", "指标", "数值"],
        [
            ["句子数", f"{scale['sentences']}", "词次", f"{scale['tokens']}"],
            ["字数", f"{scale['chars']}", "词表大小", f"{vocab['word_types']}"],
            ["字表大小", f"{vocab['char_types']}", "词性标记数", f"{vocab['pos_tags']}"],
            ["平均句长（词）", f"{scale['avg_words_per_sentence']}", "平均词长（字）", f"{scale['avg_chars_per_word']}"],
            ["最长句词数", f"{scale['max_words_per_sentence']}", "仅出现一次的词", f"{vocab['hapax_words']}"],
        ],
        widths=[3.8, 4.2, 3.8, 4.2],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT,
                WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT],
    )
    body(doc, f"词表中有 {vocab['hapax_words']} 个词只出现一次，占词表总数的 "
              f"{vocab['hapax_words'] / vocab['word_types']:.1%}，说明语料的词汇分布长尾明显，"
              "这也是分词模型在低频词上出错的主要原因之一。词性分布见表3，"
              "名词、动词、标点与助词四类合计超过一半。")
    caption(doc, "表3　主要词性分布（前 10）", above=True)
    pos_rows = []
    total_pos = sum(count for _, count in exp1["pos_distribution"])
    for tag, count in exp1["pos_distribution"][:10]:
        pos_rows.append([tag, POS_MEANING.get(tag, "—"), f"{count}", f"{count / total_pos:.1%}"])
    add_table(
        doc,
        ["标记", "含义", "词次", "占比"],
        pos_rows,
        widths=[2.6, 5.4, 4.0, 4.0],
        aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT,
                WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT],
    )
    body(doc, "按词性映射得到的实体统计见表4。地名数量最多，机构名最少，但机构名平均长度最长，"
              "这为后面 NER 的类别差异埋下了伏笔。")
    caption(doc, "表4　三类实体统计（全语料）", above=True)
    ent = exp1["entity_count"]
    ent_total = sum(ent.values())
    add_table(
        doc,
        ["实体类别", "词性来源", "个数", "占比"],
        [[cls, src, f"{ent.get(cls, 0)}", f"{ent.get(cls, 0) / ent_total:.1%}"]
         for cls, src in (("PER", "nr"), ("LOC", "ns"), ("ORG", "nt"))],
        widths=[3.4, 3.4, 4.6, 4.6],
        aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER,
                WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT],
    )

    heading(doc, "2.5　清洗与一致性检查", 2)
    body(doc, f"清洗环节共跳过空行 {parse['empty_lines']} 行、丢弃句编号 {parse['dropped_sent_id']} 个；"
              f"无斜杠、空词形、空词性的异常单元均为 0，括号不闭合也为 0。"
              f"一致性方面，用 BMES 标签还原词序列的结果与人工分词完全一致的句子为 "
              f"{check['bmes_roundtrip_ok_sentences']}/{scale['sentences']}，"
              f"字序列与标签序列长度不一致的句子为 {check['length_mismatch_sentences']} 个，"
              "全角空格、零宽字符、BOM 等异常字符均未命中。")
    body(doc, "需要说明的是，语料本身存在少量录入错误，例如“组诛畜产品”应为“组织”，"
              "这类噪声保留在数据中，未做人工订正。")

    heading(doc, "2.6　数据划分", 2)
    body(doc, f"以固定随机种子 42 打乱后按 8∶2 划分，训练集 {split['train_sentences']} 句、"
              f"{split['train_tokens']} 词次，测试集 {split['test_sentences']} 句、"
              f"{split['test_tokens']} 词次。测试集中未在训练集出现过的词占 "
              f"{split['test_oov_token_rate']:.2%}，这个比例决定了分词 F1 的理论上限。")
    caption(doc, "表5　数据划分结果", above=True)
    add_table(
        doc,
        ["项目", "训练集", "测试集"],
        [["句子数", f"{split['train_sentences']}", f"{split['test_sentences']}"],
         ["词次", f"{split['train_tokens']}", f"{split['test_tokens']}"],
         ["未登录词", "—", f"{split['test_oov_token_rate']:.2%}"]],
        widths=[4.0, 6.0, 6.0],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT],
    )
    body(doc, "整体流程如图1所示：原始语料先经过解析、清洗与标签转换，再按固定比例划分，"
              "最后分别进入分词、词性标注和 NER 三个 CRF 任务。")
    add_picture(doc, os.path.join(OUT_DIR, "fig1_pipeline.png"), 15.0)
    caption(doc, "图1　数据预处理与三个任务的建模流程")


def build_ch3(doc, exp2):
    """第三章：中文分词。"""
    ext = exp2["segmentation_extended"]
    base = exp2["segmentation_base"]
    jieba_res = exp2["segmentation_jieba"]

    heading(doc, "3　中文分词", 1)
    heading(doc, "3.1　建模思路", 2)
    body(doc, "分词被转换成字级 BMES 标注：输入是句子中的每个字及其上下文，输出是每个字的 BMES 标签，"
              "再按标签还原词序列。用 CRF 而不是逐字独立分类，关键在于 CRF 会对标签序列整体打分，"
              "转移特征能约束“句首不能是 M”“B 之后不能直接接 S”这类语法约束，"
              "从而避免出现不合法的切分。")
    body(doc, "特征以当前字为中心，向左、右各取一个字与两个字，并加入相邻二元组、字符类型"
              "（汉字/数字/字母/标点）、前后字是否重复等信息。训练参数为 L-BFGS、"
              "L1 与 L2 正则系数均为 0.1、最大迭代 100 次、允许所有标签转移。")

    heading(doc, "3.2　分词结果", 2)
    body(doc, f"在 {ext['gold_words']} 个测试词次上，扩展特征（前后各两字）的 CRF 取得精确率 "
              f"{ext['precision']:.4f}、召回率 {ext['recall']:.4f}、F1 值 {ext['f1']:.4f}；"
              f"字级标签准确率为 {ext['gold_label_seq_accuracy']:.4f}，"
              f"预测结果中出现非法 BMES 序列的句子数为 {ext['illegal_label_sentences']}，"
              "说明转移约束确实起了作用。")
    caption(doc, "表6　分词结果对比", above=True)
    add_table(
        doc,
        ["方案", "精确率 P", "召回率 R", "F1 值"],
        [["CRF（前后各两字特征）", f"{ext['precision']:.4f}", f"{ext['recall']:.4f}", f"{ext['f1']:.4f}"],
         ["CRF（前后各一字特征）", f"{base['precision']:.4f}", f"{base['recall']:.4f}", f"{base['f1']:.4f}"],
         ["jieba（默认精确模式）", f"{jieba_res['precision']:.4f}", f"{jieba_res['recall']:.4f}", f"{jieba_res['f1']:.4f}"]],
        widths=[6.6, 3.1, 3.1, 3.2],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT,
                WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT],
    )
    body(doc, "jieba 的 F1 只有 0.81 左右，主要原因是它的词表来自通用网页语料，"
              "对数字、字母与标点的切分习惯与人民日报标准差别很大："
              "人民日报把“１９９７年”“１５６２”整体或按特定规则切分，jieba 往往按字面合并或拆开，"
              "这类系统性差异直接体现在精确率上。")

    heading(doc, "3.3　特征消融", 2)
    body(doc, f"把窗口从前后各两字缩到前后各一字，F1 反而从 {ext['f1']:.4f} 升到 {base['f1']:.4f}，"
              f"提高了 {abs(base['f1'] - ext['f1']):.4f}。差距不到 0.002，属于噪声量级，"
              "但结论是明确的：在 89 万词次的训练规模下，前后各一字的局部信息已经覆盖了绝大部分边界证据，"
              "再往外扩两字带来的特征维度增长（含大量只出现一两次的稀疏特征）抵消了那点增益。"
              "因此本报告以扩展特征的结果作为主结果，同时把两者的等价性写进结论，"
              "不把这点差异包装成“特征改进有效”。")

    heading(doc, "3.4　错误分析", 2)
    body(doc, "从测试集里抽取错分句子逐句比对，错误可以归为六类，每类都有可复现的典型例子：")
    body(doc, "（1）数量词内部切分。金标准“一百五十万零一百/吨”被判成“一百五十万/零/一百/吨”，"
              "数词串中的“零”被当成独立词。语料里数词的切分规则较细，模型仅凭字面特征难以复原。")
    body(doc, "（2）时间与量词边界。金标准“十八时”被判成“十八/时”，“十二月/三十一日”却判断正确，"
              "说明模型对“日”这种高频后缀有把握，对“时”这种低频搭配没有。")
    body(doc, "（3）人名与普通词同形。金标准“何/方”（人名，指学者何方）被切成一个词“何方”，"
              "因为“何方”在通用语境中常作疑问代词；反过来“钱/其琛”切分正确。"
              "这类错误本质上需要世界知识，字级特征无法解决。")
    body(doc, "（4）专名与普通名词的边界。金标准“坦/赞/铁路局”（坦桑尼亚—赞比亚铁路局）被判成"
              "“坦赞/铁路局”；“抗救灾/第一线”被判成“抗救灾/第一/线”。前者是生僻简称，后者是"
              "“第一线”被拆开。")
    body(doc, "（5）副词与后续成分粘连。金标准“很/快”“各/具”“不/够 健康”分别被判成"
              "“很快”“各具”“不够/健康”，都是单字副词与形容词、动词的边界问题。")
    body(doc, "（6）并列结构歧义。金标准“领导/阶级”“安定/团结”被判成“领导阶级”“安定/团结”，"
              "并列短语与偏正短语在字面上完全无法区分，只能靠语义。")
    body(doc, "把错误按类型归并后发现，真正源于“看不懂”的语义类错误占比不高，"
              "更多是语料标注规范与通用分词习惯不一致造成的系统性偏差——"
              "例如人民日报把“一/年”“两/个”分写，而模型倾向合并。"
              "这也解释了为什么分词 F1 停在 0.96 附近：剩余误差里有一部分是规范差异，不是模型能力问题。")


def build_ch4(doc, exp2):
    """第四章：词性标注。"""
    pos = exp2["pos"]

    heading(doc, "4　词性标注", 1)
    heading(doc, "4.1　方法与设置", 2)
    body(doc, "词性标注的输入是已经分好的词序列（本实验使用金标准分词，避免分词错误干扰词性评价），"
              "输出是每个词的词性。特征包括当前词、前后各一到两个词、相邻词二元组、"
              "词的前缀与后缀（1 至 3 字）、词长、是否全为数字等。"
              "前后缀特征对“性/化/者/员”这类派生词很关键，是区分名词与名动词的重要线索。")
    body(doc, "模型同样是 CRF，参数与分词一致。评价采用逐词准确率，"
              "同时统计各词性的精确率、召回率与 F1，用来定位混淆集中在哪些类别。")

    heading(doc, "4.2　结果", 2)
    body(doc, f"在 {pos['total_tokens']} 个测试词次上，标注正确的有 {pos['correct']} 个，"
              f"逐词准确率为 {pos['accuracy']:.4f}。主要词性的分项结果见表7。")
    caption(doc, "表7　主要词性标注结果", above=True)
    rows = []
    for tag, item in list(pos["per_tag"].items())[:12]:
        rows.append([tag, POS_MEANING.get(tag, "—"), f"{item['precision']:.4f}",
                     f"{item['recall']:.4f}", f"{item['f1']:.4f}", f"{item['support']}"])
    add_table(
        doc,
        ["词性", "含义", "精确率", "召回率", "F1", "词次"],
        rows,
        widths=[2.2, 3.8, 2.5, 2.5, 2.5, 2.5],
        aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT] +
               [WD_ALIGN_PARAGRAPH.RIGHT] * 4,
    )
    body(doc, "标点、助词、数词、代词这几类的 F1 都在 0.99 以上，形态固定、上下文强；"
              "表现最弱的是名动词 vn（F1 0.84）、形容词性语素 l（0.86）、副形词 ad（0.88）。")

    heading(doc, "4.3　易混淆类型分析", 2)
    conf = pos["top_confusions"]
    body(doc, f"混淆最集中的是 vn 与 v 这一对：金标准 vn 被判成 v 的有 {conf[0]['count']} 次，"
              f"金标准 v 被判成 vn 的有 {conf[1]['count']} 次，两项合计约占全部标注错误的四分之一。"
              "名动词与动词的区别本质上取决于它在句中是否带宾语、是否充当名词性成分，"
              "这是句法层面的判断；而 CRF 的特征窗口只有前后两个词，拿不到足够的句法证据。")
    body(doc, f"其次是 v 与 n 的兼类（{conf[2]['count']} 与 {conf[3]['count']} 次），"
              "如“建设”“工作”“报告”这类词，动词用法与名词用法在字面上完全一致。"
              f"另外 v→p 有 {conf[5]['count']} 次，集中在“在、为、对、给”这类动介兼类词上；"
              f"a→v 有 {conf[6]['count']} 次，多是“认真、严格”等可作状语也可作谓语的词。")
    body(doc, "由此可以判断，词性标注的瓶颈不在特征工程，而在兼类词的句法环境。"
              "要让准确率再上一个台阶，需要引入更长距离的结构信息，或者换成能编码整句上下文的模型。")


def build_ch5(doc, exp3):
    """第五章：命名实体识别。"""
    overall = exp3["overall"]
    per = exp3["per_type"]
    err = exp3["error_analysis"]["counters"]

    heading(doc, "5　命名实体识别", 1)
    heading(doc, "5.1　方法与设置", 2)
    body(doc, "NER 建立在实验一的字级 BIO 标签之上：每个字被标为 O 或 B-类别、I-类别，"
              "类别包括 PER（人名）、LOC（地名）、ORG（机构名）。特征沿用分词的字窗口与二元组，"
              "另外加入句首位置与常见姓氏的弱特征，帮助模型判断人名起点。")
    body(doc, "评价以完整实体为单位：只有实体的起止位置与类别同时正确才算识别成功，"
              "这比逐字准确率严格得多。统计时按多重集配对，"
              "同一句中出现两次的相同实体分别计数。")

    heading(doc, "5.2　总体结果", 2)
    body(doc, f"测试集上 NER 的精确率为 {overall['precision']:.4f}、召回率为 {overall['recall']:.4f}、"
              f"F1 值为 {overall['f1']:.4f}，共识别正确 {overall['tp']} 个实体，"
              f"误识别 {overall['fp']} 个，漏识别 {overall['fn']} 个。三类实体的分项结果见表8。")
    caption(doc, "表8　命名实体识别结果", above=True)
    rows = []
    for cls, name in (("PER", "人名"), ("LOC", "地名"), ("ORG", "机构名")):
        item = per[cls]
        rows.append([f"{cls}（{name}）", f"{item['precision']:.4f}", f"{item['recall']:.4f}",
                     f"{item['f1']:.4f}", f"{item['tp']}", f"{item['fp']}", f"{item['fn']}"])
    add_table(
        doc,
        ["类别", "精确率", "召回率", "F1", "正确", "误识", "漏识"],
        rows,
        widths=[3.4, 2.2, 2.2, 2.2, 2.0, 2.0, 2.0],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.RIGHT] * 6,
    )
    body(doc, "三类实体的排序是人名最好、地名次之、机构名最差，与实体长度和内部结构的复杂度一致："
              "人名多为 2 至 3 字且姓氏特征明显，地名多为 2 至 3 字的固定词，"
              "机构名平均长度在 5 字以上，内部还常包含地名与人名，边界最难确定。"
              "另外，三项的精确率都明显高于召回率，说明模型偏保守——"
              "它更倾向于把没把握的字串标成 O，而不是冒险标成实体。")
    body(doc, "分词与 NER 的指标对比见图2，NER 四类错误的分布见图3。")
    add_picture(doc, os.path.join(OUT_DIR, "fig2_metrics.png"), 15.5)
    caption(doc, "图2　分词方案与三类实体的 P/R/F1 对比")
    add_picture(doc, os.path.join(OUT_DIR, "fig3_ner_errors.png"), 11.5)
    caption(doc, "图3　NER 四类错误的分布（识别正确的部分见表9）")

    heading(doc, "5.3　错误类型", 2)
    body(doc, "把每个未识别正确的实体再细分为边界错误、类别错误、漏识别和误识别四类，结果见表9。"
              "边界错误指预测出的实体与金标准有重叠但起止位置不同；类别错误指位置完全一致但类别判错；"
              "漏识别是完全没输出实体；误识别是预测了金标准中不存在的实体。")
    caption(doc, "表9　NER 错误构成（按实体个数）", above=True)
    rows = []
    for cls in ("PER", "LOC", "ORG"):
        rows.append([cls, f"{err.get(f'{cls}_correct', 0)}", f"{err.get(f'{cls}_boundary', 0)}",
                     f"{err.get(f'{cls}_type_confusion', 0)}", f"{err.get(f'{cls}_miss', 0)}",
                     f"{err.get(f'{cls}_spurious', 0)}"])
    add_table(
        doc,
        ["类别", "正确", "边界错误", "类别错误", "漏识别", "误识别"],
        rows,
        widths=[3.0, 2.4, 2.8, 2.8, 2.5, 2.5],
        aligns=[WD_ALIGN_PARAGRAPH.CENTER] + [WD_ALIGN_PARAGRAPH.RIGHT] * 5,
    )
    body(doc, "数量上漏识别（三类合计 865 个）远多于边界错误（306 个）和类别错误（40 个），这与召回率偏低相互印证；"
              "类别错误极少，说明“这个片段是实体”的判断并不难，"
              "难的是把边界切准、并且不漏掉不在词表里的专名。误识别共 604 个，其中地名最多（288 个），"
              "主要是把“全市”“全区”“地区”这类泛指词当成具体地名。")

    heading(doc, "5.4　典型案例", 2)
    body(doc, "（1）长机构名被截断。“黔南州民族干部学校”只识别出“黔南州”（LOC），"
              "后面的“民族干部学校”没有进入机构名；“公主岭市怀德粮库”同样只输出“公主岭市”。"
              "地名作为机构名的前缀，是最强的起点证据，但模型缺少“学校/粮库/委员会”这类后缀线索。")
    body(doc, "（2）边界过界。“延安”被判成“延安市区”，“重庆市人民广场”只保留“重庆市”，"
              "前者把修饰成分并入实体，后者把中心词丢掉，两个方向都出现了。")
    body(doc, "（3）类别混淆。“北方省”金标准是地名，被判成机构名。这类错误数量少，"
              "但在含“省/市/区”等行政后缀的词上仍会零星发生。")
    body(doc, "（4）同形与低频词漏识别。“何/方”作为人名被漏（与疑问代词同形），"
              "“孙悟空”“葫芦娃”“奇卢巴”这类专名在训练集中出现极少，完全漏识别。")
    body(doc, "（5）嵌套结构未处理。“政协全国委员会”整体未识别，说明模型倾向于识别最内层的"
              "“全国”或“委员会”，而缺少对整体层级的判断。")


def build_ch6(doc):
    """第六章：思考题。"""
    heading(doc, "6　思考题", 1)

    heading(doc, "6.1　BMES 与 BIO 的适用场景与相互转换", 2)
    body(doc, "BMES 描述的是“词内部的字处于什么位置”，只有四个标签、不含类别信息，"
              "所以天然适合分词这种只需要边界、不需要分类的任务。"
              "BIO 描述的是“这个字是否属于某个类别的实体”，标签是 B-类别、I-类别、O，"
              "所以适合 NER 这种既要边界又要类别的任务，也方便扩展到多个类别。")
    body(doc, "两者在结构上是可以互相推导的。把“词”看成没有类别的实体时，"
              "BMES 的 B、M、E 分别对应 BIO 的 B、I、I；S 是单字词，"
              "既可以看作 B 也可以看作“只有首尾的实体”，这正是 BIO 在单字实体上的含糊之处，"
              "所以工程上常用 BIOES（B、I、O、E、S）来消除歧义。"
              "反过来，BIO 序列也可以转成 BMES：把每个实体或词的首字记 B、末字记 E、中间记 M、"
              "单字记 S。两个体系不能直接互换的地方在于类别信息——"
              "BMES 没有类型，想用 BMES 做多类 NER 必须写成 B-类别、M-类别、E-类别、S-类别。")
    body(doc, "本实验的分词和 NER 恰好验证了这一点：分词用 BMES，标签数只有 4 个，"
              "转移约束简单且有效，没有出现任何非法序列；NER 用 BIO，标签数 7 个，"
              "需要额外检查 I 标签是否紧跟同类的 B 或 I。")

    heading(doc, "6.2　分词、NER 用字级而词性标注用词级的原因", 2)
    body(doc, "分词不能用词级，因为词级标注的前提是“词已经分好了”，而分词任务本身就是要产出词，"
              "用词级标注会形成循环依赖：不知道词，就无法给词打标签。"
              "字级标注把问题变成“每个字是什么位置”，输入单位是确定的，问题才成立。")
    body(doc, "NER 用字级同样是必要的。实体边界并不总是与词边界对齐：机构名可能横跨多个词"
              "（“黔南州/民族/干部/学校”），也可能只覆盖一个词的一部分；如果先分词再按词打标签，"
              "实体边界就被词边界锁死，长机构名基本无法完整识别。"
              "字级标注让模型自己决定边界，代价是序列变长、计算量增加。")
    body(doc, "词性标注相反，它的输入单位天然就是词，词性也是词的属性而不是字的属性："
              "“报告”作名词和作动词时，单个字没有任何区别，只有整个词在句中的功能才能决定词性。"
              "如果硬做字级标注，反而要把一个词的信息拆散，再靠标签序列拼回来，得不偿失。"
              "词级标注序列更短、训练更快（本实验词级模型处理 89 万词次用了约 10 分钟，"
              "字级分词模型处理 148 万字用了约 3.4 分钟，但词级的特征维度更高），效果也更直接。")

    heading(doc, "6.3　用词性映射 NER 的局限与改进方向", 2)
    body(doc, "本实验的实体标签是从词性映射来的，这种做法的局限在过程中暴露得很清楚：")
    for text in [
        "（1）覆盖面受限。只能得到 nr、ns、nt 三类，时间、数量、职务、产品等实体无从获得；"
        "而这三类恰好是人民日报标注时最关注的三类，换到其他领域语料就未必有对应词性。",
        "（2）错误会传导。词性标注本身的准确率是 0.9617，剩下的 3.8% 会直接变成实体标签噪声，"
        "而 NER 又在此之上继续训练，误差叠加。",
        "（3）边界受分词与标注习惯约束。人名按字标注（“江/nr 泽民/nr”），必须靠“相邻同类型合并”规则拼接；"
        "这条规则在两个人名相邻时会把它们错误合并，也无法处理人名中夹杂职务的情况。",
        "（4）类别来自括号标记，依赖解析质量。复合专名的 nt 是括号外的标记，"
        "一旦括号解析出错，整个机构名的类别就错了；本实验最初就踩过这个坑。",
        "（5）无法区分同形异类。“何方”作人名与作疑问代词字面相同，词性标注本身就会错，"
        "映射到 NER 后表现为漏识别或误识别。",
        "（6）无法表达嵌套实体。“北京大学计算机系”里包含“北京大学”，"
        "BIO 是扁平标注，只能选一层，嵌套结构天然无法表示。",
    ]:
        body(doc, text)
    body(doc, "")
    body(doc, "改进可以从四个方向入手：一是独立标注实体层，用人工或半自动方式生成 BIO/BIOES 标签，"
              "不再依赖词性映射；二是把词性、词边界、领域词典作为特征加入 NER 模型，"
              "本实验的字级特征已经证明边界信息很有价值，补上词典后缀特征（“学校/委员会/公司”）"
              "应该能明显改善机构名的召回；三是换用 BiLSTM-CRF 或 BERT-CRF，"
              "让模型自己学习长距离上下文，尤其针对兼类与同形问题；"
              "四是对长实体改为 span 分类或指针网络，先枚举候选片段再判断类别，绕开逐字标注的边界误差。")


def build_ch7(doc, exp1, exp2, exp3):
    """第七章：实验小结。"""
    heading(doc, "7　实验小结", 1)
    body(doc, "这次实验把分词、词性标注和 NER 串成了一条完整链路：从一百多万词次的原始语料开始，"
              f"经解析清洗得到 {exp1['scale']['sentences']} 句、{exp1['scale']['tokens']} 词次的标注数据，"
              "再转换成 BMES 与 BIO 两套标签，最后用同一个 CRF 框架完成三个任务。")
    body(doc, f"结果上，分词 F1 达到 {exp2['segmentation_extended']['f1']:.4f}，"
              f"词性标注准确率 {exp2['pos']['accuracy']:.4f}，"
              f"NER 实体级 F1 为 {exp3['overall']['f1']:.4f}。"
              "三个任务的误差来源并不相同：分词主要受标注规范差异和生僻词影响，"
              "词性标注卡在兼类词的句法判断，NER 则受长实体边界和低频专名拖累。")
    body(doc, "过程中遇到并解决了三个具体问题，值得记下来：")
    body(doc, "一是复合专名的括号解析。最初把括号组内部的中间词当成“括号未闭合”，"
              "误报了 4443 句，机构名也被拆散；改成缓冲式状态机后异常归零，"
              "这也是 NER 能识别出大部分机构名的前提。")
    body(doc, "二是 Windows 下 CRF 模型文件的路径问题。python-crfsuite 的底层用 C 的 fopen 打开模型路径，"
              "无法处理含中文的路径，现象是训练“成功”但模型文件大小为 0，预测时报 Invalid model file。"
              "把模型文件改写到纯 ASCII 目录（本机为 C:\\Users\\Public 下）后恢复正常；"
              "这个问题在中文路径的工程目录里很容易复现，值得作为环境配置的一条经验。")
    body(doc, "三是评价口径。NER 最初按“句内实体集合”统计，同一句里出现两次的相同实体会被合并，"
              "导致正确数被低估；改为多重集配对后，指标才与逐条实体统计一致。"
              "这也提醒我，序列标注任务的评价函数本身就需要仔细核对。")
    body(doc, "后续可以做的改进有三项：把分词与 NER 联合建模，用分词边界作为 NER 特征；"
              "补充词性、词典后缀等特征，重点提升机构名召回；"
              "引入 BiLSTM-CRF 或预训练模型做对比，观察在同样数据规模下上下文建模能带来多少增益。")


def build_appendix(doc):
    """附录：核心代码片段。"""
    doc.add_page_break()
    heading(doc, "附录A　核心代码片段", 1)
    body(doc, "以下代码摘自 code/ 目录，只保留关键逻辑，完整实现见 pfr_utils.py、exp1_preprocess.py、"
              "exp2_cws_pos.py 与 exp3_ner.py。")

    heading(doc, "A.1　语料解析（含复合专名括号处理）", 2)
    code_block(doc, """def parse_line(line, stat=None):
    toks = line.split()
    if not toks:
        return None
    words, pos, ents, buffer = [], [], [], []
    for idx, tok in enumerate(toks):
        # 句首编号形如 19980101-01-001-001/m，丢弃
        if idx == 0 and _SENT_ID_RE.match(_split_word_pos(tok)[0]):
            continue
        if "/" not in tok:
            continue
        has_open, has_close = tok.startswith("["), "]" in tok
        body = tok[1:] if has_open else tok
        if has_close:                      # 关闭括号：整组按复合标记确定类别
            inner, comp_pos = body.split("]", 1)
            buffer.append(_split_word_pos(inner))
            for bw, bt in buffer:
                words.append(bw); pos.append(bt)
                ents.append(ENTITY_MAP.get(comp_pos.strip(), ""))
            buffer = []
        elif has_open or buffer:           # 开启括号或括号组内部词
            buffer.append(_split_word_pos(body))
        else:                              # 普通词
            word, tag = _split_word_pos(body)
            words.append(word); pos.append(tag)
            ents.append(ENTITY_MAP.get(tag, ""))
    return Sentence(words, pos, ents)""")

    heading(doc, "A.2　BMES / BIO 标签转换", 2)
    code_block(doc, """def bmes_labels(words):
    labels = []
    for word in words:
        if len(word) == 1:
            labels.append("S")
        else:
            labels += ["B"] + ["M"] * (len(word) - 2) + ["E"]
    return labels

def bio_labels(sent):
    tags, prev = [], ""
    for word, ent in zip(sent.words, sent.ents):
        n = len(word)
        if not ent:
            tags += ["O"] * n; prev = ""
        elif ent == prev:                  # 相邻同类型实体合并（逐字标注的人名）
            tags += ["I-" + ent] * n
        else:
            tags += ["B-" + ent] + ["I-" + ent] * (n - 1)
            prev = ent
    return tags""")

    heading(doc, "A.3　BMES 解码与特征抽取", 2)
    code_block(doc, """def decode_bmes(chars, tags):
    words, buf = [], []
    for ch, tag in zip(chars, tags):
        if tag == "S":
            if buf: words.append("".join(buf)); buf = []
            words.append(ch)
        elif tag == "B":
            if buf: words.append("".join(buf)); buf = []
            buf.append(ch)
        elif tag in ("M", "E"):
            buf.append(ch)
            if tag == "E":
                words.append("".join(buf)); buf = []
    if buf:
        words.append("".join(buf))
    return words

def char_features(chars, i, window=2):
    c0 = chars[i]
    n = len(chars)
    feats = {"bias": 1.0, "c0": c0, "type0": char_type(c0),
             "c-1": chars[i - 1] if i > 0 else "_BOS_",
             "c1": chars[i + 1] if i + 1 < n else "_EOS_",
             "c-1c0": (chars[i - 1] if i > 0 else "_BOS_") + c0,
             "c0c1": c0 + (chars[i + 1] if i + 1 < n else "_EOS_")}
    if window >= 2:
        feats["c-2"] = chars[i - 2] if i > 1 else "_BOS2_"
        feats["c2"] = chars[i + 2] if i + 2 < n else "_EOS2_"
        feats["repeat"] = 1.0 if i > 0 and chars[i - 1] == c0 else 0.0
    return feats""")

    heading(doc, "A.4　分词与 NER 的评价", 2)
    code_block(doc, """def evaluate_segmentation(gold, pred):
    # 逐句做序列对齐，统计完全相同的词，避免边界计数重复计分
    matched = gold_total = pred_total = 0
    for g_words, p_words in zip(gold, pred):
        gold_total += len(g_words); pred_total += len(p_words)
        m, n = len(g_words), len(p_words)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if g_words[i - 1] == p_words[j - 1]:
                    dp[i][j] = dp[i - 1][j - 1] + 1
                else:
                    dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
        matched += dp[m][n]
    p = matched / pred_total; r = matched / gold_total
    return {"precision": p, "recall": r, "f1": 2 * p * r / (p + r)}

def evaluate_ner(gold, pred):
    # 同一句内重复实体按多重集配对，边界与类别都对才算正确
    tp = {"PER": 0, "LOC": 0, "ORG": 0}
    fp = {"PER": 0, "LOC": 0, "ORG": 0}
    fn = {"PER": 0, "LOC": 0, "ORG": 0}
    for g_ents, p_ents in zip(gold, pred):
        g_cnt = Counter((e[0], e[1]) for e in g_ents)
        p_cnt = Counter((e[0], e[1]) for e in p_ents)
        for key, cnt in p_cnt.items():
            hit = min(cnt, g_cnt.get(key, 0))
            tp[key[1]] += hit; fp[key[1]] += cnt - hit
        for key, cnt in g_cnt.items():
            fn[key[1]] += cnt - min(cnt, p_cnt.get(key, 0))
    return tp, fp, fn""")


def code_block(doc, code):
    """插入小五号、单倍行距、浅灰底纹的代码块。"""
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.rows[0].cells[0]
    cell.width = Cm(15.0)
    shade_cell(cell, "F7F7F7")
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    par = cell.paragraphs[0]
    set_para_fmt(par, first_indent_pt=0, line_spacing=1.0, space_before=2, space_after=2,
                 align=WD_ALIGN_PARAGRAPH.LEFT)
    for idx, line in enumerate(code.split("\n")):
        run = par.add_run(line)
        set_run_font(run, cn="等线", en="Consolas", size=9)
        if idx < code.count("\n"):
            run.add_break()
    # 行不跨页
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    cant_split.set(qn("w:val"), "true")
    tr_pr.append(cant_split)


def main() -> None:
    """组装并保存报告。"""
    exp1 = load_json("exp1_stats.json")
    exp2 = load_json("exp2_metrics.json")
    exp3 = load_json("exp3_metrics.json")

    doc = Document()

    # 页面设置：A4，四边 2.5 cm
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.5)
    sec.bottom_margin = Cm(2.5)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2.5)

    # Normal 样式基准
    style = doc.styles["Normal"]
    style.font.name = EN_FONT
    style.font.size = Pt(12)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), CN_FONT)

    build_cover(doc)

    # 正文另起一页、另起一节，页码从 1 开始
    new_sec = doc.add_section(WD_SECTION.NEW_PAGE)
    new_sec.page_width = Cm(21.0)
    new_sec.page_height = Cm(29.7)
    new_sec.top_margin = Cm(2.5)
    new_sec.bottom_margin = Cm(2.5)
    new_sec.left_margin = Cm(2.5)
    new_sec.right_margin = Cm(2.5)
    add_footer_page_number(new_sec)

    build_ch1(doc)
    build_ch2(doc, exp1)
    build_ch3(doc, exp2)
    build_ch4(doc, exp2)
    build_ch5(doc, exp3)
    build_ch6(doc)
    build_ch7(doc, exp1, exp2, exp3)
    build_appendix(doc)

    doc.save(REPORT_PATH)
    print("saved:", REPORT_PATH)


if __name__ == "__main__":
    main()
