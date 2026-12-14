"""Energy Generator + token art printings and the egalt.c token-type fix for the author's repo (user 2026-12-14: "fix the
token's and add more of them like plant token and get the rest of the energy gens from online ... push the bug fix/new ones
to the authers git").

Cards: every printed Energy Generator art the game lacks (24) and every printed token art of a token the game knows (11),
as art-only printings of the game's own card (base = that card: same name, type, rows; no token row, no new name parts).
Sources: DingDongDB card pages (all printings of DZ-SD01/005 and of each game token), official JP / EN print images
(cf-vanguard.com, en.cf-vanguard.com; BCS2425/VGS03 + VGS04 only on the DingDongDB CDN), kept in output/tokeg_sources/.
Engine (his files, his line endings): egalt.c eg_printings = same name AND same master type (D-PR/1673's token listed the
DZ-BT14/016 units), EG_PMAX 24 -> 64 (31 Energy Generator printings now), self test types; prprint.c rows for the new
Energy Generators (+ the X-ceed print): those cards have no rows, their abilities are the game's hard-coded ones.

python -E -X utf8 make_upstream_tokeg.py cards           specs + art + registry + make_package list into the worktree
python -E -X utf8 make_upstream_tokeg.py engine VERSION  egalt.c / prprint.c / vgdd2_engine.c / engine README
python -E -X utf8 make_upstream_tokeg.py check           his modtool: dry-run build of every spec on the pristine app
python -E -X utf8 make_upstream_tokeg.py ours            the same egalt.c test edits in OUR engine/src/egalt.c
"""
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
UP = WORK / "authors_repo" / "wt-tokeg"
SRC = WORK / "output" / "tokeg_sources"
PRISTINE_GAME = WORK.parent                      # its app/ = the pristine archive (make_upstream_gwave1 PRISTINE)
FOLDER = "eg_token_printings"
CARDS = UP / "cards" / FOLDER
ART = UP / "art" / FOLDER / "printed"
FIRST_ID = 27766                                 # our free run 27766-27900 (g_ids_free 2026-12-14; not in his 14.0.1)
LF = "\n"

# (JP code, EN twin or None). EN twins matched by eye on contact sheets (same picture, EN frame).
EG = [("D-PR/851", "BCS2425/VGS04"), ("D-PR/852", "BSF2025/02A"), ("D-PR/853", "BSF2025/02B"), ("D-PR/854", "BCS2425/VGS08"),
      ("D-PR/855", "BCS2425/VGS03"), ("D-PR/856", "BSF2025/05"),
      *[(f"D-PR/{n}", None) for n in (907, 908, 909, 910, 911, 912, 1552, 1553, 1557, 1558, 1559, 1560, 1561, 1562, 1671, 1685, 1686, 1892)]]
# (code, EN twin or None, base = the game's token card). D-PR/516's EN face is D-PR/249EN (same art): 248EN has a SAMPLE stamp.
TOKENS = [("D-PR/516", "D-PR/249EN", "D-BT05/T02"), ("D-PR/1438", None, "D-BT05/T02"), ("DZ-SS08/T02", "DZ-SS10/T02EN", "D-BT05/T02"),
          ("DZ-PS03/T02", "DZ-PS03/T02EN", "D-BT05/T02"), ("V-EB03/T02", "V-EB03/T02EN", "D-BT05/T02"),
          ("V-EB10/T02", "V-EB10/T02EN", "D-BT05/T02"),
          ("D-PR/1240", None, "D-BT01/T01"), ("D-PR/1677", None, "DZ-BT04/T02")]
# left out: Destined Timepiece D-PR/1408. Its base has a row (CONT, self-references), and egalt.c makes a token as the
# picked printing only when the printing's rows in the fight token table equal the base's: it would show in the menu only.
# left out: markers the exe tests by card id (field_marker_badges' counts 0x140126d00 Dragontree / 0x140126db0 Infinity Eyes,
# cmp 0x1131 / 0x1d6d also at 0x1400ee630, 0x140127490, 0x140127600, 0x1402d70f0, 0x1402e1460): a printing made in their
# place would stop counting. D-PR/485 (D-PR/230EN) Dragontree, D-PR/1241 Infinity Eyes.
# fan-made Energy Generator art the user asked for 2026-12-14 ("this one is missing from the energy gens"): D-EX01/001 EX
# "Holy Shit! It's An Energy Generator" (URR, 2023) is no official card (not on DingDongDB / the official lists). Same
# picture for both faces (the user's 2000x1371 image, halved); in the game it is an Energy Generator printing (name kept).
EXTRA_EG = {"D-EX01/001": {"ill": "", "setName": "fan-made custom card D-EX01/001 EX (URR, 2023): not an official Bushiroad card",
                           "image": "user-supplied picture (2000x1371), halved"}}
