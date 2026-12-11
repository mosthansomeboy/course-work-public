# -*- coding: utf-8 -*-
"""截图脚本公共部分：基础样式、状态栏、胶囊、tabBar。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "shots"
CHROME = Path(r"C:\Users\书衣\AppData\Local\Google\Chrome\Application\chrome.exe")

BASE_CSS = """
* { margin:0; padding:0; box-sizing:border-box; }
body { width:375px; height:812px; overflow:hidden; background:#F3F6FB;
  font-family:"Microsoft YaHei","PingFang SC","Helvetica Neue",sans-serif;
  color:#0B1B34; -webkit-font-smoothing:antialiased; }
.screen { position:relative; width:375px; height:812px; overflow:hidden;
  background:radial-gradient(120% 60% at 50% 0%, #EAF0FB 0%, #F3F6FB 62%, #F3F6FB 100%); }
.statusbar { height:20px; display:flex; align-items:center; justify-content:space-between;
  padding:0 16px 0 20px; font-size:11px; font-weight:600; letter-spacing:.3px; }
.statusbar .icons { display:flex; align-items:center; gap:5px; }
.statusbar.light { color:#fff; } .statusbar.dark { color:#16233A; }
.nav { height:44px; display:flex; align-items:center; justify-content:center; position:relative;
  font-size:16px; font-weight:600; letter-spacing:1px; }
.nav.dark { background:#0A1830; color:#fff; }
.capsule { position:absolute; right:12px; top:50%; transform:translateY(-50%); width:82px; height:30px;
  border-radius:15px; border:1px solid rgba(255,255,255,.22); background:rgba(255,255,255,.14);
  display:flex; align-items:center; }
.capsule.on-light { border-color:rgba(0,0,0,.12); background:rgba(0,0,0,.05); }
.capsule span { flex:1; text-align:center; font-size:14px; line-height:1; color:#fff; letter-spacing:2px; }
.capsule.on-light span { color:#16233A; }
.capsule::before { content:''; position:absolute; left:50%; top:7px; bottom:7px; width:1px; background:rgba(255,255,255,.22); }
.capsule.on-light::before { background:rgba(0,0,0,.12); }
.page { padding:0 16px; }
.card { background:#fff; border-radius:14px; padding:16px; box-shadow:0 8px 22px rgba(16,32,64,.07); }
.tag { display:inline-flex; align-items:center; height:21px; padding:0 9px; margin:0 6px 6px 0;
  border-radius:11px; font-size:10.5px; color:#3D4E6B; background:#EEF3FA; }
.tag.teal { color:#0A7F70; background:rgba(51,214,192,.12); }
.tag.dark { color:rgba(255,255,255,.86); background:rgba(255,255,255,.12); border:1px solid rgba(255,255,255,.16); }
.head { padding:10px 2px 4px; }
.head h1 { font-size:22px; font-weight:700; letter-spacing:1px; }
.head p { margin-top:3px; font-size:9.5px; color:#A8B2C4; letter-spacing:1.4px; }
.label { display:flex; align-items:center; font-size:12px; font-weight:600; color:#16233A; margin-bottom:9px; }
.label::before { content:''; width:3px; height:11px; border-radius:2px; margin-right:6px;
  background:linear-gradient(180deg,#33D6C0,#0F9E8A); }
.track { height:6px; border-radius:3px; background:#EEF2F8; overflow:hidden; }
.track i { display:block; height:100%; border-radius:3px; background:linear-gradient(90deg,#33D6C0,#0F9E8A); }
.tabbar { position:absolute; left:0; right:0; bottom:0; height:74px; padding:8px 0 22px; display:flex;
  background:#fff; border-top:1px solid #EFF2F7; z-index:30; }
.tab { flex:1; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:3px;
  font-size:10px; color:#8A94A6; }
.tab.on { color:#0F9E8A; font-weight:600; }
"""

STATUS = """<div class="statusbar {cls}"><span>9:41</span><span class="icons">
<svg width="15" height="11" viewBox="0 0 15 11" fill="currentColor"><path d="M0 8h2v3H0zM3.4 6h2v5h-2zM6.8 3.6h2v7.4h-2zM10.2 1.4h2V11h-2z"/></svg>
<svg width="14" height="11" viewBox="0 0 16 12" fill="currentColor"><path d="M8 10.4a1.2 1.2 0 1 0 0 .01M8 6.4c1.6 0 3 .6 4 1.6l-1.2 1.2c-.7-.7-1.7-1.1-2.8-1.1s-2.1.4-2.8 1.1L4 7.9c1-1 2.4-1.5 4-1.5M8 2.8c2.6 0 5 1 6.8 2.7l-1.2 1.2c-1.5-1.4-3.5-2.2-5.6-2.2s-4.1.8-5.6 2.2L1.2 5.5C3 3.8 5.4 2.8 8 2.8"/></svg>
<svg width="23" height="11" viewBox="0 0 25 12" fill="none"><rect x=".6" y=".6" width="21" height="10.8" rx="3" stroke="currentColor" stroke-opacity=".5"/>
<rect x="2.4" y="2.4" width="15" height="7.2" rx="1.8" fill="currentColor"/><rect x="23" y="3.8" width="1.6" height="4.4" rx=".8" fill="currentColor" fill-opacity=".5"/></svg>
</span></div>"""

CAPSULE = """<div class="capsule {c}"><span>&bull;&bull;&bull;</span><span>&#9678;</span></div>"""

ICONS = {
    "home": '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="1.8" stroke-linejoin="round"><path d="M3.5 11 L12 3.6 L20.5 11"/><rect x="5.6" y="10.4" width="12.8" height="10" rx="1.2"/><path d="M9.6 20.4 V15.4 H14.4 V20.4"/></svg>',
    "exp": '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="1.8"><rect x="5.5" y="3.4" width="13" height="17.2" rx="1.6"/><path d="M8.4 8.6 H16M8.4 12.4 H16M8.4 16.2 H16"/></svg>',
    "chart": '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="1.8"><path d="M4 20.2 H20"/><rect x="5.4" y="13.4" width="3.4" height="6.8" rx="1"/><rect x="10.3" y="9.4" width="3.4" height="10.8" rx="1"/><rect x="15.2" y="11.4" width="3.4" height="8.8" rx="1"/></svg>',
    "mail": '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="1.8"><rect x="3.6" y="5.4" width="16.8" height="13.2" rx="1.8"/><path d="M4.4 6.6 L12 12.4 L19.6 6.6"/></svg>',
}


def status(color="light"):
    return STATUS.replace("{cls}", "light" if color == "light" else "dark")


def capsule(light=True):
    return CAPSULE.replace("{c}", "" if light else "on-light")


def tabbar(active):
    keys = ["home", "exp", "chart", "mail"]
    labels = ["首页", "经历", "技能", "联系"]
    items = []
    for i, (k, label) in enumerate(zip(keys, labels)):
        color = "#0F9E8A" if i == active else "#8A94A6"
        cls = "tab on" if i == active else "tab"
        items.append(f'<div class="{cls}">{ICONS[k].replace("{c}", color)}<span>{label}</span></div>')
    return '<div class="tabbar">' + "".join(items) + "</div>"


def dark_chrome(title):
    """默认导航栏（深色）＋状态栏，用于非自定义导航页面。"""
    return ('<div style="background:#0A1830">' + status("light") + "</div>"
            + f'<div class="nav dark">{title}{capsule(True)}</div>')


def shell(body, extra_css="", script=""):
    return f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<style>{BASE_CSS}{extra_css}</style></head><body><div class="screen">{body}</div>{script}</body></html>"""
