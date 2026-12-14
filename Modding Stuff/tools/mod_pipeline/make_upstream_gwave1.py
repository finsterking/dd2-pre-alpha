"""G Wave 1 PR (2026-12-13): G-TD01 / G-TD02 / G-BT01 (+ S01-S12), the Stride + Generation Break debut, into the author's repo,
worktree authors_repo/wt-g-wave1 (branch vintage-g-wave1 off his origin/main 1ce3cd45, DZ-BT13.5.7, engine 10.6.359).
Model: make_upstream_legion2.py (PR 24). Scope = notes/upstream/pr_g_wave1_20261213.md; allow list pr_gwave1_allow.json.
  cards  as the tester add-on ships them (make_tester_addon.card_conv: GB gate / CC pins, part remap 414-419 -> 492-497, badges),
         Legion heart rows (action 1948) left out, our race 129 Royal Beast kept (his race rows end at 128: text_fixes adds 129);
         the 129 "super:" rows rewritten as retail "from" + "set" (make_upstream_mt01.convert_super), each PROVED byte-equal to
         the super row, and every row his unpatched modtool builds PROVED equal to our built mod's row (bar the part remap).
  packs  G-BT01 shop pack (engine row 85, tab 9; CUSTOM -> 86), G-TD01 / G-TD02 decks (index 138 / 139, recipe 166 / 167 as
         the tester pack shipped them), pack / deck art, make_package.py lists + summary lines, text_fixes race 129.
  engine gunits.c (G units in vintage: deck check, recipe G deck, Stride check + list, G deck tab, Stride onto Legion, heart rows),
         gbt01.c (filter 903, event 911), extraturn.c (action 910), bt17.c Limit Break 4 ids 31159 / 31188 + their wiring.
Nothing is committed or pushed. python -E -X utf8 make_upstream_gwave1.py [cards|rest|engine|all]
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
UP = WORK / "authors_repo" / "wt-g-wave1"
BRANCH, BASE = "vintage-g-wave1", "1ce3cd45"
V = "10.6.360"
GIT = r"C:\Program Files\Git\cmd\git.exe"
PRISTINE = Path(r"I:\Dear Days 2 Modded\app")
ENG = WORK / "engine" / "src"
SOURCE = f"fan contribution G-TD01 / G-TD02 / G-BT01 (Tristen with Claude, on DZ-BT13.5.7, 2026-12-13)"
# (set folder, mod, PR card folder for normal cards, PR card folder for S cards)
SETS = [("g_td01_td03", "vintage_g_td01_td02", "g_td01_td02", None),
        ("g_bt01", "vintage_g_bt01", "g_bt01", "g_bt01_sp")]
LF = "\n"
OURS = {d for _, _, a, b in SETS for d in (a, b) if d}   # the PR's card folders (not his)


def git(*args):
    env = dict(os.environ, GIT_LFS_SKIP_SMUDGE="1")
    return subprocess.run([GIT, "-C", str(UP), *args], capture_output=True, text=True, check=True, env=env, encoding="utf-8").stdout


def write_json(path, data, indent=2, nl=LF):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline=nl) as out:
        json.dump(data, out, ensure_ascii=False, indent=indent)
        out.write(LF)


def edit(name, pairs):
    """each anchor exactly once; the file's own line endings kept"""
    f = UP / name
    raw = f.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else LF
    c = raw.replace("\r\n", LF)
    for old, new in pairs:
        if c.count(old) != 1:
            raise SystemExit(f"{name}: anchor found {c.count(old)} times: {old[:90]!r}")
        c = c.replace(old, new, 1)
    f.write_bytes(c.replace(LF, nl).encode("utf-8"))


def after(anchor, text):
    return (anchor, anchor + text)


