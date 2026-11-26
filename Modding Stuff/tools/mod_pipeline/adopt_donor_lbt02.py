"""Donor package DZ-LBT02.0.0 (2026-11-07, tag dd2fan.49, their engine 10.6.65-68; reference copy references/donor_dzlbt02_0_0,
install.exe never run). Their changes since DZ-BT11.2.4: the DZ-LBT02 "Lyrical Monasterio: Season of Wonders" set (213 cards, pack),
an attack animation for every card (card row +0x58; ability rows unchanged), choice labels renumbered and pinned in their specs
(2000-2247), Vintage One Clan decks / rooms (clanfmt.c), vintage nation flags on the deck list tabs, Miqdard detour removed.
The engine was merged by hand first (notes/donors/donor_lbt02_adopted_20261107.md; ours 10.6.89).

Donor numbers are the standard, ours move around them:
  DZ-BT12 choice labels 2100-2229 -> 3100-3229 (their DZ-BT09/10/11, D-PR, EB07 and DZ-LBT02 labels now pin 2100-2247)
  DZ-BT13/088 Durable Pacifist (mods/pr) id 17201 -> 18701 (17201 = their DZ-LBT02/SR11); save + deck library converted
  name parts 280-284 -> 400-404 (renumber_parts_lbt02.py, already applied to the set sources)
  BT15 engine actions 560-563 -> 900-903 (engine 10.6.89; sets/bt15/_data/hand_encodings.py)
  DZ-LBT02 pack = our tile 72 (their 64 is our EB07)

  specs    sets/dzbt12 labels, sets/pr Durable Pacifist id, attack animations into every spec of ours whose code is in the
           package, sets/dzlbt02 (their specs + art + pack art)
  build    (game closed) dzbt12 + pr rebuilt (pr faces re-patched), BT14 / BT15+TD14 quick_fix, mods/dzlbt02 + pack, card row +0x58
           of every other card mod from the package, save conversion 17201 -> 18701, text icons + vintage flags; then
           install_engines.py ENGINE_DIR and quick_install.py --changed (everything), grant_free_cards.py

python -E -X utf8 adopt_donor_lbt02.py specs
python -E -X utf8 adopt_donor_lbt02.py build ENGINE_DIR
"""
import json
import shutil
import struct
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = HERE.parents[2]
SETS = WORK / "sets"
PY = [sys.executable, "-E", "-X", "utf8"]
PACKAGE = WORK / "references" / "donor_dzlbt02_0_0"
BACKUP = WORK / "output" / "backups" / "before_donor_lbt02_20261107"
LABEL_SHIFT = 1000
PACIFIST_OLD, PACIFIST_NEW = 17201, 18701
LBT02 = SETS / "dzlbt02"
CARD_ROW = 172
FACES = [("pr", WORK / "output" / "faces" / "vcc_promos" / "faces_install.json")]
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "donor_modtool"), str(SETS / "dzbt11" / "_data")]


def package():
    """code -> (spec path, spec) of every card in the package"""
    d = json.loads((PACKAGE / "data" / "package.json").read_text(encoding="utf-8"))
    out = {}
    for c in d["cards"]:
        p = PACKAGE / "data" / c["spec"]
        out[c["code"]] = (p, json.loads(p.read_text(encoding="utf-8")))
    return out, [c["code"] for c in d["cards"]]


def run(*cmd, cwd=HERE):
    subprocess.run([*PY, *map(str, cmd)], cwd=cwd, check=True)


# ---- specs -------------------------------------------------------------------------------------------------------------
def labels_12():
    n = 0
    for p in (SETS / "dzbt12" / "cards").rglob("*.json"):
        d = json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(d, dict) or not d.get("choices"):
            continue
        for c in d["choices"]:
            if c.get("label_ids"):
                if min(c["label_ids"]) >= 3000:
                    raise SystemExit("dzbt12 labels already moved")
                c["label_ids"] = [i + LABEL_SHIFT for i in c["label_ids"]]
                n += 1
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("dzbt12:", n, "choices moved +", LABEL_SHIFT)


def pacifist():
    spec = SETS / "pr" / "cards" / "DZ-BT13_088_durable_pacifist.json"
    d = json.loads(spec.read_text(encoding="utf-8"))
    if d["id"] == PACIFIST_OLD:
        d["id"] = PACIFIST_NEW
        spec.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    b = SETS / "pr" / "_data" / "build_mod.py"
    raw = b.read_bytes().decode("utf-8")
    raw = raw.replace('"id": 17201,', '"id": 18701,').replace(
        "Ids of added cards: 17201+ (free, after dzbt11).",
        "Ids of added cards: 18701+ (17201 until DZ-LBT02.0.0 took it for DZ-LBT02/SR11, 2026-11-07).")
    b.write_bytes(raw.encode("utf-8"))
    print("pr: Durable Pacifist", PACIFIST_NEW)


