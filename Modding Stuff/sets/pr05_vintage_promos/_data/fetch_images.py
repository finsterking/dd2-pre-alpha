"""Card faces of the vintage promos -> ../art/printed/<CODE>_<en|jp>.png (2026-11-21, 1 request/s, resumable).

JP: official https://cf-vanguard.com/wordpress/wp-content/images/cardlist/PR/<img>.png (DingDongDB "img" of the JP record).
EN: the card's English printing when DingDongDB lists one (PR/0156 = PR/0120EN, ...): official en.cf-vanguard.com, else the
    DingDongDB CDN (cdn.dingdongdb.me/images/cfv/en/_nosets/<img>.webp, as sets/fc02 fetch_pr). JP-only promos get the JP
    face for EN too (make_specs.py art = _en.png: copied from _jp.png; a VCC English face is a later, by-hand job).
No DingDongDB page (PR/0254, KAD1/001, KAD2/001): fetch_wiki.py.

python -E fetch_images.py
"""
import io
import json
import shutil
import time
import urllib.request
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ART = HERE.parent / "art" / "printed"
EN_SCAN = {"PR/0250": "B:/Cardfight Vanguard/Hd Cardfight logos/Updated Removed Erratas/PR/PR-0145EN Link Joker.png"}
JP_IMG = {"PR/0250": "pr_0250"}    # DingDongDB's img pr_0250up = the errata face; the printed one first
UA = {"User-Agent": "Mozilla/5.0 (dd2-mod-research; personal)"}


def get(urls):
    err = None
    for url in urls:
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
            time.sleep(1)
            return Image.open(io.BytesIO(data)), url
        except Exception as e:                # next source; a rerun retries what is missing
            err = e
            time.sleep(1)
    raise RuntimeError(err)


def main():
    ART.mkdir(parents=True, exist_ok=True)
    data = json.loads((HERE / "dingdongdb.json").read_text(encoding="utf-8"))
    for code, recs in data.items():
        if not recs:
            continue
        stem = code.replace("/", "_")
        jp = next((r for r in recs if r["id"] == code and r.get("lang") == "jp"), None)
        bw = code[-1] if code[-1] in "BW" and code[-2].isdigit() else ""      # PR/0195B / W: the EN print of the same colour
        en = next((r for r in recs if r.get("lang") == "en" and r["id"].startswith("PR/") and r["id"].endswith("-" + bw if bw else "")), None)
        if code in EN_SCAN:            # pre-errata HD scan of the English printing (the DingDongDB EN record shows the errata)
            out = ART / f"{stem}_en.png"
            if not out.exists():
                Image.open(EN_SCAN[code]).convert("RGB").save(out)
            en = None
        jobs = []
        if jp:
            img = JP_IMG.get(code, jp["img"])
            folder = code.split("/")[0]
            jobs.append((ART / f"{stem}_jp.png", [f"https://cf-vanguard.com/wordpress/wp-content/images/cardlist/{folder}/{img}.png",
                                                  f"https://cdn.dingdongdb.me/images/cfv/jp/{jp.get('dir') or '_nosets'}/{jp['img']}.webp"]))
        if en:
            jobs.append((ART / f"{stem}_en.png", [f"https://en.cf-vanguard.com/wordpress/wp-content/images/cardlist/pr/{en['img']}.png",
                                                  f"https://cdn.dingdongdb.me/images/cfv/en/_nosets/{en['img']}.webp"]))
        for out, urls in jobs:
            if out.exists():
                continue
            try:
                img, url = get(urls)
                img.convert("RGB").save(out)
                print(code, out.name, img.size, url)
            except RuntimeError as e:
                print(code, out.name, "ERROR", e)
        if not (ART / f"{stem}_en.png").exists() and (ART / f"{stem}_jp.png").exists():
            shutil.copyfile(ART / f"{stem}_jp.png", ART / f"{stem}_en.png")
            print(code, "EN face = JP face (no English printing)")


if __name__ == "__main__":
    main()
