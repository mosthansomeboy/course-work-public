from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

prs = Presentation(r'C:\Users\书衣\Desktop\作业\2026秋冬课程作业\并行程序设计\report.pptx')
slide = prs.slides[0]

# 颜色定义
DARK_INDIGO = RGBColor(0x18, 0x26, 0x3A)   # 深靛墨 标题
DEEP_BLUE = RGBColor(0x1E, 0x3C, 0x78)     # 深海蓝 中文标题
SLATE_GRAY = RGBColor(0x69, 0x78, 0x8C)    # 蓝灰 正文

# 找到各个形状
title_shape = None    # 英文标题 [3]
subtitle_shape = None # 副标题 [4]
line_shape = None     # 分隔线 [5]
author_shape = None    # 作者信息 [6]
footer_shape = None    # 底部信息 [7]

for shape in slide.shapes:
    if shape.has_text_frame:
        text = shape.text_frame.text
        if "You Don't Know" in text:
            title_shape = shape
        elif "Data Races Are Evil" in text:
            subtitle_shape = shape
        elif "Hans-J. Boehm" in text:
            author_shape = shape
        elif "小组文献汇报" in text:
            footer_shape = shape
    elif shape.shape_type == 9:  # LINE
        line_shape = shape

# 1. 调整英文标题框：缩小高度，上移一点
# 原: top=2.36in, h=2.22in → 改: top=2.2in, h=1.5in
title_shape.top = Inches(2.2)
title_shape.height = Inches(1.5)

# 调整英文标题字号（从原来的大小调整为约32pt）
for para in title_shape.text_frame.paragraphs:
    for run in para.runs:
        run.font.size = Pt(32)
        run.font.bold = True
        run.font.color.rgb = DARK_INDIGO
        run.font.name = '思源黑体'

# 2. 添加中文标题文本框（在英文标题下面）
# 位置: top=3.85in, left=2.5in, w=10in, h=0.5in
cn_title = slide.shapes.add_textbox(
    Inches(2.5), Inches(3.85), Inches(10), Inches(0.5)
)
tf = cn_title.text_frame
tf.text = "共享变量与内存模型：被普遍误解的核心常识"
para = tf.paragraphs[0]
para.font.size = Pt(20)
para.font.bold = True
para.font.color.rgb = DEEP_BLUE
para.font.name = '思源黑体'

# 3. 调整副标题位置
# 原: top=4.44in → 改: top=4.55in
subtitle_shape.top = Inches(4.55)
# 同时修改副标题文本，加上中文
subtitle_shape.text_frame.text = "Data Races Are Evil · 数据竞争才是万恶之源"
for para in subtitle_shape.text_frame.paragraphs:
    for run in para.runs:
        run.font.size = Pt(15)
        run.font.color.rgb = SLATE_GRAY
        run.font.name = '思源黑体'

# 4. 调整分隔线位置
# 原: top=5.13in → 改: top=5.15in
line_shape.top = Inches(5.15)

# 5. 调整作者信息位置
# 原: top=5.42in → 改: top=5.4in
author_shape.top = Inches(5.4)

# 6. 底部信息位置不变
# footer_shape.top = Inches(6.67)

# 保存
output_path = r'C:\Users\书衣\Desktop\作业\2026秋冬课程作业\并行程序设计\report_updated.pptx'
prs.save(output_path)
print(f"已保存到: {output_path}")
print("修改内容:")
print("  1. 英文标题框上移并缩小高度")
print("  2. 新增中文标题: 共享变量与内存模型：被普遍误解的核心常识")
print("  3. 副标题补充中文释义")
print("  4. 调整后续元素位置")
