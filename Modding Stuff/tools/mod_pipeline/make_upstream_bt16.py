"""PR: vintage TD14 Seeker of Hope + BT16 Legion of Dragons & Blades ver.E + TD16 Divine Judgment of the Bluish Flames into the
author's repo, worktree authors_repo/wt-bt16, branch vintage-bt16-td14-td16 (cut from his origin/main = DZ-BT13.1.3, engine
10.6.260). User 2026-11-29: "get ... these 3 sets ready to be pushed make sure eveything the auther needs for a merge is
included". Nothing is pushed.

Cards as the tester add-on converts them (make_tester_addon.convert) WITHOUT the add-on's hidden Legion heart rows (action 1948 =
our G engine). Ids are the add-on's (TD14 17441-17457, BT16 / TD16 17761-17976), so testers' bought decks and saves stay valid.
Everything the three sets need on his side, found by building the rows and listing their engine numbers against his engine:
  - shop pack BT16 (tile 76 after his DZ-BT13; D-PR-2025 / CUSTOM move to 77 / 78), trial decks TD14 (index 135, recipe 163,
    fillers 188 / 189) and TD16 (index 136, recipe 164): the add-on's numbers;
  - modtool.py deck_updates: filler recipes for vintage decks too (his D-TTD02 / D-TTD03 hold vintage index 133 / 134);
  - engine v10.6.261 = his 10.6.260 + delete.c (action 905, event 909, condition 1065; privhands.c look hook) + the approxfix.c
    pieces his file has but does not wire (filters 901 / 902, trigger marker 0x111, Knuckle Buster's dzbt11_e3.c attack list);
  - package/make_package.py: the card folders, VINTAGE_SETS, credits and summary lines.
Every other engine number the rows use is already his (D-Legion 441 / 442 / 1006 / 1007, legion.c 483 / 908 / 1093 / 1066,
oncebattle.c 904, approxfix.c 909 / 1070, diffnames.c 1064, DZ-BT11 E3 501). Name parts 401 / 404 / 405 / 406 are his (same
strings); 204 / 205 Brawler / Big Bang Knuckle are declared on BT16/001. Badge {i:55} = his Legion 20000 (PR 17).
Proof: each card's abilities built with HIS modtool.build_ability on the retail archive == our built rows.

python -E -X utf8 make_upstream_bt16.py           (the worktree must be clean)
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
UP = WORK / "authors_repo" / "wt-bt16"
OURS = GAME / "mods" / "shared" / "native" / "donor_bt10_111"
PRISTINE = GAME / "app"
V = "10.6.261"
TILE = 76
SOURCE = "fan contribution {set} (Tristen with Claude, {mod} {ver} / tester pack 1.8.32, 2026-11-29)"
# (spec folder, our built mod that holds its rows)
SETS = [("td14", "vintage_bt15"), ("bt16", "vintage_bt16")]
os.environ.pop("VGDD2_ADDON_HEART_MODS", None)  # no hidden heart rows
os.environ["VGDD2_ADDON_PROFILE"] = "tristen"
sys.path.insert(0, str(UP))
import abilities  # noqa: E402,F401  (his, imported first: the add-on's imports would find our donor copies otherwise)
import modtool  # noqa: E402  (his, from the worktree)
sys.path.insert(0, str(WORK / "tools" / "addon"))
import make_tester_addon as ta  # noqa: E402
import make_addon_engine as mae  # noqa: E402
assert Path(modtool.__file__).resolve().parent == UP.resolve(), modtool.__file__
GIT = next((g for g in (r"C:\Program Files\Git\cmd\git.exe", r"C:\Program Files\Git\bin\git.exe") if os.path.exists(g)), "git")


def git(*args):
    return subprocess.run([GIT, "-C", str(UP), *args], capture_output=True, text=True, check=True).stdout.strip()


def write_json(path, data, indent=2):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as out:
        json.dump(data, out, ensure_ascii=False, indent=indent)
        out.write("\n")


def his_parts():
    out = {}
    for f in (UP / "cards").glob("**/*.json"):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if isinstance(d, dict):
            for k, v in (d.get("name_parts") or {}).items():
                out.setdefault(k, v.get("en") if isinstance(v, dict) else v)
    return out


def folder_of(code):
    """his layout: cards/bt16 (001_...json), cards/bt16_sp (S01_ / L01_), cards/td14 + cards/td16 (TD14_001_...json, as td13)"""
    if code.startswith("BT16/"):
        return ("bt16_sp" if code[5] in "SL" else "bt16"), True
    if code.startswith(("TD14/", "TD16/")):
        return code[:4].lower(), False
    raise SystemExit(f"{code}: no folder for it in this PR")


def cards():
    his = his_parts()
    rows, parts_of = [], {}
    for folder, mod in SETS:
        built_dir = WORK / "output" / "test_mods" / mod
        info = json.loads((built_dir / "mod.json").read_text(encoding="utf-8-sig"))
        built = {c["card_number"] for c in json.loads((built_dir / "data" / "cards.json").read_text(encoding="utf-8-sig"))}
        by_code = {}
        for p in (WORK / "sets" / folder).glob("cards/*/*.json"):
            s = json.loads(p.read_text(encoding="utf-8"))
            by_code[s["code"]] = (s, p)
        parts = {}
        for k, v in sorted((info.get("name_parts") or {}).items(), key=lambda kv: int(kv[0])):
            if k in his:
                if his[k] != v.get("en"):
                    raise SystemExit(f"name part {k}: his package says {his[k]!r}, {mod} says {v.get('en')!r}")
                continue
            parts[k] = v
        parts_of[folder] = parts
        first = True
        for code in sorted(by_code):
            spec, path = by_code[code]
            if code not in built:
                raise SystemExit(f"{code} is not in our build {built_dir}")
            conv = ta.convert(spec, {c: s for c, (s, _) in by_code.items()})
            if ta.abilities_without_from(conv):
                raise SystemExit(f"{code}: abilities without \"from\" (his installer stops on them)")
            for ch in conv.get("choices") or []:
                ch.pop("label_ids", None)     # his installer numbers labels itself
            sub, strip = folder_of(code)
            art_set = "td14" if code.startswith("TD14/") else "td16" if code.startswith("TD16/") else "bt16"
            printed = UP / "art" / art_set / "printed"
            printed.mkdir(parents=True, exist_ok=True)
            for key in ("art", "art_jp"):
                if spec.get(key):
                    src = (path.parent / spec[key]).resolve()
                    shutil.copyfile(src, printed / src.name)
                    conv[key] = Path("../../art", art_set, "printed", src.name).as_posix()
            if first and parts:               # the set's own name parts ride on its first card (TD14/001, BT16/001)
                items, conv = list(conv.items()), {}
                for k, v in items:
                    if k == "abilities":
                        conv["name_parts"] = {**parts, **(dict(items).get("name_parts") or {})}
                    if k != "name_parts":
                        conv[k] = v
            first = False
            conv["_source"] = SOURCE.format(set=code.split("/")[0], mod=mod, ver=info["version"])
            name = path.name.split("_", 1)[1] if strip else path.name
            write_json(UP / "cards" / sub / name, conv)
            rows.append((code, spec["id"], conv, mod))
    return rows, parts_of


def packs():
    packs_path = UP / "packs" / "packs.json"
    raw = packs_path.read_text(encoding="utf-8")
    data = json.loads(raw)
    if any(p["code"] == "BT16" for p in data["packs"]) or any(d["code"] in ("TD14", "TD16") for d in data["decks"]):
        raise SystemExit("packs.json already has BT16 / TD14 / TD16 (rerun on a dirty branch?)")
    at = next(k for k, p in enumerate(data["packs"]) if "shop" not in p)
    for f in ("bt16_logo.png", "bt16_pack.png"):
        shutil.copyfile(WORK / "sets" / "bt16" / "pack" / f, UP / "packs" / f)
    tile = next(t for c, t, *_ in ta.PACKS if c == "BT16")        # our loader tile: its texts in mods/shared
    name, desc = ta.shop_texts(tile)          # (jp line breaks already "\n")
    data["packs"].insert(at, {
        "code": "BT16", "sort": 1016, "cards": ["BT16/"], "logo": "bt16_logo.png", "name": name, "description": desc,
        "shop": {"art": "bt16_pack.png", "featured": ["BT16/001", "BT16/002", "BT16/003"], "rates_from": "BT09",
                 "_about": f"vintage booster (English BT16 = JP BT16 + BT17 + TD15 cards, 200 VP, shop tab 9): engine g_extra_shop "
                           f"{{{TILE}, \"BT16\", 200, 9}} (engine v{V}); listed before D-PR-2025 and CUSTOM so it is tile {TILE}; "
                           f"art = the contributor's pack picture, rates copied per rarity group from BT09"}})
    decks = []
    for code, folder, listing_py, listing, idx, rid, fillers, clan, key, fv, nm, ds in (
            ("TD14", "td14", ("bt15", "quick_fix.py"), "TD14_LIST", 135, 163, [188, 189], "Royal Paladin", "TD14/001", "TD14/013",
             {"en": "[TD14] Seeker of Hope", "jp": "【TD14】\n希望の探索者"},
             {"en": "Constructed deck of Royal Paladin with \"Seeker, Sacred Wingal.\"\nCards and the deck recipe are available by purchasing.",
              "jp": "「探索者 セイクリッド・ういんがる」を軸とした\nロイヤルパラディンの構築済みデッキです\n購入するとカードとデッキレシピが入手できます"}),
            ("TD16", "bt16", ("bt16", "quick_fix.py"), "TD16_LIST", 136, 164, None, "Gold Paladin", "TD16/001", "TD16/013",
             {"en": "[TD16] Divine Judgment of the Bluish Flames", "jp": "【TD16】\n聖裁の青き炎"},
             {"en": "Constructed deck of Gold Paladin with \"Bluish Flame Liberator, Percival.\"\nCards and the deck recipe are available by purchasing.",
              "jp": "「青き炎の解放者 パーシヴァル」を軸とした\nゴールドパラディンの構築済みデッキです\n購入するとカードとデッキレシピが入手できます"})):
        text = ta.read_assignment(WORK / "sets" / listing_py[0] / "_data" / listing_py[1], listing)
        lst = [[c.split(":")[0], int(c.split(":")[1])] for c in text.split(",")]
        if sum(n for _, n in lst) != 50:
            raise SystemExit(f"{code} list is not 50 cards")
        art = f"{code.lower()}_deck.png"
        shutil.copyfile(WORK / "sets" / folder / "pack" / art, UP / "packs" / art)
        for n in (nm, ds):
            n["zh-hans"] = n["zh-hant"] = n["jp"]
        d = {"code": code, "index": idx, "recipe": rid}
        if fillers:
            d["filler_recipes"] = fillers
        d.update({"price": 500, "tab": 5, "group": 4, "regulation": "vintage", "clan": clan, "key": key, "first_vanguard": fv,
                  "cards": lst, "art": art, "name": nm, "description": ds,
                  "_about": f"vintage trial deck (VG-TD, 500 VP), fan contribution by Tristen: deck index {idx} (= 100 + its vintage "
                            f"recipe row), recipe {rid} (the tester pack's ids, so bought decks stay bought)"
                            + (f"; his D-TTD02 / D-TTD03 hold index 133 / 134, so hidden filler recipes {fillers} push it to {idx} "
                               "(modtool deck_updates: fillers for vintage decks too)" if fillers else "")})
        decks.append(d)
    data["decks"] += decks
    write_json(packs_path, data, indent=1 if "\n \"" in raw[:200] else 2)
    return [p["code"] for p in data["packs"][at:]]


def patch_modtool():
    p = UP / "modtool.py"
    raw = p.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    c = raw.replace("\r\n", "\n")
    for old, new in (("        while reg == 'standard' and idx in used_index and fillers:\n",
                      "        while idx in used_index and fillers:   # vintage too: TD14 past D-TTD02 / D-TTD03 (vintage index 133 / 134)\n"),
                     ("            lines.append(f'deck       {d[\"code\"]}: standard row {row} = index {idx} is taken: hidden filler recipe {fid}')\n"
                      "            row = len(t.sections[0].rows)\n            idx = row\n",
                      "            lines.append(f'deck       {d[\"code\"]}: {reg} row {row} = index {idx} is taken: hidden filler recipe {fid}')\n"
                      "            row = len(t.sections[0].rows)\n            idx = 100 + row if reg == 'vintage' else row\n")):
        if c.count(old) != 1:
            raise SystemExit(f"modtool.py: anchor found {c.count(old)}x: {old[:70]!r}")
        c = c.replace(old, new)
    p.write_bytes(c.replace("\n", nl).encode("utf-8"))


def patch_package():
    p = UP / "package" / "make_package.py"
    raw = p.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    c = raw.replace("\r\n", "\n")

    def sub(old, new):
        nonlocal c
        if c.count(old) != 1:
            raise SystemExit(f"make_package.py: anchor found {c.count(old)}x: {old[:70]!r}")
        c = c.replace(old, new)
    sub("              'cards/fc02', 'cards/fc02_sp', 'cards/fc02_pr',\n",
        "              'cards/fc02', 'cards/fc02_sp', 'cards/fc02_pr',\n"
        "              # vintage TD14 Seeker of Hope + BT16 Legion of Dragons & Blades ver.E + TD16 Divine Judgment of the Bluish\n"
        f"              # Flames (ids 17441-17457, 17761-17976, shop tile {TILE}, decks 135 / 136, engine v{V} delete.c): fan\n"
        "              # contribution (Tristen); last (no labels)\n"
        "              'cards/td14', 'cards/bt16', 'cards/bt16_sp', 'cards/td16',\n")
    sub("'EB10/', 'MT01/', 'FC02/', 'PR/')", "'EB10/', 'MT01/', 'FC02/', 'PR/', 'TD14/', 'BT16/', 'TD16/')")
    sub("'EB09, EB10, FC02, PR, TD08, TD09, TD10, TD11, TD12, TD13, MT01')",
        "'EB09, EB10, FC02, PR, TD08, TD09, TD10, TD11, TD12, TD13, MT01, TD14, BT16, TD16')")
    sub("in_pkg('BT11, BT12, BT13, BT14, BT15, EB06, EB07, EB08, EB09, EB10, FC02, TD10, TD11, TD12, TD13, MT01')",
        "in_pkg('BT11, BT12, BT13, BT14, BT15, EB06, EB07, EB08, EB09, EB10, FC02, TD10, TD11, TD12, TD13, MT01, TD14, BT16, TD16')")
    sub("        elif s == 'FC02':\n",
        "        elif s == 'TD14':\n"
        "            summary.append(f'  - TD14 \"Seeker of Hope\" (vintage trial deck, by Finster): {len(cs)} Royal Paladin cards, the first'\n"
        "                           ' Legion deck; the whole deck is sold in the shop (Buy Deck)')\n"
        "        elif s == 'BT16':\n"
        "            summary.append(f'  - BT16 \"Legion of Dragons & Blades ver.E\" (vintage, by Finster): {len(cs)} cards with SPs and'\n"
        "                           ' Legend Rares (Royal Paladin, Gold Paladin, Narukami, Aqua Force, Link Joker, Spike Brothers;'\n"
        "                           ' shop pack \"BT16\"); Link Joker Deletors delete vanguards (engine delete.c)')\n"
        "        elif s == 'TD16':\n"
        "            summary.append(f'  - TD16 \"Divine Judgment of the Bluish Flames\" (vintage trial deck, by Finster): {len(cs)}'\n"
        "                           ' Gold Paladin cards; the whole deck is sold in the shop (Buy Deck)')\n"
        "        elif s == 'FC02':\n")
    p.write_bytes(c.replace("\n", nl).encode("utf-8"))


def registry(rows, parts_of):
    for folder, sets, about in (("td14", ("TD14",), "TD14 Seeker of Hope (vintage trial deck, deck index 135 / recipe 163)"),
                                ("bt16", ("BT16", "TD16"), "BT16 Legion of Dragons & Blades ver.E (English BT16 = JP BT16 + BT17 + "
                                 "TD15 cards, 144 + 14 SP + 6 LR) + TD16 Divine Judgment of the Bluish Flames (deck 136 / recipe 164)")):
        d = UP / "cards" / folder / "_data"
        d.mkdir(parents=True, exist_ok=True)
        cov = WORK / "sets" / folder / "_data" / "coverage.md"
        if cov.exists():
            shutil.copyfile(cov, d / f"coverage_{folder}.md")
        ids = [i for c, i, _, _ in rows if c.split("/")[0] in sets]
        write_json(d / "registry.json", {
            "source": "DingDongDB (official EN/JP names, texts, stats) + official card images; abilities built from real game rows "
                      "by Tristen with Claude",
            "set": about, "cards": len(ids), "ids": [min(ids), max(ids)], "ability_table": "BT09",
            "name_parts_new": parts_of[folder],
            "shop": f"tile {TILE} (engine g_extra_shop {{{TILE}, \"BT16\", 200, 9}})" if folder == "bt16" else "trial deck only",
            "engine": (f"v{V}: delete.c (action 905, event 909, condition 1065), approxfix.c filters 901 / 902 + trigger marker "
                       "0x111 + Knuckle Buster's attack list wired; Legion = his legion.c / D-Legion code") if folder == "bt16"
            else "his legion.c / D-Legion code (no new engine piece)",
            "left_out": "the tester add-on's hidden Legion heart rows (action 1948, our G engine); Egbert BT16's mate is BT17 "
                        "(text only)" if folder == "bt16" else "the tester add-on's hidden Legion heart rows (action 1948, our G engine)",
            "coverage": f"coverage_{folder}.md: how each ability is built and what an approximation leaves out"})


def patch_engine():
    src = UP / "engine"
    shutil.copyfile(OURS / "delete.c", src / "delete.c")
    d = (src / "delete.c").read_text(encoding="utf-8")
    old = (" * OWNER, LIVE, GUARDED, CHECK, elog, g_test_game). NOT INSTALLED: written for vintage_bt16, which the user keeps out of the\n"
           " * game for now and checks in vgsim only (vgsim mirrors these numbers).\n")
    if old in d:   # stale note of ours: the file has been in the tester pack since 1.6
        d = d.replace(old, " * OWNER, LIVE, GUARDED, CHECK, elog, g_test_game). Used by vintage BT16 (PR by Tristen).\n")
    (src / "delete.c").write_bytes(d.encode("utf-8"))
    p = src / "vgdd2_engine.c"
    t = p.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in t else "\n"
    t = t.replace("\r\n", "\n")

    def sub(old, new):
        nonlocal t
        if t.count(old) != 1:
            raise SystemExit(f"his engine changed, anchor found {t.count(old)}x: {old[:80]!r}")
        t = t.replace(old, new)
    sub(re.search(r'#define ENGINE_VERSION "([^"]+)"', t).group(0), f'#define ENGINE_VERSION "{V}"')
    sub(" * Every custom code path runs under __try (GUARDED)",
        f" * v{V} (PR by Tristen: vintage TD14 / BT16 / TD16): delete.c = Link Joker \"delete\": action 905 (the opponent's\n"
        " *  vanguards are deleted: face down, unusable abilities, visible to both players, face up at the end of their owner's\n"
        " *  turn), event 909 \"your opponent's vanguard is deleted\" (before oppbind's 900-909), condition 1065 \"your opponent has a\n"
        " *  deleted vanguard\"; approxfix.c wired: filters 901 / 902, trigger marker 0x111 (Dracokid / Haoka), dzbt11_e3.c attack\n"
        f" *  list for the unit approxfix.c's slot 3 notes (Knuckle Buster); shop row {TILE} BT16 (D-PR-2025 / CUSTOM move to\n"
        f" *  {TILE + 1} / {TILE + 2}).\n"
        " * Every custom code path runs under __try (GUARDED)")
    anchor = "static uint8_t declare_condition(void *ctx, uint16_t kind);   /* v10.6.43 declare.c: conditions 1050-1053 */\n"
    sub(anchor, anchor +
        f"static void delete_effect(uint16_t player, uint8_t *targets);        /* v{V} delete.c: action 905 */\n"
        f"static uint8_t delete_condition(void *ctx);                          /* v{V} delete.c: condition 1065 */\n"
        f"static uint8_t delete_dispatch(uint8_t *self, uint8_t *extra);       /* v{V} delete.c: event 909 */\n"
        f"static void delete_turn_end(uint16_t player);                       /* v{V} delete.c: face up again */\n"
        f"static uint8_t approxfix_filter(void *card, int32_t type, int32_t value);   /* v{V} approxfix.c: filters 901 / 902 */\n"
        f"static uint8_t approxfix_marker_front(uint8_t *self, uint8_t *extra);       /* v{V} approxfix.c: marker 0x111 */\n"
        f"static int approxfix_multibattle(uint8_t *attacker);                        /* v{V} approxfix.c: Knuckle Buster */\n")
    sub("            if (hi == 0x101) r = r && extra && OWNER(extra) != OWNER(self);\n",
        "            if (hi == 0x101) r = r && extra && OWNER(extra) != OWNER(self);\n"
        f"            if (hi == 0x111) r = r && approxfix_marker_front(self, extra);   /* v{V}: the opponent's front-row card, your turn (approxfix.c) */\n")
    sub("    if (type == 130) return b12_filter(rec ? LIVE(rec) : NULL, value);   /* v10.6.44 BT12 E1: not attacking / boosting */\n",
        "    if (type == 130) return b12_filter(rec ? LIVE(rec) : NULL, value);   /* v10.6.44 BT12 E1: not attacking / boosting */\n"
        f"    if (type == 901 || type == 902) return approxfix_filter(rec ? LIVE(rec) : NULL, type, value);   /* v{V}: approxfix.c */\n")
    sub("    if (*(int16_t *)pair == 130) { add_criterion(query, 130, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* v10.6.44 BT12 E1 */\n",
        "    if (*(int16_t *)pair == 130) { add_criterion(query, 130, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* v10.6.44 BT12 E1 */\n"
        f"    if (*(int16_t *)pair == 901 || *(int16_t *)pair == 902) {{ add_criterion(query, *(int16_t *)pair, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }}   /* v{V}: approxfix.c */\n")
    sub("    if (crit && crit[0] == 130) return b12_filter(card, crit[2]);   /* v10.6.44 BT12 E1 */\n",
        "    if (crit && crit[0] == 130) return b12_filter(card, crit[2]);   /* v10.6.44 BT12 E1 */\n"
        f"    if (crit && (crit[0] == 901 || crit[0] == 902)) return approxfix_filter(card, crit[0], crit[2]);   /* v{V}: approxfix.c */\n")
    m = re.search(r"    if \(kind >= 1050 && kind <= 1053\) return declare_condition\(ctx, kind\);[^\n]*\n", t)
    t = t[:m.start()] + f"    if (kind == 1065) return delete_condition(ctx);              /* v{V}: your opponent has a deleted vanguard (delete.c) */\n" + t[m.start():]
    sub("    int16_t action = eff ? *(int16_t *)(eff + 0x68) : 0;\n",
        "    int16_t action = eff ? *(int16_t *)(eff + 0x68) : 0;\n"
        f"    if (action == 905) {{ delete_effect(a, targets); return NULL; }}  /* v{V}: delete the opponent's vanguards (delete.c) */\n")
    line = "    if (ev >= 630 && ev <= 639) return lbt02_e4_dispatch(self, trig, ev, extra, list);   /* DZ-LBT02 E4: 630 is resolved by the trigger check, never as an event */\n"
    sub(line, line + f"    if (ev == 909) return delete_dispatch(self, extra);      /* v{V}: your opponent's vanguard is deleted (delete.c), before oppbind's 900-909 */\n")
    line = '    if (ev == 70) GUARDED("Bomb markers at end of turn", mk_turn_end(player));   /* markers.c */\n'
    sub(line, line + f'    if (ev == 70) GUARDED("delete: end of turn", delete_turn_end(player));        /* v{V}: delete.c */\n')
    sub('#include "roomlist.c"', f'#include "delete.c"       /* v{V}: Link Joker delete (BT16 PR) */\n#include "roomlist.c"')
    m = re.search(r"static void install_room_list\(void\);[^\n]*\n", t)
    t = t[:m.start()] + "static void install_delete(void);\nstatic void self_test_delete(void);\nstatic void delete_fight_reset(void);\n" + t[m.start():]
    m = re.search(r"    install_room_list\(\);[^\n]*\n", t)
    t = t[:m.start()] + f"    install_delete();        /* v{V} */\n" + t[m.start():]
    sub("    b11e2_fight_reset();   /* dzbt11_e2.c */\n", "    b11e2_fight_reset();   /* dzbt11_e2.c */\n"
        f"    delete_fight_reset();   /* v{V} */\n")
    m = re.search(r"    self_test_room_list\(\);[^\n]*\n", t)
    t = t[:m.start()] + f"    self_test_delete();      /* v{V} */\n" + t[m.start():]
    last = re.search(r'    \{75, "DZ-BT13", 300, 4\},[^\n]*\n', t)
    if not last:
        raise SystemExit("his shop table changed (DZ-BT13 row 75 not found)")
    t = t[:last.start()] + '    {75, "DZ-BT13", 300, 4},    /* v10.6.213 fan set DZ-BT13 Parallactic Clash: 300 VP, DZ-BT tab */\n' + \
        f'    {{{TILE}, "BT16", 200, 9}},       /* v{V} vintage BT16 (Tristen): tab 9 ({TILE + 1} D-PR-2025, {TILE + 2} CUSTOM) */\n' + t[last.end():]
    sub("#define EXTRA_SHOP_MAX 25\n", "#define EXTRA_SHOP_MAX 26\n")
    p.write_bytes(t.replace("\n", nl).encode("utf-8"))
    for name, old, new in (
            ("dzbt11_e3.c", "    if (me > 1 || !b3_has_part(attacker, B3_PART_SUPERBIA)) return;",
             f"    if (me > 1 || !(b3_has_part(attacker, B3_PART_SUPERBIA) || approxfix_multibattle(attacker))) return;   /* v{V}: Knuckle Buster (approxfix.c) */"),
            ("privhands.c", "static uint8_t ph_vis_hook(int16_t viewer, uint8_t *card)\n{\n    __try {\n",
             f"static int delete_noted(const void *card);   /* v{V}: delete.c */\n"
             "static uint8_t ph_vis_hook(int16_t viewer, uint8_t *card)\n{\n    __try {\n"
             f"        if (delete_noted(card)) return 1;   /* v{V}: a deleted vanguard can be looked at */\n"),
            ("oppbind.c", "Events 901-904 and 909 are reserved; 905-907 are otherev.c (v10.6.95), 908 legion.c (v10.6.192). */",
             f"Events 901-904 are reserved; 905-907 are otherev.c (v10.6.95), 908 legion.c (v10.6.192), 909 delete.c (v{V}). */"),
            ("oppbind.c", "    CHECK(oppbind_dispatch(self, trig, 901, rec, NULL) == 0 && disp_hook(self, trig, 909, rec, NULL) == 0,\n"
                          "          \"901-909: reserved, never match\");",
             "    CHECK(oppbind_dispatch(self, trig, 901, rec, NULL) == 0 && disp_hook(self, trig, 904, rec, NULL) == 0,\n"
             f"          \"901-904: reserved, never match (909 delete.c since v{V})\");")):
        f = src / name
        c = f.read_bytes().decode("utf-8")
        fnl = "\r\n" if "\r\n" in c else "\n"
        c = c.replace("\r\n", "\n")
        if c.count(old) != 1:
            raise SystemExit(f"{name}: anchor found {c.count(old)}x")
        f.write_bytes(c.replace(old, new).replace("\n", fnl).encode("utf-8"))
    af = src / "approxfix.c"     # its header says these parts are not wired here: now they are
    c = af.read_bytes().decode("utf-8")
    if " * WIRED HERE: only action 909 and conditions 1068-1070 (eff_hook / cond_hook)." not in c:
        raise SystemExit("approxfix.c: its WIRED HERE line changed")
    af.write_bytes(c.replace(" * WIRED HERE: only action 909 and conditions 1068-1070 (eff_hook / cond_hook).",
                             f" * WIRED HERE: action 909 and conditions 1068-1070 (eff_hook / cond_hook); since v{V} (BT16 PR) also filters\n"
                             " * 901 / 902, marker 0x111 and the dzbt11_e3.c attack-list call (the notes below on what is not wired are older).", 1).encode("utf-8"))
    readme = src / "README.md"
    if readme.exists():
        raw = readme.read_bytes().decode("utf-8")
        rnl = "\r\n" if "\r\n" in raw else "\n"
        r = raw.replace("\r\n", "\n")
        r += (f"\nv{V}: vintage TD14 / BT16 / TD16 (GitHub PR, fan contribution by Tristen). `delete.c`: Link Joker delete (action 905, "
              "event 909, condition 1065; privhands.c shows a deleted vanguard to both players). `approxfix.c`: filters 901 / 902, "
              f"trigger marker 0x111 and the Knuckle Buster attack list wired. Shop: g_extra_shop {{{TILE}, \"BT16\", 200, 9}}, "
              "EXTRA_SHOP_MAX 25 -> 26.\n")
        readme.write_bytes(r.replace("\n", rnl).encode("utf-8"))
    return src


def check_engine(src):
    """our numbers outside his declared blocks, his cl line, then the self test (selftest.exe, as make_addon_engine)"""
    pkg = Path(os.environ.get("TEMP", str(WORK / "output"))) / "bt16_pr_pkg"
    if pkg.exists():
        shutil.rmtree(pkg)
    (pkg / "source").mkdir(parents=True)
    shutil.copytree(src, pkg / "source" / "engine", ignore=shutil.ignore_patterns("*.obj", "*.exp", "*.lib", "*.dll"))
    mae.OUR_FILES = ("delete.c",)
    v_tag = f"v{V}"
    eng = (src / "vgdd2_engine.c").read_text(encoding="utf-8").replace(f"/* {v_tag}", f"/* +{v_tag}")
    (pkg / "source" / "engine" / "vgdd2_engine.c").write_text(eng, encoding="utf-8")
    mae.our_numbers_outside_his_blocks(pkg, pkg / "source" / "engine", v_tag)
    out = WORK / "output" / "upstream_bt16_engine"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    build_src = out / "src"
    shutil.copytree(src, build_src, ignore=shutil.ignore_patterns("*.obj", "*.exp", "*.lib", "*.dll"))
    mae.build(build_src, out)
    log = out / "selftest.log"
    subprocess.run([str(WORK / "output" / "addon" / "engine" / "selftest.exe"), str(out / "dinput8.dll"), str(GAME / "VGDD2.exe"),
                    str(log)], capture_output=True)
    text = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    fails = [ln for ln in text.splitlines() if "FAIL" in ln]
    summary = [ln for ln in text.splitlines() if "self test" in ln.lower() and ("failed" in ln or "checks" in ln)]
    print("engine self test:", summary[-1:] or text.splitlines()[-1:], f"{len(fails)} FAIL lines")
    for ln in fails[:10]:
        print("  ", ln)
    if "delete" not in text.lower():
        raise SystemExit("self test log does not mention delete.c")
    return not fails


def proof(rows):
    """His build_ability on the retail archive == our build's rows (heart rows, action 1948, are ours only and skipped)."""
    arc = modtool.Archive(str(PRISTINE))
    size = 7144
    ours = {}
    for mod in {m for *_, m in rows}:
        rb = (WORK / "output" / "test_mods" / mod / "compiled" / "ability_rows.bin").read_bytes()
        for k in range(len(rb) // size):
            row = rb[k * size:(k + 1) * size]
            ours.setdefault(struct.unpack_from("<I", row, 0)[0], []).append(row)
    same = diff = 0
    bad, count_bad = [], []
    for code, cid, conv, _ in rows:
        mine = [r for r in ours.get(cid, []) if "action 1948" not in modtool.engine_features(bytearray(r))]
        ab = conv.get("abilities") or []
        if len(ab) != len(mine):
            count_bad.append(f"{code} {len(ab)} vs {len(mine)}")
        for index, a in enumerate(ab):
            row, _ = modtool.build_ability(arc, a, cid, index)
            if index < len(mine) and bytes(row) == bytes(mine[index]):
                same += 1
            else:
                diff += 1
                bad.append(f"{code}#{index}")
    print(f"proof: {same} rows byte-identical to our builds, {diff} differ {bad[:10]}, row counts differ: {count_bad[:10]}")
    return diff == 0 and not count_bad


def main():
    if git("status", "--porcelain"):
        raise SystemExit("the worktree has uncommitted changes")
    rows, parts_of = cards()
    order = packs()
    patch_modtool()
    patch_package()
    registry(rows, parts_of)
    src = patch_engine()
    ok = proof(rows)
    ok = check_engine(src) and ok
    print(f"{len(rows)} specs on {git('branch', '--show-current')}; new parts {parts_of}; packs from tile {TILE}: {order}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
