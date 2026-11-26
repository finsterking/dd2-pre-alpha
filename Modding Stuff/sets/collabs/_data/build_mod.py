"""Build mods/collabs: the author's three collabs of old boxes (donor DZ-LBT02.3.0, 2026-11-13), their own mod as the user asked
("build a separate collabs mod to help keep things organised"):
  Mushiking: King of the Beetles   D-BT11/EX01-20 (ids 18001-18020, Stoicheia, Machine crest)
  The Quintessential Quintuplets   D-BT12/EX01-31 (18041-18071) + D-PR/573 (18080, the nation-less grade 0)
  Love and Berry                   DZ-BT05/EX01-36 (18101-18136) + EX35b (18140) + D-PR/1033 (18141)
Specs as shipped (ids, pinned choice labels 3000-3119, name parts 300 Berry / 301 Love, crests = card type 23 tokens).
Engine: their collab_mk.c / collab_qq.c / collab_lb.c, merged into ours as v10.6.145. Races 78-84 come from
mods/shared/data/text_fixes.json (build_text_fixes.py). No shop pack: their "extend real boosters" (collab cards in the game's
own D-BT11 / D-BT12 / DZ-BT05 rate files) is not taken (overriding the game's own shop files from our assets failed for
shop_msg); the cards come with 4 free copies each. The game must be closed.

python -E -X utf8 build_mod.py [specs] [VERSION]       specs = copy the package's specs + art into ../cards first
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[2]
PACKAGE = WORK / "references" / "donor_dzlbt02_3_1"   # 3.1: Mushiking EX11-EX19 step 0 condition 1213
CARDS = HERE.parent / "cards"
sys.path[:0] = [str(WORK / "sets" / "dzbt11" / "_data")]
import build_mods as bm  # noqa: E402

PREFIXES = ("D-BT11/EX", "D-BT12/EX", "DZ-BT05/EX", "D-PR/573", "D-PR/1033")


def order():
    pkg = json.loads((PACKAGE / "data" / "package.json").read_text(encoding="utf-8"))
    return [(c["code"], PACKAGE / "data" / c["spec"]) for c in pkg["cards"]
            if c["code"].startswith(PREFIXES) and (not c["code"].startswith("D-PR/") or c["code"] in PREFIXES)]


def refresh_specs():
    if CARDS.exists():
        shutil.rmtree(CARDS)
    CARDS.mkdir(parents=True)
    for _, src in order():
        d = json.loads(src.read_text(encoding="utf-8"))
        for value in d.values():
            if isinstance(value, str) and value.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                dst = CARDS / value
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src.parent / value, dst)
        shutil.copyfile(src, CARDS / src.name)
    print(f"cards/: {len(order())} specs from {PACKAGE.name}")


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    args = sys.argv[1:]
    if args[:1] == ["specs"]:
        refresh_specs()
        args = args[1:]
    version = args[0] if args else "1.0.0"
    by_code = {json.loads(p.read_text(encoding="utf-8"))["code"]: str(p) for p in CARDS.glob("*.json")}
    files = [by_code[code] for code, _ in order()]   # the package's order: a card may copy the row of one before it
    out, info, specs = bm.build("collabs", "Collabs: Mushiking, Quintuplets, Love and Berry", "D-BT11", 23, version, files)
    info["notes"] = [f"{version} (2026-11-13): donor DZ-LBT02.3.0 collabs as shipped (ids 18001-18141, labels 3000-3119, parts "
                     "300-301, crest tokens); needs engine 10.6.145+ (collab_mk / qq / lb); no shop pack"]
    (out / "mod.json").write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n").encode("utf-8"))
    bm.install(out, "collabs")
    print("collabs:", len(specs), "specs, parts", sorted(info.get("name_parts", {})), "tokens",
          [t["card_id"] for t in info.get("tokens", [])])


if __name__ == "__main__":
    main()
