"""Donor DZ-BT12.0.0, step 2 (after adopt_donor_bt12_0_0.py merged the engine as our 10.6.161): mods/dzbt12 becomes the
author's DZ-BT12 "Chasm of Lost Souls" as shipped (233 cards: ids 18201-18341 + printings 18400-18573, labels 2200-2419,
name parts 285-292). Ours (222 cards, ids 30101-30610, sets/dzbt12) is retired; the old mod is moved to
output/backups/before_donor_bt12_0_0_20261114/dzbt12. Our base numbers were already the EN ones, so a card code means the
same card in both (decks / AI tables are converted by code: convert_dzbt12_ids.py).

Kept from ours: D-PR/1002 Festival Cannon Dragon, Dinofest (30401, not in their set), shop tile 61 (theirs is row 69 = our EB06), priority, the old name parts 204-213 (BT16 and others read
Brawler 204 / Big Bang Knuckle 205 from this mod), Decklog alias D-PR/1386 (their Re08 is a real card now: alias dropped).
Not installed, presets not built. The game must be closed.

python -E -X utf8 adopt_donor_bt12_0_0_build.py [specs] [mod]
"""
import json
import re
import shutil
import struct
import tempfile
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = HERE.parents[2]
SETS = WORK / "sets"
PY = [sys.executable, "-E", "-X", "utf8"]
PACKAGE = WORK / "references" / "donor_dzbt12_0_0"
SET = SETS / "dz_bt12"
BACKUP = WORK / "output" / "backups" / "before_donor_bt12_0_0_20261114" / "dzbt12"
VERSION = "2.0.0"
# ours, not in the author's set: kept at its id 30401 so nobody's copies are lost
OLD_PROMO = SETS / "dzbt12" / "cards" / "promo" / "D-PR_1002_festival_cannon_dragon_dinofest.json"
sys.path[:0] = [str(SETS / "dzbt11" / "_data"), str(HERE), str(HERE.parent / "donor_modtool")]


def order():
    d = json.loads((PACKAGE / "data" / "package.json").read_text(encoding="utf-8"))
    return [c for c in d["cards"] if c["code"].startswith("DZ-BT12/")]


def specs():
    """sets/dz_bt12/cards = the package's specs + art as shipped, pack/ = their pack pictures"""
    cards = SET / "cards"
    (SET / "pack").mkdir(parents=True, exist_ok=True)
    for c in order():
        src = PACKAGE / "data" / c["spec"]
        d = json.loads(src.read_text(encoding="utf-8"))
        for value in d.values():
            if isinstance(value, str) and value.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                dst = cards / value
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src.parent / value, dst)
        shutil.copyfile(src, cards / src.name)
    for f in ("dz_bt12_logo.png", "dz_bt12_pack.png"):
        shutil.copyfile(PACKAGE / "data" / "packs" / f, SET / "pack" / f)
    print("sets/dz_bt12:", len(order()), "specs")


def helpers():
    """Other fan cards (other mods hold them) whose rows DZ-BT12 specs copy, e.g. 016 Fredure #2 = DZ-BT11/107#0, and the
    cards those copy in turn: built first as helpers (the author's installer has them built by then), in package order."""
    cards = json.loads((PACKAGE / "data" / "package.json").read_text(encoding="utf-8"))["cards"]
    spec = {c["code"]: PACKAGE / "data" / c["spec"] for c in cards}
    refs = lambda p: set(re.findall(r'"(?:base": ")?([A-Z][A-Za-z0-9-]*/[A-Za-z0-9]+)(?:#\d+|")', p.read_text(encoding="utf-8")))  # noqa: E731
    need, todo = set(), [spec[c["code"]] for c in order()]
    while todo:
        for code in refs(todo.pop()):
            if code in spec and not code.startswith("DZ-BT12/") and code not in need:
                need.add(code)
                todo.append(spec[code])
    print("helpers:", sorted(need))
    return [str(spec[c["code"]]) for c in cards if c["code"] in need]


def mine(cid):
    """our old DZ-BT12 ids, and this build's own (a rebuild keeps a card's existing labels: start clean)"""
    return 30101 <= cid <= 30610 or 18200 <= cid <= 18599