# hard-coded sources (no ability rows): prprint.c {printing, source id, source set}
PP_SOURCES = {"DZ-SD01/005": (511, 40, "Energy Generator"), "DZ-BT04/T02": (7532, 49, "SYSTEM CODE: X-ceed")}
LANDSCAPE_CROP = "300,4,500,236"    # his make_reprints.py: landscape 510x350 print, character on the right half
PORTRAIT_CROP = "58,6,292,270"
# bases whose game faces are DD1 LTXF imports build-card cannot re-encode: lend a same-layout card's 2NBF textures
# (spec "texture_base", his make_reprints LTXF_BASES rule): the DZ reprint of the same token
TEXTURE_BASE = {"D-BT01/T01": "DZ-BT07/T02"}
SKIPPED = {   # same picture as a card the game has (or as a listed one): no new art choice
    "D-PR/886": "Energy Generator: DZ-SD01/005's art (凪羊)", "D-PR/598EN": "Energy Generator: DZ-SD01/005's art",
    "BSF2026/VGS03b, VGS04b": "Energy Generator: D-PR/1210 / 1211's art (SINGLES text instead of TEAMS)",
    "DZ-SD02..06/005, DZ-TD01..06/005EN, DZ-SS07..19/005(R)": "Energy Generator: DZ-SD01/005's art",
    "D-PR/517 (its EN print D-PR/249EN is D-PR/516's EN face: D-PR/248EN has a SAMPLE stamp)": "Plant: D-PR/516's art", "V-EB03/T01, V-EB10/T01": "Plant: DZ-PS03/T02's art (かわすみ)",
    "V-TD12/T02": "Plant: V-EB03/T02's art", "V-EB14/T02": "Plant: V-EB10/T02's art",
    "D-BT08/T02, D-BT09/T02, DZ-BT06/T01, DZ-SS09/T01, DZ-SS22/T03, D-BT05/H55": "Plant: D-BT05/T02's art",
    "DZ-BT13/EX34EN": "Plant: DZ-BT11/EX34's art (in the game)", "D-BT04/SP47, D-SS08/T01, DZ-SS22/T02": "Shadow Army: the game's two arts",
    "D-PR/1533, 1534 (D-PR/1108EN, 1109EN), D-BT10..12/T01, DZ-BT06/T02, DZ-SS22/T07": "Dragontree: D-BT09/T03's art",
    "DZ-SS22/T08": "Dragontree: DZ-BT07/T03's art (in the game)", "D-PR/739EN, 740EN, DZ-BT05/T03, DZ-SS22/T06": "Infinity Eyes: DZ-BT04/T03's art",
    "DZ-BT14/T02, DZ-SS22/T05": "X-ceed: DZ-BT04/T02's art", "DZ-SS11/T01EN, DZ-SS12/T01, DZ-SS22/T04": "Destined Timepiece: DZ-BT05/T02's art",
    "DZ-BT06/EX18, DZ-BT06/EX28, D-SS03/T01EN": "Chronojet Dragon / Alter Ego Messiah: the game's art",
    "D-PR/1117EN": "Zerith \"Fantôme\": D-PR/1673's EN print",
    "D-PR/1408": "Destined Timepiece promo art: LEFT OUT, its base has an ability row (with self-references) and egalt.c only "
                 "makes a token as a printing whose rows equal the base's in the fight token table: it would show in the menu only",
    "D-PR/485 (D-PR/230EN), D-PR/1241": "Dragontree / Infinity Eyes promo arts: LEFT OUT, the exe tests these markers by card id "
                                       "(4401 / 7533: marker badges and rule checks), so a printing made in their place would stop counting",
}


