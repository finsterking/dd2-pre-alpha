"""'"X" in its card name' as the GAME matches it, for every mod card (2026-11-10, testers: no Deletor / Seeker / Bluish Flame /
Liberator check worked on some BT16 cards, and vgsim had passed them all).

How the game matches a mod name part (engine name_parts_en.c): the needle is the part's English text; the stock compare
never finds it in a mod card whose name table entry is Japanese, so the engine looks the needle up in name_part_mod_jp.h
(English -> Japanese) and searches the card's Japanese name for that Japanese text. So a check works only when
  1. the part is in name_part_mod_jp.h, and
  2. the card's Japanese name (spec "name_jp") really contains that Japanese text.
A card whose "name_jp" is its English name (DingDongDB has no Japanese name on the English record) fails every part check.

python -E -X utf8 check_name_parts.py [--all] [--installed]      reads the BUILT mods (--installed: mods/* only, no test sets); exit 1 on findings; --all also lists coincidental substrings it skipped
"""
import json
import os
import re
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]
GAME = WORK.parent
HEADER = GAME / "Modding Stuff" / "engine" / "src" / "name_part_mod_jp.h"
# test sets are private (user 2026-11-14): their spellings live here, never in the shared engine header, and are checked
# against test-mod cards only
TEST_HEADER = WORK / "output" / "test_mods" / "_test_name_part_mod_jp.h"
LOADER_PARTS = {192: "Jewel Knight", 193: "Liberator", 194: "Eradicator"}
# shortcut: DZ-BT12's four Gargrex cards have no Japanese name in the built mod, drop these when dzbt12 is next rebuilt
KNOWN = ("DZ-BT12/042 ", "DZ-BT12/066 ", "DZ-BT12/070 ", "DZ-BT12/075 ",
         # shortcut: the add-on holds ONE Japanese text per part; FC02's Beast Tamer = ビーストテイマー, Silver Thorn cards say 獣使い
         # (different words in Japanese: a ruling, not a typo). Upgrade if a Beast Tamer check must see Emile in the add-on.
         "ADDON BT15/081 ",
         # 2026-11-28 (ids-sprites): the Witch ウィッチ cards (G-BT01/065, G-FC02/009 / 026, G-CHB02/052, G-BT03/067) left this
         # list: the add-on engine's partalt.c also tries ウィッチ for 魔女 (addon_part_alt below).
         # shortcut: G-FC01/005 Big Bang Knuckle Turbo,
         # printed ビックバンナックル (the add-on's part text is ビッグ; the ModLoader header has the ビック spelling). Tester
         # Pack 1.8.14, 2026-11-19; only the add-on is affected. KNOWN GAP: BT16/020 Big Bang Slash Buster's "a vanguard with
         # 'Big Bang Knuckle'" (part 205) does not count a strode Turbo in the add-on. Upgrade: fix Turbo's name_jp if the
         # official spelling is ビッグ (unchecked), or give the add-on a second part text.
         "ADDON G-FC01/005 ",
         # English-only coincidences (user 2026-11-20 "Mark them as known"): the Japanese names hold no ライジング / インフィニット /
         # クリア, so the add-on rightly leaves them out of Rising (471) / Infinite (460) / Clear (480) checks.
         "ADDON BT16/106 ", "ADDON PR/0143 ", "ADDON BT17/021 ", "ADDON EB10/026B ", "ADDON EB10/026W ", "ADDON G-FC02/038 ",
         # shortcut: G-BT05/096 Balulu (JP バルル holds ルル = "Lulu") needs {L"Lulu", L"lulu"} in the SHARED header;
         # test spellings only cover parts the test mod declares. Add the line when G-BT05 is installed (2026-11-17)
         "CASE  G-BT05/096 ",
         "CASE  G-CHB01/057 ")   # Steam Soldier, Undalulu (JP アンダルル holds ルル): the same shared-header line (C3 builder A, 2026-11-26)
AUTHORS_MODS = {"dzbt09", "dzbt10", "dzbt11", "dzlbt02"}        # the donor author's sets: their parts, their names
# English substrings that are not the part: (part, text the card name has instead)
# = the engine's name_part_not.h (10.6.134): the game takes these matches back, so the list lives there
NOT_THE_PART = {m for h in (HEADER.parent / "name_part_not.h", TEST_HEADER.with_name("_test_name_part_not.h")) if h.exists()
                for m in re.findall(r'\{L"([^"]+)", L"([^"]+)"\}', h.read_text(encoding="utf-8"))}   # + the test sets' private lines


