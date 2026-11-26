"""Official card images for G-CHB01 (G-CHB01/025, 030, 035 skipped: the HD old-text scans #6-#8 are used) -> ../art/printed/<SET>_<NUM>_<en|jp>.png

EN: https://en.cf-vanguard.com/wordpress/wp-content/images/cardlist/<set lower>/<IMG>.jpg (IMG = DingDongDB "img" of
    the EN printing, e.g. BT11_004EN), saved as PNG.
JP: https://cf-vanguard.com/wordpress/wp-content/images/cardlist/<SET>/<img>.png (img of the JP printing with the same
    number, e.g. bt11_004; SP S04 = bt11_106).
1 request/s, resumable (existing files are kept: move the stand-ins out of art/printed first).

python -E fetch_images.py
"""
import io
import json
import re
import time
import urllib.request
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ART = HERE.parent / "art" / "printed"
SKIP = ()          # codes whose face is an HD old-text scan (copied by hand into art/printed)
UA = {"User-Agent": "Mozilla/5.0 (dd2-mod-research; personal)"}


def fetch(url: str) -> bytes:
    data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
    time.sleep(1)
    return data


def save(urls, out: Path) -> str:
    if out.exists():
        return "kept"
    err = None
    for url in [urls] if isinstance(urls, str) else urls:     # G-era folders: g-td01 / gtd01 / G-TD01
        try:
            img = Image.open(io.BytesIO(fetch(url)))
            break
        except Exception as e:                # a rerun retries what is missing
            err = e
    else:
        return f"ERROR {err}"
    out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out)
    return "ok"


def main():
    data = json.loads((HERE / "dingdongdb.json").read_text(encoding="utf-8"))
    done = errors = 0
    for code_en, recs in sorted(data.items()):
        m = re.fullmatch(r"(G-CHB01)/((?:SR|S|Re:)?\d+)EN(?:-[BW])?", code_en)          # S = the SP printings, Re: = reprints (make_sp.py)
        if not m or code_en in SKIP:
            continue
        code = code_en[:-4] + code_en[-1] if code_en.endswith(("EN-B", "EN-W")) else code_en[:-2]
        base = code.replace("/", "_").replace(":", "")      # Re:01 -> Re01
        en = next((r for r in recs if r.get("id") == code_en), None)
        jp = next((r for r in recs if r.get("id") == code and r.get("lang") == "jp"), None)
        jobs = []
        if en and en.get("img"):
            folders = [m.group(1).lower(), m.group(1).lower().replace("-", ""), m.group(1)]
            jobs.append(([f"https://en.cf-vanguard.com/wordpress/wp-content/images/cardlist/{f}/{en['img']}.{x}"
                          for f in folders for x in ("jpg", "png")], ART / f"{base}_en.png"))
        if jp and jp.get("img"):
            if jp["img"].endswith("up"):       # DDB "...up" = the errata face (2026-11-18 rule): the original printing's face
                jp = {**jp, "img": jp["img"][:-2]}
            d = jp.get("dir") or m.group(1)
            jobs.append(([f"https://cf-vanguard.com/wordpress/wp-content/images/cardlist/{f}/{jp['img']}.png"
                          for f in (d, d.lower(), d.lower().replace("-", ""))], ART / f"{base}_jp.png"))
        for url, out in jobs:
            r = save(url, out)
            if r.startswith("ERROR"):
                errors += 1
                print(code, out.name, r)
            done += 1
    print(f"{done} images handled, {errors} errors -> {ART}")


if __name__ == "__main__":
    main()
