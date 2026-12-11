# -*- coding: utf-8 -*-
"""生成《视界影院》课程设计报告 Word 文档"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(BASE, ".."))
PROJ = os.path.join(ROOT, "202428******苏某某-源代码")
SHOTS = os.path.join(BASE, "shots")
OUT = os.path.join(ROOT, "202428******苏某某-运行结果.docx")

BLACK = RGBColor(0, 0, 0)
GRAY = RGBColor(0x59, 0x59, 0x59)


# ---------------------------------------------------------------- 基础样式
def set_run(run, cn="宋体", en="Times New Roman", size=12, bold=False, color=BLACK):
    run.font.name = en
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.get_or_add_rFonts()
    rfonts.set(qn("w:eastAsia"), cn)
    rfonts.set(qn("w:ascii"), en)
    rfonts.set(qn("w:hAnsi"), en)


def style_font(style, cn, en, size, bold=False):
    style.font.name = en
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = BLACK
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.get_or_add_rFonts()
    rfonts.set(qn("w:eastAsia"), cn)
    rfonts.set(qn("w:ascii"), en)
    rfonts.set(qn("w:hAnsi"), en)


def set_first_line_chars(p, chars=200):
    pPr = p._p.get_or_add_pPr()
    ind = pPr.find(qn("w:ind"))
    if ind is None:
        ind = OxmlElement("w:ind")
        pPr.append(ind)
    ind.set(qn("w:firstLineChars"), str(chars))
    ind.set(qn("w:firstLine"), str(int(chars / 100 * 12 * 20)))


def add_body(doc, text, indent=True, space_after=0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    run = p.add_run(text)
    set_run(run, "宋体", "Times New Roman", 12)
    if indent:
        set_first_line_chars(p, 200)
    return p


def add_h1(doc, text):
    p = doc.add_heading(level=1)
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    set_run(run, "黑体", "Times New Roman", 16, bold=True)
    return p


def add_h2(doc, text):
    p = doc.add_heading(level=2)
    p.paragraph_format.space_before = Pt(11)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    set_run(run, "黑体", "Times New Roman", 14, bold=True)
    return p


def add_caption(doc, text, space_after=12):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(4)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.5
    run = p.add_run(text)
    set_run(run, "宋体", "Times New Roman", 10.5)
    return p


def add_picture(doc, path, width_cm, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(width_cm))
    add_caption(doc, caption)


def add_code(doc, code):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.first_line_indent = Pt(0)
    pf.left_indent = Cm(0.3)
    pf.right_indent = Cm(0)
    pf.space_before = Pt(4)
    pf.space_after = Pt(8)
    pf.line_spacing = 1.0
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), "F7F7F9")
    pPr.append(shd)
    run = p.add_run(code)
    set_run(run, "Consolas", "Consolas", 9)
    return p


def shade_cell(cell, fill="F2F2F2"):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def cell_text(cell, text, bold=False, align="left", size=10.5):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.left_indent = Pt(0)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.0
    p.alignment = {
        "left": WD_ALIGN_PARAGRAPH.LEFT,
        "center": WD_ALIGN_PARAGRAPH.CENTER,
        "right": WD_ALIGN_PARAGRAPH.RIGHT,
    }[align]
    run = p.add_run(str(text))
    set_run(run, "宋体", "Times New Roman", size, bold=bold)


def add_table(doc, caption, headers, rows, widths, aligns):
    add_caption(doc, caption, space_after=4)
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    hdr = table.rows[0]
    trPr = hdr._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    trPr.append(OxmlElement("w:cantSplit"))

    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        cell.width = Cm(widths[i])
        cell_text(cell, h, bold=True, align="center")
        shade_cell(cell)

    for row in rows:
        r = table.add_row()
        r._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for i, val in enumerate(row):
            cell = r.cells[i]
            cell.width = Cm(widths[i])
            cell_text(cell, val, align=aligns[i])
    return table


def add_field(paragraph, instr, placeholder=""):
    r1 = paragraph.add_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "begin")
    r1._r.append(fc)

    r2 = paragraph.add_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = instr
    r2._r.append(it)

    r3 = paragraph.add_run()
    fc2 = OxmlElement("w:fldChar")
    fc2.set(qn("w:fldCharType"), "separate")
    r3._r.append(fc2)

    r4 = paragraph.add_run(placeholder)
    set_run(r4, "宋体", "Times New Roman", 12)

    r5 = paragraph.add_run()
    fc3 = OxmlElement("w:fldChar")
    fc3.set(qn("w:fldCharType"), "end")
    r5._r.append(fc3)


def read_code(rel):
    path = os.path.join(PROJ, rel.replace("/", os.sep))
    with open(path, "r", encoding="utf-8") as f:
        text = f.read().replace("\t", "    ")
    return text.rstrip("\n")


# ---------------------------------------------------------------- 文档骨架
doc = Document()

# 页面设置
sec1 = doc.sections[0]
sec1.page_width = Cm(21)
sec1.page_height = Cm(29.7)
for s in (sec1,):
    s.top_margin = Cm(2.5)
    s.bottom_margin = Cm(2.5)
    s.left_margin = Cm(2.5)
    s.right_margin = Cm(2.5)

# 正文样式
normal = doc.styles["Normal"]
style_font(normal, "宋体", "Times New Roman", 12)
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.space_after = Pt(0)

# 让标题样式默认黑色，避免主题蓝
for name, size in (("Heading 1", 16), ("Heading 2", 14), ("Heading 3", 12)):
    st = doc.styles[name]
    style_font(st, "黑体", "Times New Roman", size, bold=True)

# 打开文档时自动更新域（目录页码）
settings = doc.settings.element
update = OxmlElement("w:updateFields")
update.set(qn("w:val"), "true")
anchor = settings.find(qn("w:compat"))
if anchor is not None:
    anchor.addprevious(update)
else:
    settings.insert(0, update)

# ---------------------------------------------------------------- 封面
for _ in range(3):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(18)
run = p.add_run("《微信小程序开发》课程设计报告")
set_run(run, "黑体", "Times New Roman", 18, bold=True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(12)
run = p.add_run("视界影院——视频播放器微信小程序")
set_run(run, "楷体", "Times New Roman", 12)

for _ in range(4):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)

info = [
    ("作品名称", "视界影院 · 视频播放器小程序"),
    ("学　　号", "202428******"),
    ("姓　　名", "苏某某"),
    ("专　　业", "网络空间安全"),
    ("班　　级", "　　　　　　　　"),
    ("指导教师", "　　　　　　　　"),
]
for label, value in info:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    r1 = p.add_run(label + "：")
    set_run(r1, "宋体", "Times New Roman", 14, bold=True)
    r2 = p.add_run(value)
    set_run(r2, "宋体", "Times New Roman", 14)

for _ in range(4):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("2026 年 12 月")
set_run(run, "宋体", "Times New Roman", 14)

# ---------------------------------------------------------------- 目录
doc.add_page_break()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after = Pt(18)
run = p.add_run("目　　录")
set_run(run, "黑体", "Times New Roman", 16, bold=True)

p = doc.add_paragraph()
p.paragraph_format.line_spacing = 1.0
add_field(p, ' TOC \\o "1-2" \\h \\z \\u ', "（请右键选择“更新域”生成目录）")

# ---------------------------------------------------------------- 正文分节
sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
sec2.top_margin = Cm(2.5)
sec2.bottom_margin = Cm(2.5)
sec2.left_margin = Cm(2.5)
sec2.right_margin = Cm(2.5)

pgnum = OxmlElement("w:pgNumType")
pgnum.set(qn("w:start"), "1")
anchor = sec2._sectPr.find(qn("w:cols"))
if anchor is None:
    anchor = sec2._sectPr.find(qn("w:docGrid"))
if anchor is not None:
    anchor.addprevious(pgnum)
else:
    sec2._sectPr.append(pgnum)

# 封面与目录不显示页码
sec1.footer.is_linked_to_previous = False
sec2.footer.is_linked_to_previous = False
fp = sec2.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_field(fp, " PAGE ", "1")

# ---------------------------------------------------------------- 1 项目概述
add_h1(doc, "1　项目概述")

add_h2(doc, "1.1　设计背景与目标")
add_body(
    doc,
    "微信小程序无需下载安装、即用即走，是视频内容在移动端分发的常见载体。与原生 App 相比，"
    "小程序的视频播放能力由基础库统一封装，开发者通过 video 组件与 videoContext 接口即可完成"
    "播放、暂停、定位、倍速与全屏等控制，但控制条样式固定、播放状态分散在多个回调中，"
    "要做出接近长视频平台的体验，仍需在交互与状态管理上做较多工作。",
)
add_body(
    doc,
    "本项目以“视界影院”为主题，使用微信小程序原生框架（WXML + WXSS + JavaScript）实现一个"
    "功能相对完整的视频播放类小程序。设计目标有四条：第一，打通“浏览—选择—播放—回看”的完整链路，"
    "首页、播放页、搜索页、片单页与个人中心彼此可达；第二，覆盖视频播放器的常用控制能力，"
    "包括进度拖动、倍速、清晰度切换、全屏与自动连播；第三，在不依赖后端的前提下，"
    "借助本地存储实现观看进度记忆、观看历史与收藏等个性化功能；第四，建立统一的深色视觉规范与"
    "可复用组件，保证五个页面的观感一致。",
)

add_h2(doc, "1.2　功能设计")
add_body(
    doc,
    "按用户使用路径，功能划分为浏览、播放、检索、片单与个人中心五个部分，具体如表 1 所示。"
    "其中播放页是核心，其余页面围绕“找到一部片”和“接着上次看”两个高频动作展开。",
)
add_table(
    doc,
    "表 1　功能清单",
    ["模块", "主要功能", "说明"],
    [
        ["首页", "轮播推荐、分类切换、推荐流分页、下拉刷新、继续观看", "自定义导航，7 个分类维度"],
        ["播放页", "播放/暂停、进度拖动、倍速、清晰度、全屏、选集与自动连播", "自定义控制条 + 进度记忆"],
        ["播放页", "点赞、收藏、分享好友、分享朋友圈", "收藏与点赞落地本地存储"],
        ["发现页", "关键词搜索、搜索历史、热门搜索、空结果引导", "匹配片名、类型、地区与标签"],
        ["片单页", "观看历史、我的收藏、单条删除、一键清空", "展示观看进度与相对时间"],
        ["我的", "数据统计、清除缓存、意见反馈、关于", "统计收藏数、记录数与使用天数"],
    ],
    widths=[2.4, 8.2, 5.4],
    aligns=["center", "left", "left"],
)

add_h2(doc, "1.3　技术选型")
add_body(
    doc,
    "框架选择原生小程序而非 uni-app、Taro 等跨端方案。原因有三：本项目只面向微信一端，"
    "跨端能力没有收益；原生框架没有额外构建链，源码即运行代码，便于课程检查与逐行阅读；"
    "video 组件、videoContext、本地存储等 API 可直接调用，不必经过框架封装，排查播放问题时链路更短。"
    "代价是代码无法复用到其他平台，这也是后续可以改进的方向。",
)
add_body(
    doc,
    "界面不引入第三方 UI 库，全部使用 WXSS 手写。尺寸统一采用 rpx，在 750 设计稿宽度下等比缩放；"
    "图标不依赖图片资源，播放三角、放大镜、全屏角标、关闭按钮等均由 CSS 边框与伪元素绘制，"
    "既减少包体，也避免不同分辨率下的模糊。数据层使用本地 Mock 数据（data/videos.js），"
    "通过统一的查询函数对外暴露，后续替换为 wx.request 时页面代码无需改动。",
)

add_h2(doc, "1.4　运行环境")
add_body(
    doc,
    "开发与调试使用微信开发者工具（基础库 3.5.5），真机环境为 iOS 与 Android 版微信 8.x。"
    "项目不依赖服务器，AppID 可使用测试号；由于演示视频托管在公共 CDN，调试时需在"
    "“详情—本地设置”中勾选“不校验合法域名”。正式发布前，应把视频域名配置到小程序后台的"
    "服务器域名列表中。",
)

# ---------------------------------------------------------------- 2 项目结构
add_h1(doc, "2　项目结构")

add_h2(doc, "2.1　目录结构")
add_body(
    doc,
    "工程按“配置—数据—工具—组件—页面—资源”六层组织，页面只负责视图与交互，"
    "可复用的逻辑下沉到 utils 与 components。完整目录如图 1 所示。",
)
add_picture(doc, os.path.join(SHOTS, "00-tree.png"), 14.2, "图 1　项目目录结构")

add_body(
    doc,
    "对应的文本结构如下，其中 pages 下每个页面均由 js、json、wxml、wxss 四个文件组成，"
    "分别承担逻辑、配置、结构与样式。",
)
add_code(
    doc,
    """video-player/