# ---- cards -------------------------------------------------------------------------------------------------------------
def cards():
    os.environ["VGDD2_ADDON_HEART_MODS"] = "none"      # no hidden Legion heart rows (action 1948): out of this PR
    sys.path.insert(0, str(UP))                         # HIS abilities / modtool (unpatched)
    sys.path.insert(0, str(WORK / "tools" / "addon"))
    sys.path.insert(0, str(HERE))
    import abilities as A
    import modtool
    import make_tester_addon as ta
    import addon_install
    from make_upstream_mt01 import candidates, convert_super
    assert "super:" not in Path(modtool.__file__).read_text(encoding="utf-8"), "his modtool must be unpatched"
    assert Path(modtool.__file__).resolve().parent == UP, modtool.__file__
    ta.RACE_REMAP = {}   # his race rows end at 128: our 129 Royal Beast stays 129 (text_fixes row below), no +2 move
    his_badges = json.loads((UP / "icons" / "icons.json").read_text(encoding="utf-8")).get("badges", [])
    by_name = {b.get("name"): b["code"] for b in his_badges}
    badge_map, nxt = {}, max((b["code"] for b in his_badges), default=49) + 1
    for code, bname, src in ta.build_text_icons.BADGES:
        if src.parent != ta.build_text_icons.DONOR:
            badge_map[code], nxt = (by_name[bname], nxt) if bname in by_name else (nxt, nxt + 1)
    his_cards = [f for f in UP.glob("cards/*/*.json") if f.parent.name not in OURS]   # a re-run: our PR folders are not his
    their_parts = {}
    for f in his_cards:
        d = json.loads(f.read_text(encoding="utf-8"))
        if isinstance(d, dict):
            their_parts.update({k: (v.get("en") if isinstance(v, dict) else v) for k, v in (d.get("name_parts") or {}).items()})
    their_ids = set()
    for f in his_cards:
        d = json.loads(f.read_text(encoding="utf-8"))
        if isinstance(d, dict) and "id" in d:
            their_ids.add(d["id"])

    arc = modtool.Archive(str(PRISTINE))
    real_find = modtool.find_ability
    super_all = {}
    for f in (WORK / "sets").glob("*/_data/super_rows.json"):
        super_all.update(json.loads(f.read_text(encoding="utf-8")))
    tmp = WORK / "output" / "gwave1_super_rows.json"
    write_json(tmp, super_all)
    addon_install.super_rows_patch(modtool, str(tmp))
    super_find = modtool.find_ability
    modtool.find_ability = real_find
    pool = candidates(arc)
    print(f"{len(pool)} retail rows to start from")

    problems, part_moves, out = [], [], {}
    n_super = n_rows = 0
    for sdir, mod, folder, sp_folder in SETS:
        info = json.loads((ta.mod_dir(mod) / "mod.json").read_text(encoding="utf-8-sig"))
        parts = {}
        for k, v in (info.get("name_parts") or {}).items():
            t = str(ta.PART_REMAP.get(int(k), int(k)))
            if their_parts.get(t) == v.get("en"):
                continue                                # his declaration, same name (261 Magus, 404 Seeker, 492 / 493)
            if t in their_parts:
                problems.append(f"name part {k} -> {t}: his tree says {their_parts[t]!r}, {mod} {v.get('en')!r}")
            parts[t] = v
        built_rows, built_raw = ta.built_rows_of(mod)
        built = {c["card_number"] for c in json.loads((ta.mod_dir(mod) / "data" / "cards.json").read_text(encoding="utf-8-sig"))}
        set_specs, paths = {}, []
        for path in sorted((WORK / "sets" / sdir / "cards").glob("**/*.json")):
            s = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(s, dict) and "code" in s:
                set_specs[s["code"]] = s
                if s["code"] in built:
                    paths.append((path, s))
        first = True
        tokens = {t["card_id"]: t for t in info.get("tokens") or []}
        for path, spec in paths:
            if spec["id"] in their_ids:
                problems.append(f"{spec['code']}: id {spec['id']} is his")
            conv = ta.card_conv(spec, mod, set_specs, built_rows, built_raw, tokens, badge_map, super_all, {}, problems,
                                part_moves, parts if first else None)
            first = False
            n_super += sum(1 for a in conv.get("abilities") or [] if str(a.get("from", "")).startswith("super:"))
            modtool.find_ability = real_find
            convert_super(conv, arc, pool, real_find, super_find)   # proves each row byte-equal to its super row
            modtool.find_ability = real_find
            for a in conv.get("abilities") or []:   # convert_super's note names the old row ref: his tree has no such rows
                if "DD2 Super mod row" in str(a.get("_note", "")):
                    a["_note"] = f"{a['from']} + set: byte-equal to the original row (make_upstream_gwave1.py proof)"
            if any("super:" in json.dumps(a) for a in conv.get("abilities") or []):
                problems.append(f"{spec['code']}: a super: ref is left")
            # every row his unpatched modtool builds = our built mod's row (bar the name part remap he declares)
            for i, a in enumerate(conv.get("abilities") or []):
                try:
                    row, _ = modtool.build_ability(arc, a, spec["id"], i)
                except SystemExit as e:
                    problems.append(f"{spec['code']}#{i}: his modtool: {e}")
                    continue
                n_rows += 1
                ours = built_raw.get(spec["id"], {}).get(i)
                if ours is None:
                    problems.append(f"{spec['code']}#{i}: no built row in {mod}")
                    continue
                if bytes(row) != bytes(ours):
                    m, o = A.decode(bytearray(row)), A.decode(bytearray(ours))
                    bad = [k for k in set(m) | set(o) if m.get(k, 0) != o.get(k, 0)
                           and m.get(k) != ta.PART_REMAP.get(o.get(k))]
                    if bad:
                        problems.append(f"{spec['code']}#{i}: differs from the built row at {sorted(bad)[:6]}")
            extra = sorted(set(built_raw.get(spec["id"], {})) - set(range(len(conv.get("abilities") or []))))
            for i in extra:   # a built row the spec does not list: only the Legion heart row may be left out
                if A.get(built_raw[spec["id"]][i], "steps[0].effects[0].action") != 1948:
                    problems.append(f"{spec['code']}#{i}: built row not in the PR spec")
            dest = folder if not (sp_folder and re.match(r"^G-BT01/S\d", spec["code"])) else sp_folder
            for key in ("art", "art_jp"):
                if spec.get(key):
                    src = (path.parent / spec[key]).resolve()
                    (UP / "art" / dest / "printed").mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(src, UP / "art" / dest / "printed" / src.name)
                    conv[key] = f"../../art/{dest}/printed/{src.name}"
            conv.pop("_note", None)
            conv["_source"] = SOURCE
            for a in conv.get("abilities") or []:   # our simulator's name and engine numbering are no part of his tree
                for key in ("_note", "_close"):
                    if isinstance(a.get(key), str):
                        a[key] = a[key].replace(" + vgsim LB4_ENABLERS", "").replace("engine 10.6.149", f"engine v{V}")
            out[UP / "cards" / dest / path.name] = conv
    print(f"cards: {len(out)}, {n_rows} rows built by his modtool, {n_super} super rows as plain specs; part moves {len(part_moves)}")
    for line in part_moves[:12]:
        print("  ", line)
    if problems:
        raise SystemExit("PROBLEMS:\n  " + "\n  ".join(problems[:60]))
    for p, conv in out.items():
        write_json(p, conv)
    return len(out)


