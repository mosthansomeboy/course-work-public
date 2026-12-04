"""Probe several public mirrors for the People's Daily 1998-01 POS corpus."""
import urllib.request

URLS = [
    "https://gitee.com/hailei_yan/PeopleDaily1998/raw/master/199801.zip",
    "https://gitee.com/api/v5/repos/hailei_yan/PeopleDaily1998/contents/",
    "https://hf-mirror.com/datasets/hfl/peoples_daily/resolve/main/README.md",
    "https://huggingface.co/datasets/hfl/peoples_daily/resolve/main/README.md",
    "https://gitee.com/hailei_yan/PeopleDaily1998/raw/master/199801.txt",
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept": "*/*",
}

for url in URLS:
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=40) as resp:
            data = resp.read(400)
            print("OK  ", resp.status, url)
            print("     head:", data[:200])
    except Exception as exc:  # noqa: BLE001 - probing only
        print("FAIL", url, "->", type(exc).__name__, exc)
