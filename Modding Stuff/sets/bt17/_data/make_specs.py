"""BT17 Infinite Rebirth (vintage) -> donor-style card specs (skeletons) in
sets/bt17/cards/<clan>/<SET>_NNN_slug.json.

Source: dingdongdb.json (tools/fetch_dingdongdb.py). Texts: tools/vintage_text.py (EN 172/172, JP 169/172 identical
on BT09). Stats in the game's numbers (vintage nation 11-15, clan, race via common.mbb section 9, skill, rarity,
trigger: derived from BT09 records vs the game's own rows). Base = a vintage game card (regulation 2) of the same
card type, clan, grade and trigger, newest set first. "abilities" carry the texts + "_todo"; encoding them is the
per-card work (apply_abilities). Reprints of game cards get the game card as base and its rows ("_reprint").
SP printings are made later from these (make_printings). Existing specs are kept unless --force.

Ids (free, checked 2026-11-07 against every mod: 17733-18100 empty): BT17/NNN = 17800+N (17801-17944), TD17/NNN = 17760+N
(17761-17777, TD17 lives in this set and mod), BT17/Snn = 17950+nn, BT17/Lnn = 17970+nn (make_sp.py).
The English BT17 holds JP BT17 + BT17 + TD15 + MBT01 cards: 144 cards, 14 SP and 6 LR printings (L02/L04 = TD14/005, L06 = TD17/006).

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

NAME_JP = {"BT17/027": "煉獄竜 ブレイクダウン・ドラゴン", "BT17/028": "煉獄竜騎士 イルハーム", "BT17/007": "星輝兵 ヴェノムダンサー", "BT17/008": "星輝兵 ダークゾディアック", "BT17/010": "リコリスの銃士 ヴェラ", "BT17/025": "牡丹の銃士 マルティナ"}
ID_BASE = {"BT17": 12700, "TD17": 12660}
NATIONS = {"United Sanctuary": 11, "Dragon Empire": 1, "Star Gate": 12, "Dark Zone": 13, "Magallanica": 14, "Zoo": 15}
TYPES = {"Normal Unit": 1, "Trigger Unit": 2}
RARITY = {"C": 1, "R": 2, "RR": 4, "RRR": 5, "ЯЯЯ": 5, "SP": 9, "LR": 9, "TD": 7}          # TD = rarity byte of every game trial deck card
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
    modtool.set_home(tempfile.mkdtemp(prefix="bt17_specs_"), str(HERE.parents[3]))
    arc = modtool.Archive(modtool.APP_DIR)
    game = game_cards(arc)
    by_name = {}
    for g in game:
        by_name.setdefault(g["name"].lower(), []).append(g)
    races = {k: v for k, v in json.loads((HERE / "races_en.json").read_text(encoding="utf-8")).items()}
    data = json.loads((HERE / "dingdongdb.json").read_text(encoding="utf-8"))
    written = kept = 0
    for code_en, recs in sorted(data.items()):
        x = next((r for r in recs if r.get("id") == code_en), None)
        m = re.fullmatch(r"(BT17|TD17)/(\d+)EN", code_en)
        if not x or not m:            # SP / LR printings come from make_sp.py
            continue
        code = code_en[:-2]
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
        # DingDongDB slip: the EN record often lacks the Japanese name (name parts match on it): any record, then NAME_JP
        nj = next((r["nj"] for r in recs if r.get("nj")), None) or NAME_JP.get(code) or x["n"]
        spec = {
            "code": code, "id": ID_BASE[m.group(1)] + int(m.group(2)), "base": base, "ability_table": "BT09",
            "name": x["n"], "name_jp": nj, "reading_jp": nj,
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
