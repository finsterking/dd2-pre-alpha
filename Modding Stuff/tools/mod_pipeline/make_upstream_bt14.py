"""PR 2: BT14 + EB06 + EB09 into the author's repo clone (Modding Stuff/authors_repo/VGDD2-Fan-Mod), in their layout, on branch
vintage-bt14-eb06-eb09 off origin/main. Cards as the tester add-on converts them (make_tester_addon.convert: hidden rows, tokens,
no pinned choice labels), placed as make_upstream_bt13.py placed BT13: cards/<set>/NNN_slug.json, cards/<set>_sp/SNN_slug.json,
art/<set>/printed (Git LFS), the set's name parts on its first card, packs/packs.json (tiles 66-68 before D-PR-2025 / CUSTOM),
cards/<set>/_data (registry + coverage). Engine: only what these rows use (patch_engine, below). Nothing is pushed.

python -E -X utf8 make_upstream_bt14.py          then check_upstream_bt14.py (rows vs our mods, their engine build + self test)
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = HERE.parents[2]
UP = WORK / "authors_repo" / "VGDD2-Fan-Mod"
OURS = GAME / "mods" / "shared" / "native" / "donor_bt10_111"
BRANCH = "vintage-bt14-eb06-eb09"
sys.path.insert(0, str(WORK / "tools" / "addon"))
import make_tester_addon as ta  # noqa: E402

SOURCE = "fan contribution BT14 + EB06 + EB09 (Tristen with Claude, vintage_bt14 {bt14} / vintage_eb06_eb09 {eb06}, 2026-11-12)"
# (set prefix, our sets dir, our mod, their folder, pack tile, sort, featured, rates_from, logo, art, sets dir of the pack art)
SETS = [("BT14", "bt14", "vintage_bt14", "bt14", 66, 1014, ["BT14/001", "BT14/002", "BT14/006"], "BT09", "bt14_logo.png", "bt14_pack.png"),
        ("EB06", "eb06", "vintage_eb06_eb09", "eb06", 67, 1105, ["EB06/001", "EB06/002", "EB06/003"], "EB05", "eb06_logo.png", "eb06_pack.png"),
        ("EB09", "eb06", "vintage_eb06_eb09", "eb09", 68, 1108, ["EB09/001", "EB09/002", "EB09/003"], "EB05", "eb09_logo.png", "eb09_pack.png")]
ADDON_TILE = {"BT14": 68, "EB06": 69, "EB09": 70}      # our shop-table tiles (texts in mods/shared), make_tester_addon.PACKS
OUR_FILES = ("eb09.c", "oncebattle.c", "otherev.c", "namesel.c", "approxfix.c")
V = "10.6.95"


def git(*args):
    return subprocess.run(["git", "-C", str(UP), *args], capture_output=True, text=True, check=True).stdout.strip()


def version(mod):
    return json.loads((GAME / "mods" / mod / "mod.json").read_text(encoding="utf-8-sig"))["version"]


def write_json(path, data, indent=2):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as out:
        json.dump(data, out, ensure_ascii=False, indent=indent)
        out.write("\n")


def cards():
    source = SOURCE.format(bt14=version("vintage_bt14"), eb06=version("vintage_eb06_eb09"))
    n, ids = 0, {}
    for prefix, d, mod, folder, *_ in SETS:
        info = json.loads((GAME / "mods" / mod / "mod.json").read_text(encoding="utf-8-sig"))
        parts = info.get("name_parts") or {}
        tokens = {t["card_id"]: t for t in info.get("tokens") or []}
        built = {c["card_number"] for c in json.loads((GAME / "mods" / mod / "data" / "cards.json").read_text(encoding="utf-8-sig"))}
        paths = sorted((p for p in (WORK / "sets" / d / "cards").glob("*/*.json") if p.name.startswith(prefix + "_")),
                       key=lambda p: p.name)          # by code (BT14_001_...), not by clan folder: parts go on BT14/001
        by_code = {json.loads(p.read_text(encoding="utf-8"))["code"]: json.loads(p.read_text(encoding="utf-8")) for p in paths}
        first = True
        for path in paths:
            spec = by_code[json.loads(path.read_text(encoding="utf-8"))["code"]]
            if spec["code"] not in built:
                raise SystemExit(f"{spec['code']} is not in our mod {mod}")
            conv = ta.convert(spec, by_code)
            if ta.abilities_without_from(conv):
                raise SystemExit(f"{spec['code']}: abilities without \"from\" (their installer stops on them)")
            for ch in conv.get("choices") or []:
                ch.pop("label_ids", None)     # their installer numbers labels itself (any pinned number of ours can be taken)
            if spec["id"] in tokens:
                conv["token"] = {k: tokens[spec["id"]][k] for k in ("row", "count", "position", "kind")}
            sp = spec["code"].split("/")[1].startswith("S")
            setlow = folder
            printed = UP / "art" / setlow / "printed"
            printed.mkdir(parents=True, exist_ok=True)
            for key in ("art", "art_jp"):
                if spec.get(key):
                    src = (path.parent / spec[key]).resolve()
                    shutil.copyfile(src, printed / src.name)
                    conv[key] = Path("../../art", setlow, "printed", src.name).as_posix()
            if first and parts:               # the set's name parts ride on its first card (as BT13/001)
                items, conv = list(conv.items()), {}
                for k, v in items:
                    if k == "abilities":
                        conv["name_parts"] = parts
                    conv[k] = v
            first = False
            conv["_source"] = source
            write_json(UP / "cards" / (folder + ("_sp" if sp else "")) / path.name.split("_", 1)[1], conv)
            ids.setdefault(prefix, []).append(spec["id"])
            n += 1
    return n, ids


def packs(ids):
    packs_path = UP / "packs" / "packs.json"
    raw = packs_path.read_text(encoding="utf-8")
    data = json.loads(raw)
    data["packs"] = [p for p in data["packs"] if p["code"] not in {s[0] for s in SETS}]
    at = next(k for k, p in enumerate(data["packs"]) if "shop" not in p)
    for prefix, d, mod, folder, tile, sort, featured, rates, logo, art in reversed(SETS):
        for f in (logo, art):
            shutil.copyfile(WORK / "sets" / d / "pack" / f, UP / "packs" / f)
        name, desc = ({k: v.replace("", "\n") for k, v in t.items()} for t in ta.shop_texts(ADDON_TILE[prefix]))   # their line break
        price, tab = (200, 9) if prefix.startswith("BT") else (200, 10)
        data["packs"].insert(at, {
            "code": prefix, "sort": sort, "cards": [prefix + "/"], "logo": logo, "name": name, "description": desc,
            "shop": {"art": art, "featured": featured, "rates_from": rates,
                     "_about": f"vintage {'booster like BT10-BT13' if tab == 9 else 'extra booster like EB07 / EB08'} ({price} VP, "
                               f"shop tab {tab}): engine g_extra_shop {{{tile}, \"{prefix}\", {price}, {tab}}} (engine v{V}); listed "
                               f"before D-PR-2025 and CUSTOM so it is tile {tile} (filter-only tiles after every sold pack); art = "
                               f"the contributor's pack picture, rates copied per rarity group from {rates}"}})
    write_json(packs_path, data, indent=1 if "\n \"" in raw[:200] else 2)
    return [p["code"] for p in data["packs"][at:]]


def registry(ids):
    for prefix, d, mod, folder, tile, *_ in SETS:
        data = UP / "cards" / folder / "_data"
        data.mkdir(parents=True, exist_ok=True)
        cov = WORK / "sets" / d / "_data" / "coverage.md"
        if cov.exists() and folder == d:          # EB06 + EB09 share one coverage note: it sits with EB06
            shutil.copyfile(cov, data / f"coverage_{d}.md")
        info = json.loads((GAME / "mods" / mod / "mod.json").read_text(encoding="utf-8-sig"))
        write_json(data / "registry.json", {
            "source": "DingDongDB (official EN/JP names, texts, stats) + official card images; abilities built from real game rows "
                      "by Tristen with Claude",
            "set": prefix, "cards": len(ids[prefix]), "ids": [min(ids[prefix]), max(ids[prefix])],
            "ability_table": "BT09",
            "name_parts_new": info.get("name_parts") or {},
            "shop": f"tile {tile} (engine g_extra_shop {{{tile}, \"{prefix}\", 200, {9 if prefix.startswith('BT') else 10}}})",
            "engine": "see the PR text: eb09.c, oncebattle.c, otherev.c, namesel.c, approxfix.c (turn slots only)",
            "coverage": f"{'' if folder == d else f'../../{d}/_data/'}coverage_{d}.md: how each ability is built and what an "
                        "approximation leaves out"})


def patch_engine():
    src = UP / "engine"
    p = src / "vgdd2_engine.c"
    t = p.read_text(encoding="utf-8")

    def sub(old, new):
        nonlocal t
        if t.count(old) != 1:
            raise SystemExit(f"their engine changed, anchor found {t.count(old)}x: {old[:80]!r}")
        t = t.replace(old, new)
    m = re.search(r'#define ENGINE_VERSION "([^"]+)"', t)
    sub(m.group(0), f'#define ENGINE_VERSION "{V}"')
    sub(" * Every custom code path runs under __try (GUARDED)",
        f" * v{V} (PR by Tristen: vintage BT14 / EB06 / EB09): shop rows 66 BT14 (tab 9), 67 EB06, 68 EB09 (tab 10), EXTRA_SHOP_MAX 19\n"
        " *  (D-PR-2025 / CUSTOM move to 69 / 70); eb09.c (action 226: Nouvelle Vague nullifies the opponent's trigger effects;\n"
        " *  condition 1060 this unit's critical; its 1061 is not wired, no row uses it); oncebattle.c (condition 1063 / action 904: once per\n"
        " *  battle slots, BT14/004 Yatagarasu); otherev.c (events 905-907: another unit's 307 / 395 / 192, fired from markers.c;\n"
        " *  BT14/056 Dolgal, BT14/069 / 072 Myth Guards; 910 is dispatched too, no row uses it here); namesel.c (zone low 0xF6:\n"
        " *  the first chosen card's name, BT14/019 Master Wisteria); approxfix.c turn slots only (action 909, conditions\n"
        " *  1068-1070: EB09/002 Cruel Dragon). approxfix.c's filters 901 / 902, zone lows 0xE0 / 0xE1 and marker 0x111 are in\n"
        " *  the file (its self test runs them) but NOT wired here, and its mid hook (install_approxfix) is NOT installed: rows\n"
        " *  of later sets use them.\n"
        " * Every custom code path runs under __try (GUARDED)")
    # shop rows after BT13's (its comment runs over 3 lines), before the table's end
    i = t.index('    {65, "BT13", 200, 9},')
    j = t.index("};", i)
    t = (t[:j] + f'    {{66, "BT14", 200, 9}},       /* v{V} vintage fan set (Tristen): vintage tab 9 */\n'
         f'    {{67, "EB06", 200, 10}},      /* v{V} vintage extra booster (Tristen): tab 10 = EB01-EB08\'s */\n'
         f'    {{68, "EB09", 200, 10}},      /* v{V} vintage extra booster (Tristen): tab 10 */\n' + t[j:])
    sub("#define EXTRA_SHOP_MAX 16\n", "#define EXTRA_SHOP_MAX 19\n")
    anchor = "static uint8_t declare_condition(void *ctx, uint16_t kind);   /* v10.6.43 declare.c: conditions 1050-1053 */"
    sub(anchor, anchor + "\n" +
        f"static uint8_t eb09_condition(void *ctx, int count, uint16_t cmp);   /* v{V} eb09.c: condition 1060 */\n"
        f"static int eb09_nullify(uint8_t *targets);                          /* v{V} eb09.c: action 226 */\n"
        "static void install_eb09(void);\nstatic void self_test_eb09(void);\n"
        f"static uint8_t oncebattle_condition(void *ctx, int count);              /* v{V} oncebattle.c: condition 1063 */\n"
        f"static void oncebattle_mark(uint16_t player, const uint8_t *eff);        /* v{V} oncebattle.c: action 904 */\n"
        "static void self_test_oncebattle(void);\nstatic void oncebattle_fight_reset(void);\n"
        f"static void otherev_event(uint16_t player, uint16_t ev, uint8_t *card, void *list);   /* v{V} otherev.c: 905-907 */\n"
        f"static uint8_t otherev_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list);\n"
        "static void self_test_otherev(void);\nstatic void otherev_fight_reset(void);\n"
        f"static void namesel_zone_low(uint8_t *q);                               /* v{V} namesel.c: zone low 0xF6 */\n"
        "static void install_namesel(void);\nstatic void self_test_namesel(void);\nstatic void namesel_fight_reset(void);\n"
        f"static uint8_t approxfix_condition(void *ctx, uint16_t kind, int count);   /* v{V} approxfix.c: conditions 1068-1070 */\n"
        f"static void approxfix_mark(uint16_t player, const uint8_t *eff, uint8_t *targets);   /* v{V} approxfix.c: action 909 */\n"
        "static void install_approxfix(void);\nstatic void self_test_approxfix(void);\nstatic void approxfix_fight_reset(void);")
    sub("    if (kind >= 1050 && kind <= 1053) return declare_condition(ctx, kind);",
        f"    if (kind == 1060) return eb09_condition(ctx, count, cmp);   /* v{V}: this unit's critical (eb09.c) */\n"
        f"    if (kind == 1063) return oncebattle_condition(ctx, count);   /* v{V}: slot `count` not used in this battle (oncebattle.c) */\n"
        f"    if (kind == 1068 || kind == 1069 || kind == 1070) return approxfix_condition(ctx, kind, count);   /* v{V}: turn / battle slots (approxfix.c) */\n"
        "    if (kind >= 1050 && kind <= 1053) return declare_condition(ctx, kind);")
    sub("    int16_t action = eff ? *(int16_t *)(eff + 0x68) : 0;\n",
        "    int16_t action = eff ? *(int16_t *)(eff + 0x68) : 0;\n"
        f"    if (action == 226 && eb09_nullify(targets)) return NULL;   /* v{V}: Nouvelle Vague (eb09.c) */\n"
        f"    if (action == 904) {{ oncebattle_mark(a, eff); return NULL; }}    /* v{V}: Yatagarasu, slot used in this battle (oncebattle.c) */\n"
        f"    if (action == 909) {{ approxfix_mark(a, eff, targets); return NULL; }}    /* v{V}: turn slot used (approxfix.c) */\n")
    sub("    if (ev >= 900 && ev <= 909) return oppbind_dispatch(self, trig, ev, extra, list);",
        f"    if ((ev >= 905 && ev <= 907) || ev == 910) return otherev_dispatch(self, trig, ev, extra, list);   /* v{V} otherev.c */\n"
        "    if (ev >= 900 && ev <= 909) return oppbind_dispatch(self, trig, ev, extra, list);")
    sub('        if (sel && *(uint16_t *)sel >= 0xF9 && *(uint16_t *)sel <= 0xFC) GUARDED("zone low 0xF9-0xFC", dzbt11_e5_zone_low((uint8_t *)ctx, sel, q));   /* DZ-BT11 E5 */\n',
        '        if (sel && *(uint16_t *)sel >= 0xF9 && *(uint16_t *)sel <= 0xFC) GUARDED("zone low 0xF9-0xFC", dzbt11_e5_zone_low((uint8_t *)ctx, sel, q));   /* DZ-BT11 E5 */\n'
        f'        if (sel && q && *(uint16_t *)sel == 0xF6) GUARDED("zone low 0xF6", namesel_zone_low(q));   /* v{V}: Master Wisteria (namesel.c) */\n')
    sub('#include "roomlist.c"', f'#include "eb09.c"         /* v{V}: vintage BT14 / EB06 / EB09 (Tristen) */\n#include "oncebattle.c"\n'
        '#include "otherev.c"\n#include "namesel.c"\n#include "approxfix.c"\n#include "roomlist.c"')
    sub("    install_room_list();", f"    install_eb09();          /* v{V} */\n    install_namesel();\n"
        "    (void)install_approxfix;  /* its in-battle mid hook (zone low 0xE1) is not installed: no row of this version uses it */\n"
        "    install_room_list();")
    sub("    b11e2_fight_reset();   /* dzbt11_e2.c */\n", "    b11e2_fight_reset();   /* dzbt11_e2.c */\n"
        f"    oncebattle_fight_reset();   /* v{V} */\n    otherev_fight_reset();\n    namesel_fight_reset();\n    approxfix_fight_reset();\n")
    sub("    self_test_room_list();", f"    self_test_eb09();          /* v{V} */\n    self_test_oncebattle();\n    self_test_otherev();\n"
        "    self_test_namesel();\n    self_test_approxfix();\n    self_test_room_list();")
    p.write_text(t, encoding="utf-8", newline="\n")
    for f in OUR_FILES:
        c = (OURS / f).read_text(encoding="utf-8").replace("\r\n", "\n")
        if f == "eb09.c":                      # BT17's action 907 (bt17.c) rides on this hook: not part of this PR
            for a, b in (('        GUARDED("trigger check (action 907)", once = bt17_null_check(*(void **)(act + 0x1a0)));   /* v10.6.127: used up by any check */\n', ""),
                         ("        int nul = 0, once = 0;\n", "        int nul = 0;\n"), ("            if (nul || once) state = 0xe;\n", "            if (nul) state = 0xe;\n")):
                if c.count(a) != 1:
                    raise SystemExit(f"our eb09.c changed: {a.strip()!r}")
                c = c.replace(a, b)
        (src / f).write_text(c, encoding="utf-8", newline="\n")
    # markers.c: their 307 / 395 / 192 listener also fires our 905-907 (the one line of ours they lack)
    mk = src / "markers.c"
    c = mk.read_text(encoding="utf-8")
    line = f'    GUARDED("events 905-907", otherev_event(player, ev, card, list));   /* v{V}: 905 / 906 / 907 after 307 / 395 / 192 (otherev.c) */\n'
    ours = (OURS / "markers.c").read_text(encoding="utf-8").replace("\r\n", "\n")
    k = ours.index(line.replace(f"v{V}", "v10.6.92"))
    before = ours[:k].rsplit("\n", 2)[-2] + "\n"          # the line above ours in our markers.c
    if c.count(before) != 1:
        raise SystemExit(f"their markers.c changed: anchor for the otherev line found {c.count(before)}x: {before!r}")
    mk.write_text(c.replace(before, before + line), encoding="utf-8", newline="\n")
    ob = src / "oppbind.c"
    c = ob.read_text(encoding="utf-8")
    for a, b in ((" Events 901-909 are reserved. */", " Events 901-904 and 908-909 are reserved; 905-907 are otherev.c (v" + V + "). */"),):
        if c.count(a) != 1:
            raise SystemExit(f"their oppbind.c changed: {a!r}")
        c = c.replace(a, b)
    ob.write_text(c, encoding="utf-8", newline="\n")
    readme(src / "README.md")


def readme(path):
    """engine/README.md: the version paragraph after BT13's (v10.6.81) and the number-table rows after event 900's."""
    lines = path.read_text(encoding="utf-8").split("\n")
    at = next(k for k, line in enumerate(lines) if line.startswith("v10.6.81: vintage BT13"))
    lines[at + 1:at + 1] = ["", (
        f'v{V}: vintage BT14 "Brilliant Strike", EB06 "Dazzling Divas" and EB09 "Divine Dragon Progression" (GitHub PR, fan '
        'contribution by Tristen; 194 cards). Shop: g_extra_shop {66, "BT14", 200, 9}, {67, "EB06", 200, 10}, {68, "EB09", 200, 10} '
        '(D-PR-2025 69, CUSTOM 70), EXTRA_SHOP_MAX 16 -> 19. `eb09.c`: EB09/001 + S01 Dragonic Nouvelle Vague "during your turn, all of '
        "your opponent's trigger effects are nullified\" (the game's action 226 returns nothing and the trigger check's state becomes 0xe "
        "while the checked card's owner is not the turn player and the turn player's vanguard is card 17521 / 17561; the card ids are in "
        "the file), condition 1060. `oncebattle.c`: per-battle slots (action 904, condition 1063). `otherev.c`: events 905 / 906 / 907 / 910 "
        "= the game's 307 / 395 / 192 / 283 fired again from `markers.c`'s event core hook (one added line) for \"another of your units\" / "
        '"your card from the soul". `namesel.c`: zone low 0xF6. `approxfix.c`: per-turn slots (action 909, conditions 1068-1070); the '
        "file also holds filters 901 / 902, zone lows 0xE0 / 0xE1 and trigger marker 0x111 for later vintage sets, which are NOT wired into "
        "the hooks here and whose mid hook (0x14011d3e5) is NOT installed. Notes that must not outlive a fight are cleared in "
        "`engine_fight_reset` (oncebattle, otherev, namesel, approxfix).")]
    row = next(k for k, line in enumerate(lines) if line.startswith("| trigger `event` | **900** |"))
    old = "901-909 reserved, never match"
    if lines[row].count(old) != 1:
        raise SystemExit("their engine/README.md changed: the event 900 row")
    lines[row] = lines[row].replace(old, f"901-904 / 908 / 909 reserved, never match (905-907 / 910: `otherev.c`, v{V})")
    lines[row + 1:row + 1] = [
        f"| effect `action` (the game's) | **226** | (v{V}, `eb09.c`) the game's \"trigger effect of the checked card\" does nothing while the checked card's owner is not the turn player and the turn player's vanguard is Dragonic Nouvelle Vague (card ids in the file); the trigger check's state becomes 0xe (no effect) | EB09/001, S01 |",
        f"| step condition `kind` | **1060** | this unit's critical (live) compared with `count` (`count_compare` 1 >=, 2 <=, 3 >, 4 <, 5 ==, 6 !=, as 1008) (v{V}, `eb09.c`) | EB09/003, S03 |",
        f"| effect `action` | **904** | `amount` N (0-7): the effect's player used battle slot N in the current battle (turn + battle number); needs a target that exists (v{V}, `oncebattle.c`) | BT14/004, S04 |",
        "| step condition `kind` | **1063** | `count` N: battle slot N of this player was NOT used in the current battle (\"this ability cannot be used for the rest of that battle\" for rows many cards hold a copy of) | BT14/004, S04 |",
        f"| trigger `event` | **905** | another of your units' attack hits a vanguard: the game's 307 fired again, dispatched as 307 + the event card is not this card (v{V}, `otherev.c`) | BT14/056 |",
        "| | **906** | another of your units is placed on RC from the soul: the game's 395 fired again, as 905 | none yet (BT15/078) |",
        "| | **907** | your card is put into the drop zone from your soul: the game's 192 fired again; the event card is the holder's player's + the trigger filters on it | BT14/069, BT14/072 |",
        "| | **910** | your unit is placed on GC from your hand: the game's 283 fired again, dispatched as 907 | none yet (FC02/013) |",
        f"| select / condition zone low | **0xF6** | the same name as the FIRST card chosen in select 0 when it chose two or more cards, else nothing (the game's 0x1f = the LAST one) (v{V}, `namesel.c`) | BT14/019 |",
        f"| effect `action` | **909** | `amount` N (0-7): the effect's player used turn slot N this turn; the first target's live card is noted with it (v{V}, `approxfix.c`) | EB09/002, S02 |",
        "| step condition `kind` | **1068** | `count` N: turn slot N of this player was NOT used this turn | none yet |",
        "| | **1069** | `count` N: turn slot N was used this turn BY THIS CARD (the card action 909 noted) | EB09/002, S02 |",
        "| | **1070** | `count` N: battle slot N (action 904) was marked in the CURRENT battle (the opposite of 1063) | none yet |"]
    path.write_text("\n".join(lines), encoding="utf-8", newline="\n")


def main():
    if "--engine-only" in sys.argv:              # redo the engine part on the branch (engine/ restored from git first)
        patch_engine()
        return
    if git("status", "--porcelain"):
        raise SystemExit("the clone has uncommitted changes")
    git("fetch", "origin")
    if git("branch", "--list", BRANCH):
        git("checkout", BRANCH)
    else:
        git("checkout", "-b", BRANCH, "origin/main")
    n, ids = cards()
    order = packs(ids)
    registry(ids)
    patch_engine()
    print(f"{n} specs on branch {BRANCH} ({', '.join(f'{k} {len(v)}' for k, v in ids.items())}); packs from tile 66: {order}")


if __name__ == "__main__":
    main()
