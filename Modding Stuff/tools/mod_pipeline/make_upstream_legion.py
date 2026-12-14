"""PR: the rest of vintage Legion into the author's repo (worktree authors_repo/wt-legion, branch vintage-legion-rest off his
origin/main = DZ-BT13.3.2, engine 10.6.307). User 2026-12-05: "we need the pr for the rest of legion all the engine work code card
faces from our fixed files for english and jap"; engine scope "All our add-on engine". Nothing is pushed here.

Sets: EB11 (9501-9582), EB12 (9701-9782), BT17 ver.E + TD17 (12661-12876), PR Card Pack Vintage Vol.4 (pr04 + the
vintage_pr promos their packs list). Cards = the testers add-on's converted specs (ADDON = .../data/addon of a testers build: name
part / race / badge moves and the Legion heart rows already applied), faces = our fixed PNG scans (sets/<set>/cards, EN + JP).
His cards: only the Legion heart row is added to his Legion leaders (TD14 / BT16 / TD16 / FC02) the add-on replaces.
Engine = tools/addon/make_addon_engine.py (tester profile) output on his 10.6.307 (ENGINE_SRC), shop rows trimmed to his + ours.

python -E -X utf8 make_upstream_legion.py ADDON ENGINE_SRC      (the worktree must be clean)
"""
import json
import os
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = WORK.parent
UP = WORK / "authors_repo" / "wt-legion"
PRISTINE = GAME / "app"
V = "10.6.309"   # 10.6.308 = PR 22 (sleeves picks fix)
ADDON = Path(sys.argv[1])
ENGINE_SRC = Path(sys.argv[2])
OUR_PACKS = ["EB11", "EB12", "BT17", "VINTAGE-PR04"]   # Vol.5 out: user 2026-12-05 "they dont have strides yet"
OUR_DECKS = ["TD17"]
# add-on set label -> (his card folder stem, pack code whose list holds the promos)
SET_FOLDER = {"EB11": "eb11", "EB12": "eb12", "BT17 + TD17": "bt17", "VINTAGE-PR04": "pr04_vintage"}
SOURCE = "fan contribution {set} (Tristen with Claude, tester add-on {ver} on DZ-BT13.3.2, 2026-12-05)"
os.environ.setdefault("VGDD2_ADDON_PROFILE", "tester")
sys.path.insert(0, str(UP))
import abilities  # noqa: E402  (his)
import modtool  # noqa: E402  (his, from the worktree)
sys.path.insert(0, str(WORK / "tools" / "addon"))
import make_tester_addon as ta  # noqa: E402
assert Path(modtool.__file__).resolve().parent == UP.resolve(), modtool.__file__
GIT = r"C:\Program Files\Git\cmd\git.exe"
from PIL import Image  # noqa: E402
JP_SCANS = json.loads((HERE / "legion_bt17_jp_scans.json").read_text(encoding="utf-8"))


def git(*args):
    return subprocess.run([GIT, "-C", str(UP), *args], capture_output=True, text=True, check=True).stdout.strip()


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8-sig"))


def write_json(path, data, indent=2):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as out:
        json.dump(data, out, ensure_ascii=False, indent=indent)
        out.write("\n")


def his_cards():
    out = {}
    for f in (UP / "cards").glob("**/*.json"):
        try:
            d = load(f)
        except ValueError:
            continue
        if isinstance(d, dict) and "code" in d:
            out[d["code"]] = (d, f)
    return out


def his_parts(his):
    out = {}
    for d, _ in his.values():
        for k, v in (d.get("name_parts") or {}).items():
            out.setdefault(k, v.get("en") if isinstance(v, dict) else v)
    return out


def our_specs():
    """code -> (spec, path) from every sets folder the add-on's selected sets come from"""
    out = {}
    for label, folders, mod, *_ in ta.SETS:
        for folder in folders:
            for p in (WORK / "sets" / folder).glob("cards/*/*.json"):
                s = load(p)
                if isinstance(s, dict) and "code" in s:
                    out.setdefault(s["code"], (s, p, mod))
    return out


