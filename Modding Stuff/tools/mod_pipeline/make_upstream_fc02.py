"""PR: vintage FC02 "Fighter's Collection 2014" + its promos (37 FC02 + 53 PR cards = the add-on's FC02 pack) into the author's
repo, worktree authors_repo/wt-fc02, branch vintage-fc02 (cut from his origin/main = DZ-BT12.2.9, engine 10.6.191). User
2026-11-23: "get fc02 ready for github with all the engine pieces and stuff it needs to work". Nothing is pushed.

Cards as the tester add-on converts them (make_tester_addon.convert) WITHOUT the add-on's hidden Legion heart rows (action 1948 =
our G engine's heart pick, not part of this PR). Ids 32001-32100 = our numbers since the DZ-BT12.2.7 move (his V series has
30001+). Pack: tile 72 after his EB10 (D-PR-2025 / CUSTOM move to 73 / 74), the add-on's FC02 list of codes.

Engine v10.6.192 = his 10.6.191 + legion.c (vintage Legion on his D-Legion: event 483 "this unit performed Legion", event 908
"your vanguard performed Legion", condition 1093 "your vanguard is in Legion" (1013 until today: his Bomb GC took it), condition
1066 "you performed Legion this turn"), otherev.c OE_FIRE_910 1 (FC02/013: placed on GC from hand), shop row 72 FC02. Every
other number FC02's rows use is already his (D-Legion 441 / 442 / 1006 / 1007, declare.c 1050-1052 / 520, eb09.c 1060, otherev.c
906, 440, 1002, 1022).
Proof: each card's abilities built with HIS modtool.build_ability on the retail archive == our vintage_fc02 build's rows.

python -E -X utf8 make_upstream_fc02.py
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
UP = WORK / "authors_repo" / "wt-fc02"
SET = WORK / "sets" / "fc02"
BUILT = WORK / "output" / "test_mods" / "vintage_fc02"
OURS = GAME / "mods" / "shared" / "native" / "donor_bt10_111"
PRISTINE = GAME / "app"                          # retail app/ (his installer builds from pristine files too)
V = "10.6.192"
TILE = 72
SOURCE = "fan contribution FC02 (Tristen with Claude, vintage_fc02 {ver} / tester pack 1.8.21, 2026-11-23)"
os.environ.pop("VGDD2_ADDON_HEART_MODS", None)  # no hidden heart rows
os.environ["VGDD2_ADDON_PROFILE"] = "tristen"
sys.path.insert(0, str(UP))
import abilities  # noqa: E402,F401  (his, imported first: the add-on's imports would find our donor copies otherwise)
import modtool  # noqa: E402  (his, from the worktree)
sys.path.insert(0, str(WORK / "tools" / "addon"))
import make_tester_addon as ta  # noqa: E402
assert Path(modtool.__file__).resolve().parent == UP.resolve(), modtool.__file__


def git(*args):
    return subprocess.run(["git", "-C", str(UP), *args], capture_output=True, text=True, check=True).stdout.strip()


def write_json(path, data, indent=2):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as out:
        json.dump(data, out, ensure_ascii=False, indent=indent)
        out.write("\n")


def our_parts(info):
    """FC02's own name parts (ours: not declared anywhere in his repo)."""
    his = set()
    for f in (UP / "cards").glob("**/*.json"):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if isinstance(d, dict):
            his |= set((d.get("name_parts") or {}).keys())
    return {k: v for k, v in sorted((info.get("name_parts") or {}).items()) if k not in his}