# ---- packs, decks, race row, package lists ------------------------------------------------------------------------------
def dump_like(path, data):
    """his JSON file's own indent and line ends (text_fixes.json is CRLF, indent 1)"""
    raw = path.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else LF
    write_json(path, data, indent=1 if raw.replace("\r\n", LF).startswith('{\n "') else 2, nl=nl)


# G trial decks as the tester pack ships them (make_tester_addon.G_DECKS): code, deck file, clan, clan jp, index, recipe, titles
G_DECKS = [("G-TD01", "g_td01_gear_chronicle", "Gear Chronicle", "ギアクロニクル", 138, 166,
            "Awakening of the Interdimensional Dragon", "覚醒の時空竜"),
           ("G-TD02", "g_td02_royal_paladin", "Royal Paladin", "ロイヤルパラディン", 139, 167,
            "Divine Swordsman of the Shiny Star", "明星の聖剣士")]


def rest():
    sys.path.insert(0, str(WORK / "tools" / "addon"))
    import make_tester_addon as ta
    git("checkout", BASE, "--", "packs/packs.json", "text_fixes.json", "package/make_package.py")   # a re-run starts from his
    p = UP / "packs" / "packs.json"
    cur = json.loads(p.read_text(encoding="utf-8"))
    cur["packs"] = [x for x in cur["packs"] if x.get("code") != "G-BT01"]
    cur["decks"] = [x for x in cur["decks"] if x.get("code") not in ("G-TD01", "G-TD02")]
    # pack G-BT01 (engine row 85), before CUSTOM; the tester pack's texts (shop tile 79 of mods/shared)
    nm, desc = ta.shop_texts(79)
    sp = WORK / "sets" / "g_bt01" / "pack"
    for f in ("gbt01_logo.png", "gbt01_pack.png"):
        shutil.copyfile(sp / f, UP / "packs" / f)
    pack = {"code": "G-BT01", "sort": 1018, "cards": ["G-BT01/"], "logo": "gbt01_logo.png", "name": nm, "description": desc,
            "shop": {"art": "gbt01_pack.png", "featured": ["G-BT01/001", "G-BT01/002", "G-BT01/003"], "rates_from": "BT09",
                     "_about": f"vintage pack, fan contribution by Tristen: engine g_extra_shop row 85 (engine v{V}), listed before "
                               "CUSTOM (86); rates copied per rarity group from BT09; 'G-BT01/' also sells G-BT01/S01-S12"},
            "set": "G-BT01"}
    if any(c["code"].startswith("G-") for x in cur["packs"] for c in [{"code": y} for y in x.get("cards", [])]):
        raise SystemExit("a pack of his already lists a G- prefix")
    i = next(k for k, x in enumerate(cur["packs"]) if x.get("code") == "CUSTOM")
    cur["packs"][i:i] = [pack]
    # decks G-TD01 / G-TD02 (50 main + 2 G units, the game's G-era recipe layout), appended: index = his last + 1, 2
    rec_used = {int(r) for d in cur["decks"] for r in [d["recipe"], *(d.get("filler_recipes") or [])]}
    for cf in (UP / "packs" / "cpus").glob("*.json"):
        rec_used |= {int(d["id"]) for d in (json.loads(cf.read_text(encoding="utf-8")).get("decks") or []) if d and "id" in d}
    idx_used = {d.get("index") for d in cur["decks"]}
    g_dir = WORK / "sets" / "g_td01_td03"
    g_specs = {}
    for path in (g_dir / "cards").glob("**/*.json"):
        c = json.loads(path.read_text(encoding="utf-8"))
        g_specs[c["code"]] = c
    for code, deck_file, clan, clan_jp, index, recipe, title, title_jp in G_DECKS:
        if recipe in rec_used or index in idx_used:
            raise SystemExit(f"{code}: recipe {recipe} / index {index} is his")
        lines = (g_dir / "decks" / f"{deck_file}.txt").read_text(encoding="utf-8").splitlines()
        first = next(ln.split(":", 1)[1].strip() for ln in lines if ln.startswith("first:"))
        cards_ = [[m.group(2), int(m.group(1))] for m in (re.match(r"^(\d+) (\S+)", ln) for ln in lines) if m]
        g_units = sum(n for c, n in cards_ if (g_specs.get(c) or {}).get("stats", {}).get("type") == 22)
        if sum(n for _, n in cards_) - g_units != 50 or g_units != 2:
            raise SystemExit(f"{code}: not 50 cards + 2 G units")
        key = g_specs[f"{code}/001"]
        art = f"{code.lower()}_deck.png"
        shutil.copyfile(g_dir / "pack" / art, UP / "packs" / art)
        name = {"en": f"[{code}] {title}", "jp": f"【{code}】\n{title_jp}"}
        desc = {"en": f"G trial deck of {clan} with \"{key['name']}.\"\nCards and the deck recipe are available by purchasing.",
                "jp": f"「{key['name_jp']}」を軸とした\n{clan_jp}のGトライアルデッキです\n購入するとカードとデッキレシピが入手できます"}
        for n in (name, desc):
            n["zh-hans"] = n["zh-hant"] = n["jp"]
        cur["decks"].append({"code": code, "index": index, "recipe": recipe, "price": 500, "tab": 5, "group": 4,
                             "regulation": "vintage", "clan": clan, "key": f"{code}/001", "first_vanguard": first, "cards": cards_,
                             "art": art, "name": name, "description": desc,
                             "_about": f"vintage G trial deck (500 VP), fan contribution by Tristen: deck index {index}, recipe "
                                       f"{recipe} (as the tester pack sold it); 50 cards + the 2 G units (engine gunits.c gives a "
                                       "vintage recipe its G deck)"})
    dump_like(p, cur)
    # race 129 Royal Beast (G-BT01/025 Kirin): his slot 63 is now Music, his rows end at 128
    tf = UP / "text_fixes.json"
    t = json.loads(tf.read_text(encoding="utf-8"))
    t["fixes"] = [r for r in t["fixes"] if not (r.get("section") == 9 and r.get("key") == 129)]
    last = max(k for k, r in enumerate(t["fixes"]) if r.get("section") == 9 and r.get("key") == 128)
    why = ("NEW race slot 129 Royal Beast (G-BT01/025 Soaring Auspicious Beast, Kirin; vintage G-BT01 PR by Tristen): the game's "
           "Royal Beast slot 63 is Music since 2026-11-20; after the fighter icons 127 / 128")
    t["fixes"][last + 1:last + 1] = [{"path": path, "section": 9, "key": 129, "old": None, "new": new, "_why": why}
                                     for path, new in (("table/common/common.mbb", "ロイヤルビースト"),
                                                       ("language/en/table/common/common.mbb", "Royal Beast"),
                                                       ("language/zhch/table/common/common.mbb", "Royal Beast"),
                                                       ("language/zhtw/table/common/common.mbb", "Royal Beast"))]
    dump_like(tf, t)
    git("checkout", BASE, "--", "package/make_package.py")
    edit("package/make_package.py", [
        ("              'cards/dz_tbp01', 'cards/dz_tbp01_sp'],",
         "              'cards/dz_tbp01', 'cards/dz_tbp01_sp',\n"
         "              # vintage G-TD01 / G-TD02 + G-BT01 Generation Stride (the Stride + Generation Break debut; ids 31001-31039,\n"
         f"              # 31101-31232, name parts 494-497, race 129; engine v{V}: gunits.c / gbt01.c / extraturn.c): fan contribution (Tristen); last\n"
         "              'cards/g_td01_td02', 'cards/g_bt01', 'cards/g_bt01_sp'],"),
        ("'TD17/', 'VZ/')", "'TD17/', 'VZ/', 'G-TD01/', 'G-TD02/', 'G-BT01/')"),
        ("'EB09, EB10, FC02, PR, TD08, TD09, TD10, TD11, TD12, TD13, MT01, TD14, BT16, TD16, EB11, EB12, BT17, TD17')])",
         "'EB09, EB10, FC02, PR, TD08, TD09, TD10, TD11, TD12, TD13, MT01, TD14, BT16, TD16, EB11, EB12, BT17, TD17, '\n"
         "                    'G-TD01, G-TD02, G-BT01')])"),
        ("TD13, MT01, TD14, BT16, TD16, EB11, EB12, BT17, TD17'))",
         "TD13, MT01, TD14, BT16, TD16, EB11, EB12, BT17, TD17, G-TD01, G-TD02, G-BT01'))"),
        ("        elif s == 'TD17':\n",
         "        elif s in ('G-TD01', 'G-TD02'):\n"
         "            summary.append(f'  - {s} \"' + {'G-TD01': 'Awakening of the Interdimensional Dragon', 'G-TD02': 'Divine Swordsman of the Shiny Star'}[s]\n"
         "                           + f'\" (vintage G trial deck, by Finster): {len(cs)} cards with 2 G units; the whole deck is sold in the'\n"
         "                           ' shop (Buy Deck); Stride and Generation Break in vintage (engine gunits.c)')\n"
         "        elif s == 'G-BT01':\n"
         "            summary.append(f'  - G-BT01 \"Generation Stride\" (vintage, by Finster): {len(cs)} cards with SPs (Royal Paladin,'\n"
         "                           ' Oracle Think Tank, Kagero, Nova Grappler, Gear Chronicle and the G units; shop pack \"G-BT01\")')\n"
         "        elif s == 'TD17':\n"),
    ])
    print("packs.json: G-BT01 pack + G-TD01 / G-TD02 decks; text_fixes race 129; make_package lists")