def selection(addon, his):
    packs = {p["code"]: p for p in addon["packs"]}
    listed = {}
    for code in ("VINTAGE-PR04",):
        for c in packs[code]["cards"]:
            if not c.endswith("/"):
                listed.setdefault(c, code)
    sel = []
    for e in addon["cards"]:
        pre = e["code"].split("/")[0]
        if pre in ("EB11", "EB12", "BT17", "TD17"):
            sel.append((e, SET_FOLDER["EB11" if pre == "EB11" else "EB12" if pre == "EB12" else "BT17 + TD17"]))
        elif e["code"] in listed:
            sel.append((e, SET_FOLDER[listed[e["code"]]]))
    missing = [c for c in listed if c not in his and c not in {e["code"] for e, _ in sel}]
    if missing:
        raise SystemExit(f"pack-listed codes in neither his tree nor the add-on: {missing}")
    clash = [e["code"] for e, _ in sel if e["code"] in his or e["id"] in {d.get("id") for d, _ in his.values()}]
    if clash:
        raise SystemExit(f"already in his tree (code or id): {clash}")
    return sel


def sub_folder(code, stem):
    num = code.split("/", 1)[1]
    if stem in ("eb11", "eb12", "bt17"):
        if code.startswith("TD17/"):
            return "td17"
        return stem + ("_sp" if num[:1] in "SL" else "")
    return stem


def cards(addon, his, ours):
    parts_his = his_parts(his)
    rows, super_used, new_parts, files = [], {}, {}, []
    supers = load(ADDON / "super_rows.json")
    first_seen = set()
    for e, stem in selection(addon, his):
        conv = load(ADDON / e["spec"].split("addon/", 1)[1])
        if e["code"] not in ours:
            raise SystemExit(f"{e['code']}: no spec in sets/ (faces)")
        spec, path, mod = ours[e["code"]]
        if spec["id"] != e["id"]:
            raise SystemExit(f"{e['code']}: add-on id {e['id']} != sets id {spec['id']}")
        sub = sub_folder(e["code"], stem)
        art_set = sub.replace("_sp", "")
        printed = UP / "art" / art_set / "printed"
        printed.mkdir(parents=True, exist_ok=True)
        for key in ("art", "art_jp"):
            if not spec.get(key):
                raise SystemExit(f"{e['code']}: no {key} in our spec")
            src = (path.parent / spec[key]).resolve()
            if key == "art_jp" and spec["art_jp"] == spec["art"] and e["code"] in JP_SCANS:
                # user 2026-12-05 "Yes, add JP scans": BT17 cards whose spec reuses the EN face get the JP print (350x510 like
                # every face, so the fixed illust_crop holds); matched by legion_bt17_jp_match.py (art diff <= 15.6, unrelated >= 45)
                jp = printed / src.name.replace("_en.png", "_jp.png")
                Image.open(JP_SCANS[e["code"]]).convert("RGB").save(jp)
                assert Image.open(jp).size in ((350, 510), (350, 511)), jp   # 511 = as our EN faces
                conv[key] = Path("../../art", art_set, "printed", jp.name).as_posix()
                continue
            shutil.copyfile(src, printed / src.name)
            conv[key] = Path("../../art", art_set, "printed", src.name).as_posix()
        # name parts: his win when equal, a clash stops; ours declared once (first card that carries them)
        for k, v in list((conv.get("name_parts") or {}).items()):
            en = v.get("en") if isinstance(v, dict) else v
            if k in parts_his:
                if parts_his[k] != en:
                    raise SystemExit(f"name part {k}: his {parts_his[k]!r}, ours {en!r} ({e['code']})")
                del conv["name_parts"][k]
            elif k in first_seen:
                del conv["name_parts"][k]
            else:
                first_seen.add(k)
                new_parts[k] = en
        if conv.get("name_parts") == {}:
            del conv["name_parts"]
        for key in sorted(set(re.findall(r"super:(\d+#\d+)", json.dumps(conv)))):
            if key not in supers:
                raise SystemExit(f"{e['code']}: super:{key} not in the add-on's super_rows.json")
            super_used[key] = supers[key]
        ta.add_legion_heart_row(conv)   # every Legion leader (the testers build limits it to some sets; our built mods have it)
        conv["_source"] = SOURCE.format(set=e["set"], ver=addon["version"])
        out = UP / "cards" / sub / path.name
        if out.exists():
            raise SystemExit(f"{out} exists")
        write_json(out, conv)
        files.append(out)
        rows.append((e["code"], e["id"], conv, mod))
    write_json(UP / "cards" / "super_rows.json", dict(sorted(super_used.items())), indent=1)
    order = ["eb11", "eb11_sp", "eb12", "eb12_sp", "bt17", "bt17_sp", "td17", "pr04_vintage"]
    return rows, new_parts, [f for f in order if f in {x.parent.name for x in files}]


