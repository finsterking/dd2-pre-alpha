"""Official card images for FC02 (+ SP printings, 023 B / W) -> ../art/printed/<SET>_<NUM>_<en|jp>.png

EN: https://en.cf-vanguard.com/wordpress/wp-content/images/cardlist/<set lower>/<IMG>.jpg (IMG = DingDongDB "img" of
    the EN printing, e.g. BT11_004EN), saved as PNG.
JP: https://cf-vanguard.com/wordpress/wp-content/images/cardlist/<SET>/<img>.png (img of the JP printing with the same
    number, e.g. bt11_004; SP S04 = bt11_106).
1 request/s, resumable (existing files are kept).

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
    # file stem -> (EN record id, JP record id); 023 = the B art (FC02/023EN-B, jp 023B), 023W = the W art
    jobs_for = {}
    for key in sorted(data):
        m = re.fullmatch(r"FC02/(S?\d+)EN(?:-([BW]))?", key)
        if not m:
            continue
        num, colour = m.groups()
        stem = f"FC02_{num}" + ("W" if colour == "W" else "")
        jp_id = f"FC02/{num}{colour or ''}" if colour else f"FC02/{num}"
        jobs_for[stem] = (key, jp_id)
    for stem, (en_id, jp_id) in sorted(jobs_for.items()):
        recs = data[en_id]
        en = next((r for r in recs if r.get("id") == en_id), None)
        jp = next((r for r in recs if r.get("id") == jp_id and r.get("lang") == "jp"), None)
        jobs = []
        if en and en.get("img"):
            jobs.append((f"https://en.cf-vanguard.com/wordpress/wp-content/images/cardlist/fc02/{en['img']}.jpg",
                         ART / f"{stem}_en.png"))
        if jp and jp.get("img"):
            jobs.append((f"https://cf-vanguard.com/wordpress/wp-content/images/cardlist/{jp.get('dir') or 'FC02'}/"
                         f"{jp['img']}.png", ART / f"{stem}_jp.png"))
        for url, out in jobs:
            r = save(url, out)
            if r.startswith("ERROR"):
                errors += 1
                print(stem, out.name, r)
            done += 1
    print(f"{done} images handled, {errors} errors -> {ART}")


NEW_PR = set([86, 89, 98, 101, 102, 103, 104, 105, 106, 107, 108, 109, 115, 116, 117, 119, 121, 122, 124, 126, 127, 128, 146, 147, 148, 149, 166, 167, 211, 217, 218, 219])      # new promos keep the EN in the code (make_specs.NEW_PR_IDS)


def fetch_pr():
    """Legion Campaign promos (PR/0130-0144, 0159-0164, user 2026-11-08): English only; the card faces of DingDongDB's CDN
    (cdn.dingdongdb.me/images/cfv/en/_nosets/pr_NNNN.webp) -> ../art/printed/PR_NNNN_en.png"""
    data = json.loads((HERE / "dingdongdb_pr.json").read_text(encoding="utf-8"))
    for code_en, recs in sorted(data.items()):
        en = next((r for r in recs if r.get("id") == code_en), None)
        if not en or not en.get("img"):
            continue
        out = ART / (f"{code_en.replace('/', '_')}_en.png" if int(code_en[3:7]) in NEW_PR else f"{code_en[:-2].replace('/', '_')}_en.png")
        r = save(f"https://cdn.dingdongdb.me/images/cfv/en/_nosets/{en['img']}.webp", out)
        print(code_en, r)


if __name__ == "__main__":
    main()
    fetch_pr()
