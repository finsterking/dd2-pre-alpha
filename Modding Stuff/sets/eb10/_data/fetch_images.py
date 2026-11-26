"""Official card images for EB10 (B and W prints, SP B / W) -> ../art/printed/EB10_<num><B|W>_<en|jp>.png

EN: https://en.cf-vanguard.com/wordpress/wp-content/images/cardlist/eb10/<IMG>.jpg (IMG = DingDongDB "img" of the EN print,
    e.g. EB10_001EN-B; some are .png there), saved as PNG.
JP: https://cf-vanguard.com/wordpress/wp-content/images/cardlist/EB10/<img>.png (img of the JP print EB10/001B = eb10_001,
    EB10/001W = eb10_002, SP S01B = eb10_071).
The English SP prints have no scan online (official site 404, Cardfight wiki has none; checked 2026-11-09): their EN face is the
Japanese SP scan, as BT16's SPs.
1 request/s, resumable: existing files are KEPT, so move stand-ins out of art/printed before a run.

python -E fetch_images.py
"""
import io
import json
import re
import shutil
import time
import urllib.request
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ART = HERE.parent / "art" / "printed"
UA = {"User-Agent": "Mozilla/5.0 (dd2-mod-research; personal)"}


def fetch(url: str) -> bytes:
    data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
    time.sleep(1)
    return data


def save(url: str, out: Path) -> str:
    if out.exists():
        return "kept"
    try:
        img = Image.open(io.BytesIO(fetch(url)))
    except Exception as e:                    # a rerun retries what is missing
        return f"ERROR {e}"
    out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out)
    return "ok"


def main():
    data = json.loads((HERE / "dingdongdb.json").read_text(encoding="utf-8"))
    done = errors = 0
    for key, recs in sorted(data.items()):
        m = re.fullmatch(r"EB10/(S?\d+)EN-([BW])", key)
        if not m:
            continue
        num, colour = m.groups()
        stem = f"EB10_{num}{colour}"
        en = next((r for r in recs if r.get("id") == key), None)
        jp = next((r for r in recs if r.get("id") == f"EB10/{num}{colour}" and r.get("lang") == "jp"), None)
        jobs = []
        if jp and jp.get("img"):
            jobs.append((f"https://cf-vanguard.com/wordpress/wp-content/images/cardlist/{jp.get('dir') or 'EB10'}/{jp['img']}.png",
                         ART / f"{stem}_jp.png"))
        if en and en.get("img") and not num.startswith("S"):
            jobs.append((f"https://en.cf-vanguard.com/wordpress/wp-content/images/cardlist/eb10/{en['img']}.jpg", ART / f"{stem}_en.png"))
        for url, out in jobs:
            r = save(url, out)
            if r.startswith("ERROR") and url.endswith(".jpg"):     # the official EN site has EB10/016B and 022-035 as .png
                r = save(url[:-4] + ".png", out)
            if r.startswith("ERROR"):
                errors += 1
                print(stem, out.name, r)
            done += 1
        if num.startswith("S") and (ART / f"{stem}_jp.png").exists() and not (ART / f"{stem}_en.png").exists():
            shutil.copyfile(ART / f"{stem}_jp.png", ART / f"{stem}_en.png")     # no English SP scan exists
    print(f"{done} images handled, {errors} errors -> {ART}")


if __name__ == "__main__":
    main()