def cards():
    info = json.loads((BUILT / "mod.json").read_text(encoding="utf-8-sig"))
    source = SOURCE.format(ver=info["version"])
    built = {c["card_number"] for c in json.loads((BUILT / "data" / "cards.json").read_text(encoding="utf-8-sig"))}
    paths = sorted(SET.glob("cards/*/*.json"), key=lambda p: p.name)
    by_code = {}
    for p in paths:
        s = json.loads(p.read_text(encoding="utf-8"))
        by_code[s["code"]] = (s, p)
    parts = our_parts(info)
    out, first = [], True
    for code in sorted(by_code, key=lambda c: (not c.startswith("FC02/"), c)):   # FC02/001 first: it carries the parts
        spec, path = by_code[code]
        if code not in built:
            raise SystemExit(f"{code} is not in our build {BUILT}")
        conv = ta.convert(spec, {c: s for c, (s, _) in by_code.items()})
        if ta.abilities_without_from(conv):
            raise SystemExit(f"{code}: abilities without \"from\" (his installer stops on them)")
        for ch in conv.get("choices") or []:
            ch.pop("label_ids", None)     # his installer numbers labels itself
        folder = "fc02" if code.startswith("FC02/") else "fc02_pr"
        if code.startswith("FC02/S"):
            folder = "fc02_sp"
        printed = UP / "art" / "fc02" / "printed"
        printed.mkdir(parents=True, exist_ok=True)
        for key in ("art", "art_jp"):
            if spec.get(key):
                src = (path.parent / spec[key]).resolve()
                shutil.copyfile(src, printed / src.name)
                conv[key] = Path("../../art", "fc02", "printed", src.name).as_posix()
        if first and parts:
            items, conv = list(conv.items()), {}
            for k, v in items:
                if k == "abilities":
                    conv["name_parts"] = parts
                conv[k] = v
        first = False
        conv["_source"] = source
        write_json(UP / "cards" / folder / path.name.split("_", 1)[1] if folder == "fc02" else UP / "cards" / folder / path.name, conv)
        out.append((code, spec["id"], conv))
    return out, parts


def packs():
    packs_path = UP / "packs" / "packs.json"
    raw = packs_path.read_text(encoding="utf-8")
    data = json.loads(raw)
    data["packs"] = [p for p in data["packs"] if p["code"] != "FC02"]
    at = next(k for k, p in enumerate(data["packs"]) if "shop" not in p)
    for f in ("fc02_logo.png", "fc02_pack.png"):
        shutil.copyfile(SET / "pack" / f, UP / "packs" / f)
    tile = next(t for t, c, *_ in ta.SHOP_ROWS if c == "FC02")
    name, desc = ({k: v.replace("", "\n") for k, v in t.items()} for t in ta.shop_texts(tile))
    extra = [c for c in ta.PACK_EXTRA_PREFIXES["FC02"] if c != "PR/0080EN"]   # Pentagonal Magus: not in this PR
    data["packs"].insert(at, {
        "code": "FC02", "sort": 1112, "cards": ["FC02/"] + extra, "logo": "fc02_logo.png", "name": name, "description": desc,
        "shop": {"art": "fc02_pack.png", "featured": ["FC02/001", "FC02/002", "FC02/018"], "rates_from": "BT09",
                 "_about": f"vintage fighters collection with the Legion / Lock Break / Limit Break 4 promos (200 VP, shop tab 9): "
                           f"engine g_extra_shop {{{TILE}, \"FC02\", 200, 9}} (engine v{V}); listed before D-PR-2025 and CUSTOM so it is "
                           f"tile {TILE}; art = the contributor's pack picture, rates copied per rarity group from BT09"}})
    write_json(packs_path, data, indent=1 if "\n \"" in raw[:200] else 2)
    return [p["code"] for p in data["packs"][at:]]


def registry(rows, parts):
    d = UP / "cards" / "fc02" / "_data"
    d.mkdir(parents=True, exist_ok=True)
    if (SET / "_data" / "coverage.md").exists():
        shutil.copyfile(SET / "_data" / "coverage.md", d / "coverage_fc02.md")
    ids = [i for _, i, _ in rows]
    write_json(d / "registry.json", {
        "source": "DingDongDB (official EN/JP names, texts, stats) + official card images; abilities built from real game rows "
                  "by Tristen with Claude",
        "set": "FC02 + its promos (Legion Campaign PR/0130-0144, 0159-0164; Lock Break / Legion pair / Limit Break 4 PR/0086EN ..)",
        "cards": len(rows), "ids": [min(ids), max(ids)], "ability_table": "BT09", "name_parts_new": parts,
        "shop": f"tile {TILE} (engine g_extra_shop {{{TILE}, \"FC02\", 200, 9}})",
        "engine": f"v{V}: legion.c (events 483 / 908, conditions 1093 / 1066), otherev.c OE_FIRE_910 1, shop row {TILE}",
        "coverage": "coverage_fc02.md: how each ability is built and what an approximation leaves out"})