def attacks():
    """stats.attack of the package into our specs of the same code (our sets keep everything else)."""
    pkg, _ = package()
    changed = {}
    for p in SETS.rglob("*.json"):
        if "cards" not in p.parts or "_data" in p.parts:
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except (ValueError, UnicodeDecodeError):
            continue
        if not isinstance(d, dict) or d.get("code") not in pkg or not isinstance(d.get("stats"), dict):
            continue
        a = pkg[d["code"]][1].get("stats", {}).get("attack")
        if a is None or d["stats"].get("attack") == a:
            continue
        d["stats"]["attack"] = a
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        set_name = p.relative_to(SETS).parts[0]
        changed[set_name] = changed.get(set_name, 0) + 1
    print("attack animations into our specs:", changed)


def dzlbt02_specs():
    pkg, order = package()
    cards = LBT02 / "cards"
    (cards / "art").mkdir(parents=True, exist_ok=True)
    (LBT02 / "pack").mkdir(parents=True, exist_ok=True)
    n = 0
    for code in order:
        if not code.startswith("DZ-LBT02/"):
            continue
        src, d = pkg[code]
        for value in d.values():
            if isinstance(value, str) and value.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                dst = cards / value
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src.parent / value, dst)
        shutil.copyfile(src, cards / src.name)
        n += 1
    for f in ("dz_lbt02_logo.png", "dz_lbt02_pack.png"):
        shutil.copyfile(PACKAGE / "data" / "packs" / f, LBT02 / "pack" / f)
    print("sets/dzlbt02:", n, "specs")


def specs():
    labels_12()
    pacifist()
    attacks()
    dzlbt02_specs()


# ---- build ---------------------------------------------------------------------------------------------------------------
def build_dzbt12():
    import build_mods as bm  # noqa: E402 (sets/dzbt11/_data)
    import make_mod  # noqa: E402
    from match_donor_numbers import assets_of  # noqa: E402
    target = GAME / "mods" / "dzbt12"
    old = json.loads((target / "mod.json").read_text(encoding="utf-8-sig"))
    codes = {c["card_number"] for c in json.loads((target / "data" / "cards.json").read_text(encoding="utf-8-sig"))}
    files = [str(p) for p in sorted((SETS / "dzbt12" / "cards").rglob("*.json"))
             if isinstance(d := json.loads(p.read_text(encoding="utf-8")), dict) and d.get("code") in codes]
    if len(files) != len(codes):
        raise SystemExit(f"dzbt12: {len(files)} specs for {len(codes)} cards")
    keep = assets_of(target)
    major, minor, _ = (int(x) for x in old["version"].split("."))
    version = f"{major}.{minor + 1}.0"
    out, info, _ = bm.build("dzbt12", old["name"], "DZ-BT12", old["priority"], version, files)
    for key in ("name_parts", "decklog_aliases", "tokens", "pack"):
        if key in old:
            info[key] = old[key]
    notes = old.get("notes", [])
    info["notes"] = (notes if isinstance(notes, list) else [notes]) + [
        f"{version} (2026-11-07): choice labels 2100-2229 -> 3100-3229 (donor DZ-LBT02.0.0 pins 2100-2247)"]
    (out / "mod.json").write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n").encode("utf-8"))
    have = assets_of(out)
    extra = {k: v for k, v in keep.items() if k not in have}
    make_mod.write_assets(out, [(a, b, "", v) for (a, b), v in {**have, **extra}.items()])
    bm.install(out, "dzbt12")
    print("dzbt12", version, "built,", len(extra), "old assets kept")


def build_pr():
    sys.path[:0] = [str(SETS / "pr" / "_data")]
    import build_mod as pr  # noqa: E402 (sets/pr/_data; its specs() would copy the package's promos over our fixes)
    info = json.loads((GAME / "mods" / "pr" / "mod.json").read_text(encoding="utf-8-sig"))
    _, order_list = package()
    order = {c: i for i, c in enumerate(order_list)}
    files = sorted((str(p) for p in pr.CARDS.glob("*.json")),
                   key=lambda f: (order.get(json.load(open(f, encoding="utf-8")).get("code"), 1 << 30), f))
    major, minor, patch = (int(x) for x in info["version"].split("."))
    out, _, got = pr.bm.build("pr", info["name"], "D-PR", info["priority"], f"{major}.{minor}.{patch + 1}", files)
    pr.bm.install(out, "pr")
    for mod, faces in FACES:
        run(WORK / "tools" / "vcc" / "patch_mod_faces.py", mod, faces, cwd=WORK / "tools" / "vcc")
    print("pr:", len(got), "cards")


def build_dzlbt02():
    run(LBT02 / "_data" / "build_mod.py", cwd=LBT02 / "_data")


