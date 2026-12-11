# -*- coding: utf-8 -*-
"""调用 Chrome headless 输出六张页面效果图。"""
import base64
import subprocess
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))

from shots_common import CHROME, OUT_DIR, ROOT, capsule, shell, status, tabbar
from screens_home import INDEX_SCROLL, INDEX_SCROLL_CSS, INDEX_TOP, INDEX_TOP_CSS
from screens_detail import (
    CONTACT, CONTACT_CSS, EXP_CSS, EXP_EDU_BODY, EXP_JOB_BODY,
    RADAR_JS, SKILLS, SKILLS_CSS, TABS_CSS, tab_panel,
)


def shot(name, body, css, script=""):
    html = shell(body, css, script)
    html_path = OUT_DIR / f"{name}.html"
    html_path.write_text(html, encoding="utf-8")
    raw_path = OUT_DIR / f"{name}_raw.png"
    png_path = OUT_DIR / f"{name}.png"
    # 说明：本机 Chrome headless 会把窗口缩放到 --window-size，
    # 直接用 375x812 会导致画面被拉伸；改为大窗口渲染 2 倍图后裁切。
    cmd = [
        str(CHROME), "--headless=new", "--disable-gpu", "--hide-scrollbars",
        "--force-device-scale-factor=2", "--window-size=800,1200",
        f"--screenshot={raw_path}", html_path.as_uri(),
    ]
    proc = subprocess.run(cmd, capture_output=True, encoding="utf-8", timeout=120)
    if proc.returncode != 0:
        print(name, "FAILED", (proc.stderr or "")[-300:])
        return
    Image.open(raw_path).convert("RGB").crop((0, 0, 750, 1624)).save(png_path)
    raw_path.unlink(missing_ok=True)
    print(f"{name}.png  {png_path.stat().st_size // 1024} KB")


def main():
    qr = base64.b64encode((ROOT / "resume-miniprogram" / "images" / "qrcode.png").read_bytes()).decode()
    shot("01-home", INDEX_TOP + tabbar(0), INDEX_TOP_CSS)
    shot("02-home-scroll", INDEX_SCROLL + tabbar(0), INDEX_SCROLL_CSS)
    shot("03-education", tab_panel(0) + EXP_EDU_BODY + "</div>" + tabbar(1), TABS_CSS + EXP_CSS)
    shot("04-internship", tab_panel(1) + EXP_JOB_BODY + "</div>" + tabbar(1), TABS_CSS + EXP_CSS)
    shot("05-skills", SKILLS + tabbar(2), SKILLS_CSS, f"<script>{RADAR_JS}</script>")
    shot("06-contact", CONTACT.replace("{QR}", f"data:image/png;base64,{qr}") + tabbar(3), CONTACT_CSS)


if __name__ == "__main__":
    main()
