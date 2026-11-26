"""Card faces of the vintage promos -> ../art/printed/<CODE>_<en|jp>.png (2026-11-21, 1 request/s, resumable).

JP: official https://cf-vanguard.com/wordpress/wp-content/images/cardlist/PR/<img>.png (DingDongDB "img" of the JP record).
EN: the card's English printing when DingDongDB lists one (PR/0156 = PR/0120EN, ...): official en.cf-vanguard.com, else the
    DingDongDB CDN (cdn.dingdongdb.me/images/cfv/en/_nosets/<img>.webp, as sets/fc02 fetch_pr). JP-only promos get the JP
    face for EN too (make_specs.py art = _en.png: copied from _jp.png; a VCC English face is a later, by-hand job).
PR06 (2026-11-24): MB cards from cardlist/MB; PR/0338 Geisharaizer has no DingDongDB page (Super face, by hand).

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
OLD = "B:/Cardfight Vanguard/Hd Cardfight logos/Updated Removed Erratas/PR/"
OLD_SCANS = {"PR/0354": OLD + "PR-0152EN Gear Chronicle.png", "PR/0740": OLD + "PR-0449EN Granblue.png",
             "PR/0739": OLD + "PR-0452EN Pale Moon.png",
             # HD English faces the user pointed to (2026-11-24): B:/Cardfight Vanguard/Hd Cardfight logos/Cards/Vintage PRs
             "PR/0660": "B:/Cardfight Vanguard/Hd Cardfight logos/Cards/Vintage PRs/Messianic_Lord_Blaster.png",
             "PR/0661": "B:/Cardfight Vanguard/Hd Cardfight logos/Cards/Vintage PRs/Wandering_Starhulk_Ruler_Brandt.png"}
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
        en = next((r for r in recs if r.get("lang") == "en" and r["id"].startswith("PR/")), None)
        jobs = []
        if jp:
            img = jp["img"].removesuffix("up")      # "...up" = the errata face: the original printing (PR/0354, 0739, 0740)
            folder = code.split("/")[0]
            jobs.append((ART / f"{stem}_jp.png", [f"https://cf-vanguard.com/wordpress/wp-content/images/cardlist/{folder}/{img}.png",
                                                  f"https://cdn.dingdongdb.me/images/cfv/jp/{jp.get('dir', '_nosets')}/{img}.webp"]))
        if code in OLD_SCANS:                       # the pre-errata EN scan (HD folder, read for make_specs.OLD_TEXT)
            if not (ART / f"{stem}_en.png").exists():
                Image.open(OLD_SCANS[code]).convert("RGB").save(ART / f"{stem}_en.png")
        elif en:
            img = en["img"].removesuffix("up")
            jobs.append((ART / f"{stem}_en.png", [f"https://en.cf-vanguard.com/wordpress/wp-content/images/cardlist/pr/{img}.png",
                                                  f"https://cdn.dingdongdb.me/images/cfv/en/{en.get('dir', '_nosets')}/{img}.webp"]))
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
