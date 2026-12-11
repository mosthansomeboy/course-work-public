"""Download the People's Daily 1998-01 POS corpus through the Gitee git-blob API."""
import base64
import io
import json
import os
import zipfile
import urllib.request

SHA = "f2a8af9cbc9e57fb17e29e7f325bb19555bb6aea"
API = f"https://gitee.com/api/v5/repos/hailei_yan/PeopleDaily1998/git/blobs/{SHA}"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0 Safari/537.36"}
OUT_DIR = os.path.dirname(os.path.abspath(__file__))

req = urllib.request.Request(API, headers=HEADERS)
with urllib.request.urlopen(req, timeout=120) as resp:
    meta = json.loads(resp.read().decode("utf-8"))

print("size:", meta.get("size"), "encoding:", meta.get("encoding"))
blob = base64.b64decode(meta["content"])
print("bytes:", len(blob))

zf = zipfile.ZipFile(io.BytesIO(blob))
for info in zf.infolist():
    print("member:", info.filename, info.file_size)
zf.extractall(os.path.join(OUT_DIR, "pfr_raw"))
print("extracted to", os.path.join(OUT_DIR, "pfr_raw"))