def fname(code):
    return code.replace("/", "_")


def slug(name):
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")[:40].rstrip("_")


def records():
    out = {}
    for f in ("eg.json", "tokens.json"):
        for page in json.loads((SRC / "dl_ddb" / f).read_text(encoding="utf-8")).values():
            for r in page:
                out[r["id"]] = r
    return out


def crop_for(path: Path, crop: str, w0: int, h0: int) -> str:
    """his pixel crop (made for a w0 x h0 print) scaled to this picture (D-PR/907-912 are 350x240 official scans)"""
    from PIL import Image
    w, h = Image.open(path).size
    x0, y0, x1, y1 = (int(v) for v in crop.split(","))
    return crop if (w, h) == (w0, h0) else f"{round(x0 * w / w0)},{round(y0 * h / h0)},{round(x1 * w / w0)},{round(y1 * h / h0)}"


def portrait(src: Path, dst: Path):
    """the print as the game shows a crest: landscape rotated 90 degrees clockwise (his make_reprints.portrait)"""
    from PIL import Image
    Image.open(src).transpose(Image.Transpose.ROTATE_270).save(dst)


def cards():
    recs = records()
    game = json.loads((UP / "cards" / "d_pr2025" / "_data" / "game_cards.json").read_text(encoding="utf-8"))
    if CARDS.exists():
        shutil.rmtree(CARDS)
    if ART.parent.exists():
        shutil.rmtree(ART.parent)
    (CARDS / "_data").mkdir(parents=True)
    ART.mkdir(parents=True)
    rel = lambda p: os.path.relpath(p, CARDS).replace("\\", "/")
    id_of, sources = {}, {}
    nid = FIRST_ID
    for kind, rows in (("eg", [(c, e, "DZ-SD01/005") for c, e in EG]), ("token", TOKENS),
                       ("eg", [(c, None, "DZ-SD01/005") for c in EXTRA_EG])):
        for code, en, base in rows:
            jp_rec = recs.get(code) or EXTRA_EG[code]
            g = game[base]
            jp_png = ART / f"{fname(code)}_jp.png"
            shutil.copyfile(SRC / "dl_prints" / f"{fname(code)}_jp.png", jp_png)
            en_png = jp_png
            if en:
                en_png = ART / f"{fname(en.removesuffix('EN'))}_en.png"
                shutil.copyfile(SRC / "dl_prints" / f"{fname(en)}.png", en_png)
            spec = {"code": code, "id": nid, "base": base, "name": g["en"][0], "name_jp": g["jp"][0],
                    "reading_jp": g["jp"][1] or g["jp"][0], "names": {"zh-hans": g["zh-hans"][0], "zh-hant": g["zh-hant"][0]},
                    "flavor": "", "flavor_jp": "", "illustrator": (jp_rec.get("ill") or "").strip()}
            if kind == "eg":
                jp_por, en_por = jp_png.with_name(jp_png.stem + "_portrait.png"), en_png.with_name(en_png.stem + "_portrait.png")
                portrait(jp_png, jp_por)
                if en:
                    portrait(en_png, en_por)
                spec.update({"art": rel(en_por), "art_jp": rel(jp_por), "illust_art": rel(jp_png), "illust_crop": crop_for(jp_png, LANDSCAPE_CROP, 510, 350),
                             "stats": {"rarity": 17}, "copies": 4})
            else:
                spec.update({"art": rel(en_png), "art_jp": rel(jp_png), "illust_crop": crop_for(jp_png, PORTRAIT_CROP, 350, 510),
                             "stats": {"rarity": 17 if code.startswith("D-PR/") else 18}, "copies": 0})
                if base in TEXTURE_BASE:
                    spec["texture_base"] = TEXTURE_BASE[base]
            if not en:
                spec["_art_note"] = "no EN print of this art: the JP print for every language"
            spec["_printing_of"] = base
            if code in EXTRA_EG:
                spec["_art_note"] = "fan-made card, not an official print: the user's picture (English text) for every language"
            spec["_about"] = (("fan-made art of" if code in EXTRA_EG else "promo-art printing of") + " DZ-SD01/005 for the Energy "
                              "Generator tab (no rows: the game's hard-coded abilities through prprint.c)" if kind == "eg" else
                              f"art-only printing of the game's {g['en'][0]} token "
                              f"{base} for the Tokens tab (egalt.c picks it by name + type and makes the token as it). No \"token\" "
                              "key: the base keeps its fight_token_card rows, a printing would only add unused copies")
            name = f"{fname(code)}_{slug(g['en'][0])}.json"
            (CARDS / name).write_bytes((json.dumps(spec, ensure_ascii=False, indent=2) + LF).encode("utf-8"))
            id_of[code] = nid
            sources[code] = {"kind": kind, "base": base, "en_print": en, "jp_set": jp_rec.get("setName"),
                             "jp_image": jp_rec.get("image") or f"cf-vanguard.com cardlist {jp_rec.get('img')}.png",
                             "en_image": (f"DingDongDB CDN {en}" if en and en.startswith("BCS2425/VGS0") and not en.endswith("8")
                                          else f"en.cf-vanguard.com cardlist {en}") if en else None}
            nid += 1
    reg = {
        "source": "DingDongDB card pages (every printing of DZ-SD01/005 and of each token the game knows) + official print images "
                  "(cf-vanguard.com JP, en.cf-vanguard.com EN; BCS2425/VGS03 / VGS04 from the DingDongDB CDN); fetched 2026-12-14 by "
                  "Tristen with Claude",
        "set": "Energy Generator + token art printings for CHANGE ACCESSORIES' Energy Generator / Tokens tabs (egalt.c)",
        "cards": len(id_of), "ids": [FIRST_ID, nid - 1], "id_of": id_of,
        "name_parts_new": {}, "labels": "none (no ability rows: every card copies its base)",
        "shop": "none: Energy Generators copies 4 like D-PR/1199; token printings copies 0 (not deck cards)",
        "engine": "egalt.c (same-type printings, EG_PMAX 64), prprint.c rows for the Energy Generators and D-PR/1677",
        "sources": sources, "skipped_same_art": SKIPPED,
    }
    (CARDS / "_data" / "registry.json").write_bytes((json.dumps(reg, ensure_ascii=False, indent=2) + LF).encode("utf-8"))
    package_list()
    print(f"{len(id_of)} specs ({FIRST_ID}-{nid - 1}) in {CARDS}, {len(list(ART.iterdir()))} images")


