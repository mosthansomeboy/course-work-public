# -*- coding: utf-8 -*-
"""生成小程序演示素材：影片封面（750x422）与 tabBar 图标（81x81）"""
import os
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(BASE, "..", "202428******苏某某-源代码")
COVER_DIR = os.path.join(PROJ, "images", "covers")
ICON_DIR = os.path.join(PROJ, "images")
os.makedirs(COVER_DIR, exist_ok=True)

FONT_BOLD = "C:/Windows/Fonts/msyhbd.ttc"
FONT_REG = "C:/Windows/Fonts/msyh.ttc"

# (标题, 副标题, 主色, 次色, 角标)
COVERS = [
    ("星际回响", "BEYOND THE SIGNAL", (34, 26, 74), (110, 70, 190), "科幻"),
    ("山谷里的信号", "THE LAST BROADCAST", (26, 46, 48), (52, 118, 110), "剧情"),
    ("城市漫游者", "CITY WANDERER", (30, 30, 44), (86, 72, 150), "剧集"),
    ("极地笔记", "POLAR NOTES", (18, 44, 62), (46, 128, 168), "纪录"),
    ("夏日大作战", "SUMMER PROJECT", (72, 40, 30), (232, 138, 74), "动画"),
    ("一分钟料理", "ONE MINUTE DISH", (60, 30, 30), (196, 92, 78), "美食"),
    ("深海之下", "BENEATH THE DEEP", (10, 36, 54), (26, 112, 148), "自然"),
    ("逆光飞行", "FLY AGAINST LIGHT", (46, 38, 58), (150, 108, 176), "励志"),
    ("深夜食堂 · 冬至", "MIDNIGHT DINER", (44, 30, 26), (178, 110, 66), "温情"),
    ("机械之心", "MECHANICAL HEART", (22, 32, 50), (72, 104, 168), "动画"),
    ("山海之间", "BETWEEN MOUNTAIN AND SEA", (24, 40, 34), (70, 132, 96), "人文"),
    ("雨夜出租车", "TAXI IN THE RAIN", (26, 28, 40), (78, 82, 140), "悬疑"),
]


def lerp(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def gradient(w, h, c1, c2):
    """低分辨率逐像素生成斜向渐变，再放大得到平滑效果"""
    sw, sh = w // 6, h // 6
    small = Image.new("RGB", (sw, sh))
    px = small.load()
    for y in range(sh):
        for x in range(sw):
            t = (x / sw * 0.6 + y / sh * 0.4)
            px[x, y] = lerp(c1, c2, min(1.0, t))
    return small.resize((w, h), Image.BICUBIC)


def draw_cover(path, title, subtitle, c1, c2, tag, index):
    w, h = 750, 422
    img = gradient(w, h, c1, c2).convert("RGBA")

    # 装饰层：先画在透明图层再合成，避免直接改 alpha 造成色块
    deco = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(deco)
    r = 210 + (index % 3) * 40
    d.ellipse([w - r - 40, -r + 30, w + 60, r + 30], outline=(255, 255, 255, 26), width=3)
    d.ellipse([w - r - 110, -r + 120, w - 20, r + 220], fill=(255, 255, 255, 12))
    d.line([(0, h * 0.72), (w * 0.55, h * 0.28)], fill=(255, 255, 255, 30), width=2)
    d.line([(0, h * 0.86), (w * 0.72, h * 0.20)], fill=(255, 255, 255, 20), width=2)
    for i in range(46):
        x = (i * 137 + index * 53) % w
        y = (i * 89 + index * 71) % int(h * 0.8)
        a = 14 + (i % 5) * 6
        d.ellipse([x, y, x + 3, y + 3], fill=(255, 255, 255, a))
    # 远景山脊剪影，让画面更像影视剧照
    base = h - 96
    d.polygon(
        [
            (0, h),
            (0, base + 26),
            (120, base - 12 + index * 3),
            (250, base + 20),
            (400, base - 30 + (index % 3) * 8),
            (540, base + 10),
            (660, base - 18),
            (w, base + 16),
            (w, h),
        ],
        fill=(8, 10, 16, 96),
    )
    d.ellipse([w - 150, 40, w - 30, 160], fill=(255, 255, 255, 16))
    img = Image.alpha_composite(img, deco)

    # 底部压暗
    shade = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for y in range(h):
        ratio = max(0.0, (y - h * 0.40) / (h * 0.60))
        sd.line([(0, y), (w, y)], fill=(6, 8, 12, int(240 * ratio ** 1.15)))
    img = Image.alpha_composite(img, shade)

    # 文字层：仅保留英文片名，避免与小程序内标题重复
    text = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    t = ImageDraw.Draw(text)

    t.rectangle([34, 330, 38, 392], fill=(255, 255, 255, 150))
    f_sub = ImageFont.truetype(FONT_REG, 21)
    t.text((52, 344), subtitle, font=f_sub, fill=(255, 255, 255, 165))
    f_tag = ImageFont.truetype(FONT_REG, 18)
    t.text((52, 372), tag + " · 视界影院", font=f_tag, fill=(255, 255, 255, 95))

    img = Image.alpha_composite(img, text)
    img.convert("RGB").save(path, quality=92)


def draw_icons():
    s = 4  # 超采样倍数
    size = 81 * s

    def new_canvas():
        return Image.new("RGBA", (size, size), (0, 0, 0, 0))

    def save(img, name):
        img.resize((81, 81), Image.LANCZOS).save(os.path.join(ICON_DIR, name))

    # 首页：屋顶 + 屋身
    for color, name in [((124, 130, 143), "tab-home.png"), ((123, 97, 255), "tab-home-active.png")]:
        img = new_canvas()
        d = ImageDraw.Draw(img)
        w = int(6.5 * s)
        d.line([(12 * s, 38 * s), (40.5 * s, 14 * s), (69 * s, 38 * s)], fill=color, width=w, joint="curve")
        d.line([(20 * s, 36 * s), (20 * s, 66 * s), (61 * s, 66 * s), (61 * s, 36 * s)], fill=color, width=w, joint="curve")
        d.rounded_rectangle([33 * s, 46 * s, 48 * s, 66 * s], radius=2 * s, fill=color)
        save(img, name)

    # 发现：放大镜
    for color, name in [((124, 130, 143), "tab-search.png"), ((123, 97, 255), "tab-search-active.png")]:
        img = new_canvas()
        d = ImageDraw.Draw(img)
        d.ellipse([13 * s, 13 * s, 56 * s, 56 * s], outline=color, width=int(6 * s))
        d.line([(53 * s, 53 * s), (68 * s, 68 * s)], fill=color, width=int(7 * s))
        save(img, name)

    # 我的：头像
    for color, name in [((124, 130, 143), "tab-mine.png"), ((123, 97, 255), "tab-mine-active.png")]:
        img = new_canvas()
        d = ImageDraw.Draw(img)
        d.ellipse([28 * s, 12 * s, 53 * s, 37 * s], outline=color, width=int(6 * s))
        d.arc([14 * s, 40 * s, 67 * s, 86 * s], start=180, end=360, fill=color, width=int(6 * s))
        save(img, name)


if __name__ == "__main__":
    for i, (title, sub, c1, c2, tag) in enumerate(COVERS):
        draw_cover(os.path.join(COVER_DIR, "c%02d.jpg" % (i + 1)), title, sub, c1, c2, tag, i)
    draw_icons()
    print("covers:", len(os.listdir(COVER_DIR)))
    print("icons:", sorted(f for f in os.listdir(ICON_DIR) if f.endswith(".png")))
