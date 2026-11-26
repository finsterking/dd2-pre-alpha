"""FC02 Fighters Collection 2014 (vintage) -> donor-style card specs (skeletons) in
sets/fc02/cards/<clan>/<SET>_NNN_slug.json.

Source: dingdongdb.json (tools/fetch_dingdongdb.py). Texts: tools/vintage_text.py (EN 172/172, JP 169/172 identical
on BT09). Stats in the game's numbers (vintage nation 11-15, clan, race via common.mbb section 9, skill, rarity,
trigger: derived from BT09 records vs the game's own rows). Base = a vintage game card (regulation 2) of the same
card type, clan, grade and trigger, newest set first. "abilities" carry the texts + "_todo"; encoding them is the
per-card work (apply_abilities). Reprints of game cards get the game card as base and its rows ("_reprint").
SP printings are made later from these (make_printings). Existing specs are kept unless --force.

Ids (free, checked 2026-11-07: 17977-32100 empty, BT16 ends at 17976): FC02/NNN = 18000+N (32001-32029), FC02/Snn =
32040+nn, FC02/023 W art = 32050 (make_sp.py). 28 new cards (023 has a B and a W art on DingDongDB: B = the main card), 7 SP
printings of retail cards (S01-S07). DingDongDB rarity "-": these are RRR-class foils, rarity byte 5.

python -E make_specs.py [--force]
"""
import json
import re
import struct
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CARDS = HERE.parent / "cards"
TOOLS = HERE.parents[2] / "tools"
sys.path[:0] = [str(TOOLS), str(TOOLS / "donor_modtool")]
import modtool  # noqa: E402
import tbb  # noqa: E402
import vintage_text as vt  # noqa: E402

ID_BASE = {"FC02": 32000}   # 18000 until 2026-11-13
# Legion Campaign promos (PR/0130-0144, 0159-0164; user 2026-11-08: "add them to our FC02 pack"): ids 32060.. (free: FC02 uses
# 32001-32029, SP 32041-32050); no JP printing exists (English-only promos), so the EN text and face show in every language
PR_IDS = {**{n: 32060 + n - 130 for n in range(130, 145)}, **{n: 32075 + n - 159 for n in range(159, 165)}}
# New promos (user 2026-11-08: Lock Break Campaign PR/0102-0107 EN, Legion pairs, LB4 vanguards): their numbers clash with the game's Japanese
# PR/0086.. cards, so the code carries "EN" (PR/0086EN); ids from the free gaps 32081-32100, 32030-32040, 32051.
NEW_PR_IDS = {102: 32081, 103: 32082, 104: 32083, 105: 32084, 106: 32085, 107: 32086, 146: 32087, 147: 32088, 148: 32089, 149: 32090, 166: 32091, 167: 32092, 211: 32093, 217: 32094, 218: 32095, 219: 32096, 86: 32097, 89: 32098, 98: 32099, 101: 32100, 108: 32030, 109: 32031, 115: 32032, 116: 32033, 117: 32034, 119: 32035, 121: 32036, 122: 32037, 124: 32038, 126: 32039, 127: 32040, 128: 32051}
NATIONS = {"United Sanctuary": 11, "Dragon Empire": 1, "Star Gate": 12, "Dark Zone": 13, "Magallanica": 14, "Zoo": 15}
TYPES = {"Normal Unit": 1, "Trigger Unit": 2}
RARITY = {"PR": 5, "C": 1, "R": 2, "RR": 4, "RRR": 5, "ЯЯЯ": 5, "SP": 9, "LR": 9, "TD": 7, "-": 5}          # TD = rarity byte of every game trial deck card
SKILL = {"Boost": 1, "Intercept": 2, "Twin Drive": 3}
TRIGGERS = {"Critical": 1, "Draw": 2, "Heal": 4, "Stand": 6}


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")[:48]


def game_cards(arc) -> list[dict]:
    """every vintage card the game has, with the stats base picking compares"""
    out = []
    en = tbb.Tbb(arc.read(arc.by_h1(modtool.TEXT_TABLES["en"]))).sections[0]
    for r in modtool.master_rows(arc):
        r = bytes(r)
        u32 = lambda o: struct.unpack_from("<I", r, o)[0]          # noqa: E731
        if struct.unpack_from("<H", r, 0x18)[0] != 2:
            continue
        cid = u32(0)
        out.append({"code": modtool.card_code_of(r), "id": cid, "name": en.get(cid) or "", "nation": u32(0x1C),
                    "clan": u32(0x2C), "type": r[0x3C], "grade": r[0x3D], "skill": r[0x3E], "trigger": r[0x42],
                    "power": u32(0x48), "shield": u32(0x4C)})
    return out


def stats_of(x: dict, races: dict) -> dict:
    race = x.get("race") or []
    out = {
        "nation": NATIONS[x["nation"]],
        "clan": modtool.CLANS[x["clan"].lower()],
        "grade": int(x.get("g") or 0),
        "power": int(x.get("pow") or 0),
        "shield": int(x.get("sh") or 0),
        "race": races.get(race[0], 0) if race else 0,
        "race2": races.get(race[1], 0) if len(race) > 1 else 0,
        "rarity": RARITY[x["rar"]],
        "skill": next((SKILL[s] for s in (x.get("skills") or []) if s in SKILL), 0),
        "type": TYPES[x["type"]],
        "trigger": TRIGGERS.get(x.get("trig") or "", 0),
    }
    return out


