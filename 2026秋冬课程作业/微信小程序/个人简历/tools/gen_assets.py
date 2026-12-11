# -*- coding: utf-8 -*-
"""
生成小程序静态资源：
1. tabBar 图标（未选中 / 选中两套，81x81 PNG）
2. 联系页名片二维码（MECARD 格式）

说明：图标先用 3 倍尺寸绘制再降采样，避免线条锯齿。
"""
from pathlib import Path

import qrcode
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
IMG_DIR = ROOT / "resume-miniprogram" / "images"
IMG_DIR.mkdir(parents=True, exist_ok=True)

SIZE = 81
SCALE = 3
CANVAS = SIZE * SCALE
NORMAL = "#8A94A6"
ACTIVE = "#0F9E8A"
STROKE = 5 * SCALE


def new_canvas():
    img = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def save(img, name):
    img.resize((SIZE, SIZE), Image.LANCZOS).save(IMG_DIR / name)


def draw_home(color):
    img, d = new_canvas()
    d.line([(44, 112), (121, 42), (198, 112)], fill=color, width=STROKE, joint="curve")
    d.rounded_rectangle([(60, 104), (182, 204)], radius=10 * SCALE, outline=color, width=STROKE)
    d.line([(104, 204), (104, 152), (138, 152), (138, 204)], fill=color, width=STROKE)
    save(img, "tab-home.png" if color == NORMAL else "tab-home-on.png")


def draw_exp(color):
    img, d = new_canvas()
    d.rounded_rectangle([(62, 34), (182, 208)], radius=12 * SCALE, outline=color, width=STROKE)
    for y in (92, 128, 164):
        d.line([(84, y), (160, y)], fill=color, width=int(STROKE * 0.8))
    save(img, "tab-exp.png" if color == NORMAL else "tab-exp-on.png")


def draw_skills(color):
    img, d = new_canvas()
    d.line([(52, 196), (188, 196)], fill=color, width=int(STROKE * 0.9))
    bars = [(62, 132), (98, 96), (134, 118), (170, 66)]
    for x, top in bars:
        d.rounded_rectangle([(x, top), (x + 22 * SCALE, 190)], radius=8 * SCALE,
                            outline=color, width=int(STROKE * 0.85))
    save(img, "tab-skills.png" if color == NORMAL else "tab-skills-on.png")


def draw_contact(color):
    img, d = new_canvas()
    d.rounded_rectangle([(44, 62), (198, 184)], radius=14 * SCALE, outline=color, width=STROKE)
    d.line([(50, 74), (121, 132), (192, 74)], fill=color, width=int(STROKE * 0.85), joint="curve")
    save(img, "tab-contact.png" if color == NORMAL else "tab-contact-on.png")


def build_icons():
    for color, suffix in ((NORMAL, ""), (ACTIVE, "-on")):
        # 文件名后缀由各函数内部处理
        draw_home(color)
        draw_exp(color)
        draw_skills(color)
        draw_contact(color)


def build_qrcode():
    content = (
        "MECARD:N:苏某某;"
        "TEL:138****0000;"
        "EMAIL:202428******@zut.edu.cn;"
        ";;"
    )
    qr = qrcode.QRCode(version=None, box_size=10, border=2,
                       error_correction=qrcode.constants.ERROR_CORRECT_H)
    qr.add_data(content)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0A1830", back_color="white").convert("RGB")
    img.save(IMG_DIR / "qrcode.png")


if __name__ == "__main__":
    build_icons()
    build_qrcode()
    print("assets generated:", sorted(p.name for p in IMG_DIR.iterdir()))