def c_string(s):
    """A C wide string literal's text (\\uXXXX, \\xXXXX and \\" escapes)."""
    s = re.sub(r"\\x([0-9a-fA-F]+)", lambda m: chr(int(m.group(1), 16)), s)
    return re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), s).replace('\\"', '"').replace("\\\\", "\\")


def addon_part_alt():
    """{shipped part text: [extra Japanese spellings]} of the add-on engine's partalt.c (g-engine-3 2026-11-28, Witch 魔女 ->
    ウィッチ): the add-on's name compares also try these. Empty while partalt.c is not in the engine source (DD2_ENGINE_SRC
    = a bench's engine, else the main engine folder)."""
    src = Path(os.environ.get("DD2_ENGINE_SRC") or HEADER.parent) / "partalt.c"
    out = {}
    if src.exists():
        for part, alt in re.findall(r'\{L"((?:[^"\\]|\\.)*)", L"((?:[^"\\]|\\.)*)"\}', src.read_text(encoding="utf-8")):
            out.setdefault(c_string(part), []).append(c_string(alt))
    return out


def header_parts(test=False):
    text = HEADER.read_text(encoding="utf-8")
    if test and TEST_HEADER.exists():
        text += TEST_HEADER.read_text(encoding="utf-8")
    pat = re.compile(r'\{L"((?:[^"\\]|\\.)*)", L"((?:[^"\\]|\\.)*)"\}')
    out = {}                                   # a part may have several Japanese spellings (Beast Tamer)
    for a, b in pat.findall(text):
        out.setdefault(c_string(a), []).append(c_string(b))
    return out


def mod_folders():
    """mods/* and Modding Stuff/output/test_mods/* (sets built for vgsim only, kept out of mods/ so no install picks them up)"""
    test = WORK / "output" / "test_mods"
    # --installed (quick_install.py): only what an install can pick up; a test set another chat is still building must not stop it
    return sorted((GAME / "Modding Stuff" / "source" / "mods").iterdir()) + (sorted(test.iterdir()) if test.exists() and "--installed" not in sys.argv else [])


def declared_parts():
    out = {}
    for mod in mod_folders():
        mj = mod / "mod.json"
        if mj.exists():
            for key, v in (json.loads(mj.read_text(encoding="utf-8-sig")).get("name_parts") or {}).items():
                out.setdefault(v.get("en"), set()).add((int(key), mod.name))
    for key, en in LOADER_PARTS.items():        # the loader's own parts (kDonorNameFragments) our vintage cards use
        out.setdefault(en, set()).add((key, "loader"))
    return out


def addon_sets():
    """make_tester_addon.SETS [(label, [set dirs], mod, only)] read as a literal (that module imports PIL and the author's tools)."""
    import ast
    src = (WORK / "tools" / "addon" / "make_tester_addon.py").read_text(encoding="utf-8")
    node = next(n for n in ast.parse(src).body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "SETS")
    return ast.literal_eval(node.value)


def addon_part_text():
    """(part -> (jp, en, who), conflicts) as the tester add-on installs them. The author's installer writes each card spec's
    "name_parts" in install order and keeps the LAST text for a part; make_tester_addon puts a set's mod.json parts on its first
    card, under that card's own spec parts. 1.6.3 (user 2026-11-11): EB10 / FC02 said 406 = デリーター after BT16's 根絶者, so no
    Deletor check matched in the add-on, while this game (English names) and vgsim said yes."""
    final, seen, conflicts = {}, {}, []
    for _label, dirs, mod, _only in addon_sets():
        mj = GAME / "Modding Stuff" / "source" / "mods" / mod / "mod.json"
        if not mj.exists():          # 1.8.14: tester-pack-only sets stay in output/test_mods (make_tester_addon.mod_dir)
            mj = WORK / "output" / "test_mods" / mod / "mod.json"
        decl =[(k, v, mod) for k, v in ((json.loads(mj.read_text(encoding="utf-8-sig")).get("name_parts") or {}).items()
                                         if mj.exists() else [])]
        for d in dirs:
            for path in sorted((WORK / "sets" / d / "cards").glob("**/*.json")):
                spec = json.loads(path.read_text(encoding="utf-8"))
                if isinstance(spec, dict):
                    decl += [(k, v, spec.get("code", path.name)) for k, v in (spec.get("name_parts") or {}).items()]
        for k, v, who in decl:
            k = int(k)
            if k in seen and seen[k][0] != v.get("jp"):
                conflicts.append(f"CONFLICT part {k} \"{v.get('en')}\": {seen[k][1]} says {seen[k][0]}, {who} says {v.get('jp')} "
                                 "(the add-on keeps the last one)")
            seen.setdefault(k, (v.get("jp"), who))
            final[k] = (v.get("jp"), v.get("en"), who)
    return final, conflicts


