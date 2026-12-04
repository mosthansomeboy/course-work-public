# -*- coding: utf-8 -*-
"""生成《苏某某个人简历小程序：界面设计、系统实现与运行效果说明》Word 文档。"""
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "resume-miniprogram"
SHOTS = ROOT / "shots"
OUT = ROOT / "苏某某-个人简历小程序-设计与实现.docx"

SONG, HEI, KAI, MONO = "宋体", "黑体", "楷体", "Consolas"
COLOR_TEXT = RGBColor(0x00, 0x00, 0x00)
COLOR_SUB = RGBColor(0x59, 0x59, 0x59)


# ----------------------------------------------------------------- 基础排版
def set_font(run, cn=SONG, en="Times New Roman", size=12, bold=False, color=COLOR_TEXT):
    run.font.name = en
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), cn)
    rfonts.set(qn("w:ascii"), en)
    rfonts.set(qn("w:hAnsi"), en)


def title(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(18)
    p.paragraph_format.line_spacing = 1.2
    set_font(p.add_run(text), HEI, size=18, bold=True)


def subtitle(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    set_font(p.add_run(text), KAI, size=12)


def cover_line(text, size=12, space_before=6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.first_line_indent = Pt(0)
    set_font(p.add_run(text), SONG, size=size, color=COLOR_SUB)


def heading(text, level):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt({1: 14, 2: 11, 3: 9}[level])
    pf.space_after = Pt({1: 6, 2: 5, 3: 4}[level])
    pf.keep_with_next = True
    pf.first_line_indent = Pt(0)
    pf.line_spacing = 1.3
    set_font(p.add_run(text), HEI, size={1: 16, 2: 14, 3: 12}[level], bold=True)
    # 记录大纲级别，便于导航窗格识别
    ppr = p._p.get_or_add_pPr()
    outline = OxmlElement("w:outlineLvl")
    outline.set(qn("w:val"), str(level - 1))
    ppr.append(outline)


def body(text, indent=True):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.first_line_indent = Pt(24) if indent else Pt(0)
    set_font(p.add_run(text), SONG, size=12)


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(4)
    pf.space_after = Pt(6)
    pf.first_line_indent = Pt(0)
    pf.line_spacing = 1.0
    set_font(p.add_run(text), SONG, size=10.5)


PPR_AFTER_BDR = (
    "w:shd", "w:tabs", "w:suppressAutoHyphens", "w:kinsoku", "w:wordWrap", "w:overflowPunct",
    "w:topLinePunct", "w:autoSpaceDE", "w:autoSpaceDN", "w:bidi", "w:adjustRightInd",
    "w:snapToGrid", "w:spacing", "w:ind", "w:contextualSpacing", "w:mirrorIndents",
    "w:suppressOverlap", "w:jc", "w:textDirection", "w:textAlignment", "w:textboxTightWrap",
    "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr", "w:pPrChange",
)
PPR_AFTER_SHD = PPR_AFTER_BDR[1:]


def shade_para(p, fill="F6F8FB"):
    ppr = p._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), "12")
    left.set(qn("w:space"), "6")
    left.set(qn("w:color"), "0F9E8A")
    borders.append(left)
    ppr.insert_element_before(borders, *PPR_AFTER_BDR)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    ppr.insert_element_before(shd, *PPR_AFTER_SHD)


def code_block(text):
    """代码逐行成段：等宽字体、浅底、左侧色条，保证可复制且不被段落间距撑散。"""
    last = None
    for line in text.rstrip("\n").split("\n"):
        p = doc.add_paragraph()
        shade_para(p)
        pf = p.paragraph_format
        pf.line_spacing = 1.0
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.first_line_indent = Pt(0)
        pf.left_indent = Pt(6)
        pf.right_indent = Pt(2)
        set_font(p.add_run(line if line.strip() else " "), SONG, en=MONO, size=8)
        last = p
    return last


def code_file(rel_path, note=""):
    """插入一个源码文件：小标题 + 说明 + 代码。"""
    path = SRC / rel_path
    text = path.read_text(encoding="utf-8")
    heading(rel_path.replace("\\", "/"), 3)
    if note:
        body(note, indent=False)
    last = code_block(text)
    if last is not None:
        last.paragraph_format.space_after = Pt(8)


def set_cell_border(cell, **kwargs):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "BFBFBF")
        borders.append(el)
    tcPr.append(borders)