def edit(path: Path, pairs, count=1):
    raw = path.read_bytes().decode("utf-8")
    for old, new in pairs:
        hits = raw.count(old)
        if hits != count:
            crlf = old.replace(LF, "\r\n")
            if raw.count(crlf) == count:
                old, new = crlf, new.replace(LF, "\r\n")
            else:
                raise SystemExit(f"{path.name}: {old[:70]!r} found {hits}x (CRLF {raw.count(crlf)}x), want {count}")
        raw = raw.replace(old, new)
    path.write_bytes(raw.encode("utf-8"))


def package_list():
    f = UP / "package" / "make_package.py"
    if f"'cards/{FOLDER}'" in f.read_text(encoding="utf-8"):
        return
    edit(f, [("              'cards/dz_bt14', 'cards/dz_bt14_ex', 'cards/dz_bt14_hr', 'cards/dz_bt14_ex_sp'],",
              "              'cards/dz_bt14', 'cards/dz_bt14_ex', 'cards/dz_bt14_hr', 'cards/dz_bt14_ex_sp',\n"
              "              # Energy Generator + token art printings for the CHANGE ACCESSORIES tabs (egalt.c; 2026-12-14, fan\n"
              "              # contribution, Tristen): 24 promo Energy Generators + 8 token prints the game lacks + 1 fan-made Energy\n"
              "              # Generator art (D-EX01/001 EX) (ids\n"
              f"              # {FIRST_ID}-{FIRST_ID + len(EG) + len(TOKENS) + len(EXTRA_EG) - 1}); no rows of their own (base = the game's card), last (no labels)\n"
              f"              'cards/{FOLDER}'],")])


