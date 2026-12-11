# -*- coding: utf-8 -*-
"""渲染项目目录结构图（用于报告插图）"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(BASE, "..", "202428******苏某某-源代码")
OUT = os.path.join(BASE, "shots", "00-tree.png")

FONT = "C:/Windows/Fonts/msyh.ttc"
FONT_BD = "C:/Windows/Fonts/msyhbd.ttc"


def line_count(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return len(f.readlines())
    except Exception:
        return None


def count_dir(path):
    total = 0
    for root, _, files in os.walk(path):
        for name in files:
            n = line_count(os.path.join(root, name))
            if n:
                total += n
    return total


# (层级, 名称, 是否目录, 备注)
ROWS = [
    (0, "video-player/", True, "小程序根目录"),
    (1, "app.js", False, "入口逻辑"),
    (1, "app.json", False, "全局配置"),
    (1, "app.wxss", False, "全局样式"),
    (1, "project.config.json", False, "项目配置"),
    (1, "sitemap.json", False, "索引配置"),
    (1, "README.md", False, "说明文档"),
    (1, "data/", True, "数据层"),
    (2, "videos.js", False, "影片数据与查询"),
    (1, "utils/", True, "工具层"),
    (2, "format.js", False, "格式化"),
    (2, "storage.js", False, "本地存储封装"),
    (1, "components/", True, "自定义组件"),
    (2, "video-card/", True, "影片卡片"),
    (3, "index.js / .json / .wxml / .wxss", False, "组件四件套"),
    (2, "empty-state/", True, "空状态"),
    (3, "index.js / .json / .wxml / .wxss", False, "组件四件套"),
    (1, "pages/", True, "页面"),
    (2, "index/", True, "首页"),
    (3, "index.js / .json / .wxml / .wxss", False, ""),
    (2, "play/", True, "播放页"),
    (3, "play.js / .json / .wxml / .wxss", False, ""),
    (2, "search/", True, "发现页"),
    (3, "search.js / .json / .wxml / .wxss", False, ""),
    (2, "library/", True, "片单页"),
    (3, "library.js / .json / .wxml / .wxss", False, ""),
    (2, "mine/", True, "我的"),
    (3, "mine.js / .json / .wxml / .wxss", False, ""),
    (1, "images/", True, "静态资源"),
    (2, "covers/", True, "12 张影片封面"),
    (2, "tab-*.png", False, "tabBar 图标 ×6"),
]

W = 1180
ROW_H = 40
TOP = 132
H = TOP + ROW_H * len(ROWS) + 74

img = Image.new("RGB", (W, H), (255, 255, 255))
d = ImageDraw.Draw(img)
f_title = ImageFont.truetype(FONT_BD, 30)
f_body = ImageFont.truetype(FONT, 22)
f_note = ImageFont.truetype(FONT, 19)

d.text((54, 40), "项目目录结构", font=f_title, fill=(28, 32, 40))
d.text((54, 84), "WeChat MiniProgram · video-player", font=f_note, fill=(140, 146, 158))
d.line([(54, 118), (W - 54, 118)], fill=(226, 229, 235), width=2)

x0 = 62
indent = 34
for i, (depth, name, is_dir, note) in enumerate(ROWS):
    y = TOP + i * ROW_H
    if depth > 0:
        # 仅画短横折线，避免竖线穿过文字
        lx = x0 + depth * indent - 14
        d.line([(lx, y + 15), (lx + 14, y + 15)], fill=(214, 218, 226), width=2)

    tx = x0 + depth * indent + 6
    color = (28, 62, 140) if is_dir else (52, 58, 70)
    f = ImageFont.truetype(FONT_BD if is_dir else FONT, 22)
    d.text((tx, y + 2), name, font=f, fill=color)

    if note:
        d.text((820, y + 4), note, font=f_note, fill=(150, 156, 168))

d.line([(54, H - 54), (W - 54, H - 54)], fill=(226, 229, 235), width=2)
d.text((54, H - 44), "共 5 个页面 · 2 个自定义组件 · 36 个源码文件 · 约 3400 行代码", font=f_note, fill=(150, 156, 168))

img.save(OUT)
print("saved", OUT, img.size)