├── app.js                 小程序入口：全局初始化、冷启动清理
├── app.json               全局配置：页面路由、tabBar、窗口样式
├── app.wxss               全局样式：配色变量、面板、渐变按钮
├── project.config.json    开发者工具项目配置
├── sitemap.json           搜索索引配置
├── data/videos.js         影片数据源与查询方法
├── utils/format.js        时长、播放量、时间格式化
├── utils/storage.js       观看历史、收藏、搜索历史封装
├── components/video-card/ 影片卡片组件（js/json/wxml/wxss）
├── components/empty-state/空状态组件（js/json/wxml/wxss）
├── pages/index/           首页：轮播、分类、推荐流
├── pages/play/            播放页：播放器、选集、简介、推荐
├── pages/search/          发现页：搜索、历史、热词
├── pages/library/         片单页：历史与收藏管理
├── pages/mine/            我的：统计与设置
└── images/                封面与 tabBar 图标""",
)

add_h2(doc, "2.2　模块职责")
add_body(
    doc,
    "各模块的职责边界如表 2 所示。划分原则是：凡是两个以上页面会用到的能力，都不写在页面里。"
    "例如历史记录的写入、去重、上限控制全部收敛在 utils/storage.js，页面只调用函数，"
    "从而避免同一份逻辑在多处出现不同实现。",
)
add_table(
    doc,
    "表 2　模块职责划分",
    ["模块", "文件", "职责"],
    [
        ["入口", "app.js / app.json", "注册页面与 tabBar、读取窗口信息、冷启动清理过期历史"],
        ["数据", "data/videos.js", "静态影片数据、分类、搜索、相关推荐、按 ID 查询"],
        ["工具", "utils/format.js", "时长、播放量、日期与相对时间格式化，数值区间裁剪"],
        ["工具", "utils/storage.js", "历史、收藏、搜索历史的读写，去重、容量上限与过期清理"],
        ["组件", "video-card", "影片卡片展示与点击跳转，内部计算时长与播放量文案"],
        ["组件", "empty-state", "空列表、无搜索结果时的占位与引导按钮"],
        ["页面", "pages/*", "视图渲染、用户交互、调用工具与组件"],
    ],
    widths=[2.2, 4.6, 9.2],
    aligns=["center", "left", "left"],
)

add_h2(doc, "2.3　页面路由与数据流")
add_body(
    doc,
    "小程序共 5 个页面，其中首页、发现页、我的为 tabBar 页面，播放页与片单页通过 navigateTo 打开。"
    "页面之间不传递完整对象，只传递影片 ID 与集数，目标页再用 ID 从数据层取数据，"
    "这样分享链接、历史记录与推荐位都能复用同一套参数格式。路由与参数见表 3。",
)
add_table(
    doc,
    "表 3　页面路由与参数",
    ["页面", "路径", "入口方式", "参数"],
    [
        ["首页", "pages/index/index", "tabBar", "无"],
        ["播放页", "pages/play/play", "navigateTo / redirectTo / 分享", "id 影片 ID，ep 集数下标"],
        ["发现页", "pages/search/search", "tabBar / switchTab", "无"],
        ["片单页", "pages/library/library", "navigateTo", "tab 取 history 或 favorite"],
        ["我的", "pages/mine/mine", "tabBar", "无"],
    ],
    widths=[2.2, 5.4, 5.2, 5.2],
    aligns=["center", "left", "left", "left"],
)
add_body(
    doc,
    "数据流是单向的：数据层提供只读数据，页面在 onLoad 中取出并写入 data，用户操作触发事件后"
    "修改 data 或写入本地存储；返回页面时在 onShow 中重新读取存储，保证收藏、历史等状态与"
    "其他页面保持一致。整条链路不依赖全局变量，也不需要在页面间手动同步状态。",
)

# ---------------------------------------------------------------- 3 关键实现
add_h1(doc, "3　关键功能实现")

add_h2(doc, "3.1　自定义播放控制条")
add_body(
    doc,
    "video 组件自带控制条样式固定，与深色界面不协调，也无法插入倍速、清晰度等入口。"
    "因此把 controls 置为 false，改为在视频下方实现一条独立控制条：第一行是当前时间、进度滑块与"
    "总时长，第二行是播放/暂停、倍速、清晰度与全屏四个按钮。控制条位于 video 之外，"
    "无需使用 cover-view，普通 view 即可正常响应点击。",
)
add_code(
    doc,
    read_code("pages/play/play.wxml").split("<!-- ============ 自定义控制条 ============ -->")[1]
    .split("<!-- ============ 影片信息 ============ -->")[0]
    .strip(),
)
add_body(
    doc,
    "进度、倍速与全屏都通过 videoContext 操作。拖动滑块只更新进度百分比，松手后才 seek，"
    "避免拖动过程中频繁跳转造成卡顿；倍速与清晰度使用动作面板选择，符合移动端操作习惯。",
)
add_code(
    doc,
    """onSeek(e) {
  const value = e.detail.value
  const total = this.data.duration || 0
  this.getVideoContext().seek((value / 100) * total)
  this.setData({ percent: value })
},