def test_edits(path: Path, V):
    """egalt.c's self test: the fake printings get master types (the type check would drop 600 / 700 as type-1 units),
    plus a same-name card of another type that must not be listed"""
    edit(path, [
        ("    if (id == 2889 || id == 2890) return L\"Plant\";\n    return NULL;\n}\n",
         "    if (id == 2889 || id == 2890 || id == 800) return L\"Plant\";\n    return NULL;\n}\n"
         f"/* {V}: master types for t_eg_name's cards: the EG fakes one type, the Plants 3, 800 a unit named \"Plant\" (D-PR/1673's case) */\n"
         "static int t_eg_type_b(uint32_t id) { return id == 511 || id == 600 || id == 700 ? 29 : id == 2889 || id == 2890 ? 3 : id == 800 ? 1 : -1; }\n"),
        ("        eg_detect_fn = t_eg_detect;\n        eg_name_fn = t_eg_name;\n",
         "        eg_detect_fn = t_eg_detect;\n        eg_name_fn = t_eg_name; eg_type_fn = t_eg_type_b;\n"),
        ("    eg_detect_fn = d0; eg_text_orig = t0; eg_name_fn = eg_name;\n",
         "    eg_detect_fn = d0; eg_text_orig = t0; eg_name_fn = eg_name; eg_type_fn = eg_type;\n"),
        ("          g_eg_items[1][2].id == 101 && g_eg_items[1][2].tok == 101, \"egalt B: Tokens list = each token's printings, by token\");\n",
         "          g_eg_items[1][2].id == 101 && g_eg_items[1][2].tok == 101, \"egalt B: Tokens list = each token's printings, by token\");\n"
         "    {\n        uint32_t pr[EG_PMAX];\n"
         "        CHECK(eg_printings(2889, pr, EG_PMAX) == 2 && pr[0] == 2889 && pr[1] == 2890,\n"
         f"              \"egalt B: a card of another master type with the token's name is no printing of it ({V}: D-PR/1673 vs DZ-BT14/016)\");\n    }}\n"),
        ("        eg_name_fn = t_eg_name; g_eg_npc = 0;                         /* 511 / 600 / 700 share a name */\n",
         "        eg_name_fn = t_eg_name; eg_type_fn = t_eg_type_b; g_eg_npc = 0;   /* 511 / 600 / 700 share a name and type */\n"),
        ("        eg_name_fn = n0; g_eg_npc = 0;\n", "        eg_name_fn = n0; eg_type_fn = eg_type; g_eg_npc = 0;\n"),
    ])


