"""Faces DingDongDB does not have (2026-11-21): Cardfight wiki scans (KAD1/001, KAD2/001: JP + EN), the JP printing of
Pentagonal Magus (official JP PR/0143 = EN PR/0080EN), and PR/0254 Tobihiko from the Super mod's face (no scan found: the wiki
has only its later PR/0349EN / PR/0459 printings). -> ../art/printed/<CODE>_<en|jp>.png

python -E fetch_wiki.py
"""
import io
import shutil
import time
import urllib.request
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ART = HERE.parent / "art" / "printed"
UA = {"User-Agent": "Mozilla/5.0 (dd2-mod-research; personal)"}
W = "https://static.wikia.nocookie.net/cardfight/images/"
JOBS = {"KAD1_001_jp.png": W + "d/d7/KAD1-001.jpg/revision/latest?cb=20130503114214",
        "KAD1_001_en.png": W + "e/e3/KAD1-001EN.jpg/revision/latest?cb=20130502214638",
        "KAD2_001_jp.png": W + "c/c2/KAD2-001.jpg/revision/latest?cb=20130503113154",
        "KAD2_001_en.png": W + "8/8d/KAD2-001EN.jpg/revision/latest?cb=20140505184523",
        "PR_0080EN_jp.png": "https://cf-vanguard.com/wordpress/wp-content/images/cardlist/PR/pr_0143.png"}
SUPER_FACE = Path(r"F:\DD2 Super Mod Data\sets\7_Promos\PR - Vintage promo cards\faces\PR_0254.png")


def main():
    for name, url in JOBS.items():
        out = ART / name
        if out.exists():
            continue
        img = Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()))
        img.convert("RGB").resize((350, 510), Image.LANCZOS).save(out)
        print(name, img.size)
        time.sleep(1)
    for lang in ("jp", "en"):
        out = ART / f"PR_0254_{lang}.png"
        if not out.exists():
            Image.open(SUPER_FACE).convert("RGB").resize((350, 510), Image.LANCZOS).save(out)
            print(out.name, "from the Super mod face")
    # DingDongDB's English printings of these three are 124 px thumbnails: the 350 px JP scan reads better in EN too
    for stem in ("PR_0316", "PR_0318", "PR_0327"):
        if Image.open(ART / f"{stem}_en.png").width < 300:
            shutil.copyfile(ART / f"{stem}_jp.png", ART / f"{stem}_en.png")
            print(stem, "EN = JP face (EN printing only a thumbnail)")


if __name__ == "__main__":
    main()
