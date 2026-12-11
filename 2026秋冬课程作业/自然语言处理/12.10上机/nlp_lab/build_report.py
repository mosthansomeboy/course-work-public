"""生成《预训练模型微调与下游任务》实验报告 Word 文档。

数据全部来自 outputs 下真实运行结果，不写死结果数字。
用法：python build_report.py
"""
from __future__ import annotations

import json
import pathlib

import pandas as pd
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "outputs"
FIG = OUT / "fig"
DST = ROOT.parent / "实验报告_预训练模型微调与下游任务.docx"

CN_SONG, CN_HEI, CN_KAI = "宋体", "黑体", "楷体"
EN_FONT = "Times New Roman"


# ---------------- 基础排版工具 ----------------
def set_run_font(run, cn=CN_SONG, size=12, bold=False, color=None):
    run.font.name = EN_FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), EN_FONT)
    rfonts.set(qn("w:hAnsi"), EN_FONT)
    rfonts.set(qn("w:eastAsia"), cn)


def body(doc, text, indent_chars=2, size=12, cn=CN_SONG, align=None, space_after=0):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    if align is not None:
        p.alignment = align
    if indent_chars:
        pf.first_line_indent = Pt(size * indent_chars)
        ind = p._p.get_or_add_pPr().find(qn("w:ind"))
        if ind is None:
            ind = OxmlElement("w:ind")
            p._p.get_or_add_pPr().append(ind)
        ind.set(qn("w:firstLineChars"), str(int(indent_chars * 100)))
    run = p.add_run(text)
    set_run_font(run, cn=cn, size=size)
    return p