def strip_old_shared():
    """Rows of this mod's cards (see mine) out of the shared tables, then Our old DZ-BT12 cards' choice rows (30101-30610, labels 3300-3343) out of the shared choice table: their labels are
    free for the author's cards, and no row stays behind for a card that is gone."""
    import tbb  # noqa: E402
    p = GAME / "mods" / "shared" / "resources" / "table" / "fight" / "fight_ability_select.tbb"
    t = tbb.Tbb(p.read_bytes())
    rows = t.sections[0].rows
    keep = [r for r in rows if not mine(struct.unpack_from("<I", r, 0)[0])]
    if len(keep) != len(rows):
        if not (BACKUP.parent / "fight_ability_select.tbb").exists():
            (BACKUP.parent / "fight_ability_select.tbb").write_bytes(p.read_bytes())
        t.sections[0].rows = keep
        p.write_bytes(t.build())
    print("shared choice rows of old DZ-BT12 cards removed:", len(rows) - len(keep))
    # dlc.tbb (1, card id, copies) rows: merge_shared replaces only the rows of the ids it is given
    p = GAME / "mods" / "shared" / "resources" / "table" / "common" / "dlc" / "dlc.tbb"
    t = tbb.Tbb(p.read_bytes())
    rows = t.sections[0].rows
    keep = [r for r in rows if not mine(struct.unpack_from("<I", r, 4)[0])]
    if len(keep) != len(rows):
        if not (BACKUP.parent / "dlc.tbb").exists():
            (BACKUP.parent / "dlc.tbb").write_bytes(p.read_bytes())
        t.sections[0].rows = keep
        p.write_bytes(t.build())
    print("shared dlc rows of old DZ-BT12 cards removed:", len(rows) - len(keep))


def mod():
    import build_mods as bm  # noqa: E402 (sets/dzbt11/_data)
    target = GAME / "mods" / "dzbt12"
    old = json.loads(((BACKUP if BACKUP.exists() else target) / "mod.json").read_text(encoding="utf-8-sig"))
    assert old["card_id_range"][0] == 30101, "not our old 30101+ build"
    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    strip_old_shared()
    files = [str(SET / "cards" / Path(c["spec"]).name) for c in order()]     # the package's order
    files.append(str(OLD_PROMO))
    out, info, built = bm.build("dzbt12", old["name"], "DZ-BT12", old["priority"], VERSION, files, helpers())
    assert len(built) == 234, len(built)
    info["name_parts"] = dict(sorted({**old["name_parts"], **info.get("name_parts", {})}.items(), key=lambda kv: int(kv[0])))
    info["decklog_aliases"] = {k: v for k, v in old.get("decklog_aliases", {}).items() if not k.startswith("DZ-BT12/")}
    assert [t["card_id"] for t in info.get("tokens", [])] == [18341], info.get("tokens")
    notes = old.get("notes", [])
    info["notes"] = (notes if isinstance(notes, list) else [notes]) + [
        f"{VERSION} (2026-11-14): the author's DZ-BT12 from donor DZ-BT12.0.0 as shipped (233 cards, ids 18201-18573, labels "
        "2200-2419, parts 285-292, all exact, needs engine 10.6.161+); ours (30101-30610) retired. Pack tile 61 (ours; their 69 is "
        "our EB06). Old parts 204-213 still declared for the mods that read them. Our D-PR/1002 Dinofest (30401) kept."]
    (out / "mod.json").write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n").encode("utf-8"))
    if not BACKUP.exists():
        shutil.copytree(target, BACKUP)
    shutil.rmtree(target)                     # a clean folder: no old assets / shared_updates / faces of 30101+ cards
    bm.install(out, "dzbt12")
    p = next(x for x in json.loads((PACKAGE / "data" / "packs" / "packs.json").read_text(encoding="utf-8"))["packs"]
             if x["code"] == "DZ-BT12")
    with tempfile.TemporaryDirectory(prefix="dzbt12_pack_") as assets:     # pack list + rates: DZ-BT12 cards only (not Dinofest)
        listed = Path(assets) / "cards.json"
        listed.write_text(json.dumps([c for c in json.loads((target / "data" / "cards.json").read_text(encoding="utf-8-sig"))
                                      if c["card_number"].startswith("DZ-BT12/")]), encoding="utf-8")
        subprocess.run([*PY, str(HERE / "add_pack.py"), "--mod", "dzbt12", "--code", "DZ-BT12", "--sort", str(p["sort"]),
                        "--cards", str(listed),
                        "--logo", str(SET / "pack" / "dz_bt12_logo.png"), "--art", str(SET / "pack" / "dz_bt12_pack.png"),
                        "--featured", *p["shop"]["featured"], "--rates-from", p["shop"]["rates_from"],
                        "--name-en", p["name"]["en"], "--name-jp", p["name"]["jp"], "--desc-en", p["description"]["en"],
                        "--desc-jp", p["description"]["jp"], "--assets-out", assets], cwd=HERE, check=True)
    subprocess.run([*PY, str(HERE / "replace_pack_art.py"), "--mod", "dzbt12", "--code", "DZ-BT12", "--logo",
                    str(SET / "pack" / "dz_bt12_logo.png"), "--art", str(SET / "pack" / "dz_bt12_pack.png"),
                    "--rates-from", p["shop"]["rates_from"]], cwd=HERE, check=True)
    print("dzbt12", VERSION, "built:", len(built), "cards, parts", sorted(info["name_parts"]), "tokens",
          [t["card_id"] for t in info["tokens"]])


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    what = sys.argv[1:] or ["specs", "mod"]
    if "specs" in what:
        specs()
    if "mod" in what:
        mod()


if __name__ == "__main__":
    main()