def shade_cell(cell, fill="F2F2F2"):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def table_borders(table):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "BFBFBF")
        borders.append(el)
    tblPr.insert_element_before(
        borders, "w:shd", "w:tblLayout", "w:tblCellMar", "w:tblLook", "w:tblCaption", "w:tblDescription"
    )


def no_borders(table):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "none")
        el.set(qn("w:sz"), "0")
        el.set(qn("w:space"), "0")
        borders.append(el)
    tblPr.insert_element_before(
        borders, "w:shd", "w:tblLayout", "w:tblCellMar", "w:tblLook", "w:tblCaption", "w:tblDescription"
    )


def fill_cell(cell, text, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT, size=10.5):
    p = cell.paragraphs[0]
    p.alignment = align
    pf = p.paragraph_format
    pf.first_line_indent = Pt(0)
    pf.left_indent = Pt(0)
    pf.right_indent = Pt(0)
    pf.space_before = Pt(2)
    pf.space_after = Pt(2)
    pf.line_spacing = 1.0
    set_font(p.add_run(text), SONG, size=size, bold=bold)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def make_table(header, rows, widths, aligns=None, header_fill="F2F2F2"):
    table = doc.add_table(rows=1 + len(rows), cols=len(header))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table_borders(table)
    aligns = aligns or [WD_ALIGN_PARAGRAPH.LEFT] * len(header)
    # 表头
    row = table.rows[0]
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    trPr.append(OxmlElement("w:cantSplit"))
    for i, col in enumerate(header):
        cell = row.cells[i]
        shade_cell(cell, header_fill)
        fill_cell(cell, col, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    # 数据行
    for r, data in enumerate(rows):
        row = table.rows[r + 1]
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        for i, value in enumerate(data):
            cell = row.cells[i]
            fill_cell(cell, str(value), align=aligns[i])
    for i, w in enumerate(widths):
        table.columns[i].width = Cm(w)
        for cell in table.columns[i].cells:
            cell.width = Cm(w)
    return table


def add_page_field(paragraph):
    run = paragraph.add_run()
    fld = OxmlElement("w:fldChar")
    fld.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(fld)
    run._r.append(instr)
    run._r.append(end)
    set_font(run, SONG, size=10.5)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER


def figure_pair(pair):
    """两联图：无边框表格承载，图片等高、等宽，图题在图下方。"""
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    no_borders(table)
    for idx, (path, cap) in enumerate(pair):
        cell = table.rows[0].cells[idx]
        cell.width = Cm(7.6)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        p.add_run().add_picture(str(path), width=Cm(5.6))
        cap_p = cell.add_paragraph()
        cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap_p.paragraph_format.space_before = Pt(4)
        cap_p.paragraph_format.space_after = Pt(10)
        cap_p.paragraph_format.first_line_indent = Pt(0)
        set_font(cap_p.add_run(cap), SONG, size=10.5)
    # 单元格铺白、无填充
    for cell in table.rows[0].cells:
        cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP


# ----------------------------------------------------------------- 文档初始化
doc = Document()

section = doc.sections[0]
section.page_width = Cm(21)
section.page_height = Cm(29.7)
for attr in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
    setattr(section, attr, Cm(2.5))

normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(12)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), SONG)
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.space_after = Pt(0)

# ----------------------------------------------------------------- 封面
title("苏某某个人简历小程序")
subtitle("界面设计、系统实现与运行效果说明")
cover_line("项目类型：微信小程序（原生框架）", space_before=150)
cover_line("页面数量：4 个业务页面 + 1 组自定义组件")
cover_line("交付内容：Word 说明文档、小程序完整源码")
cover_line("编写：苏某某", space_before=170)
cover_line("2026 年 11 月")

# 正文另起一节，页码从 1 开始，封面不显示页码
new_section = doc.add_section(WD_SECTION.NEW_PAGE)
pg_num = OxmlElement("w:pgNumType")
pg_num.set(qn("w:start"), "1")
new_section._sectPr.append(pg_num)
new_section.footer.is_linked_to_previous = False
add_page_field(new_section.footer.paragraphs[0])

# ----------------------------------------------------------------- 1 项目概述
heading("1 项目概述", 1)