def heart_rows(addon, his):
    """his Legion leaders the add-on replaces: his own spec + the heart row only (anything else the add-on changes is reported)"""
    done, other = [], []
    for r in addon.get("replace") or []:
        code = r["code"]
        if code not in his:
            other.append(f"{code}: not in his tree")
            continue
        d, f = his[code]
        new = json.loads(json.dumps(d))
        if not ta.add_legion_heart_row(new):
            other.append(f"{code}: no heart row to add (add-on changes something else)")
            continue
        rep = load(ADDON / r["spec"].split("addon/", 1)[1])
        if json.dumps(rep.get("abilities"), sort_keys=True) != json.dumps(new.get("abilities"), sort_keys=True):
            other.append(f"{code}: add-on abilities differ beyond the heart row (his spec + heart row written)")
        raw = f.read_text(encoding="utf-8")
        write_json(f, new, indent=1 if "\n \"" in raw[:200] else 2)
        done.append(code)
    return done, other


def packs(addon):
    path = UP / "packs" / "packs.json"
    raw = path.read_text(encoding="utf-8")
    data = json.loads(raw)
    if any(p["code"] in OUR_PACKS for p in data["packs"]) or any(d["code"] in OUR_DECKS for d in data["decks"]):
        raise SystemExit("packs.json already has our packs (dirty branch?)")
    at = next(k for k, p in enumerate(data["packs"]) if "shop" not in p)     # before CUSTOM (filter-only tile)
    ap = {p["code"]: p for p in addon["packs"]}
    new = []
    for code in OUR_PACKS:
        p = json.loads(json.dumps(ap[code]))
        for key, holder in (("logo", p), ("art", p["shop"])):
            stem = Path(holder[key]).stem
            png = next((WORK / "sets").glob(f"*/pack/{stem}.png"), None)
            if not png:
                raise SystemExit(f"{code}: no sets/*/pack/{stem}.png")
            shutil.copyfile(png, UP / "packs" / png.name)
            holder[key] = png.name
        p["shop"]["_about"] = (f"vintage pack, fan contribution by Tristen: engine g_extra_shop row (engine v{V}), listed before "
                               "CUSTOM; rates copied per rarity group from " + p["shop"]["rates_from"])
        new.append(p)
    data["packs"][at:at] = new
    ad = {d["code"]: d for d in addon["decks"]}
    for code in OUR_DECKS:
        d = json.loads(json.dumps(ad[code]))
        d.pop("set", None)
        stem = Path(d["art"]).stem
        png = next((WORK / "sets").glob(f"*/pack/{stem}.png"))
        shutil.copyfile(png, UP / "packs" / png.name)
        d["art"] = png.name
        d["_about"] = f"vintage trial deck (500 VP), fan contribution by Tristen: deck index {d['index']}, recipe {d['recipe']}"
        data["decks"].append(d)
    write_json(path, data, indent=1 if "\n \"" in raw[:200] else 2)
    return [p["code"] for p in data["packs"][at - 8:]]