def engine(V):
    eg = UP / "engine" / "egalt.c"
    edit(eg, [
        ("#define EG_PMAX         24                                        /* printings of one card */",
         f"#define EG_PMAX         64                                        /* printings of one card ({V}: 24 -> 64, 31 Energy Generators) */"),
        ("            if (m && wcscmp(m, nm) == 0) out[n++] = id;",
         f"            if (m && wcscmp(m, nm) == 0 && eg_type_fn(id) == eg_type_fn(base)) out[n++] = id;   /* {V}: same master type only (D-PR/1673's token listed the DZ-BT14/016 units) */"),
    ])
    test_edits(eg, V)
    reg = json.loads((CARDS / "_data" / "registry.json").read_text(encoding="utf-8"))
    rows = []
    for code, cid in reg["id_of"].items():
        base = reg["sources"][code]["base"]
        if base in PP_SOURCES:
            sid, sset, nm = PP_SOURCES[base]
            entry = f"{{{cid}, {sid}, {sset}}},"
            rows.append(f"    {entry}{' ' * max(1, 22 - len(entry))}/* {code} <- {base} {nm} ({V} eg_token_printings) */\n")
    edit(UP / "engine" / "prprint.c", [
        ("    {28936, 7532, 49},    /* DZ-BT14/T02X <- DZ-BT04/T02 SYSTEM CODE: X-ceed (DZ-BT14 E3: the X-ceed token in token row 6) */\n",
         "    {28936, 7532, 49},    /* DZ-BT14/T02X <- DZ-BT04/T02 SYSTEM CODE: X-ceed (DZ-BT14 E3: the X-ceed token in token row 6) */\n"
         + "".join(rows))])
    edit(UP / "engine" / "replay.c", [
        ("#define RP_ART_PMAX    24                       /* printings tried per card (egalt.c EG_PMAX) */",
         f"#define RP_ART_PMAX    64                       /* printings tried per card (= egalt.c EG_PMAX, {V}: 24 -> 64; replay.c is included before egalt.c) */")])
    landscape()
    relations_entries()
    n_eg = sum(1 for r in rows if "Energy Generator" in r)
    log = (f" * {V} (egalt.c + prprint.c, 2026-12-14 report: the Tokens tab of a Zerith deck listed the DZ-BT14/016 unit printings for\n"
           " *  D-PR/1673's token): eg_printings lists cards of the base's name AND master type only; EG_PMAX 24 -> 64; prprint.c rows\n"
           f" *  for the {n_eg} new Energy Generator printings and the X-ceed print D-PR/1677 (cards/{FOLDER}, Tristen); replay.c\n"
           " *  RP_ART_PMAX 24 -> 64 (= EG_PMAX); landscape_table.h + the new crests.\n")
    vf = UP / "engine" / "vgdd2_engine.c"
    t = vf.read_bytes().decode("utf-8")
    m = re.search(r'#define ENGINE_VERSION "([0-9.]+)"', t)
    nl = "\r\n" if "\r\n" in t else LF
    t = t.replace(m.group(0), f'#define ENGINE_VERSION "{V[1:]}"', 1)
    first = next(s for s in t.replace("\r\n", LF).split(LF) if s.startswith(" * v10.6.377 "))   # his newest note
    t = t.replace(first, log.replace(LF, nl) + first, 1)
    vf.write_bytes(t.encode("utf-8"))
    rd = UP / "engine" / "README.md"
    r = rd.read_bytes().decode("utf-8")
    anchor = "v10.6.377 (`iconfilt.c`"
    assert r.count(anchor) == 1, "README anchor"
    note = (f"{V} (`egalt.c` + `prprint.c`, 2026-12-14 report: the Tokens tab of a deck with Great Magick Caster of Transitory, "
            "Zerith \"Fantôme\" offered the DZ-BT14/016 unit printings DZ-BT14/016, FFR16, SR32, SEC08, DSR01): D-PR/1673 is a token "
            "(master type 3) with the units' Japanese name, and eg_printings listed every card of the base's name. The pick is an id swap "
            "at token creation (0x140137a73), so a unit printing would make the token that grade 3 unit. Now a printing must have the "
            "base's name AND master type (eg_type: master +0x3C). EG_PMAX (printings of one card, base included; the id scan stops at "
            f"the cap) 24 -> 64: `cards/{FOLDER}` (Tristen) adds 24 promo Energy Generators and one fan-made Energy Generator art (D-EX01/001 EX, not an official card; 32 with the game's / 2025 ones) and 8 "
            "token art printings (Plant x6, Shadow Army, SYSTEM CODE: X-ceed; "
            "base = the game's card, no rows, no token row). prprint.c maps the new Energy Generators to DZ-SD01/005 (511, set 40) and "
            "D-PR/1677 to DZ-BT04/T02 (7532, set 49): those cards' abilities are hard-coded. Self test: the slice B / cut-in fakes "
            "get master types (t_eg_type_b) and a unit named like a token is checked to be no printing of it. replay.c RP_ART_PMAX "
            "(printings its art search tries, = EG_PMAX) 24 -> 64 too: a replay of a deck with one of the later Energy Generators "
            "would not find its pick, and a replay asking first would have left the printings cache cut at 24 for the session. "
            "landscape_table.h: + the 24 new crests (gen_landscape.py).")
    rd.write_bytes(r.replace(anchor, note + nl + nl + anchor, 1).encode("utf-8"))
    print(f"engine {V}: egalt.c, prprint.c ({len(rows)} rows), vgdd2_engine.c, README.md")


# Related Cards tags (make_package stops when cards/relations.json lacks a packaged card). relations.py generate needs an
# installed game; its rule for a reprint (same EN name and text) is "that card's tags": the Energy Generators = D-PR/1199's,
# D-PR/1677 = DZ-BT14/T02X's, the Plants = DZ-BT10/T02's ([]), Shadow Army = D-BT01/T01's (the game's own: none).
REL_LIKE = {"DZ-SD01/005": "D-PR/1199", "DZ-BT04/T02": "DZ-BT14/T02X", "D-BT05/T02": "DZ-BT10/T02", "D-BT01/T01": None}