def patch_engine():
    src = UP / "engine"
    shutil.copyfile(OURS / "legion.c", src / "legion.c")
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
        f" * v{V} (PR by Tristen: vintage FC02 + its promos): legion.c = vintage Legion on the D-Legion code: event 483 \"this unit\n"
        " *  performed Legion\" (fired from dl_mate_placed, dispatched before the DZ-BT10 E1 range), event 908 \"your vanguard\n"
        " *  performed Legion\", condition 1093 \"your vanguard is in Legion\", condition 1066 \"you performed Legion this turn\";\n"
        f" *  otherev.c OE_FIRE_910 1 (FC02/013); shop row {TILE} FC02 (D-PR-2025 / CUSTOM move to {TILE + 1} / {TILE + 2}).\n"
        " * Every custom code path runs under __try (GUARDED)")
    anchor = "static uint8_t declare_condition(void *ctx, uint16_t kind);   /* v10.6.43 declare.c: conditions 1050-1053 */\n"
    sub(anchor, anchor +
        f"static void legion_fire(uint8_t *leader, uint8_t *rec);           /* v{V} legion.c: event 483 */\n"
        f"static uint8_t legion_vc_condition(void *ctx);                     /* v{V} legion.c: condition 1093 */\n"
        f"static uint8_t legion_vg_dispatch(uint8_t *self, uint8_t *extra);    /* v{V} legion.c: event 908 */\n"
        f"static uint8_t legion_turn_condition(void *ctx);                     /* v{V} legion.c: condition 1066 */\n")
    sub('    elog("D-Legion: mate %u placed on VC (vanguard placed events)", FC_ID(mate));\n}',
        '    elog("D-Legion: mate %u placed on VC (vanguard placed events)", FC_ID(mate));\n'
        f'    legion_fire(leader, rec);                   /* v{V}: "when this unit Legions" (event 483, legion.c) */\n}}')
    sub("    if (ev >= 480 && ev <= 489)                  /* DZ-BT10 E1 (dzbt10_e1.c) */\n",
        f"    if (ev == 483) return subj_this_card(self, trig, extra, list);   /* v{V}: Legion (legion.c), before the E1 range */\n"
        "    if (ev >= 480 && ev <= 489)                  /* DZ-BT10 E1 (dzbt10_e1.c) */\n")
    sub("    if (kind == 1006 || kind == 1007)\n        return dl_condition(ctx, kind);",
        f"    if (kind == 1093) return legion_vc_condition(ctx);           /* v{V}: your vanguard is in Legion (legion.c) */\n"
        f"    if (kind == 1066) return legion_turn_condition(ctx);         /* v{V}: you performed Legion this turn (legion.c) */\n"
        "    if (kind == 1006 || kind == 1007)\n        return dl_condition(ctx, kind);")
    sub("    AttackerFn ba0 = battle_attacker;\n    battle_attacker = t_attacker;\n",
        "    AttackerFn ba0 = battle_attacker;\n    FireFn fe0 = fire_event;\n    battle_attacker = t_attacker;\n"
        f"    fire_event = t_fire;                 /* v{V}: dl_mate_placed fires event 483 (legion.c) */\n")
    sub("    battle_attacker = ba0;\n", "    fire_event = fe0;\n    battle_attacker = ba0;\n")
    sub("    if (ev >= 630 && ev <= 639) return lbt02_e4_dispatch(self, trig, ev, extra, list);   /* DZ-LBT02 E4: 630 is resolved by the trigger check, never as an event */\n",
        "    if (ev >= 630 && ev <= 639) return lbt02_e4_dispatch(self, trig, ev, extra, list);   /* DZ-LBT02 E4: 630 is resolved by the trigger check, never as an event */\n"
        f"    if (ev == 908) return legion_vg_dispatch(self, extra);   /* v{V}: your vanguard performed Legion (legion.c) */\n")
    sub('#include "roomlist.c"', f'#include "legion.c"       /* v{V}: vintage Legion (FC02 PR) */\n#include "roomlist.c"')
    sub("static void install_room_list(void);",
        "static void install_legion(void);\nstatic void self_test_legion(void);\nstatic void legion_fight_reset(void);\n"
        "static void install_room_list(void);")
    sub("    install_room_list();", f"    install_legion();        /* v{V} */\n    install_room_list();")
    sub("    b11e2_fight_reset();   /* dzbt11_e2.c */\n", "    b11e2_fight_reset();   /* dzbt11_e2.c */\n"
        f"    legion_fight_reset();   /* v{V} */\n")
    m = re.search(r"    self_test_room_list\(\);[^\n]*\n", t)
    if not m:
        raise SystemExit("his engine changed: self_test_room_list() call not found")
    t = t[:m.start()] + f"    self_test_legion();      /* v{V} */\n" + t[m.start():]
    last = re.search(r'    \{71, "EB10", 200, 10\},[^\n]*\n', t)
    if not last:
        raise SystemExit("his shop table changed (EB10 row 71 not found)")
    t = t[:last.start()] + '    {71, "EB10", 200, 10},      /* v10.6.172 vintage extra booster (Tristen): tab 10 */\n' + \
        f'    {{{TILE}, "FC02", 200, 9}},       /* v{V} vintage fighters collection + promos (Tristen): tab 9 ({TILE + 1} D-PR-2025, {TILE + 2} CUSTOM) */\n' + t[last.end():]
    sub("#define EXTRA_SHOP_MAX 22\n", "#define EXTRA_SHOP_MAX 23\n")
    p.write_bytes(t.replace("\n", nl).encode("utf-8"))
    o = src / "otherev.c"
    raw = o.read_bytes().decode("utf-8")
    c = raw.replace("#define OE_FIRE_910         0       /*", f"#define OE_FIRE_910         1       /* v{V}: FC02/013 is in this repo now (FC02 PR);", 1)
    if c == raw:
        raise SystemExit("otherev.c: OE_FIRE_910 line not found")
    c = c.replace('CHECK(t_oe_core_n == 0, "910 is not fired after 283 (no row uses it, OE_FIRE_910 0)");',
                  'CHECK(t_oe_core_n == 1, "910 is fired after 283 (FC02/013, OE_FIRE_910 1)");')
    o.write_bytes(c.encode("utf-8"))
    readme = src / "README.md"
    if readme.exists():
        raw = readme.read_bytes().decode("utf-8")
        rnl = "\r\n" if "\r\n" in raw else "\n"          # his README is CRLF: keep it (a LF rewrite showed 2205 changed lines)
        r = raw.replace("\r\n", "\n")
        r += (f"\nv{V}: vintage FC02 + its promos (GitHub PR, fan contribution by Tristen; 90 cards, ids 32001-32100). `legion.c`: "
              "vintage Legion on the D-Legion code (event 483 this unit performed Legion, event 908 your vanguard performed Legion, "
              "condition 1093 your vanguard is in Legion, condition 1066 you performed Legion this turn). `otherev.c` OE_FIRE_910 1 "
              f"(FC02/013). Shop: g_extra_shop {{{TILE}, \"FC02\", 200, 9}}, EXTRA_SHOP_MAX 22 -> 23.\n")
        readme.write_bytes(r.replace("\n", rnl).encode("utf-8"))