def patch_modtool():
    """'super:<id>#n' ability refs (rows of the DD2 Super mod our sets reuse) from cards/super_rows.json, as our add-on installer"""
    p = UP / "modtool.py"
    c = p.read_bytes().decode("utf-8")
    old = "def find_ability(arc, ref, rows_by_id=None):\n    \"\"\"'D-PR/084#0' -> (card id, row), wherever the card's rows are stored.\"\"\"\n"
    if c.count(old) != 1:
        raise SystemExit("modtool.py: find_ability anchor moved")
    c = c.replace(old, old +
                  "    if ref.startswith('super:'):   # vintage Legion PR (Tristen): prebuilt rows, cards/super_rows.json {\"id#n\": hex}\n"
                  "        rows = json.load(open(os.path.join(HERE, 'cards', 'super_rows.json'), encoding='utf-8'))\n"
                  "        if ref[6:] not in rows:\n"
                  "            sys.exit(f'no row {ref!r} in cards/super_rows.json')\n"
                  "        return int(ref[6:].partition('#')[0]), bytearray(bytes.fromhex(rows[ref[6:]]))\n")
    if not re.search(r"^HERE = ", c, re.M):
        raise SystemExit("modtool.py has no HERE")
    p.write_bytes(c.encode("utf-8"))


def patch_package(folders, codes):
    p = UP / "package" / "make_package.py"
    c = p.read_bytes().decode("utf-8")

    def sub(old, new):
        nonlocal c
        if c.count(old) != 1:
            raise SystemExit(f"make_package.py: anchor found {c.count(old)}x: {old[:70]!r}")
        c = c.replace(old, new)
    prefixes = sorted({x.split("/")[0] + "/" for x in codes} - {"PR/"})
    sub("              'cards/td14', 'cards/bt16', 'cards/bt16_sp', 'cards/td16',\n",
        "              'cards/td14', 'cards/bt16', 'cards/bt16_sp', 'cards/td16',\n"
        "              # vintage EB11 / EB12 / BT17 ver.E + TD17 / PR Card Pack Vintage Vol.4 (the rest of Legion; ids 9501-9782,\n"
        f"              # 12661-12876, 27101-27135 + vintage promos; engine v{V} = the tester add-on engine): fan contribution (Tristen); last\n"
        "              " + ", ".join(f"'cards/{f}'" for f in folders) + ",\n")
    sub("'PR/', 'TD14/', 'BT16/', 'TD16/')", "'PR/', 'TD14/', 'BT16/', 'TD16/', " + ", ".join(f"'{x}'" for x in prefixes) + ")")
    sub("'EB09, EB10, FC02, PR, TD08, TD09, TD10, TD11, TD12, TD13, MT01, TD14, BT16, TD16')",
        "'EB09, EB10, FC02, PR, TD08, TD09, TD10, TD11, TD12, TD13, MT01, TD14, BT16, TD16, EB11, EB12, BT17, TD17')")
    sub("in_pkg('BT11, BT12, BT13, BT14, BT15, EB06, EB07, EB08, EB09, EB10, FC02, TD10, TD11, TD12, TD13, MT01, TD14, BT16, TD16')",
        "in_pkg('BT11, BT12, BT13, BT14, BT15, EB06, EB07, EB08, EB09, EB10, FC02, TD10, TD11, TD12, TD13, MT01, TD14, BT16, TD16, "
        "EB11, EB12, BT17, TD17')")
    sub("        elif s == 'PR' and all(c.startswith('PR/0') for c in cs):\n"
        "            summary.append(f'  - Vintage promos sold in the FC02 pack (by Finster): {len(cs)} Legion Campaign, Lock Break,'\n"
        "                           ' Legion pair and Limit Break 4 promo cards (PR/0080EN to PR/0219EN)')\n",
        "        elif s == 'EB11':\n"
        "            summary.append(f'  - EB11 \"Requiem at Dusk\" (vintage extra booster, by Finster): {len(cs)} cards (shop pack \"EB11\")')\n"
        "        elif s == 'EB12':\n"
        "            summary.append(f'  - EB12 \"Waltz of the Goddess\" (vintage extra booster, by Finster): {len(cs)} cards (shop pack \"EB12\")')\n"
        "        elif s == 'BT17':\n"
        "            summary.append(f'  - BT17 \"Blazing Perdition ver.E\" (vintage, by Finster): {len(cs)} cards with SPs (shop pack \"BT17\")')\n"
        "        elif s == 'TD17':\n"
        "            summary.append(f'  - TD17 \"Will of the Locked Dragon\" (vintage trial deck, by Finster): {len(cs)} Link Joker cards;'\n"
        "                           ' the whole deck is sold in the shop (Buy Deck)')\n"
        "        elif s == 'PR' and all(c.startswith('PR/0') for c in cs):\n"
        "            summary.append(f'  - Vintage promos (by Finster): {len(cs)} promo cards sold in the FC02 pack and in PR Card Pack'\n"
        "                           ' Vintage Vol.4')\n")
    p.write_bytes(c.encode("utf-8"))