def pick_base(stats: dict, game: list) -> tuple[str, int]:
    def score(g):
        s = 100 if g["clan"] == stats["clan"] else (30 if g["nation"] == stats["nation"] else 0)
        s += 50 if g["grade"] == stats["grade"] else 0
        s += 40 if stats["trigger"] and g["trigger"] == stats["trigger"] else 0
        s += 20 if g["power"] == stats["power"] else 0
        s += 20 if g["shield"] == stats["shield"] else 0
        s += 10 if g["skill"] == stats["skill"] else 0
        s += {"BT09": 6, "BT08": 5, "BT07": 4, "EB05": 4, "EB04": 3}.get(g["code"].split("/")[0], 0)
        s += 3 if re.fullmatch(r"[A-Z]+\d+/\d+", g["code"]) else 0          # a normal printing, not SP
        return s
    cands = [g for g in game if g["type"] == stats["type"]]
    best = max(cands, key=score)
    return best["code"], score(best)


def tidy_en(t: str) -> str:
    """BT12's DingDongDB English has typing slips the game's text does not (BT09/BT11 calibrated without them)."""
    t = re.sub(r"(\]) ?(?=[A-Za-z])", r"\1 ", t)                         # "[{CB:1}]When" -> "[{CB:1}] When"
    t = re.sub(r"(boosts|boosted|boosting|intercept|Boost|Intercept)\(\{i:", r"\1 ({i:", t)    # "boosts({i:38})"
    t = re.sub(r":\{REST\} this unit\] ?", ":[{REST} this unit] ", t)         # missing "["
    t = t.replace("Silver thorn", "Silver Thorn").replace("if your have", "if you have").replace('"rides', '" rides')
    return t


def main():
    force = "--force" in sys.argv
    modtool.set_home(tempfile.mkdtemp(prefix="fc02_specs_"), str(HERE.parents[3]))
    arc = modtool.Archive(modtool.APP_DIR)
    game = game_cards(arc)
    by_name = {}
    for g in game:
        by_name.setdefault(g["name"].lower(), []).append(g)
    races = {k: v for k, v in json.loads((HERE / "races_en.json").read_text(encoding="utf-8")).items()}
    data = json.loads((HERE / "dingdongdb.json").read_text(encoding="utf-8"))
    data.update(json.loads((HERE / "dingdongdb_pr.json").read_text(encoding="utf-8")))
    written = kept = 0
    for code_en, recs in sorted(data.items()):
        x = next((r for r in recs if r.get("id") == code_en), None)
        m = re.fullmatch(r"(FC02|PR)/(\d+)EN(?:-B)?", code_en)
        if not x or not m:            # SP / LR printings come from make_sp.py
            continue
        code = f"{m.group(1)}/{m.group(2)}" + ("EN" if m.group(1) == "PR" and int(m.group(2)) in NEW_PR_IDS else "")
        stats = stats_of(x, races)
        has_jp = any(r.get("id") == code and r.get("lang") == "jp" for r in recs)   # BT11/055: EN only in DDB
        en_p, jp_p = [tidy_en(t) for t in vt.en(x.get("txt"))], vt.jp(x.get("txtJa"))
        if not jp_p:                  # DingDongDB has no JP text for a few cards (BT11/055): the EN text shows there
            jp_p = en_p
        reprint = next((g for g in by_name.get(x["n"].lower(), []) if g["clan"] == stats["clan"]), None)
        if reprint:
            base, score = reprint["code"], 999
        else:
            base, score = pick_base(stats, game)
        abilities = [{"text": e, "text_jp": j, "_todo": True} for e, j in zip(en_p, jp_p)]
        spec = {
            "code": code, "id": (NEW_PR_IDS.get(int(m.group(2))) or PR_IDS[int(m.group(2))]) if m.group(1) == "PR" else ID_BASE[m.group(1)] + int(m.group(2)), "base": base, "ability_table": "BT09",
            "name": x["n"], "name_jp": x.get("nj") or x["n"], "reading_jp": x.get("nj") or x["n"],
            "flavor": "", "illustrator": x.get("ill") or "",
            "art": f"../../art/printed/{code.replace('/', '_')}_en.png",
            "art_jp": f"../../art/printed/{code.replace('/', '_')}_{'jp' if has_jp else 'en'}.png",
            "illust_crop": "55,8,295,270",
            "stats": stats, "copies": 4, "abilities": abilities,
            "_status": "todo",
            "_ddb": {"race": x.get("race"), "skills": x.get("skills"), "trig": x.get("trig"), "rar": x.get("rar"),
                     "img": x.get("img"), "base_score": score},
        }
        if reprint:
            spec["_reprint"] = reprint["code"]
        folder = CARDS / slug(x["clan"])
        path = folder / f"{code.replace('/', '_')}_{slug(x['n'])}.json"
        if path.exists() and not force:
            kept += 1
            continue
        folder.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        written += 1
    print(f"{written} specs written, {kept} kept")


if __name__ == "__main__":
    main()
