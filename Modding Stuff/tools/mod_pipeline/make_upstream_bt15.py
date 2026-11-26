"""PR: vintage BT15 Infinite Rebirth into the author's repo clone (Modding Stuff/authors_repo/VGDD2-Fan-Mod), in their layout, on
branch vintage-bt15 off origin/main. Cards / packs as make_upstream_bt14.py (whose cards() and packs() run here with BT15's
SETS), plus:
  - the 18 hidden rows of BT15/005 / 006 / 008 (+ S) for FC02/018 Halcion are dropped (FC02 is not in the repo; they are the
    last rows of each card, so no index moves) and name part 404 Seeker (TD14's) is not declared;
  - BT13's Я units get back their hidden "also a <<Link Joker>> while your vanguard is card 17600 / 17606" rows (left out of
    PR 1 because BT15 was not in the repo), appended after their own abilities;
  - engine (theirs + V): lord.c, nounlock.c (action 900), winaction.c (901), facedown.c (902), redirect.c (903), diffnames.c
    (condition 1064), our dzbt11_e5.c (zone low 0xE3 Venus Luquier), our otherev.c (fires 906), our markers.c (face-down
    hook for 902 + the look-zone fix: a unit called from looked-at cards counts as from the deck, BT15/054 Zorron).
TD14 (inside our vintage_bt15) is not part of it: it needs legion.c. Nothing is pushed.

python -E -X utf8 make_upstream_bt15.py [--engine-only]      then check_upstream_bt15.py
"""
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_upstream_bt14 as base  # noqa: E402

UP, WORK, GAME, OURS, ta = base.UP, base.WORK, base.GAME, base.OURS, base.ta
BRANCH = "vintage-bt15"
V = "10.6.114"
base.SETS = [("BT15", "bt15", "vintage_bt15", "bt15", 69, 1015, ["BT15/005", "BT15/000", "BT15/002"], "BT09", "bt15_logo.png",
              "bt15_pack.png")]
base.ADDON_TILE = {"BT15": 70}
base.SOURCE = "fan contribution BT15 (Tristen with Claude, vintage_bt15 {bt14}, 2026-11-14)"
base.version = (lambda f: lambda mod: f("vintage_bt15"))(base.version)     # SOURCE.format(bt14=...) names our BT15 version
COPY = ("lord.c", "nounlock.c", "winaction.c", "facedown.c", "redirect.c", "diffnames.c", "dzbt11_e5.c", "otherev.c", "markers.c")
BT13_ROWS = ("17600", "17606")


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def trim_bt15():
    """Drop the Halcion rows (FC02 is not in the repo) and part 404 from the exported BT15 cards."""
    dropped = 0
    for folder in ("bt15", "bt15_sp"):
        for p in sorted((UP / "cards" / folder).glob("*.json")):
            card = read(p)
            ab = card["abilities"]
            keep = [a for a in ab if "FC02/" not in a.get("_note", "")]
            if len(keep) != len(ab):
                if ab[:len(keep)] != keep:
                    raise SystemExit(f"{card['code']}: the FC02 rows are not the last ones")
                dropped += len(ab) - len(keep)
                card["abilities"] = keep
            if card.get("name_parts"):
                card["name_parts"].pop("404", None)
            base.write_json(p, card)
    return dropped


def bt13_rows():
    """Our hidden 17600 / 17606 rows of each BT13 Я unit, appended to the author's card of the same code."""
    ours = {}
    for p in (WORK / "sets" / "bt13" / "cards").glob("*/*.json"):
        spec = read(p)
        if any(r in a.get("_note", "") for a in spec.get("abilities") or [] for r in BT13_ROWS):
            ours[spec["code"]] = spec
    n = 0
    for folder in ("bt13", "bt13_sp"):
        for p in sorted((UP / "cards" / folder).glob("*.json")):
            card = read(p)
            spec = ours.get(card["code"])
            if not spec:
                continue
            conv = ta.convert(spec, {spec["code"]: spec})
            rows = [a for a in conv["abilities"] if a.get("_hidden") and any(r in a.get("_note", "") for r in BT13_ROWS)]
            if any(a.get("_note") == r.get("_note") for a in card["abilities"] for r in rows):
                continue                                  # already there (rerun)
            for r in rows:
                r.pop("label_ids", None)
            card["abilities"] += rows
            base.write_json(p, card)
            n += len(rows)
    if n != 2 * len(ours):
        raise SystemExit(f"BT13: {n} rows for {len(ours)} cards")
    return n


