"""Rebuild mods/pr (launcher group "Promos"): the donor's two D-PR cards plus single cards of sets we do not have, added so a Decklog deck imports whole (user, 2026-10-31,
deck 704XX). A new mod would double the preset count. Ids of added cards: 18701+ (17201 until DZ-LBT02.0.0 took it for DZ-LBT02/SR11, 2026-11-07). Rows come from the same-effect retail card. The game must be closed.

python -E -X utf8 build_mod.py VERSION
"""
import glob
import json
import shutil
import struct
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[3]
CARDS = HERE.parent / "cards"
sys.path[:0] = [str(HERE.parents[1] / "dzbt11" / "_data")]
import build_mods as bm  # noqa: E402

# the Downloads copy is gone (2026-11-11); the references copy has package.json (card order) but no card specs, so specs()
# copies nothing and cards/ (already holding the package's D-PR specs) is built as it is
PACKAGE = bm.PACKAGE if bm.PACKAGE.exists() else HERE.parents[2] / "references" / "donor_dzbt11_2_0"
UA = {"User-Agent": "Mozilla/5.0 (dd2-mod-research; personal)"}
ART = "https://en.cf-vanguard.com/wordpress/wp-content/images/cardlist/{}/{}.png"


def inline_other_mods(d, package):
    """A promo reprint may copy a row of a card in another mod (DZ-BT09). That card is not in this build, so its row spec goes
    into this one, which then only needs retail cards."""
    for k, ab in enumerate(d.get("abilities", [])):
        ref = ab.get("from", "")
        code = ref.split("#")[0]
        if not code.startswith("DZ-BT") or code not in package:
            continue
        src = package[code]["abilities"][int(ref.split("#")[1])]
        merged = {**src, **ab, "from": src["from"]}
        for field in ("entries", "steps", "set"):
            if field in src or field in ab:
                merged[field] = {**src.get(field, {}), **ab.get(field, {})}
        if "clear" in src or "clear" in ab:
            merged["clear"] = [*src.get("clear", []), *ab.get("clear", [])]
        d["abilities"][k] = merged
    for ab in d.get("abilities", []):             # single entries copied from such a card: its source, plus its changes
        for path, ref in list((ab.get("entries") or {}).items()):
            code = ref.split("#")[0]
            while code.startswith("DZ-BT") and code in package:
                index, sub = ref.split("#")[1].split(":")
                src = package[code]["abilities"][int(index)]
                ref = (src.get("entries") or {}).get(sub) or f'{src["from"]}:{sub}'
                changes = {path + key[len(sub):]: v for key, v in (src.get("set") or {}).items() if key.startswith(sub + ".")}
                ab["set"] = {**changes, **(ab.get("set") or {})}
                ab["entries"][path] = ref
                code = ref.split("#")[0]


def specs():
    (CARDS / "art").mkdir(parents=True, exist_ok=True)
    package = {}
    for p in glob.glob(str(PACKAGE / "data" / "cards" / "*.json")):
        d = json.load(open(p, encoding="utf-8"))
        if isinstance(d, dict) and d.get("code"):
            package[d["code"]] = d
    for p in glob.glob(str(PACKAGE / "data" / "cards" / "**" / "*.json"), recursive=True):
        d = json.load(open(p, encoding="utf-8"))
        if isinstance(d, dict) and d.get("code", "").startswith("D-PR/"):
            inline_other_mods(d, package)
            for key, value in d.items():
                if isinstance(value, str) and value.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                    src = Path(p).parent / value
                    if not (CARDS / "art" / src.name).exists():
                        shutil.copyfile(src, CARDS / "art" / src.name)
                    d[key] = "art/" + src.name
            (CARDS / Path(p).name).write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    template = json.load(open(next(p for p in glob.glob(str(GAME / "Modding Stuff/sets/dzbt11/cards/*.json")) if json.load(open(p, encoding="utf-8"))["code"] == "DZ-BT11/EX20"), encoding="utf-8"))
    race = json.loads((HERE.parents[1] / "bt12" / "_data" / "races_en.json").read_text(encoding="utf-8"))["Battleroid"]
    art = CARDS / "art" / "DZ-BT13_088_en.png"
    if not art.exists():
        art.write_bytes(urllib.request.urlopen(urllib.request.Request(ART.format("dzbt13", "dzbt13_088"), headers=UA), timeout=60).read())
        time.sleep(1)
    text = [a["text"] for a in template["abilities"]], [a.get("text_jp", "") for a in template["abilities"]]
    print("template text:", text[0], text[1])
    spec = {"code": "DZ-BT13/088", "id": 18701, "base": "DZ-BT01/054", "name": "Durable Pacifist", "name_jp": "デュラブル・パシフィスト", "reading_jp": "デュラブル・パシフィスト",
            "flavor": "", "illustrator": "がり", "art": "art/DZ-BT13_088_en.png", "art_jp": "art/DZ-BT13_088_en.png", "illust_crop": "55,8,295,270",
            "stats": {"nation": "Brandt Gate", "grade": 1, "power": 6000, "shield": 0, "race": race, "race2": 0, "rarity": 2, "skill": 1}, "copies": 4,
            "abilities": [{"from": "DZ-BT01/054#0", "text": text[0][0].replace("cards with sentinel", 'cards with "{CONT}:Sentinel"'),"text_jp": text[1][0]}, {"from": "DZ-BT01/054#1", "text": text[0][1].replace("a card from hand", "a card from your hand"), "text_jp": text[1][1]}],
            "_status": "exact: same printed text and rows as DZ-BT01/054"}
    (CARDS / "DZ-BT13_088_durable_pacifist.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    version = sys.argv[1]
    specs()
    info = json.loads((GAME / "Modding Stuff" / "source" / "mods" / "pr" / "mod.json").read_text(encoding="utf-8-sig"))
    # the package's order: a promo can copy the row of a promo before it
    order = {c["code"]: i for i, c in enumerate(json.load(open(PACKAGE / "data" / "package.json", encoding="utf-8"))["cards"])}
    files = sorted((str(p) for p in CARDS.glob("*.json")),
                   key=lambda f: (order.get(json.load(open(f, encoding="utf-8")).get("code"), 1 << 30), f))
    out, new, got = bm.build("pr", info["name"], "D-PR", info["priority"], version, files)
    bm.install(out, "pr")
    print("pr:", len(got), "cards", [(d["code"], d["id"]) for d in got])


if __name__ == "__main__":
    main()