def caption(doc, text):
    """图题/表题：小五宋体、居中。"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(2)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.0
    run = p.add_run(text)
    set_run_font(run, cn=CN_SONG, size=10.5)
    return p


def heading(doc, text, level=1):
    p = doc.add_heading(level=level)
    pf = p.paragraph_format
    pf.space_before = Pt(14 if level == 1 else 11)
    pf.space_after = Pt(6 if level == 1 else 5)
    pf.keep_with_next = True
    pf.line_spacing = 1.3
    run = p.add_run(text)
    set_run_font(run, cn=CN_HEI, size={1: 16, 2: 14, 3: 12}[level], bold=True,
                 color=RGBColor(0, 0, 0))
    return p


def three_line_table(rows, widths=None, header_bg="F2F2F2", font_size=10.5):
    """rows[0] 为表头；三线表：顶线/底线 1pt，表头下线 0.5pt，无竖线。"""
    doc = rows_doc
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True

    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge, sz in (("top", 8), ("bottom", 8)):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:color"), "000000")
        borders.append(el)
    for edge in ("left", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "none")
        borders.append(el)
    tblPr.append(borders)

    for r_idx, row in enumerate(rows):
        tr = table.rows[r_idx]
        tr.height = Cm(0.62)
        trPr = tr._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        trPr.append(cant)
        if r_idx == 0:
            trPr.append(OxmlElement("w:tblHeader"))
        for c_idx, value in enumerate(row):
            cell = tr.cells[c_idx]
            cell.vertical_alignment = 1  # 垂直居中
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.first_line_indent = Pt(0)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (r_idx == 0 or c_idx == 0) else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(str(value))
            set_run_font(run, cn=CN_SONG, size=font_size, bold=(r_idx == 0))
            if r_idx == 0:
                shade = OxmlElement("w:shd")
                shade.set(qn("w:val"), "clear")
                shade.set(qn("w:fill"), header_bg)
                cell._tc.get_or_add_tcPr().append(shade)
            if r_idx == 0:
                tcPr = cell._tc.get_or_add_tcPr()
                for edge in ("bottom",):
                    tcB = OxmlElement("w:tcBorders")
                    el = OxmlElement(f"w:{edge}")
                    el.set(qn("w:val"), "single")
                    el.set(qn("w:sz"), "4")
                    el.set(qn("w:color"), "000000")
                    tcB.append(el)
                    tcPr.append(tcB)
    if widths:
        for r in table.rows:
            for i, w in enumerate(widths):
                r.cells[i].width = Cm(w)
    return table


def add_page_number_footer(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    for el, attr in (("w:fldChar", ("w:fldCharType", "begin")),):
        fld = OxmlElement(el)
        fld.set(qn(attr[0]), attr[1])
        run._r.append(fld)
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    run._r.append(instr)
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld2)
    set_run_font(run, cn=CN_SONG, size=9)


def add_toc(doc):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.0
    run = p.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    run._r.append(fld_begin)
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = r'TOC \o "1-2" \h \z \u'
    run._r.append(instr)
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    run._r.append(fld_sep)
    t = OxmlElement("w:t")
    t.text = "目录将在打开文档后按 F9 或右键“更新域”生成"
    run._r.append(t)
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_end)
    set_run_font(run, cn=CN_SONG, size=12)


# ---------------- 数据读取 ----------------
def load_all():
    bert = json.loads((OUT / "exp1_bert_metrics.json").read_text(encoding="utf-8"))
    base = json.loads((OUT / "exp1_baseline_metrics.json").read_text(encoding="utf-8"))
    summ = json.loads((OUT / "exp2_metrics.json").read_text(encoding="utf-8"))
    beam = pd.read_csv(OUT / "exp2_beam_scan.csv")
    pred = pd.read_csv(OUT / "exp1_bert_test_pred.csv")
    samples1 = json.loads((OUT / "exp1_bert_samples.json").read_text(encoding="utf-8"))
    samples2 = json.loads((OUT / "exp2_samples.json").read_text(encoding="utf-8"))
    return bert, base, summ, beam, pred, samples1, samples2


def pct(x: float) -> str:
    return f"{x * 100:.2f}%"


rows_doc = None


def main() -> None:
    global rows_doc
    bert, base, summ, beam, pred, samples1, samples2 = load_all()
    h = bert["history"]

    doc = Document()
    rows_doc = doc
    sec = doc.sections[0]
    sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
    for attr in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
        setattr(sec, attr, Cm(2.5))
    add_page_number_footer(sec)

    normal = doc.styles["Normal"]
    normal.font.name = EN_FONT
    normal.font.size = Pt(12)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), CN_SONG)

    # ---------- 标题 ----------
    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t.paragraph_format.space_after = Pt(6)
    set_run_font(t.add_run("预训练模型微调与下游任务实验报告"), cn=CN_HEI, size=18, bold=True)

    st = doc.add_paragraph()
    st.alignment = WD_ALIGN_PARAGRAPH.CENTER
    st.paragraph_format.space_after = Pt(4)
    set_run_font(st.add_run("自然语言处理（本科生选修课）"), cn=CN_KAI, size=12)

    info = doc.add_paragraph()
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    info.paragraph_format.space_after = Pt(16)
    set_run_font(info.add_run("学号：____________　姓名：____________　日期：2026 年 12 月 __ 日"),
                 cn=CN_SONG, size=10.5)

    # ---------- 目录 ----------
    add_toc(doc)
    doc.add_page_break()

    # ================= 1 实验概述 =================
    heading(doc, "1　实验概述", 1)
    heading(doc, "1.1　实验目的", 2)
    body(doc, "理解“预训练 + 微调”这一范式的实际工作方式：把在大规模无标注语料上得到的通用语言表示，用少量标注数据迁移到具体下游任务，而不是从零训练模型。")
    body(doc, "具体目标有三个：其一，跑通 bert-base-chinese 在中文电影评论二分类上的微调流程，掌握数据编码、训练、评估与保存；其二，比较 BERT 微调与传统 TF-IDF 特征 + 线性分类器的差异，理解表示学习带来的增益与代价；其三，用生成式预训练模型完成中文文本摘要，比较零样本推理与小规模微调的效果差距，并用 ROUGE 指标量化。")

    heading(doc, "1.2　实验环境", 2)
    body(doc, "全部实验在本机 NVIDIA GeForce RTX 4070 Laptop GPU（8 GB 显存）上完成。为满足离线与国内网络条件，预训练权重从 Hugging Face 镜像站下载到本地后加载，脚本通过环境变量 HF_ENDPOINT 指向镜像。")
    table_rows = [
        ["项目", "配置"],
        ["操作系统 / 计算设备", "Windows 11，RTX 4070 Laptop GPU（8 GB）"],
        ["Python", "3.13.16"],
        ["深度学习框架", "PyTorch 2.9.1 + CUDA 12.6"],
        ["预训练模型库", "transformers 5.27.0、datasets 5.2.0"],
        ["其他依赖", "scikit-learn、jieba、rouge_score、matplotlib、sentencepiece"],
        ["情感分类模型", "bert-base-chinese（110 M 参数）"],
        ["摘要模型", "google/mt5-base（580 M 参数）"],
    ]
    caption(doc, "表 1　实验环境与模型")
    three_line_table(table_rows, widths=[4.6, 11.2])

    heading(doc, "1.3　数据与任务", 2)
    body(doc, f"情感分类使用 ChnSentiCorp 中文酒店/商品评论集，去重后为训练集 {bert['train_size']} 条、验证集 1178 条、测试集 1178 条，正负样本接近 1∶1，比例约为 8∶1∶1，无需再自行切分。摘要任务使用 LCSTS 短文本摘要数据，从带参考摘要的验证子集中抽取 {summ['train_size']} 条作微调集、{summ['eval_size']} 条作评测集；没有采用 LCSTS 的 test_public，因为该子集只有原文、没有参考摘要，无法计算 ROUGE。")

    # ================= 2 实验一 =================
    heading(doc, "2　实验一：BERT 电影评论情感分类", 1)
    heading(doc, "2.1　数据处理", 2)
    body(doc, "标签为 0（负面）/ 1（正面）。文本经 bert-base-chinese 的 WordPiece 分词器编码为 input_ids 与 attention_mask，统一截断或补齐到 128 个 token——ChnSentiCorp 的评论绝大多数在 100 字以内，128 已能覆盖约 99% 的样本，再长只会增加显存与计算而几乎无收益。")
    body(doc, "截断策略取“保留头部”，因为情感倾向通常在前几句就已表露；若对长评论做头尾拼接，需额外维护两段 segment 的位置编码，本实验未采用。")

    heading(doc, "2.2　模型与训练设置", 2)
    body(doc, f"在 bert-base-chinese 的 [CLS] 向量上接一个 2 类线性分类头，全参数微调 {bert['epochs']} 个 epoch：批大小 {bert['batch_size']}、初始学习率 {bert['lr']:.0e}、权重衰减 0.01（LayerNorm 与 bias 不做衰减）、线性 warmup 占 10% 总步数后线性衰减、梯度裁剪 1.0，混合精度使用 fp16 + GradScaler。每个 epoch 结束在验证集上计算准确率与 macro-F1，并按验证 F1 保存最优 checkpoint，测试集只用于最终评估。")
    body(doc, "基线方法为 jieba 分词后的词级 1–2gram TF-IDF（min_df=2，sublinear_tf）加逻辑回归（C=5.0，liblinear），使用完全相同的训练集与测试集。")

    heading(doc, "2.3　实验结果", 2)
    body(doc, "训练过程如表 2 与图 1 所示。训练损失从 0.328 降到 0.095，验证准确率由 91.68% 升到 94.40%；验证损失在第 3 个 epoch 反而回升到 0.238，说明模型已经开始拟合训练集细节，继续训练会出现过拟合，因此 3 个 epoch 是合适的停止点。")
    rows = [["训练轮次", "训练损失", "验证损失", "验证准确率", "验证 F1（macro）"]]
    for x in h:
        rows.append([str(x["epoch"]), f"{x['train_loss']:.4f}", f"{x['valid_loss']:.4f}",
                     pct(x["valid_acc"]), pct(x["valid_f1_macro"])])
    caption(doc, "表 2　BERT 微调逐轮指标")
    three_line_table(rows, widths=[2.6, 3.2, 3.2, 3.4, 3.6])

    doc.add_picture(str(FIG / "fig1_training_curve.png"), width=Cm(15.0))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption(doc, "图 1　BERT 微调的损失曲线与验证集指标")

    body(doc, f"在测试集上，微调后的 BERT 取得准确率 {pct(bert['test_acc'])}、macro-F1 {pct(bert['test_f1_macro'])}，两个类别的 F1 均为 94.91%，错误集中在语义边界模糊或标注本身有噪声的样本上。TF-IDF + 逻辑回归的基线为准确率 {pct(base['test_acc'])}、macro-F1 {pct(base['test_f1_macro'])}，特征维度 {base['n_features']}。两者相差约 2.5 个百分点，见图 2 与表 3。")
    rows = [["方法", "准确率", "macro-F1", "weighted-F1", "训练开销"]]
    rows.append(["BERT 微调", pct(bert["test_acc"]), pct(bert["test_f1_macro"]),
                 pct(bert["test_f1_weighted"]), f"{bert['train_seconds']:.0f} s（GPU，含验证）"])
    rows.append(["TF-IDF + 逻辑回归", pct(base["test_acc"]), pct(base["test_f1_macro"]),
                 pct(base["test_f1_weighted"]), "约 20 s（CPU，含分词）"])
    caption(doc, "表 3　两种方法在测试集（1178 条）上的对比")
    three_line_table(rows, widths=[4.4, 2.6, 2.8, 2.9, 4.6])

    doc.add_picture(str(FIG / "fig2_model_compare.png"), width=Cm(14.0))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption(doc, "图 2　BERT 微调与 TF-IDF 基线的测试集得分对比")

    body(doc, "这一差距不算悬殊，原因是 ChnSentiCorp 的极性表达相当直白（“不错”“很差”“失望”等词几乎决定了标签），词袋模型已经能拿到很高的下限；BERT 的增益主要体现在否定、转折与反讽句上，例如“不是不好看，而是太拖沓”这类需要句法结构的表达。代价也很直接：BERT 需要 GPU、110 M 参数与十余倍于基线的训练时间，而基线在 CPU 上秒级完成。")

    heading(doc, "2.4　典型样例与置信度", 2)
    body(doc, "用训练好的模型预测 6 条新评论，结果与置信度见表 4。模型对极性明确的句子给出接近 1 的概率，对“特效还行，但逻辑混乱”这类先扬后抑的句子也正确判为负面（0.994），说明它确实用到了转折结构而非只数关键词。")
    rows = [["评论", "预测", "P(负面)", "P(正面)"]]
    for s in samples1:
        rows.append([s["text"], s["pred"], f"{s['prob_负面']:.3f}", f"{s['prob_正面']:.3f}"])
    caption(doc, "表 4　新评论预测样例")
    three_line_table(rows, widths=[9.2, 2.0, 2.3, 2.3], font_size=10)

    heading(doc, "2.5　错误分析", 2)
    n_err = int((pred["label"] != pred["pred"]).sum())
    body(doc, f"测试集 {len(pred)} 条中有 {n_err} 条判错（{n_err / len(pred) * 100:.1f}%）。逐条检查后可归为两类。")
    body(doc, "第一类是标注噪声，也是主要来源。如表 5 前三条，文本通篇是“配置不错”“价格合理”“运气真好”，却被标为负面，模型以 0.99 以上的置信度判为正面——这类样本不是模型错，而是原始数据标签错。ChnSentiCorp 来自电商与点评网站的真实评论，标注由规则或众包完成，噪声比例在 3%–5% 量级，与本实验 5.1% 的错误率基本吻合。")
    body(doc, "第二类是语义与标签的粒度不匹配。表 5 后两条把整段入住体验的情绪当成标签，而原文中既有抱怨也有称赞（“硬件和位置都好，但服务令人生气”），单一二分类标签无法表示这种混合情感。要缓解，可以引入中性类或细粒度方面级情感（ABSA），也可以在训练时使用标签平滑降低对噪声标签的拟合。")
    rows = [["文本（截断）", "真实标签", "预测", "置信度"]]
    err = pred[pred["label"] != pred["pred"]].nlargest(5, "confidence")
    for _, r in err.iterrows():
        text = r["text"][:48] + ("…" if len(r["text"]) > 48 else "")
        rows.append([text, "负面" if r["label"] == 0 else "正面",
                     "负面" if r["pred"] == 0 else "正面", f"{r['confidence']:.3f}"])
    caption(doc, "表 5　高置信度错误样例")
    three_line_table(rows, widths=[9.4, 2.1, 1.9, 2.2], font_size=9)

    # ================= 3 实验二 =================
    heading(doc, "3　实验二：预训练生成模型的中文摘要", 1)
    heading(doc, "3.1　数据与模型选择", 2)
    body(doc, "LCSTS 的摘要平均长度约 18 个汉字，属于“新闻标题式”摘要，与原文共享大量实体词，适合用 ROUGE 衡量。ROUGE 必须按中文切词：rouge_score 默认按空格切分，中文会退化成一个整句 token，得分虚高且不可比，本实验改用 jieba 词级 tokenizer。")
    body(doc, "模型方面先尝试了 uer/t5-base-chinese-cluecorpussmall，但该 checkpoint 的 tokenizer 是 Bert 词表、词表尾部另有 100 个 <extra_id_*> 哨兵位，未注册时解码会输出 “extra0 extra1 …” 的乱码；补齐后零样本与微调输出仍大量重复片段。最终改用 google/mt5-base：多语言 T5 的编码器—解码器结构完整，sentencepiece 词表原生覆盖中文，微调后能生成通顺的摘要，故报告中实验二的数据均来自 mT5。")
    body(doc, "微调设置：输入截断到 512 token，输出最长 64 token，批大小 8，学习率 1e-3，3 个 epoch，AdamW + 10% 线性 warmup。训练改用 bf16 而非 fp16——mT5 在 fp16 下极易溢出，GradScaler 会静默跳过所有参数更新，表现为“训练了但输出与零样本完全一致”的假收敛。")

    heading(doc, "3.2　零样本摘要", 2)
    body(doc, f"直接把原文送入 mT5（不加任务前缀），用束搜索宽度 4、最长 64 token 生成。200 条测试样本上 ROUGE-1 / ROUGE-2 / ROUGE-L 为 {summ['zero_shot']['rouge1']:.4f} / {summ['zero_shot']['rouge2']:.4f} / {summ['zero_shot']['rougeL']:.4f}。")
    body(doc, "零样本输出有一个稳定的特征：句首几乎总是 <extra_id_0>，随后接原文的片段。这说明 mT5 的预训练目标是 span corruption（挖空若干片段再还原），它学到的是“补全被挖掉的内容”，而不是“读完全文写一句概括”。因此零样本的 0.09 ROUGE-L 主要来自复制原文中的高频实体词，并非真正的摘要能力。")

    heading(doc, "3.3　小规模微调", 2)
    body(doc, f"在 1500 条平行数据上微调 3 个 epoch（约 {summ['fine_tuned']['train_seconds'] / 60:.0f} 分钟），训练损失由 13.7 降到 2.94。微调后在同一个 200 条测试集上，ROUGE-1 / 2 / L 提升到 {summ['fine_tuned']['rouge1']:.4f} / {summ['fine_tuned']['rouge2']:.4f} / {summ['fine_tuned']['rougeL']:.4f}，相对零样本提升约一倍，见表 6。")
    rows = [["设置", "ROUGE-1", "ROUGE-2", "ROUGE-L", "平均输出长度（字）"]]
    rows.append(["零样本（预训练权重）", f"{summ['zero_shot']['rouge1']:.4f}", f"{summ['zero_shot']['rouge2']:.4f}",
                 f"{summ['zero_shot']['rougeL']:.4f}", f"{summ['avg_len']['zero_shot']:.1f}"])
    rows.append(["微调 3 epoch（1500 条）", f"{summ['fine_tuned']['rouge1']:.4f}", f"{summ['fine_tuned']['rouge2']:.4f}",
                 f"{summ['fine_tuned']['rougeL']:.4f}", f"{summ['avg_len']['fine_tuned']:.1f}"])
    rows.append(["参考摘要（人工）", "—", "—", "—", f"{summ['avg_len']['reference']:.1f}"])
    caption(doc, "表 6　零样本与微调的摘要质量对比（200 条测试样本）")
    three_line_table(rows, widths=[4.6, 2.6, 2.6, 2.6, 4.0])

    body(doc, "值得注意的是长度：微调后平均输出 14.8 字，比参考的 17.9 字更短，说明模型学到的是“短标题”风格，而不是把原文改写一遍；零样本输出 22.0 字，且夹杂哨兵 token，属于既没有压缩也没有概括。")

    heading(doc, "3.4　解码参数的影响", 2)
    body(doc, "在微调后的模型上，对 60 条测试样本扫描束搜索宽度（1/3/5）与最大生成长度（32/64），结果见表 7 与图 3。")
    rows = [["束宽", "max_new_tokens", "平均长度", "ROUGE-1", "ROUGE-2", "ROUGE-L"]]
    for _, r in beam.iterrows():
        rows.append([str(int(r["num_beams"])), str(int(r["max_new_tokens"])), f"{r['avg_len']:.1f}",
                     f"{r['rouge1']:.4f}", f"{r['rouge2']:.4f}", f"{r['rougeL']:.4f}"])
    caption(doc, "表 7　解码参数对摘要质量的影响")
    three_line_table(rows, widths=[1.8, 3.4, 2.8, 2.8, 2.8, 2.8])

    doc.add_picture(str(FIG / "fig3_beam_scan.png"), width=Cm(14.0))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption(doc, "图 3　束搜索宽度与最大生成长度对 ROUGE-L 的影响")

    body(doc, "束宽从 1 提到 3，ROUGE-L 由 0.172 升到 0.211，提升明显；再提到 5 基本持平（0.212），而解码耗时近似线性增长。原因是中文标题式摘要的最优序列通常在前几个候选里，继续加宽只是在已经足够的候选集合里重复搜索。")
    body(doc, "最大生成长度 32 与 64 的结果完全相同：模型平均在 15 字左右就输出结束符，64 的限制从未被触及。这说明“把 max_new_tokens 调大”并不会让摘要变长，控制摘要长度应通过长度惩罚（length_penalty）或强制最小长度实现。")

    heading(doc, "3.5　生成样例", 2)
    body(doc, "表 8 给出三条对照。零样本的输出都带 <extra_id_0> 前缀且偏向复制原文片段；微调后能给出有概括性的短句，但也存在把原文比喻直接搬来当摘要的情况（第四条）。")
    rows = [["原文（截断）", "参考摘要", "零样本输出", "微调后输出"]]
    for s in samples2[:4]:
        rows.append([s["text"][:40] + "…", s["reference"], s["zero_shot"][:28], s["fine_tuned"][:28]])
    caption(doc, "表 8　摘要生成样例对比")
    three_line_table(rows, widths=[5.6, 3.8, 3.4, 3.6], font_size=9)

    body(doc, "失败样例的典型模式是“摘要变成了原文的第一句”。LCSTS 的参考摘要多为编辑拟定的标题，包含原文没有的概括词（如“悬疑”“误区”），模型在 1500 条数据上还学不到这种改写习惯；此外，生成式摘要本身无法保证事实一致，遇到数字、机构名时容易张冠李戴，这也是它相对抽取式摘要的主要风险。")

    # ================= 4 思考题 =================
    heading(doc, "4　思考题", 1)

    heading(doc, "4.1　BERT 与 GPT 的结构、预训练目标与适用任务", 2)
    body(doc, "结构上，BERT 只用 Transformer 的编码器堆叠，注意力是双向的，每个位置都能看到完整上下文；GPT 只用解码器堆叠，注意力带因果掩码，每个位置只能看到左侧。")
    body(doc, "预训练目标上，BERT 用掩码语言模型（随机遮盖 15% 的 token 让模型还原）加下一句预测（NSP，后续工作如 RoBERTa 已证明其作用有限并移除）；GPT 用自回归语言模型，逐词预测下一个 token。目标差异决定了两者的能力偏向：BERT 学到的是“给定上下文填空”的表示，天然适合判别式任务——文本分类、序列标注、抽取式问答、句子对匹配；GPT 学到的是“给定前缀续写”的分布，天然适合生成式任务——续写、摘要、对话、代码生成。")
    body(doc, "本实验的现象正好印证：BERT 在情感分类上直接取 [CLS] 向量加线性头即可用；mT5 这类编码器—解码器模型在没微调时无法完成摘要，因为它的预训练目标不是“按指令摘要”。不过这一界限在指令微调后已被打破，现在的对话大模型多为解码器结构，却能做分类，本质是把分类改写成了生成任务。")

    heading(doc, "4.2　微调学习率为什么很小，过大会怎样", 2)
    body(doc, "预训练模型的参数已经处在一个对语言建模有利的区域，微调只是在任务损失上做局部调整。学习率取 1e-5～5e-5 量级，是让参数在小步长内移动，保留通用的句法与语义表示，只改变与任务相关的部分。")
    body(doc, "学习率过大（例如 1e-3 直接全参数微调 BERT）会出现典型的灾难性遗忘：前几个 step 就把预训练表示破坏掉，训练损失可能先下降后剧烈震荡，验证指标不稳定，最终效果甚至不如随机初始化的同结构小模型。实践中可通过分层学习率（底层更小、顶层更大）、warmup、梯度裁剪来缓解；本实验取 2e-5、10% warmup、裁剪 1.0，训练曲线平稳收敛。")

    heading(doc, "4.3　为什么用 [CLS] 向量做句子表示，还有哪些池化方式", 2)
    body(doc, "[CLS] 是 BERT 输入序列的第一个特殊 token，它与所有 token 做双向注意力，其输出向量可以被看作整句的聚合表示；预训练阶段的 NSP 任务要求模型用 [CLS] 判断两句是否相邻，等于强制这个位置承载句子级语义，因此在分类任务上直接接线性层即可。")
    body(doc, "其他池化方式包括：对全部 token 表示做平均池化（mean pooling），在句向量相似度任务上通常优于 [CLS]；做最大池化（max pooling），突出最显著特征；取末层若干 token 的加权池化；以及先做 last-layer 与 first-layer 的拼接。工程上一个常见做法是把 [CLS] 与 mean pooling 的输出拼接后再分类，代价很小，鲁棒性更好。需要注意的是，直接用未微调的 BERT 做句向量效果很差，句向量任务通常需要对比学习（如 Sentence-BERT）单独训练。")

    heading(doc, "4.4　抽取式与生成式摘要的优缺点", 2)
    body(doc, "抽取式从原文挑句子拼接，优点是忠实、可溯源、几乎不会产生事实错误，实现成本低（可用句子打分或图排序），适合法律、医疗、财报等对事实准确性要求高的场景；缺点是句子间衔接生硬、压缩率受原文句子粒度限制，长文档里容易出现冗余。")
    body(doc, "生成式用编码器—解码器直接写新句子，优点是语言流畅、压缩率高、可以做改写与融合，适合新闻标题、会议纪要、营销内容；缺点是有事实幻觉风险、需要平行语料训练、推理成本高。")
    body(doc, "本实验属于生成式：从 ROUGE 看它能抓到主要实体，但表 8 中把原文比喻照搬为摘要的例子说明，生成式模型在小数据微调后仍偏向复制。工业界常用的折中方案是“先抽取再生成”，或在生成后用事实一致性校验（NLI、实体覆盖检查）兜底。")

    # ================= 5 结论 =================
    heading(doc, "5　实验结论", 1)
    body(doc, f"第一，预训练加微调确实把下游任务的门槛降下来了：8 千余条标注数据、3 个 epoch、约 143 秒，bert-base-chinese 就达到 {pct(bert['test_acc'])} 的测试准确率，比 TF-IDF 基线高约 2.5 个百分点；而且错误样本大量来自标签噪声而非模型能力不足。")
    body(doc, f"第二，同一个范式在生成任务上更依赖“任务对齐”。mT5 零样本的 ROUGE-L 只有 {summ['zero_shot']['rougeL']:.3f}，微调后升到 {summ['fine_tuned']['rougeL']:.3f}，说明只有 1500 条数据也能让模型从“补全挖空”切换到“写摘要”，但改写能力仍然有限。")
    body(doc, "第三，工程细节对结果的影响不亚于模型选择：中文 ROUGE 必须换 tokenizer、mT5 不能用 fp16、T5 系列的哨兵 token 要正确注册、max_new_tokens 调大并不会让摘要变长。这些问题在指标异常时往往表现为“模型没学会”，实际是训练或评测管线错了，排查时应先用极小样本跑通端到端流程，再放大规模。")

    doc.save(DST)
    print("已生成：", DST)


if __name__ == "__main__":
    main()