onRateTap() {
  wx.showActionSheet({
    itemList: RATES.map((rate) => `${rate}x`),
    success: (res) => {
      this.getVideoContext().playbackRate(Number(RATES[res.tapIndex]))
      this.setData({ rateText: `${RATES[res.tapIndex]}x` })
    }
  })
}""",
)

add_h2(doc, "3.2　播放进度记忆与续播")
add_body(
    doc,
    "timeupdate 事件每秒触发多次，不能每次都写存储。这里采用节流策略：只有当距上次写入超过 5 秒时"
    "才落盘，同时在 onHide、onUnload 时强制写入一次，保证退出页面时进度不丢失。"
    "进入播放页时先查历史记录，若进度大于 5 秒且距结尾仍有 5 秒以上，说明上次没看完，"
    "则通过 initial-time 属性直接定位，并用 toast 提示用户。",
)
add_code(
    doc,
    """onTimeUpdate(e) {
  const { currentTime, duration } = e.detail
  const total = duration || this.data.duration || 0
  this.setData({
    currentTime,
    duration: total,
    percent: total ? Math.min(100, (currentTime / total) * 100) : 0,
    currentText: fmt.formatDuration(currentTime),
    durationText: fmt.formatDuration(total)
  })
  const now = Date.now()
  if (!this._lastSave || now - this._lastSave > SAVE_INTERVAL) {
    this._lastSave = now
    storage.updateProgress(this.data.video.id, currentTime, total)
  }
},