def specs():
    """(mod, {code, name, name_jp}) of every BUILT mod card (mods/<id>/data/cards.json = what an install puts in the game)."""
    for cj in sorted(d / "data" / "cards.json" for d in mod_folders() if (d / "data" / "cards.json").exists()):
        if cj.parent.parent.name in AUTHORS_MODS:
            continue
        for c in json.loads(cj.read_text(encoding="utf-8-sig")):
            text = c.get("text") or {}
            yield cj.parent.parent.name, {"code": c.get("card_number"), "name": (text.get("en") or {}).get("name"),
                                          "name_jp": (text.get("jp") or {}).get("name")}


def check():
    main_hdr, test_hdr, decl = header_parts(), header_parts(test=True), declared_parts()
    test_mods = {d.name for d in (WORK / "output" / "test_mods").iterdir() if d.is_dir()} if (WORK / "output" / "test_mods").exists() else set()
    findings, skipped = [], []
    for en, ids in sorted(decl.items(), key=str):
        if min(ids)[0] < 184 or all(m in AUTHORS_MODS for _k, m in ids):
            continue                               # the game's own parts (Japanese needles) / the author's mods
        if en and en not in (test_hdr if all(m in test_mods for _k, m in ids) else main_hdr):
            findings.append(f"PART  {min(ids)[0]} \"{en}\" ({', '.join(sorted(m for _k, m in ids))}) is not in name_part_mod_jp.h: "
                            "the game never matches it on a card with a Japanese name")
    for path, s in specs():
        # test spellings never judge installed cards, nor another test set's cards: a test mod = main + its own parts
        hdr = main_hdr if path not in test_mods else {**main_hdr, **{en: v for en, v in test_hdr.items()
                                                                     if any(m == path for _k, m in decl.get(en, ()))}}
        name, jp_name = s.get("name") or "", s.get("name_jp") or ""
        hits = [en for en in hdr if en and en in name]
        if jp_name == name and hits:
            findings.append(f"NAME  {s['code']} \"{name}\": no Japanese name, so it fails the part check(s) {sorted(hits)}")
            continue
        for en in hits:
            if any(jp in jp_name for jp in hdr[en]):
                continue
            if any(p == en and other in name for p, other in NOT_THE_PART):
                skipped.append(f"{s['code']} \"{name}\" / {en}")
                continue
            findings.append(f"JP    {s['code']} \"{name}\" [{jp_name}] lacks {hdr[en]} = the Japanese text of part \"{en}\"")
        # this game's ModLoader registers only the ENGLISH name (card_registry.bin), and the compare is case sensitive: a
        # part written in another case inside the name ("Raizer" in "Phoenixraizer", user 2026-11-10) needs that spelling
        # as one more header entry
        for en in hdr:
            if en and en not in name and en.lower() in name.lower() and not any(alt in name for alt in hdr[en])                     and any(jp in jp_name for jp in hdr[en]):
                findings.append(f"CASE  {s['code']} \"{name}\" holds part \"{en}\" only in another case: add that spelling to "
                                "name_part_mod_jp.h")
    # the tester add-on: one Japanese text per part (no engine table there), the last set's
    addon, conflicts = addon_part_text()
    alt = addon_part_alt()
    findings += conflicts
    addon_mods = {m: only for _l, _d, m, only in addon_sets()}
    for path, s in specs():
        if path not in addon_mods or (addon_mods[path] and s["code"] not in addon_mods[path]):
            continue
        name, jp_name = s.get("name") or "", s.get("name_jp") or ""
        for k, (jp, en, who) in addon.items():
            if k < 204 or not en or en not in name or not jp or jp in jp_name or jp_name == name:
                continue                               # (no Japanese name at all = the NAME finding above)
            if any(a in jp_name for a in alt.get(jp, ())):
                continue                               # partalt.c: the add-on engine also tries this spelling
            if any(p == en and other in name for p, other in NOT_THE_PART):
                continue
            findings.append(f"ADDON {s['code']} \"{name}\" [{jp_name}] lacks {jp} = part {k} \"{en}\" as the add-on installs it ({who})")
    findings = [f for f in findings if not any(k in f for k in KNOWN)]
    return findings, skipped


def main():
    findings, skipped = check()
    print(f"name part check: {len(findings)} findings")
    for f in findings:
        print("  " + f)
    if "--all" in sys.argv:
        print(f"skipped as coincidental substrings: {len(skipped)}")
        for f in skipped:
            print("  " + f)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