heading("1.1 需求与目标", 2)
body(
    "本项目的任务是把一份已有的 PDF 简历改造为微信小程序，使招聘方在微信内即可打开、浏览并转发，"
    "而不必下载文件或用第三方软件打开。据此确定三个目标：内容完整还原简历事实；"
    "交互上覆盖浏览、筛选、联系三类动作；视觉上摆脱表格化简历的单调感，形成可长期复用的界面规范。"
)
body(
    "在实现方式上选择微信原生框架而非第三方 UI 库：一方面小程序的体积和首屏速度对转发场景敏感，"
    "另一方面原生组件本身已能覆盖轮播、分段选项卡、进度条、表单、画布等需求，"
    "把组件用足比引入组件库更能体现对框架的掌握。"
)
body(
    "文档中的简历信息全部取自用户提供的 PDF 文件，未做任何虚构补充；"
    "涉及自评的能力分值（雷达图与熟练度）在页面上明确标注为自评口径，避免被误读为客观测评结果。"
)

heading("1.2 功能范围", 2)
body(
    "小程序共四个页面，通过 tabBar 串联。首页承担“第一眼”职责：展示姓名、求职意向、期望城市与薪资，"
    "用轮播卡片轮换三条核心亮点，并把教育、实习、技能、联系四个入口前置。"
    "经历页按教育、实习、社团、证书四类分段展示，教育部分给出专业排名进度，证书支持点击查看说明。"
    "技能页用 canvas 绘制六维雷达图，并列出七项技能的熟练度进度，支持“只看核心”开关过滤。"
    "联系页提供名片二维码、电话与邮箱的一键复制，以及一份可提交的岗位意向表单。"
)

heading("1.3 运行环境", 2)
body(
    "开发工具为微信开发者工具（稳定版），基础库选取 3.5.5，使用 canvas 2d 接口与 wx.getWindowInfo 等较新能力；"
    "AppID 可直接使用测试号 touristappid，正式发布时替换即可。运行端为 iOS 与 Android 微信 8.x，"
    "页面尺寸全部使用 rpx，750rpx 等于屏幕宽度，因此在 375、390、414 等逻辑宽度下均按比例缩放。"
)

heading("1.4 目录结构", 2)
body(
    "工程按“全局配置—数据层—自定义组件—业务页面”四层组织。数据与视图分离，"
    "页面只从 utils/resume.js 取数，换人换岗位时仅改这一个文件。"
)
code_block(
    """resume-miniprogram/
├─ app.js                  全局入口，计算状态栏 / 导航栏 / 安全区尺寸
├─ app.json                页面路由、窗口样式、tabBar 配置
├─ app.wxss                设计变量与通用样式（卡片、标签、按钮、动画）
├─ project.config.json     开发者工具工程配置
├─ sitemap.json            搜索索引配置
├─ images/                 tabBar 图标（选中 / 未选中）与名片二维码
├─ utils/
│  ├─ resume.js            简历数据唯一出口
│  └─ format.wxs           视图层纯函数（熟练度分级）
├─ components/
│  └─ section-card/        通用分组卡片自定义组件
└─ pages/
   ├─ index/               首页
   ├─ experience/          经历页
   ├─ skills/              技能页
   └─ contact/             联系页"""
)

# ----------------------------------------------------------------- 2 系统设计
heading("2 系统设计", 1)

heading("2.1 信息架构与导航", 2)
body(
    "页面层级控制在两级：tabBar 四个页面为一级，页面内部不再跳转新页面，"
    "避免招聘方在浏览简历时产生“迷路”感。首页采用自定义导航（navigationStyle: custom），"
    "让深色头图延伸到状态栏，形成整屏的视觉封面；其余三页使用默认深色导航栏，标题分别为“经历”“技能”“联系”。"
    "首页的快捷入口使用 navigator 组件携带 tab 参数跳转，落到经历页时直接选中对应分段。"
)

heading("2.2 数据层设计", 2)
body(
    "utils/resume.js 以普通对象导出个人信息、数据卡、亮点轮播、快捷入口、教育、实习、社团、证书、"
    "雷达维度、技能项与工具清单共十一组数据，页面通过 require 引入后写入 data。"
    "这样处理有两个好处：一是所有页面看到的是同一份事实，不会出现首页写“三个月实习”、经历页写“四个月”的矛盾；"
    "二是数据结构即页面契约，后续接入云开发或接口时，只需把 require 换成请求，视图层无需改动。"
)