def relations_entries():
    f = UP / "cards" / "relations.json"
    raw = f.read_text(encoding="utf-8")
    rel = json.loads(raw)
    reg = json.loads((CARDS / "_data" / "registry.json").read_text(encoding="utf-8"))
    add = {}
    for code in reg["id_of"]:
        like = REL_LIKE[reg["sources"][code]["base"]]
        add[code] = rel["cards"][like] if like else []
    keys = sorted(set(rel["cards"]) | set(add))
    lines = raw.split("\n")
    for code in sorted(add):
        if code in rel["cards"]:
            continue
        nxt = next(k for k in keys[keys.index(code) + 1:] if k in rel["cards"])   # the next existing code (none sorts last)
        i = lines.index(f'    "{nxt}": {json.dumps(rel["cards"][nxt])},')
        lines.insert(i, f'    "{code}": {json.dumps(add[code])},')
    raw = "\n".join(lines)
    for tag in {t for v in add.values() for t, k in v if k == 3}:     # "cards" = members of an exact tag (kind 3)
        old = rel["new_tags"][str(tag)]["cards"]
        n = old + sum(1 for v in add.values() if [tag, 3] in v)
        a2 = f'"{tag}": {{"cards": {old}, '
        assert raw.count(a2) == 1, a2
        raw = raw.replace(a2, f'"{tag}": {{"cards": {n}, ')
    json.loads(raw)
    f.write_bytes((raw).encode("utf-8"))
    print(f"relations.json: {len(add)} codes")


def landscape():
    """landscape_table.h + the new crests (their faces are landscape prints turned clockwise). His gen_landscape.py, run on
    the new folder only (this worktree has his art as LFS pointers, so a full run cannot compare his faces), merged with
    the header's entries for his cards: the same text his full run writes when his header is current."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("gen_landscape", UP / "engine" / "gen_landscape.py")
    gl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gl)
    real = gl.glob

    class OnlyOurs:
        @staticmethod
        def glob(pattern, recursive=False):
            return sorted(real.glob(str(CARDS / "*.json")))
    gl.glob = OnlyOurs
    try:
        ours = gl.landscape_cards()
    finally:
        gl.glob = real
    hdr = Path(gl.HEADER)
    his = [(int(m[1]), m[2].lower(), m[3], m[4]) for m in
           re.finditer(r"\{(\d+), LS_(CW|CCW)\},   /\* (\S+) \((.*)\) \*/", hdr.read_text(encoding="utf-8"))]
    merged = sorted({c[0]: c for c in his + ours}.values())
    assert len(merged) == len(his) + len(ours) and all(w == "cw" for _, w, _, _ in ours), (len(his), len(ours))
    hdr.write_bytes(gl.header_text(merged).encode("utf-8"))
    print(f"landscape_table.h: {len(his)} + {len(ours)} new = {len(merged)}")


def check():
    sys.path.insert(0, str(UP))
    os.chdir(UP)
    import modtool
    assert Path(modtool.__file__).resolve().parent == UP, modtool.__file__
    assert "super:" not in Path(modtool.__file__).read_text(encoding="utf-8"), "his modtool must be unpatched"
    home = SRC / "modtool_home"   # kept: his first run indexes every COMP bundle of the archive (backup/bundle_map.json)
    home.mkdir(exist_ok=True)
    modtool.set_home(str(home), str(PRISTINE_GAME))
    from types import SimpleNamespace
    modtool.cmd_build_card(SimpleNamespace(spec=[str(CARDS)], dry_run=True, show=True, keep_art=False))


def ours(V):
    test_edits(WORK / "engine" / "src" / "egalt.c", V)
    edit(WORK / "engine" / "src" / "egalt.c", [
        ("#define EG_PMAX         24                                        /* printings of one card */",
         f"#define EG_PMAX         64                                        /* printings of one card ({V}: 24 -> 64, 31 Energy Generators) */")])
    print("our engine/src/egalt.c: EG_PMAX 64 + self test types")


if __name__ == "__main__":
    {"cards": cards, "check": check}.get(sys.argv[1], lambda: {"engine": engine, "ours": ours}[sys.argv[1]](sys.argv[2]))()
