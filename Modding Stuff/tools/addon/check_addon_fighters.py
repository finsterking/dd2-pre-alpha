"""Dry run of the add-on's fighter part with the AUTHOR's own code (their package's source/), in memory only:
their table_updates with their 10 fighter specs + ours (57-62), then our CPU step's recipe / achievement rows on those
tables, and their navigator-picture loader, with the limits raised as addon_install does (pictures to 62, navigator menu to 64).
Nothing is written to the game.

python -E -X utf8 check_addon_fighters.py AUTHOR_PACKAGE_DIR ADDON_DIR [FIGHTER_PACK_DIR]
(FIGHTER_PACK_DIR = a data/addon/fighter_pack folder: its fighters join, and the navigator picture sheet is built with all)
"""
import json
import os
import struct
import sys
import tempfile
from pathlib import Path

package, addon_dir = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
pack_dir = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else None
GAME = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(package / "source"))
import modtool  # noqa: E402  (the author's)
import fanchars  # noqa: E402
import tbb  # noqa: E402
from PIL import Image  # noqa: E402
from lpkg import lcd1_unpack  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import addon_install  # noqa: E402  (its limit raises, as at install time)
addon_install.raise_atlas_limit()
addon_install.raise_nav_menu_limit()
modtool.set_home(tempfile.mkdtemp(prefix="addon_fcheck_"), str(GAME))
arc = modtool.Archive(modtool.APP_DIR)
pristine = modtool.pristine_archive()
theirs = json.loads((package / "data" / "chars" / "chars.json").read_text(encoding="utf-8"))
ours = json.loads((addon_dir / "data" / "addon" / "chars" / "chars_addon.json").read_text(encoding="utf-8"))
pack = json.loads((pack_dir / "chars_pack.json").read_text(encoding="utf-8")) if pack_dir else {"specs": [], "lips": {}}
specs = []
for s in theirs["specs"] + ours["specs"] + pack["specs"]:       # as addon_install.merged_chars: a fighter the author has stays theirs
    if s["id"] not in {x["id"] for x in specs}:
        specs.append(s)
lips = {}
for idx, folder, name in ((theirs, package / "data" / "chars", "chars.bin"), (ours, addon_dir / "data" / "addon" / "chars", "chars_addon.bin"),
                          *([(pack, pack_dir, "chars_pack.bin")] if pack_dir else [])):
    # references keep chars.bin packed (.xz): CHARS_BIN = an unpacked copy of the same version (e.g. the B: install)
    with open(os.environ.get("CHARS_BIN") if name == "chars.bin" and os.environ.get("CHARS_BIN") else folder / name, "rb") as f:
        for n, (at, size) in idx["lips"].items():
            f.seek(at)
            rows = f.read(size)
            lips[int(n)] = [rows[i:i + 80] for i in range(0, size, 80)]
lines = []
out = fanchars.table_updates(arc, pristine, specs, lips, lines)
print("\n".join(l for l in lines if "opponent" in l or "navigator" in l or "sound" in l)[-1800:])
tables = {}
for e, payload in out:
    for path in ("table/achievement/achievement.tbb", "table/common/deck_recipe/deck_recipe_standard.tbb",
                 "table/common/deck_recipe/deck_recipe_vintage.tbb"):
        if arc.by_path(path) is e or (e.h1, e.h2) == (arc.by_path(path).h1, arc.by_path(path).h2):
            tables[path] = tbb.Tbb(lcd1_unpack(bytes(payload)) if bytes(payload[:4]) == b"LCD1" else bytes(payload))
for path in ("table/achievement/achievement.tbb", "table/common/deck_recipe/deck_recipe_standard.tbb",
             "table/common/deck_recipe/deck_recipe_vintage.tbb"):
    if path not in tables:
        tables[path] = modtool.load_table(arc, arc.by_path(path))
cpu = json.loads((addon_dir / "data" / "addon" / "cpu" / "cpu.json").read_text(encoding="utf-8"))
for reg in ("standard", "vintage"):
    t = tables[f"table/common/deck_recipe/deck_recipe_{reg}.tbb"]
    assert len(t.sections) == len(t.sections[0].rows) + 1, f"{reg}: layout"
    have = {struct.unpack_from("<H", r)[0] for r in t.sections[0].rows}
    for r in (x for x in cpu["recipes"] if x["table"] == reg):
        print(f"recipe {r['id']} ({reg}): {'TAKEN' if r['id'] in have else 'free'}")
ach = tables["table/achievement/achievement.tbb"].sections[1].rows
chars = [struct.unpack_from("<2H", r) for r in ach]
print("achievement rows 44-62:", chars[44:63], "total", len(chars))
last = max(s["id"] for s in specs)
bad = [i for i in range(last) if chars[i] != (i + 1, 1)]
print(f"achievement rows 0-{last - 1} = characters 1-{last}:", "ok" if not bad else f"NOT at rows {bad[:10]}")
for a in cpu["achievement"]:
    key = tuple(a["fields"][:2])
    at = None if a.get("append") else next((i for i, c in enumerate(chars) if c == key), None)
    print(f"CPU {a['fields']}: {'replaces row ' + str(at) if at is not None else 'appended'}")
fn = None
icons = json.loads((package / "data" / "icons" / "icons.json").read_text(encoding="utf-8"))
navs = json.loads((addon_dir / "data" / "addon" / "icons" / "navigator_pictures.json").read_text(encoding="utf-8"))
for p in navs:
    im = Image.open(package / "data" / "icons" / p["image"]) if False else Image.open((package / "data" / "icons" / p["image"]).resolve()
                                                                                        if (package / "data" / "icons" / p["image"]).resolve().exists()
                                                                                        else addon_dir / "data" / "addon" / "icons" / Path(p["image"]).name)
    print("picture", p["character"], im.size, "anchor", p["anchor"])
print("engine list:", fanchars.engine_list_text(specs).splitlines()[-4:])
if pack_dir:      # the navigator picture sheet with every picture, as the install builds it (atlas limit raised above)
    import atlas
    pictures = [(p["character"], Image.open((package / "data" / "icons" / p["image"]).resolve()).convert("RGBA"), int(p["anchor"]))
                for p in icons.get("navigator_pictures", [])]
    pictures += [(p["character"], Image.open(addon_dir / "data" / "addon" / "icons" / Path(p["image"]).name).convert("RGBA"),
                  int(p["anchor"])) for p in navs]
    pictures += [(p["character"], Image.open(pack_dir / "icons" / Path(p["image"]).name).convert("RGBA"), int(p["anchor"]))
                 for p in json.loads((pack_dir / "navigator_pictures.json").read_text(encoding="utf-8"))]
    seen = set()                  # as addon_install.merged_icons: a character the author has a picture for keeps theirs
    pictures = [p for p in pictures if not (p[0] in seen or seen.add(p[0]))]
    gtx, tpc = (pristine.read(pristine.by_path(modtool.NAV_ATLAS + ext)) for ext in (".gtx", ".tpc"))
    gtx, tpc = atlas.add_nav_pictures(gtx, tpc, pictures)
    print(f"navigator pictures: {len(pictures)} (characters {min(c for c, _, _ in pictures)}-{max(c for c, _, _ in pictures)}), "
          f"sheet {len(gtx) / 1e3:.0f} KB + {len(tpc) / 1e6:.1f} MB")