heading("2.3 交互与反馈", 2)
body(
    "全站的系统能力调用集中在四类：wx.makePhoneCall 用于拨号，wx.setClipboardData 用于复制电话与邮箱，"
    "wx.vibrateShort 在切换分段与复制成功时给出轻震动，wx.showToast / wx.showModal 承担结果反馈。"
    "联系页的表单在前端完成三项校验——称呼非空、联系方式符合手机号或邮箱格式、已勾选信息使用同意，"
    "校验通过后写入本地 storage 模拟投递记录，并在弹窗中回执。真实项目只需替换 handleSubmit 中的存储段为 wx.request 即可。"
)

heading("2.4 视觉规范", 2)
body(
    "界面以深海军蓝为底、青绿为强调色。深色头图制造“封面感”，青绿只出现在按钮、进度条、关键数值与图标上，"
    "保证信息层级不因装饰而混乱。下表为落地时实际使用的规范值，页面中的所有颜色与间距均取自该表，没有临时取值。"
)
caption("表1 视觉规范")
make_table(
    ["项目", "取值", "用途"],
    [
        ["主色", "#0F9E8A", "按钮、进度条、强调数值、图标"],
        ["高光色", "#33D6C0", "渐变的亮端、头像描边、指示点"],
        ["深色", "#0B1B34 / #0A1830", "首页头图、导航栏、名片卡"],
        ["辅色", "#2F6BFF", "渐变第二色，蓝绿过渡"],
        ["页面背景", "#F3F6FB", "全站底色，配合顶部径向浅蓝"],
        ["文字", "#16233A / #5A6B85 / #9AA6BA", "主文本 / 次文本 / 辅助说明"],
        ["字号", "44 / 30 / 27 / 23 / 19 rpx", "页面标题 / 卡片标题 / 姓名 / 正文 / 辅助"],
        ["圆角", "28 / 24 / 22 rpx", "卡片 / 内层卡片 / 标签与图标"],
        ["间距", "32 / 28 / 20 rpx", "页面左右留白 / 模块间距 / 行内间距"],
    ],
    widths=[3.0, 5.4, 7.6],
    aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
)
body(
    "字号与间距在代码中一律以 rpx 表达，上表的 px 值为 375 逻辑宽度下的等效值（2rpx 等于 1px），"
    "目的是让文档阅读者与设计稿的像素直觉对齐。"
)

heading("2.5 关键实现", 2)
body(
    "自定义导航栏的高度不能写死。app.js 在 onLaunch 中读取窗口信息与胶囊按钮位置，"
    "用“(胶囊顶部 − 状态栏高度) × 2 + 胶囊高度”反推导航栏高度，首页据此预留状态栏与标题区，"
    "避免不同机型上标题被胶囊压住。"
)
body(
    "首页滚动超过 180px 后浮出白色吸顶导航。实现上监听 onPageScroll，只在状态翻转时 setData，"
    "而不是每帧写入，减少逻辑层与视图层的通信开销。"
)
body(
    "技能页的雷达图使用 canvas 2d 绘制。取到节点后按设备像素比放大画布尺寸再 ctx.scale，"
    "使高分屏上的线条不发虚；绘制顺序为同心六边形网格、六条轴线、数据多边形、顶点与轴标签，"
    "半径由画布短边减去标签留白计算，保证不同机型上标签不被裁切。"
)