def registry(ids):
    data = UP / "cards" / "bt15" / "_data"
    data.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(WORK / "sets" / "bt15" / "_data" / "coverage.md", data / "coverage_bt15.md")
    info = json.loads((GAME / "mods" / "vintage_bt15" / "mod.json").read_text(encoding="utf-8-sig"))
    parts = {k: v for k, v in (info.get("name_parts") or {}).items() if k != "404"}
    base.write_json(data / "registry.json", {
        "source": "DingDongDB (official EN/JP names, texts, stats) + official card images; abilities built from real game rows "
                  "by Tristen with Claude",
        "set": "BT15", "cards": len(ids["BT15"]), "ids": [min(ids["BT15"]), max(ids["BT15"])],
        "ids_note": "BT15/NNN = 17600 + NNN, BT15/SNN = 17720 + NN",
        "ability_table": "BT09",
        "name_parts_new": {k: v for k, v in parts.items() if int(k) >= 400},
        "name_parts_used": sorted(parts, key=int),
        "shop": 'tile 69 (engine g_extra_shop {69, "BT15", 200, 9})',
        "engine": f"v{V}: lord.c, nounlock.c (action 900), winaction.c (901), facedown.c (902), redirect.c (903), diffnames.c "
                  "(condition 1064), zone low 0xE3 (dzbt11_e5.c), event 906 fired (otherev.c), markers.c face-down + look-zone",
        "left_out": "FC02/018 Halcion's hidden rows on BT15/005 / 006 / 008 (+ S): FC02 is not in this repo; TD14 (needs legion.c)",
        "coverage": "coverage_bt15.md: how each ability is built and what an approximation leaves out"})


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
        f" * v{V} (PR by Tristen: vintage BT15 Infinite Rebirth): shop row 69 BT15 (tab 9), EXTRA_SHOP_MAX 20 (D-PR-2025 / CUSTOM\n"
        " *  move to 70 / 71); nounlock.c action 900 (Omega Glendios #1: your opponent's locked cards are not unlocked at their\n"
        " *  end phase), winaction.c action 901 (Omega Glendios #0: you win the game), facedown.c action 902 (Cold Death Dragon:\n"
        " *  put on RC, not called = no placement events; markers.c rcplaced hook), redirect.c action 903 (Rubidium: the attacked\n"
        " *  unit becomes the chosen Я rear-guard), diffnames.c condition 1064 (different card names), lord.c (Lord honours\n"
        " *  \"is also a <<clan>>\": Glendios' Я rear-guards may attack), zone low 0xE3 (dzbt11_e5.c: total grade with a fixed X,\n"
        " *  Venus Luquier), otherev.c fires 906 after 395 (Upright Lion), markers.c look-zone fix (a unit called from among\n"
        " *  looked-at cards is placed \"from the deck\": event 210, BT15/054 Zorron).\n"
        " * Every custom code path runs under __try (GUARDED)")
    i = t.index('    {68, "EB09", 200, 10},')
    j = t.index("};", i)
    t = t[:j] + f'    {{69, "BT15", 200, 9}},       /* v{V} vintage fan set (Tristen): vintage tab 9 */\n' + t[j:]
    sub("#define EXTRA_SHOP_MAX 19\n", "#define EXTRA_SHOP_MAX 20\n")
    anchor = "static uint8_t declare_condition(void *ctx, uint16_t kind);   /* v10.6.43 declare.c: conditions 1050-1053 */\n"
    sub(anchor, anchor +
        f"static int lord_condition(void *ctx, uint8_t *r);                  /* v{V}, lord.c: kind 5 on zone 0x10095 */\n"
        f"static void nounlock_effect(uint16_t player);                      /* v{V}, nounlock.c: action 900 */\n"
        f"static int win_effect(uint16_t player);                            /* v{V}, winaction.c: action 901 */\n"
        f"static void facedown_effect(uint8_t *targets);                     /* v{V}, facedown.c: action 902 */\n"
        f"static int redirect_effect(uint8_t *targets);                      /* v{V}, redirect.c: action 903 */\n"
        f"static uint8_t diffnames_condition(void *ctx, void *a2, uint8_t *sel, int count, uint16_t cmp);   /* v{V}, diffnames.c: condition 1064 */\n"
        "static void install_diffnames(void);\nstatic void diffnames_fight_reset(void);\n")
    line = "        if (sel && q && *(uint16_t *)sel == 0xF7) GUARDED(\"zone low 0xF7\", namesel_zone_low_every(q));   /* v10.6.95: any chosen card's name, Master Wisteria (namesel.c) */\n"
    sub(line, line + f'        if (sel && *(uint16_t *)sel == 0xE3) GUARDED("zone low 0xE3", dzbt11_e5_zone_low((uint8_t *)ctx, sel, q));   /* v{V}: Venus Luquier (dzbt11_e5.c) */\n')
    sub("    if (kind >= 1050 && kind <= 1053) return declare_condition(ctx, kind);",
        f"    if (kind == 1064) return diffnames_condition(ctx, a2, sel, count, cmp);   /* v{V}: different card names (diffnames.c) */\n"
        "    if (kind >= 1050 && kind <= 1053) return declare_condition(ctx, kind);")
    sub("    if (kind < 1000) return dzbt11_e4_counted_cond(ctx, a2, a3, a4, kind, sel, subj, count, cmp);",
        f"    if (kind == 5 && sel && *(uint32_t *)sel == 0x10095) {{   /* v{V}: Lord with \"is also a <<clan>>\" units (lord.c) */\n"
        "        uint8_t lr = 0;\n"
        "        if (lord_condition(ctx, &lr)) return lr;\n"
        "    }\n"
        "    if (kind < 1000) return dzbt11_e4_counted_cond(ctx, a2, a3, a4, kind, sel, subj, count, cmp);")
    sub("    int16_t action = eff ? *(int16_t *)(eff + 0x68) : 0;\n",
        "    int16_t action = eff ? *(int16_t *)(eff + 0x68) : 0;\n"
        f"    if (action == 900) {{ nounlock_effect(a); return NULL; }}   /* v{V}: Omega Glendios #1 (nounlock.c) */\n"
        f"    if (action == 901) {{ win_effect(a); return NULL; }}        /* v{V}: Omega Glendios #0, you win (winaction.c) */\n"
        f"    if (action == 902) {{ facedown_effect(targets); return NULL; }}   /* v{V}: Cold Death Dragon (facedown.c) */\n"
        f"    if (action == 903) {{ redirect_effect(targets); return NULL; }}   /* v{V}: Rubidium (redirect.c) */\n")
    sub('#include "roomlist.c"', f'#include "lord.c"         /* v{V}: vintage BT15 (Tristen) */\n#include "nounlock.c"\n'
        '#include "winaction.c"\n#include "facedown.c"\n#include "redirect.c"\n#include "diffnames.c"\n#include "roomlist.c"')
    sub("static void install_room_list(void);",
        "static void install_lord(void);\nstatic void self_test_lord(void);\n"
        "static void install_nounlock(void);\nstatic void self_test_nounlock(void);\nstatic void nounlock_fight_reset(void);\n"
        "static void install_winaction(void);\nstatic void self_test_winaction(void);\n"
        "static void self_test_facedown(void);\nstatic void facedown_fight_reset(void);\nstatic void self_test_redirect(void);\n"
        "static void self_test_diffnames(void);\nstatic void install_room_list(void);")
    sub("    install_room_list();", f"    install_lord();          /* v{V} */\n    install_nounlock();\n    install_winaction();\n"
        "    install_diffnames();\n    install_room_list();")
    sub("    b11e2_fight_reset();   /* dzbt11_e2.c */\n", "    b11e2_fight_reset();   /* dzbt11_e2.c */\n"
        f"    nounlock_fight_reset(); /* v{V} */\n    facedown_fight_reset();\n    diffnames_fight_reset();\n")
    sub("    self_test_room_list();", f"    self_test_lord();          /* v{V} */\n    self_test_nounlock();\n    self_test_winaction();\n"
        "    self_test_facedown();\n    self_test_redirect();\n    self_test_diffnames();\n    self_test_room_list();")
    p.write_text(t, encoding="utf-8", newline="\n")
    for f in COPY:
        c = (OURS / f).read_text(encoding="utf-8").replace("\r\n", "\n")
        if f == "nounlock.c":                     # BT17's action 906 (bt17.c) is not part of this PR
            a = " || bt17_card_stays_locked((uint8_t *)LIVE(r), turn)"
            if c.count(a) != 1:
                raise SystemExit("our nounlock.c changed: the bt17 call")
            c = c.replace(a, "")
        if f == "lord.c":                         # its self test borrows legion.c's fighter stub (legion.c is not in this PR)
            a = "static uint8_t *t_lord_vanguard(void *f)"
            if c.count(a) != 1 or c.count("fighter_of = lg_t_fighter;") != 1:
                raise SystemExit("our lord.c changed: the self test stubs")
            c = c.replace(a, "static void *t_lord_fighter(void *slot) { return slot; }\n" + a)
            c = c.replace("fighter_of = lg_t_fighter;", "fighter_of = t_lord_fighter;")
        crlf = (src / f).exists() and b"\r\n" in (src / f).read_bytes()      # keep each file's line endings (.gitattributes)
        (src / f).write_bytes(c.replace("\n", "\r\n").encode("utf-8") if crlf else c.encode("utf-8"))


def main():
    if "--engine-only" in sys.argv:
        patch_engine()
        return
    if base.git("status", "--porcelain"):
        raise SystemExit("the clone has uncommitted changes")
    base.git("fetch", "origin")
    if base.git("branch", "--list", BRANCH):
        base.git("checkout", BRANCH)
    else:
        base.git("checkout", "-b", BRANCH, "origin/main")
    n, ids = base.cards()
    dropped = trim_bt15()
    order = base.packs(ids)
    registry(ids)
    rows = bt13_rows()
    patch_engine()
    print(f"{n} BT15 specs on branch {BRANCH} ({dropped} FC02 rows dropped), {rows} BT13 rows back; packs from tile 66: {order}")


if __name__ == "__main__":
    main()