def proof(rows):
    """His build_ability on the retail archive == our build's rows (heart rows, action 1948, are ours only and skipped)."""
    arc = modtool.Archive(str(PRISTINE))
    size = 7144
    rb = (BUILT / "compiled" / "ability_rows.bin").read_bytes()
    ours = {}
    for k in range(len(rb) // size):
        row = rb[k * size:(k + 1) * size]
        ours.setdefault(struct.unpack_from("<I", row, 0)[0], []).append(row)
    same = diff = skipped = 0
    bad = []
    for code, cid, conv in rows:
        mine = [r for r in ours.get(cid, []) if "action 1948" not in modtool.engine_features(bytearray(r))]
        for index, a in enumerate(conv.get("abilities") or []):
            row, _ = modtool.build_ability(arc, a, cid, index)
            if index >= len(mine):
                skipped += 1
                continue
            if bytes(row) == bytes(mine[index]):
                same += 1
            else:
                diff += 1
                bad.append(f"{code}#{index}")
    print(f"proof: {same} rows byte-identical to vintage_fc02, {diff} differ {bad[:10]}, {skipped} without a built row")
    return diff == 0


def main():
    if git("status", "--porcelain"):
        raise SystemExit("the worktree has uncommitted changes")
    rows, parts = cards()
    order = packs()
    registry(rows, parts)
    patch_engine()
    ok = proof(rows)
    print(f"{len(rows)} specs on {git('branch', '--show-current')}; parts {sorted(parts)}; packs from tile {TILE}: {order}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