def patch_attacks():
    """Card row +0x58 (attack animation) of every card mod from the package (the only byte their new specs change in the
    mods we do not rebuild here); mod.json card-rows hash refreshed, version + 0.0.1 with a note."""
    import hashlib
    import modtool  # noqa: E402
    pkg, _ = package()
    for mod_json in sorted((GAME / "mods").glob("*/mod.json")):
        mod = mod_json.parent
        cards_json = mod / "data" / "cards.json"
        rows_path = mod / "compiled" / "card_rows.bin"
        if not cards_json.exists() or not rows_path.exists():
            continue
        cards = json.loads(cards_json.read_text(encoding="utf-8-sig"))
        data = bytearray(rows_path.read_bytes())
        by_id = {struct.unpack_from("<I", data, k)[0]: k for k in range(0, len(data), CARD_ROW)}
        n = 0
        for c in cards:
            spec = pkg.get(c["card_number"])
            if not spec or spec[1].get("id") != c["card_id"] or "attack" not in spec[1].get("stats", {}):
                continue
            k = by_id.get(c["card_id"])
            if k is None:
                continue
            value = modtool.attack_type(spec[1]["stats"]["attack"])
            if struct.unpack_from("<I", data, k + 0x58)[0] != value:
                struct.pack_into("<I", data, k + 0x58, value)
                n += 1
        if not n:
            continue
        rows_path.write_bytes(data)
        info = json.loads(mod_json.read_text(encoding="utf-8-sig"))
        info["precompiled_card_rows"]["sha256"] = hashlib.sha256(data).hexdigest()
        major, minor, patch = (int(x) for x in info["version"].split("."))
        info["version"] = f"{major}.{minor}.{patch + 1}"
        notes = info.get("notes", [])
        info["notes"] = (notes if isinstance(notes, list) else [notes]) + [
            f"{info['version']} (2026-11-07): attack animations of {n} cards as donor DZ-LBT02.0.0 (card row +0x58)"]
        mod_json.write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n").encode("utf-8"))
        print(f"{mod.name} {info['version']}: {n} attack animations")


def convert_save():
    import match_donor_numbers as m  # noqa: E402
    m.BACKUP = BACKUP / f"save_{time.strftime('%Y%m%d_%H%M%S')}"
    m.BACKUP.mkdir(parents=True)
    m.convert_save({PACIFIST_OLD: PACIFIST_NEW})


def build(engine_dir, start="dzbt12"):
    """Steps in order; `start` resumes at a step (2026-11-07: the first run stopped in bt14 because the DZ-LBT02 rate file
    did not exist yet when the set's quick_fix ran make_shared_assets, so dzlbt02 now comes before the quick_fixes)."""
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    steps = [
        ("dzbt12", build_dzbt12),
        ("pr", build_pr),
        ("dzlbt02", build_dzlbt02),
        ("bt14", lambda: run(SETS / "bt14" / "_data" / "quick_fix.py", cwd=SETS / "bt14" / "_data")),
        ("bt15", lambda: run(SETS / "bt15" / "_data" / "quick_fix.py", cwd=SETS / "bt15" / "_data")),
        ("check", lambda: run(HERE / "renumber_parts_lbt02.py", "--check")),
        ("attacks", patch_attacks),
        ("save", convert_save),
        ("icons", lambda: run(HERE / "build_text_icons.py")),
        ("assets", lambda: run(HERE / "make_shared_assets.py")),
        ("engine", lambda: run(HERE / "install_engines.py", engine_dir,
                               "v10.6.89: donor DZ-LBT02.0.0 (their 10.6.65-68), our actions 900-903")),
        ("install", lambda: run(HERE / "quick_install.py", "--changed", "shared", "dzbt09", "dzbt10", "dzbt11", "dzbt12", "dzlbt02",
                                "customs", "pr", "vintage_bt10", "vintage_td10_td11", "vintage_bt11", "vintage_bt12",
                                "vintage_eb07_eb08_td12", "vintage_bt13", "vintage_bt14", "vintage_bt15", "vintage_eb06_eb09",
                                "fighters", "dd2_rp_fighters", "updated_fighters")),
        ("grant", lambda: run(HERE / "grant_free_cards.py")),
    ]
    names = [n for n, _ in steps]
    for name, fn in steps[names.index(start):]:
        print(f"== step {name}", flush=True)
        fn()
    print("ALL DONE")


if __name__ == "__main__":
    if sys.argv[1:2] == ["specs"]:
        specs()
    elif sys.argv[1:2] == ["build"] and len(sys.argv) in (3, 4):
        build(*sys.argv[2:])
    elif len(sys.argv) == 2 and sys.argv[1] in globals():
        globals()[sys.argv[1]]()
    else:
        sys.exit(__doc__)