# ---- engine ------------------------------------------------------------------------------------------------------------
def engine():
    PR = WORK / "engine" / "pr_gwave1"
    git("checkout", BASE, "--", "engine/vgdd2_engine.c", "engine/bt17.c")
    for f in ("gunits.c", "gbt01.c", "extraturn.c"):
        (UP / "engine" / f).write_bytes((PR / f).read_bytes().replace(b"\r\n", b"\n"))
    T = f"/* v{V} vintage G PR (Tristen)"
    edit("engine/bt17.c", [
        ("static const uint32_t g_bt17_lb_ids[] = {17861, 17879, 17895, 17941, 12766, 12782, 12821, 12831};",
         "static const uint32_t g_bt17_lb_ids[] = {17861, 17879, 17895, 17941, 12766, 12782, 12821, 12831,\n"
         f"                                         31159, 31188}};   {T}: G-BT01/059 Lollipop, 088 Frog Master */")])
    edit("engine/vgdd2_engine.c", [
        (" * v10.6.359 (tbp_e1.c + monstrike_ab.c, 2026-12-12)",
         f" * v{V} (PR by Tristen: vintage G-TD01 / G-TD02 / G-BT01, Stride + Generation Break): gunits.c (G units in vintage:\n"
         " *  the deck builder's ride deck check, the G unit check, a vintage recipe's G deck, the Stride check without the ride\n"
         " *  deck status, the G deck tab in the vintage editor, Stride onto a Legion pair (both hearts, picked by original power;\n"
         " *  the attached-card rule check skips a heart mate), Stride over a deleted vanguard ends the delete, a heart's CONT / ACT\n"
         " *  rows off), gbt01.c (filter 903: power <= the chosen unit's; event 911: your opponent's rear-guard put into the deck by\n"
         " *  your other card), extraturn.c (action 910: an additional turn, the game's own turn queue), bt17.c Limit Break 4 ids\n"
         " *  31159 / 31188. Shop row 85 G-BT01 (200 VP, tab 9); CUSTOM moves to 86 (EXTRA_SHOP_MAX 32: 2 spare\n"
         " *  rows kept).\n"
         " * v10.6.359 (tbp_e1.c + monstrike_ab.c, 2026-12-12)"),
        ('#define ENGINE_VERSION "10.6.359"', f'#define ENGINE_VERSION "{V}"'),
        after("static void bt17_fight_reset(void);\n",
              f"static int extra_turn_effect(uint16_t player);                     {T}: extraturn.c action 910 */\n"
              "static void install_extraturn(void);\nstatic void self_test_extraturn(void);\n"
              f"static uint8_t gbt01_filter(void *card, int32_t type, int32_t value);   {T}: gbt01.c filter 903, event 911 */\n"
              "static void gbt01_history(uint8_t *list, uint8_t *rec);\nstatic uint8_t gbt01_dispatch(uint8_t *self, uint8_t *extra);\n"
              "static void gbt01_fight_reset(void);\nstatic void self_test_gbt01(void);\n"
              f"static void install_gunits(void);                                   {T}: gunits.c G units in vintage */\n"
              "static void self_test_gunits(void);\n"),
        after("    if (ev >= 630 && ev <= 639) return lbt02_e4_dispatch(self, trig, ev, extra, list);   /* DZ-LBT02 E4: 630 is resolved by the trigger check, never as an event */\n",
              f"    if (ev == 911) return gbt01_dispatch(self, extra);       {T}: your opponent's RG to their deck by your other card (gbt01.c) */\n"),
        after("    int16_t action = eff ? *(int16_t *)(eff + 0x68) : 0;\n",
              f"    if (action == 910) {{ extra_turn_effect(a); return NULL; }}   {T}: an additional turn (extraturn.c) */\n"),
        after("    if (type == 130) return b12_filter(rec ? LIVE(rec) : NULL, value);   /* v10.6.44 BT12 E1: not attacking / boosting */\n",
              f"    if (type == 903) return gbt01_filter(rec ? LIVE(rec) : NULL, type, value);   {T}: gbt01.c */\n"),
        after("    if (*(int16_t *)pair == 130) { add_criterion(query, 130, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* v10.6.44 BT12 E1 */\n",
              f"    if (*(int16_t *)pair == 903) {{ add_criterion(query, 903, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }}   {T}: gbt01.c */\n"),
        after("    if (crit && crit[0] == 130) return b12_filter(card, crit[2]);   /* v10.6.44 BT12 E1 */\n",
              f"    if (crit && crit[0] == 903) return gbt01_filter(card, crit[0], crit[2]);   {T}: gbt01.c */\n"),
        after('    GUARDED("collab LB history", collab_lb_history(list, rec));   /* COLLAB LB: event 680 */\n',
              f'    GUARDED("G-BT01 event 911", gbt01_history(list, rec));   {T}: gbt01.c */\n'),
        ('    {84, "DZ-TBP01", 300, 4},   /* v10.6.332 Title Booster Premium BanG Dream! Girls Band Party!: 300 VP, DZ-BT tab */  /* (85 CUSTOM, filter tile only) */',
         '    {84, "DZ-TBP01", 300, 4},   /* v10.6.332 Title Booster Premium BanG Dream! Girls Band Party!: 300 VP, DZ-BT tab */\n'
         f'    {{85, "G-BT01", 200, 9}},   {T}: vintage tab 9 */  /* (86 CUSTOM, filter tile only) */'),
        ("#define EXTRA_SHOP_MAX 30", f"#define EXTRA_SHOP_MAX 32   {T}: 30 rows, his 2 spare rows kept */"),
        after("    install_bt17();          /* v10.6.316 vintage Legion PR (Tristen) */\n", f"    install_extraturn();     {T} */\n"),
        after("    install_sealed();         /* v10.6.71: Sneak Preview Sealed (sealed.c), needs clanfmt.c's popup / editor / check hooks */\n",
              f"    install_gunits();         {T}: gunits.c, after sealed.c */\n"),
        after('#include "bt17.c"         /* v10.6.316 vintage Legion PR (Tristen): BT17 / TD17 (after delete.c, markers.c, dzbt11_e5.c) */\n',
              f'#include "extraturn.c"    {T}: action 910 */\n#include "gbt01.c"        {T}: filter 903, event 911 (after namesel.c) */\n'),
        after('#include "sealed.c"      /* v10.6.71: Sneak Preview Sealed (offline): pool, editor, deck rules, CPU deck, fight rules */\n',
              f'#include "gunits.c"      {T}: G units in vintage (after sealed.c, legion.c, delete.c) */\n'),
        after("    bt17_fight_reset();     /* v10.6.316 vintage Legion PR (Tristen) */\n", f"    gbt01_fight_reset();    {T} */\n"),
        after("    self_test_bt17();        /* v10.6.316 vintage Legion PR (Tristen) */\n",
              f"    self_test_extraturn();   {T} */\n    self_test_gbt01();\n"),
        after("    self_test_sealed();      /* v10.6.71 */\n", f"    self_test_gunits();      {T} */\n"),
        # Stride onto a Legion pair (gunits.c): the mate is a heart (flag 0x8000) under the G unit: no vanguard (CR 10.27.4), and
        # the Stride's unattach of the old vanguard's attached cards leaves it (no unlink, no move): Legion again at end of turn
        ("    if (!card || !(FC_FLAGS(card) & ATTACHED_FLAG) || !FC_LINKS(card)) return 0;\n"
         "    for (i = 0; i < FC_LINKS_N(card) && i < 8; i++)\n"
         "        if (FC_LINKS(card)[i] && dl_marked_mate(FC_LINKS(card)[i]) == card) return 1;",
         "    if (!card || !(FC_FLAGS(card) & ATTACHED_FLAG) || !FC_LINKS(card)) return 0;\n"
         f"    if (FC_FLAGS(card) & 0x8000) return 0;   {T}: a heart under a G unit (Stride onto Legion, gunits.c) is no vanguard */\n"
         "    for (i = 0; i < FC_LINKS_N(card) && i < 8; i++)\n"
         "        if (FC_LINKS(card)[i] && dl_marked_mate(FC_LINKS(card)[i]) == card) return 1;"),
        ("            uint8_t *mate = *(uint8_t **)(act + 0x278);\n            if (dl_is_mate(mate)) {\n",
         "            uint8_t *mate = *(uint8_t **)(act + 0x278);\n"
         f"            if (dl_is_mate(mate) && (FC_FLAGS(mate) & 0x8000)) {{   {T}: a heart of the G unit (Stride onto Legion,\n"
         "                 * gunits.c) stays: no unlink, no move (state 0 skips both when +0x278 is NULL); CR 10.27.4: the pair is a\n"
         "                 * Legion again at end of turn */\n"
         "                *(uint8_t **)(act + 0x278) = NULL;\n"
         "                elog(\"D-Legion mate %u kept: a heart of the G unit\", FC_ID(mate));\n"
         "            } else if (dl_is_mate(mate)) {\n"),
        ("    /* leader leaves: the unattach sends the mate to soul */\n",
         f"    {T}: Stride onto Legion: the mate is a heart (0x8000) -> not unattached, the pair record kept */\n"
         "    {\n"
         "        DlRecord keep = g_dl_mate[0];\n"
         "        uint32_t f0 = FC_FLAGS(mate);\n"
         "        memset(act, 0, sizeof act); *(void **)(act + 0x278) = mate; FC_STATUS_N(leader) = 0;\n"
         "        FC_FLAGS(mate) |= 0x8000;\n"
         "        CHECK(dl_is_mate(mate), \"Legion stride: the test mate is a D-Legion mate\");\n"
         "        unattach_hook(act);\n"
         "        CHECK(*(void **)(act + 0x278) == NULL && *(uint16_t *)(act + 0xD42) == 0 && g_dl_mate[0].mate == keep.mate,\n"
         "              \"Legion stride: a heart mate is not unattached (no move, pair record kept)\");\n"
         "        FC_FLAGS(mate) = f0; g_dl_mate[0] = keep;\n"
         "    }\n"
         "    /* leader leaves: the unattach sends the mate to soul */\n"),
    ])
    t = (UP / "engine" / "vgdd2_engine.c").read_text(encoding="utf-8").replace("\r\n", LF)
    m = re.search(r"g_extra_shop\[\] = \{\n(.*?)\n\};", t, re.S)
    n = len(re.findall(r'^\s*\{\d+, "', m.group(1), re.M))
    if n != 30:   # his 29 rows (56-84) + G-BT01; EXTRA_SHOP_MAX 32 keeps his 2 spare rows
        raise SystemExit(f"shop rows {n}, expected 30")
    print(f"engine v{V}: gunits.c / gbt01.c / extraturn.c + wiring, bt17.c ids, shop row 85")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if git("rev-parse", "--abbrev-ref", "HEAD").strip() != BRANCH:
        raise SystemExit(f"{UP} must be on {BRANCH}")
    if what in ("cards", "all"):
        cards()
    if what in ("rest", "all"):
        rest()
    if what in ("engine", "all"):
        engine()
    print(git("status", "--porcelain", "--", "engine", "package", "packs", "text_fixes.json").strip())