SKIP = ("*.obj", "*.exp", "*.lib", "*.dll", "*.log", "*.pdb", "*.exe")


def patch_engine():
    """ENGINE_SRC over his engine/, ENGINE_VERSION = V, shop rows = his + OUR_PACKS (renumbered from his first free row)"""
    dst = UP / "engine"
    changed = []
    for f in sorted(ENGINE_SRC.iterdir()):
        if f.is_dir() or any(f.match(s) for s in SKIP):
            continue
        t = dst / f.name
        data = f.read_bytes()
        if f.suffix in (".c", ".h", ".txt", ".md"):
            # his line endings: an existing file keeps its own (22 of his are CRLF), a new one gets LF (his usual)
            his_crlf = t.exists() and b"\r\n" in t.read_bytes()
            data = data.replace(b"\r\n", b"\n")
            if his_crlf:
                data = data.replace(b"\n", b"\r\n")
        if not t.exists() or t.read_bytes() != data:
            t.write_bytes(data)
            changed.append(f.name)
    # sleeves 2026-12-05: csleevesub.c with the #ifndef EG_STORE_FN guard (stays out once PR 22's egalt.c carries the picks)
    guarded = (dst / "csleevesub.c").read_text(encoding="utf-8")
    if "#ifndef EG_STORE_FN" not in guarded:
        shutil.copyfile(WORK / "bench_sdn" / "engine" / "csleevesub.c", dst / "csleevesub.c")
        if "#ifndef EG_STORE_FN" not in (dst / "csleevesub.c").read_text(encoding="utf-8"):
            raise SystemExit("csleevesub.c: no EG_STORE_FN guard (PR 22 clash)")
    p = dst / "vgdd2_engine.c"
    t = p.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in t else "\n"
    t = t.replace("\r\n", "\n")
    t = re.sub(r'#define ENGINE_VERSION "[^"]+"', f'#define ENGINE_VERSION "{V}"', t, count=1)
    m = re.search(r"(g_extra_shop\[\] = \{\n)(.*?)(\n\};)", t, re.S)
    lines = m.group(2).split("\n")
    keep, ours = [], []
    for ln in lines:
        r = re.match(r'\s*\{(\d+), "([^"]+)"', ln)
        if r and "tester add-on */" in ln:          # an add-on-only row (his rows the add-on retunes, FC02 tab 10, stay)
            if r.group(2) in OUR_PACKS:
                ours.append((r.group(2), ln))
        else:
            keep.append(ln)
    last = max(int(x) for x in re.findall(r'^\s*\{(\d+), "', "\n".join(keep), re.M))
    if sorted(c for c, _ in ours) != sorted(OUR_PACKS):
        raise SystemExit(f"engine shop rows: found {[c for c, _ in ours]}")
    keep = [l.replace(f"  /* ({last + 1} CUSTOM, filter tile only) */", "") for l in keep]
    for k, code in enumerate(OUR_PACKS, start=last + 1):     # as packs.json: ours before CUSTOM, which moves after them
        ln = next(l for c, l in ours if c == code)
        keep.append(re.sub(r"\{\d+,", f"{{{k},", ln, count=1).replace("/* +vt110: tester add-on */", f"/* v{V} vintage Legion PR (Tristen) */"))
    keep[-1] += f"  /* ({last + 1 + len(OUR_PACKS)} CUSTOM, filter tile only) */"
    t = t[:m.start(2)] + "\n".join(keep) + t[m.end(2):]
    n_rows = len(re.findall(r'^\s*\{\d+, "', "\n".join(keep), re.M))
    t = re.sub(r"#define EXTRA_SHOP_MAX \d+\n", f"#define EXTRA_SHOP_MAX {n_rows}\n", t, count=1)
    p.write_bytes(t.replace("\n", nl).encode("utf-8"))
    return changed