onUnload() {
  this.saveProgress(true)
}""",
)

add_h2(doc, "3.3　清晰度切换与线路容错")
add_body(
    doc,
    "切换清晰度本质上更换 src。若直接赋值，播放器会回到片头，因此这里记录切换瞬间的播放位置，"
    "在新片源触发 loadedmetadata 后再 seek 回去。播放出错时做同样的处理：先尝试同一集的备用线路，"
    "只有备用线路也失败才弹窗提示，避免用户因单条 CDN 异常而中断观看。",
)
add_code(
    doc,
    """onLoadedMetadata() {
  if (this._pendingSeek && this._pendingSeek > 0) {
    const target = this._pendingSeek
    this._pendingSeek = 0
    this.getVideoContext().seek(target)
  }
},

onError(e) {
  const { episode } = this.data
  if (episode && episode.backup && !this._usingBackup) {
    this._usingBackup = true
    this._pendingSeek = this.data.currentTime
    this.setData({ src: episode.backup })
    wx.showToast({ title: '主线路异常，已切换备用线路', icon: 'none' })
    return
  }
  wx.showModal({ title: '播放失败', content: '当前视频源无法访问', showCancel: false })
}""",
)

add_h2(doc, "3.4　本地存储层设计")
add_body(
    doc,
    "三个业务对象分别使用三个存储键，读写统一走 utils/storage.js。写入时按主键去重并限制容量，"
    "读取时按更新时间倒序返回；冷启动时清理超过 30 天的观看记录，防止存储无限增长。"
    "所有读写都包裹 try/catch，单个键损坏不会影响其他功能。存储键设计见表 4。",
)
add_table(
    doc,
    "表 4　本地存储键设计",
    ["存储键", "内容", "容量上限", "清理策略"],
    [
        ["watch_history", "观看记录（含集数、进度、时长、更新时间）", "60 条", "冷启动清理 30 天前记录"],
        ["favorite_list", "收藏列表（片名、封面、评分、标签）", "200 条", "用户手动删除或清空"],
        ["search_history", "搜索关键词", "12 条", "用户手动清空"],
        ["launch_record", "首次启动时间与启动次数", "1 条", "清除缓存时重置"],
        ["like_{id}", "单部影片的点赞状态", "按片计", "清除缓存时随存储一并清除"],
    ],
    widths=[3.6, 7.4, 2.4, 4.0],
    aligns=["left", "left", "center", "left"],
)
add_code(
    doc,
    """function upsertHistory(payload) {
  if (!payload || !payload.videoId) return
  const list = readArray(HISTORY_KEY).filter((item) => item.videoId !== payload.videoId)
  list.unshift({
    videoId: payload.videoId,
    title: payload.title || '',
    cover: payload.cover || '',
    episodeIndex: payload.episodeIndex || 0,
    episodeTitle: payload.episodeTitle || '',
    progress: Math.max(0, Math.floor(payload.progress || 0)),
    duration: Math.max(0, Math.floor(payload.duration || 0)),
    updatedAt: Date.now()
  })
  writeArray(HISTORY_KEY, list.slice(0, HISTORY_LIMIT))
}""",
)

add_h2(doc, "3.5　组件化与样式体系")
add_body(
    doc,
    "影片卡片在首页与发现页重复出现，因此抽成自定义组件。组件只接收一个 video 对象，"
    "在 observers 中计算时长文案、播放量文案与评分，页面不必为展示格式做任何处理；"
    "点击事件由组件内部完成跳转，页面无需再写一遍导航逻辑。空状态同样组件化，"
    "通过 text、sub、actionText 三个属性适配“无内容”“无搜索结果”“无历史”等场景。",
)
add_body(
    doc,
    "样式层面先在 app.wxss 中确定基础参数：背景 #0E1014、卡片 #171B22、主色渐变由 #7B61FF 过渡到"
    "#35C8FF、正文 #F2F4F8、次要文字 #8C93A1，圆角统一为 24rpx 与 28rpx 两档。"
    "页面背景由两层径向渐变叠加纯色构成，避免大面积纯黑显得沉闷；卡片使用 1rpx 半透明白边，"
    "在深色背景上形成轻微的层次感。",
)

add_h2(doc, "3.6　性能与体验细节")
add_body(
    doc,
    "列表按每页 4 条分批加载，配合图片 lazy-load，首屏渲染压力较小；setData 只更新发生变化的字段，"
    "例如播放进度只写入 percent、currentText 等四个值，不整体替换 video 对象。"
    "交互细节上，暂停时在画面中央浮出播放按钮，点击画面任意位置可切换播放状态；"
    "切换分类后用 pageScrollTo 回到顶部；收藏、删除等破坏性操作均使用 showModal 二次确认。",
)

# ---------------------------------------------------------------- 4 运行结果
add_h1(doc, "4　运行结果与界面展示")

add_h2(doc, "4.1　运行步骤")
add_body(doc, "在本地运行本项目共四步，无需额外配置服务器：", indent=True)
steps = [
    "打开微信开发者工具，选择“导入项目”，目录指向解压后的 video-player 文件夹；",
    "AppID 选择测试号，或填入自己的小程序 AppID（工程默认使用 touristappid）；",
    "在“详情—本地设置”中勾选“不校验合法域名、web-view、TLS 版本以及 HTTPS 证书”；",
    "点击编译，模拟器加载首页；点击任意影片即可进入播放页。",
]
for i, s in enumerate(steps, 1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.left_indent = Cm(0.74)
    pf.first_line_indent = Cm(-0.37)
    pf.line_spacing = 1.5
    pf.space_after = Pt(0)
    run = p.add_run(f"（{i}）{s}")
    set_run(run, "宋体", "Times New Roman", 12)

add_body(
    doc,
    "以下界面图按小程序 375×812 的逻辑分辨率、iPhone 状态栏与胶囊按钮样式还原页面视觉效果，"
    "各元素尺寸、配色与 WXSS 中的 rpx 取值一一对应。",
)

add_h2(doc, "4.2　首页")
add_body(
    doc,
    "首页顶部为品牌标识与搜索入口，其下是自动轮播的推荐位，左侧渐变压暗保证标题可读；"
    "若存在未看完的记录，“继续观看”卡片会显示封面、集数与进度条，点击直接回到上次的位置。"
    "分类栏横向滚动，推荐流以“评分角标 + 时长 + 播放按钮”的卡片呈现。界面如图 2 所示。",
)
add_picture(doc, os.path.join(SHOTS, "01-index.png"), 7.0, "图 2　首页界面")

add_h2(doc, "4.3　播放页")
add_body(
    doc,
    "播放页上方为视频画面，暂停时中央显示播放按钮，右上角提示当前清晰度与倍速；"
    "画面下方是自定义控制条，时间与滑块在同一行，四个功能按钮在下一行，"
    "选中态与未选中态通过颜色区分。影片信息区展示播放量、年份、地区、标签与评分，"
    "并提供点赞、收藏、分享三个入口。界面如图 3 所示。",
)
add_picture(doc, os.path.join(SHOTS, "02-play.png"), 7.0, "图 3　播放页（上屏）")

add_body(
    doc,
    "向下滚动依次是选集、剧情简介与相关推荐。选集采用横向卡片，当前集使用渐变底突出；"
    "简介默认折叠三行，可展开全文；相关推荐优先展示同分类影片，点击后以 redirectTo 替换当前页面，"
    "避免页面栈无限增长。界面如图 4 所示。",
)
add_picture(doc, os.path.join(SHOTS, "03-play-detail.png"), 7.0, "图 4　播放页（下屏）")

add_h2(doc, "4.4　发现页")
add_body(
    doc,
    "发现页顶部是搜索框与搜索按钮，未搜索时展示搜索历史与热门搜索，点击标签直接发起检索；"
    "搜索后显示结果数量与结果卡片，搜不到时给出“回首页看看”的引导。检索范围覆盖片名、副标题、"
    "类型、地区与标签，输入“科幻”可同时命中《星际回响》与《机械之心》，如图 5 所示。",
)
add_picture(doc, os.path.join(SHOTS, "04-search.png"), 7.0, "图 5　搜索结果")

add_h2(doc, "4.5　片单页")
add_body(
    doc,
    "片单页用两个胶囊按钮切换“观看历史”与“我的收藏”，标题后跟随数量。历史记录显示封面、"
    "已看时长与总时长、相对时间，封面底部有一条进度条；每条右侧提供删除按钮，顶部可一键清空，"
    "两个操作都会先弹出确认框。界面如图 6 所示。",
)
add_picture(doc, os.path.join(SHOTS, "05-library.png"), 7.0, "图 6　观看历史")

add_h2(doc, "4.6　我的")
add_body(
    doc,
    "个人中心顶部是渐变的会员卡片，显示累计使用天数与观看时长；中部统计收藏数、记录数与使用天数；"
    "下方两组菜单分别进入片单、清除缓存、意见反馈与关于页面，清除缓存会明确提示将删除历史与收藏。"
    "界面如图 7 所示。",
)
add_picture(doc, os.path.join(SHOTS, "06-mine.png"), 7.0, "图 7　我的")

add_h2(doc, "4.7　功能验收要点")
add_body(
    doc,
    "按功能点整理验收要点，逐项在模拟器中操作即可核对，见表 5。表中“预期表现”描述的是"
    "代码实现应达到的效果，也是后续回归时的检查依据。",
)
add_table(
    doc,
    "表 5　功能验收要点",
    ["编号", "操作", "预期表现"],
    [
        ["1", "首页下拉、上拉", "触发刷新提示；列表按 4 条递增，到底显示“已经到底啦”"],
        ["2", "切换分类标签", "列表重置并回到顶部，标题变为“电影精选”等"],
        ["3", "点击继续观看", "进入对应影片与集数，并从上次进度开始播放"],
        ["4", "播放/暂停、拖动进度", "画面与按钮状态同步，松手后跳到目标位置"],
        ["5", "选择 1.5x 倍速", "播放速度变化，控制条显示 1.5x，右上角提示同步更新"],
        ["6", "切换清晰度", "重新加载后从原位置继续，不回到片头"],
        ["7", "退出后重新进入", "提示“已续播上次进度”，进度条位置正确"],
        ["8", "收藏、点赞、分享", "收藏状态持久化，点赞数加一，可拉起分享面板"],
        ["9", "搜索不存在的关键词", "显示空状态与“回首页看看”按钮"],
        ["10", "清空观看历史", "二次确认后列表为空，首页不再出现继续观看"],
    ],
    widths=[1.4, 5.6, 10.4],
    aligns=["center", "left", "left"],
)

# ---------------------------------------------------------------- 5 源代码
add_h1(doc, "5　源代码")

add_h2(doc, "5.1　全局配置")
add_body(
    doc,
    "app.json 注册 5 个页面与 3 个 tabBar 入口，统一深色导航栏；app.js 在启动时读取窗口信息并清理"
    "过期历史；app.wxss 定义全局配色与通用类，供各页面复用。",
)
CONFIG = [
    ("app.json", "全局配置：页面路由、窗口样式、tabBar"),
    ("app.js", "入口逻辑：全局初始化、冷启动清理"),
    ("app.wxss", "全局样式：设计变量与通用类"),
    ("project.config.json", "开发者工具项目配置"),
    ("sitemap.json", "搜索索引配置"),
]
for name, note in CONFIG:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(f"文件：{name}　（{note}）")
    set_run(run, "宋体", "Times New Roman", 10.5, bold=True)
    add_code(doc, read_code(name))

add_h2(doc, "5.2　数据层")
add_body(
    doc,
    "data/videos.js 存放 12 部影片的元数据与播放地址，并对外提供按 ID 查询、按分类筛选、"
    "关键词搜索与相关推荐四类方法。每个播放源都带一条备用地址，供播放失败时切换。",
)
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(6)
p.paragraph_format.space_after = Pt(2)
p.paragraph_format.keep_with_next = True
run = p.add_run("文件：data/videos.js　（影片数据源与查询方法）")
set_run(run, "宋体", "Times New Roman", 10.5, bold=True)
add_code(doc, read_code("data/videos.js"))

add_h2(doc, "5.3　工具层")
add_body(
    doc,
    "工具层包含格式化与本地存储两个模块。前者把秒数、播放量、时间戳转换为界面文案；"
    "后者封装历史、收藏与搜索历史的读写，统一处理去重、容量上限与异常。",
)
UTILS = [
    ("utils/format.js", "时长、播放量、日期与相对时间格式化"),
    ("utils/storage.js", "本地存储封装"),
]
for name, note in UTILS:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(f"文件：{name}　（{note}）")
    set_run(run, "宋体", "Times New Roman", 10.5, bold=True)
    add_code(doc, read_code(name))

add_h2(doc, "5.4　自定义组件")
add_body(
    doc,
    "两个组件均为标准四件套结构：json 声明 component，js 定义属性与事件，wxml 描述结构，"
    "wxss 提供独立样式。组件开启 addGlobalClass，可复用全局的文本与面板样式。",
)
COMPONENTS = [
    ("components/video-card/index.js", "影片卡片：属性、派生数据与跳转"),
    ("components/video-card/index.wxml", "影片卡片：结构"),
    ("components/video-card/index.wxss", "影片卡片：样式"),
    ("components/video-card/index.json", "影片卡片：组件声明"),
    ("components/empty-state/index.js", "空状态：属性与事件"),
    ("components/empty-state/index.wxml", "空状态：结构"),
    ("components/empty-state/index.wxss", "空状态：样式"),
    ("components/empty-state/index.json", "空状态：组件声明"),
]
for name, note in COMPONENTS:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(f"文件：{name}　（{note}）")
    set_run(run, "宋体", "Times New Roman", 10.5, bold=True)
    add_code(doc, read_code(name))

add_h2(doc, "5.5　页面")
add_body(
    doc,
    "五个页面按“首页—播放—发现—片单—我的”的顺序列出，每个页面包含逻辑、结构、样式与配置四个文件。"
    "播放页代码量最大，集中体现了播放器控制、进度记忆、线路容错与选集连播等逻辑。",
)
PAGES = [
    ("index", "首页"),
    ("play", "播放页"),
    ("search", "发现页"),
    ("library", "片单页"),
    ("mine", "我的"),
]
for folder, cn in PAGES:
    for ext, note in (
        ("js", "逻辑"),
        ("wxml", "结构"),
        ("wxss", "样式"),
        ("json", "配置"),
    ):
        name = f"pages/{folder}/{folder}.{ext}"
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(f"文件：{name}　（{cn}·{note}）")
        set_run(run, "宋体", "Times New Roman", 10.5, bold=True)
        add_code(doc, read_code(name))

# ---------------------------------------------------------------- 6 总结
add_h1(doc, "6　总结与改进方向")

add_h2(doc, "6.1　完成情况")
add_body(
    doc,
    "项目完成了浏览、播放、检索、片单与个人中心五个模块，共 5 个页面、2 个自定义组件、"
    "36 个源码文件、约 3400 行代码。核心的播放能力不依赖任何第三方库，倍速、清晰度切换、"
    "进度记忆、自动连播与线路容错均由 video 组件与 videoContext 组合实现；个性化数据全部落地本地存储，"
    "在没有后端的情况下也能保持状态一致。视觉上形成了一套可复用的深色设计规范，"
    "五个页面的卡片、按钮与标签风格统一。",
)

add_h2(doc, "6.2　不足与改进方向")
add_body(
    doc,
    "第一，数据仍为本地 Mock，影片增减需要改代码，后续可接入云开发或自建接口，把数据层替换为"
    "wx.request，并在页面增加加载骨架与失败重试。第二，播放能力还可以继续扩展，例如弹幕、"
    "画中画、后台音频播放与投屏，这些需要在 video 组件之外引入 live-player 或云点播 SDK。"
    "第三，缺少用户体系，收藏与历史只存在本机，换设备后无法同步，可通过微信登录与云数据库解决。"
    "第四，交互细节仍有打磨空间，例如列表首屏骨架屏、下拉刷新的自定义动画、长列表的虚拟滚动。"
    "第五，工程层面可以引入分包与按需注入，把非首屏页面拆到分包中，进一步压缩主包体积。",
)

doc.save(OUT)
print("saved", OUT)
