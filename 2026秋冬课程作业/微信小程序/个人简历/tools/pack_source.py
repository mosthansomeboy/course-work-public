# -*- coding: utf-8 -*-
"""打包小程序源码，便于一次性提交。"""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "苏某某-个人简历小程序-源代码.zip"

with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zf:
    for path in sorted((ROOT / "resume-miniprogram").rglob("*")):
        if path.is_file():
            zf.write(path, path.relative_to(ROOT).as_posix())
    zf.write(ROOT / "tools" / "gen_assets.py", "tools/gen_assets.py")

print("zip:", OUT.name, OUT.stat().st_size // 1024, "KB")

with zipfile.ZipFile(OUT) as zf:
    names = zf.namelist()
print("files:", len(names))