def proof(rows):
    """his build_ability on the retail archive == our built mods' rows, name-part / race moves (PART_REMAP / RACE_REMAP) allowed"""
    arc = modtool.Archive(str(PRISTINE))
    size = 7144
    ours = {}
    for mod in {m for *_, m in rows}:
        # the newest build (source/mods vintage_eb12 is 0.1.7, output/test_mods 0.1.9)
        dirs = [d for d in (WORK / "source" / "mods" / mod, WORK / "output" / "test_mods" / mod) if (d / "mod.json").exists()]
        best = max(dirs, key=lambda d: [int(x) for x in load(d / "mod.json")["version"].split(".")])
        print(f"proof: {mod} {load(best / 'mod.json')['version']} from {best.parent.name}")
        rb = (best / "compiled" / "ability_rows.bin").read_bytes()
        for k in range(len(rb) // size):
            row = rb[k * size:(k + 1) * size]
            ours.setdefault(struct.unpack_from("<I", row, 0)[0], []).append(row)
    remap = {**ta.PART_REMAP, **ta.RACE_REMAP}
    same = moved = 0
    bad, count_bad = [], []
    for code, cid, conv, _ in rows:
        mine = ours.get(cid, [])
        ab = conv.get("abilities") or []
        if len(ab) != len(mine):
            count_bad.append(f"{code} {len(ab)} vs {len(mine)}")
        for index, a in enumerate(ab):
            row, _ = modtool.build_ability(arc, a, cid, index)
            if index >= len(mine):
                bad.append(f"{code}#{index}")
            elif bytes(row) == bytes(mine[index]):
                same += 1
            else:
                fa, fb = abilities.decode(bytearray(row)), abilities.decode(bytearray(mine[index]))
                diffs = [k for k in fa if fa[k] != fb.get(k)]
                if all(remap.get(fb.get(k)) == fa[k] for k in diffs):
                    moved += 1
                else:
                    bad.append(f"{code}#{index} {diffs[:4]}")
    print(f"proof: {same} rows byte-identical, {moved} equal but for name-part / race moves, {len(bad)} differ {bad[:10]}, "
          f"row counts differ: {count_bad[:10]}")
    return not bad and not count_bad


def main():
    if git("status", "--porcelain"):
        raise SystemExit("the worktree has uncommitted changes")
    addon = load(ADDON / "addon.json")
    his = his_cards()
    ours = our_specs()
    rows, new_parts, folders = cards(addon, his, ours)
    hearts, other = heart_rows(addon, his)
    order = packs(addon)
    patch_modtool()
    global modtool
    import importlib
    modtool = importlib.reload(modtool)   # the proof must use the patched find_ability
    patch_package(folders, [c for c, *_ in rows])
    eng = patch_engine()
    ok = proof(rows)
    print(f"{len(rows)} cards in {folders}; new name parts {len(new_parts)}; heart rows on his {hearts}")
    for o in other:
        print("  NOTE", o)
    print(f"packs: {order}; engine files changed {len(eng)}: {eng}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