# ----------------------------------------------------------------- 3 运行效果
heading("3 系统运行效果", 1)
body(
    "以下六张效果图按 iPhone 375×812 的逻辑分辨率、2 倍像素密度输出，包含微信状态栏与胶囊按钮，"
    "与实际运行时的观感一致。图片顺序对应“自上而下、逐页浏览”的使用路径。"
)
figure_pair([
    (SHOTS / "01-home.png", "图1 首页顶部：个人信息、亮点轮播与操作区"),
    (SHOTS / "02-home-scroll.png", "图2 首页下滑：时间轴、教育信息与核心工具"),
])
body(
    "首页把最关键的四项信息压缩在头图内：姓名与年龄、求职意向、期望城市与薪资、三条轮播亮点。"
    "数据卡上浮叠在头图下沿，用“前 20% / 3 个月 / 100+”三个数字替代长句描述，"
    "下滑后依次是精选经历时间轴、教育背景与核心工具，形成“结论先行、细节在后”的阅读顺序。"
)
figure_pair([
    (SHOTS / "03-education.png", "图3 经历页：教育背景与专业排名"),
    (SHOTS / "04-internship.png", "图4 经历页：实习经历与产出"),
])
body(
    "经历页的四段内容共用一个卡片骨架，差异只体现在字段与块级结构上，因此切换分段时页面不跳动。"
    "教育段用进度条表达“前 20%”，比单纯写一行文字更直观；实习段把公司、岗位、周期分层排列，"
    "并以带左侧色条的产出块收尾，突出“100+ 条测试数据”这一可量化结果。"
)
figure_pair([
    (SHOTS / "05-skills.png", "图5 技能页：六维雷达图与技能熟练度"),
    (SHOTS / "06-contact.png", "图6 联系页：名片、二维码与意向表单"),
])
body(
    "技能页用雷达图给出能力轮廓，用进度条给出逐项刻度，两种表达互为补充；"
    "右上角的“只看核心”开关把七项技能收敛为五项，方便招聘方快速抓重点。"
    "联系页把联系方式做成深色名片，二维码为 MECARD 格式，扫码可直接存入通讯录；"
    "下方表单覆盖输入框、下拉、单选、多选、滑块、开关与多行文本七类控件，"
    "在真实投递场景中可直接使用。"
)

# ----------------------------------------------------------------- 4 组件
heading("4 组件使用说明", 1)
body(
    "除 tabBar 与自定义组件外，页面共调用 18 类原生组件。选择组件的原则是“让组件承担语义”，"
    "例如能用 progress 表达排名就不用两张图片拼，能用 picker 选择城市就不用输入框让用户手打。"
)
caption("表2 原生组件使用清单")
make_table(
    ["组件", "使用位置", "承担的作用"],
    [
        ["swiper / swiper-item", "首页", "三张能力亮点卡自动轮播，配自定义指示点"],
        ["scroll-view", "经历页", "常用工具卡横向滚动，不撑破页面宽度"],
        ["navigator", "首页", "四个快捷入口跳转，携带 tab 参数"],
        ["progress", "经历页", "专业排名进度，配 active 动画"],
        ["icon", "经历页、技能页", "证书状态与提示图标"],
        ["canvas（2d）", "技能页", "手绘六维雷达图，按 DPR 适配"],
        ["form", "联系页", "表单容器与 submit 事件聚合"],
        ["input", "联系页", "称呼、联系方式输入"],
        ["textarea", "联系页", "补充说明，auto-height"],
        ["picker", "联系页", "意向城市下拉选择"],
        ["radio-group / radio", "联系页", "求职类型单选"],
        ["checkbox-group / checkbox", "联系页", "关注方向多选"],
        ["switch", "技能页、联系页", "核心技能过滤、接受出差与知情同意"],
        ["slider", "联系页", "期望薪资上限，6 至 11K 步进 1"],
        ["button", "全站", "分享、拨号、复制、提交"],
        ["image", "联系页", "名片二维码"],
        ["template", "经历页", "条目渲染复用，三处共用一套结构"],
        ["wxs", "技能页", "熟练度分级，视图层直接计算"],
    ],
    widths=[4.2, 4.2, 7.6],
    aligns=[WD_ALIGN_PARAGRAPH.LEFT] * 3,
)

# ----------------------------------------------------------------- 5 代码
heading("5 核心代码", 1)
body(
    "本章按工程层级给出完整源码，文件顺序与目录结构一致。代码为最终运行版本，"
    "未做删减；受版面宽度限制，个别长行会在 Word 中自动换行，复制到编辑器后仍为单行。"
)

heading("5.1 全局配置与启动逻辑", 2)
body("app.json 定义四个页面、深色导航栏与 tabBar；app.js 负责一次性的设备尺寸测量，供自定义导航复用。", indent=False)
code_file("app.json")
code_file("app.js")
code_file("app.wxss", "全局样式：CSS 变量、卡片、标签、按钮与入场动画，页面样式在此基础上叠加。")

heading("5.2 数据层", 2)
body("resume.js 是全站唯一数据出口；format.wxs 把“分数到等级”的映射下沉到视图层，避免为纯展示逻辑反复 setData。", indent=False)
code_file("utils/resume.js")
code_file("utils/format.wxs")

