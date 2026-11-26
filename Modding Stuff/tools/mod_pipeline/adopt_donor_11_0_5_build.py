"""Second half of adopt_donor_11_0_5.py: builds what it changed, in this order because the engine's name part table reads the
mods: pr (2025 promos + filter tile), dzbt10 (Plant token), dzbt11, BT12 (name parts moved), engine, then the last mod's
quick_fix installs everything. The game must be closed.

python -E -X utf8 adopt_donor_11_0_5_build.py ENGINE_DIR
"""
import glob
import json
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
WORK = HERE.parents[1]
PY = [sys.executable, "-E", "-X", "utf8"]
sys.path[:0] = [str(WORK / "sets" / "dzbt11" / "_data"), str(HERE.parent / "deck_import")]
import build_mods as bm  # noqa: E402
import decklog_import as dl  # noqa: E402
import make_mod  # noqa: E402

PACKAGE = bm.PACKAGE


def run(*cmd, cwd=HERE):
    print("###", Path(str(cmd[0])).name, *[str(c) for c in cmd[1:3]], flush=True)
    r = subprocess.run([*PY, *map(str, cmd)], cwd=cwd)
    if r.returncode:
        raise SystemExit(f"{cmd[0]} failed: {r.returncode}")


def assets_of(target):
    out = {}
    raw = make_mod.lcd1_unpack((target / "assets.lpkg").read_bytes())
    with open(target / "assets.lpkg.0", "rb") as f:
        for n in range((len(raw) - 16) // 32):
            h1, h2, part, _, off, size = struct.unpack_from("<IIiiQQ", raw, 16 + 32 * n)
            f.seek(off)
            out[(h1, h2)] = f.read(size)
    return out


def dzbt10():
    target = GAME / "mods" / "dzbt10"
    keep = assets_of(target)
    info = json.loads((target / "mod.json").read_text(encoding="utf-8-sig"))
    files = []
    for p in sorted(glob.glob(str(PACKAGE / "data" / "cards" / "*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        if isinstance(d, dict) and d.get("code", "").startswith("DZ-BT10/"):
            files.append(p)
    out, new, specs = bm.build("dzbt10", info["name"], "DZ-BT10", info["priority"], "1.2.0", files)
    have = assets_of(out)
    extra = {k: v for k, v in keep.items() if k not in have}
    if extra:                  # pack art the old package carried
        make_mod.write_assets(out, [(h1, h2, "", v) for (h1, h2), v in {**have, **extra}.items()])
    bm.install(out, "dzbt10")
    print("dzbt10:", len(specs), "specs,", len(extra), "old assets kept")


def pr_tile():
    packs = json.loads((PACKAGE / "data" / "packs" / "packs.json").read_text(encoding="utf-8"))
    p = next(x for x in packs["packs"] if x["code"] == "D-PR-2025")
    art = WORK / "sets" / "pr" / "pack"
    art.mkdir(exist_ok=True)
    logo = art / p["logo"]
    shutil.copyfile(PACKAGE / "data" / "packs" / p["logo"], logo)
    db = dl.CardDB(GAME)
    cards, missing = [], []
    mod_ids = {c["card_number"]: c["card_id"] for c in json.loads((GAME / "mods" / "pr" / "data" / "cards.json").read_text(encoding="utf-8-sig"))}
    for code in p["cards"]:
        c = db.by_code.get(dl.base_number(code)) or db.by_code.get(code)
        if code in mod_ids:                  # just built: the card database reads the installed preset
            cards.append({"card_number": code, "card_id": mod_ids[code], "copies": 4, "rarity_id": 1})   # never sold: the rates are not read
        elif c:
            cards.append({"card_number": code, "card_id": c.id, "copies": 4, "rarity_id": 1})
        else:
            missing.append(code)
    print("D-PR-2025 tile:", len(cards), "cards, missing", missing[:10])
    for k, c in enumerate(cards):        # never sold, the rate file is not loaded; add_pack only needs every rarity group filled
        c["rarity_id"] = (1, 2, 4, 5, 9)[k % 5]
    with tempfile.TemporaryDirectory(prefix="pr_tile_") as assets:
        only = Path(assets) / "cards_of_pack.json"
        only.write_text(json.dumps(cards), encoding="utf-8")
        # a filter tile: no engine shop row, so it is never sold (their CUSTOM works the same way)
        run(HERE / "add_pack.py", "--mod", "pr", "--code", "D-PR-2025", "--sort", p["sort"], "--template", "BT10", "--cards", only,
            "--rates-from", "BT09", "--logo", logo, "--art", logo, "--featured", *p["cards"][:3], "--name-en", p["name"]["en"],
            "--name-jp", p["name"]["jp"], "--desc-en", p["description"]["en"], "--desc-jp", p["description"]["jp"],
            "--assets-out", assets)
    run(HERE / "replace_pack_art.py", "--mod", "pr", "--code", "D-PR-2025", "--logo", logo)


def main():
    engine_dir = sys.argv[1]
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    pr_version = "1.2.0"
    run(WORK / "sets" / "pr" / "_data" / "build_mod.py", pr_version, cwd=WORK / "sets" / "pr" / "_data")
    pr_tile()
    dzbt10()
    run(WORK / "sets" / "dzbt11" / "_data" / "build_mods.py", "dzbt11", cwd=WORK / "sets" / "dzbt11" / "_data")
    run(WORK / "sets" / "bt12" / "_data" / "quick_fix.py", cwd=WORK / "sets" / "bt12" / "_data")
    run(HERE.parent / "make_mod_part_jp.py", PACKAGE, cwd=HERE.parent)
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(HERE / "build_engines.ps1"),
                    "-OutputDirectory", engine_dir], check=True)
    run(HERE / "install_engines.py", engine_dir, "v10.6.42: donor DZ-BT11.0.5 (their 10.6.34-37), our declare + name part table")
    run(WORK / "sets" / "eb07" / "_data" / "quick_fix.py", cwd=WORK / "sets" / "eb07" / "_data")
    run(HERE / "grant_free_cards.py")
    print("ALL DONE")


if __name__ == "__main__":
    main()
