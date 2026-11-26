"""Card faces of VINTAGE-PR04 -> ../art/printed/<CODE>_<en|jp>.png (2026-11-24, 1 request/s, resumable).

JP: the JP printing (codes.PAGE): official cf-vanguard.com cardlist/<dir>/<img>.png, else the DingDongDB CDN.
EN: an EN-numbered code (PR/0067EN ...) = that printing's English scan: DingDongDB's EN record when it has one, else the Cardfight wiki API (prop=images + imageinfo,
    file name "<CODE with - for />.<ext>"). JP-numbered cards with no English printing under that number get the JP face for
    EN too, as sets/pr_vintage_promos did (an EN scan of another printing may show other art).

python -E fetch_images.py
"""
import io
import json
import shutil
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from codes import CODES, PAGE, VANILLA_CODES  # noqa: E402

ART = HERE.parent / "art" / "printed"
UA = {"User-Agent": "Mozilla/5.0 (dd2-mod-research; personal)"}
API = "https://cardfight.fandom.com/api.php?format=json&action=query&"


def fetch(url):
    data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
    time.sleep(1)
    return data


def get(urls):
    err = None
    for url in urls:
        try:
            return Image.open(io.BytesIO(fetch(url))), url
        except Exception as e:                # next source; a rerun retries what is missing
            err = e
    raise RuntimeError(err)


def wiki_scan(name: str, code: str) -> str:
    """URL of the wiki file of this printing (e.g. PR-0067EN.jpg) on the card's page"""
    pages = json.loads(fetch(API + "prop=images&imlimit=200&redirects=1&titles=" + urllib.parse.quote(name)))["query"]["pages"]
    want = code.replace("/", "-").lower()
    files = [i["title"] for p in pages.values() for i in p.get("images", [])
             if i["title"].lower().removeprefix("file:").rsplit(".", 1)[0] == want]
    if not files:
        raise RuntimeError(f"no wiki file {want} for {name}")
    info = json.loads(fetch(API + "prop=imageinfo&iiprop=url&titles=" + urllib.parse.quote(files[0])))["query"]["pages"]
    return next(iter(info.values()))["imageinfo"][0]["url"]


def main():
    ART.mkdir(parents=True, exist_ok=True)
    data = json.loads((HERE / "dingdongdb.json").read_text(encoding="utf-8"))
    for code in CODES:
        stem = code.replace("/", "_")
        jp = next((r for r in data[code] if r["id"] == PAGE[code] and r.get("lang") == "jp"), None)
        jobs = []
        if jp:
            d = jp.get("dir") or "_nosets"
            jobs.append((ART / f"{stem}_jp.png", [
                f"https://cf-vanguard.com/wordpress/wp-content/images/cardlist/{'PR' if d == '_nosets' else d.lower()}/{jp['img']}.png",
                f"https://cdn.dingdongdb.me/images/cfv/jp/{d}/{jp['img']}.webp"]))
        if code in VANILLA_CODES:        # its English printing (PR/0001EN): DingDongDB CDN / official EN site, else the wiki
            en_code = VANILLA_CODES[code]
            img = en_code.replace("/", "_").lower()[:-2]
            jobs.append((ART / f"{stem}_en.png", [f"https://en.cf-vanguard.com/wordpress/wp-content/images/cardlist/pr/{img}.png",
                                                  f"https://cdn.dingdongdb.me/images/cfv/en/_nosets/{img}.webp"]))
        elif code.endswith("EN"):           # DingDongDB's English record of this printing first (official EN site / CDN), else the wiki
            e = next((r for r in data[code] if r["id"] == code), None)
            jobs.append((ART / f"{stem}_en.png", e and [
                f"https://en.cf-vanguard.com/wordpress/wp-content/images/cardlist/pr/{e['img']}.png",
                f"https://cdn.dingdongdb.me/images/cfv/en/{e.get('dir') or '_nosets'}/{e['img']}.webp"]))
        for out, urls in jobs:
            if out.exists():
                continue
            try:
                img, url = get(urls or [wiki_scan(jp["n"] if jp else data[code][0]["n"], code)])
                img.convert("RGB").save(out)
                print(code, out.name, img.size, url)
            except Exception as e:
                print(code, out.name, "ERROR", e)
        en, jpf = ART / f"{stem}_en.png", ART / f"{stem}_jp.png"
        if not en.exists() and jpf.exists():
            shutil.copyfile(jpf, en)
            print(code, "EN face = JP face (no English printing under this number)")
        if not jpf.exists() and en.exists():
            shutil.copyfile(en, jpf)
            print(code, "JP face = EN face (EN-only printing)")


if __name__ == "__main__":
    main()