heading("5.3 自定义组件 section-card", 2)
body("分组卡片把标题、色条、“更多”入口与内容区封装在一起，首页的精选经历直接以 slot 传入内容。", indent=False)
code_file("components/section-card/section-card.js")
code_file("components/section-card/section-card.wxml")
code_file("components/section-card/section-card.wxss")

heading("5.4 首页", 2)
body("首页是唯一使用自定义导航的页面，包含自定义导航、轮播、数据卡、快捷入口、时间轴与邮箱条六个区块。", indent=False)
code_file("pages/index/index.js")
code_file("pages/index/index.wxml")
code_file("pages/index/index.wxss")

heading("5.5 经历页", 2)
body("分段选项卡 + 四套面板，条目使用 template 复用；证书点击后以 showModal 展示说明。", indent=False)
code_file("pages/experience/experience.js")
code_file("pages/experience/experience.wxml")
code_file("pages/experience/experience.wxss")

heading("5.6 技能页", 2)
body("canvas 2d 绘制雷达图，按 DPR 缩放；开关切换时重算可见技能列表，进度条使用 transform 动画。", indent=False)
code_file("pages/skills/skills.js")
code_file("pages/skills/skills.wxml")
code_file("pages/skills/skills.wxss")

heading("5.7 联系页", 2)
body("名片卡提供复制与拨号，表单覆盖七类控件，提交时完成三项校验并写入本地记录。", indent=False)
code_file("pages/contact/contact.js")
code_file("pages/contact/contact.wxml")
code_file("pages/contact/contact.wxss")

# ----------------------------------------------------------------- 6 运行与扩展
heading("6 运行与扩展", 1)

heading("6.1 导入与预览", 2)
body(
    "打开微信开发者工具，选择“导入项目”，目录指向 resume-miniprogram，AppID 填测试号或自有 AppID，"
    "编译后即可在模拟器查看首页；点击底部 tabBar 可依次验证其余三页。真机预览时扫码即可，"
    "拨号与复制会调用真实系统能力。"
)

heading("6.2 内容替换", 2)
body(
    "修改 utils/resume.js 中的 profile、education、internship、club、certificates、radar、skills 等字段即可完成换人；"
    "如需调整配色，只改 app.wxss 顶部的 CSS 变量与页面样式中的渐变端点，不需要逐页查找色值。"
    "名片二维码由 tools/gen_assets.py 生成，改完联系方式后重跑一次脚本即可更新。"
)

heading("6.3 可扩展方向", 2)
body(
    "一是接入后端：把联系页的本地存储改为云函数或自建接口，即可在后台看到投递记录与意向分布；"
    "二是增加分享海报：用 canvas 合成“姓名 + 意向 + 二维码”的长图，配合 onShareAppMessage 提升转发转化；"
    "三是补充作品集：新增一个作品页，用列表承载靶场复现报告与漏洞验证截图，与技能页的自评形成互证。"
)

# ----------------------------------------------------------------- 附录
heading("附录A 源码文件清单", 1)
make_table(
    ["文件", "职责"],
    [
        ["app.js", "启动时测量状态栏、导航栏与安全区"],
        ["app.json", "页面路由、窗口样式、tabBar 图标与配色"],
        ["app.wxss", "设计变量、卡片、标签、按钮、入场动画"],
        ["project.config.json", "工程配置与编译选项"],
        ["sitemap.json", "搜索索引规则"],
        ["utils/resume.js", "简历数据唯一出口"],
        ["utils/format.wxs", "熟练度分级等视图层函数"],
        ["components/section-card/*", "分组卡片（js / wxml / wxss）"],
        ["pages/index/*", "首页（js / wxml / wxss / json）"],
        ["pages/experience/*", "经历页（js / wxml / wxss / json）"],
        ["pages/skills/*", "技能页（js / wxml / wxss / json）"],
        ["pages/contact/*", "联系页（js / wxml / wxss / json）"],
        ["images/*.png", "tabBar 图标 8 张、名片二维码 1 张"],
        ["README.md", "运行说明与目录导读"],
    ],
    widths=[6.0, 10.0],
    aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
)

doc.save(str(OUT))
print("saved:", OUT.name, OUT.stat().st_size // 1024, "KB")
