"""VINTAGE-PR06 = the user's "G" promo rows (notes/sets/promo_list_user_20261124.tsv, 2026-11-24) -> donor-style card specs
(skeletons) in sets/pr06_vintage_promos/cards/<clan>/<CODE>_slug.json. Copied from sets/pr_vintage_promos/_data/make_specs.py.

Codes: codes.json (pick_codes.py: the DingDongDB PR printing, JP numbers plain / EN-only with EN, else the product code MB/0xx).
Ids: ids.json, pinned on first run from 27301 in list order (block 27301-27599, g_ids_free.py 2026-11-24); append-only, a code
never changes its id. Records: dingdongdb.json (written here from fetch_pages.py's ddb_pages.json). Rarity PR = byte 17.
Parked (not written): PARKED below.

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

NAME_JP = {}
PAGES = json.loads((HERE / "ddb_pages.json").read_text(encoding="utf-8"))
CODE_OF = json.loads((HERE / "codes.json").read_text(encoding="utf-8"))          # {list name: code}
PARKED = {"PR/0320": "Mikazuki Munechika (grade 2 vanilla, Touken Ranbu): our game has no Touken Ranbu clan"}
CODES = [c for c in CODE_OF.values() if c not in PARKED]
_ids_path = HERE / "ids.json"
IDS = json.loads(_ids_path.read_text(encoding="utf-8")) if _ids_path.exists() else {}
for _c in CODES:                                    # append-only: new codes take the next free id of the block
    if _c not in IDS:
        IDS[_c] = max([27300, *IDS.values()]) + 1
assert max(IDS.values()) <= 27599, "id block 27301-27599 is full"
_ids_path.write_text(json.dumps(IDS, indent=1), encoding="utf-8")
SUPER_OF = {c: PAGES[n]["super"] for n, c in CODE_OF.items()
            if json.loads((HERE.parents[2] / "notes/sets/promo_gap_20261124_sources.json").read_text(encoding="utf-8"))[n]["super"]}
# no DingDongDB page: stats from the Super mod (F:/DD2 Super Mod Data, same clan / nation numbers as ours), vanilla
VANILLA = {
    "PR/0338": {"n": "Geisharaizer", "nj": "ゲイシャライザー", "nation": "Star Gate", "clan": "Nova Grappler", "g": 0,
                "pow": 5000, "sh": 5000, "trig": "Draw", "type": "Trigger Unit", "skills": ["Boost"], "race": ["Battleroid"],
                "ill": "Quily"},   # face: official cardlist/PR/pr_0338.png (no DingDongDB page)
}
STRIDE_EN = ("(This card cannot be in your main deck)\n[Stride](Released when both players' vanguards are grade 3 or greater!)-Stride Step-"
             "[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] [Stride] this "
             "card on your (VC) from face down. (When this card strides, it gains the power and card name of one heart. At the end of "
             "the turn, return it face up)")
STRIDE_JP = ("（Ｇユニットはメインデッキに入れることができない）\n【超越】（お互いのヴァンガードがグレード３以上で解放！）-ストライドステップ-"
             "[あなたの手札からグレードの合計が３以上になるように1枚以上選び、捨てる]裏のこのカードを(V)に【超越】する。"
             "（超越した時、ハーツ１枚のパワーとカード名を得る。このユニットは、ターンの終わりに表で戻る）")
# PR prints only the Stride paragraph (no "(cannot be in your main deck)" line, scans #6-#8), as DingDongDB has it
STRIDE_BT01_EN = ("[Stride](Released when both players' vanguards are grade 3 or greater!)-Stride Step-[Choose one or more cards with "
                  "the sum of their grades being 3 or greater from your hand, and discard them] [Stride] this card on your (VC) from face down.")
STRIDE_BT01_JP = ("【超越】（お互いのヴァンガードがグレード３以上で解放！）-ストライドステップ-[あなたの手札からグレードの合計が３以上に"
                  "なるように１枚以上選び、捨てる]裏のこのカードを(V)に【超越】する。")
W_IDS = {}   # {"SET/003W": id}: the W print of a B / W pair (the B print takes ID_BASE + N)
_HEAL_BIND = ('[AUTO]:When this card is discarded from hand for the cost of calling a [G Guardian], [COST][bind this card face up & '
              'choose another card with "[Heal] Heal" from your drop zone, and bind it face up], and [Counter-Charge 1] or [Soul-Charge 1].')
_LOST_AGE_EN = ("(This card cannot be in your main deck)\n[Stride](Released when both players' vanguards are grade 3 or greater!)-Stride "
                "Step-[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] [Stride] "
                "this card on your (VC) from face down. (When this card strides, it gains the power and card name of one heart. At the end "
                "of the turn, return it face up)\n[AUTO](VC):When this unit's attack hits a vanguard, choose one of your opponent's "
                "rear-guards, and your opponent puts that unit on the bottom of his or her deck.")
_LOST_AGE_JP = ("（Ｇユニットはメインデッキに入れることができない）\n【超越】（お互いのヴァンガードがグレード３以上で解放！）-ストライドステップ-"
                "[あなたの手札からグレードの合計が３以上になるように１枚以上選び、捨てる]裏のこのカードを(V)に【超越】する。（超越した時、"
                "ハーツ１枚のパワーとカード名を得る。このユニットは、ターンの終わりに表で戻る）\n【自】【(V)】：このユニットのアタックがヴァンガード"
                "にヒットした時、相手のリアガードを１枚選び、相手はそのユニットを山札の下に置く。")
# printed (pre-errata) text, read off the HD old-text scans B:/Cardfight Vanguard/Hd Cardfight logos/Updated Removed Erratas/PR
# (PR-0152EN = PR/0354, PR-0449EN = PR/0740, PR-0452EN = PR/0739); EN/JP as DingDongDB writes them, vt.en / vt.jp convert.
# Lost Age's JP is written in the G-set style from the EN scan (no JP old-text scan); the heal triggers' JP = DDB minus the update line.
OLD_TEXT = {"PR/0354": (_LOST_AGE_EN, _LOST_AGE_JP), "PR/0740": (_HEAL_BIND, None), "PR/0739": (_HEAL_BIND, None)}
_STRIDE_SHORT = ("{i:30}-Stride Step-[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and "
                 "discard them] {i:30} this card on your {VC} from face down.")
# EN paragraphs by hand where neither Super nor DingDongDB pairs with the JP (Super joins Jirron's two lines; Nightrose has no
# Super row and DingDongDB's EN lost the Stride paragraph + half the cost): written from the JP in the Super / G-set wording
EN_FIX = {
    "PR/0296": None,    # = Super's first paragraph split at its Stride icon (see main)
    "PR/0686": [_STRIDE_SHORT,
                "{ACT}{{VC}}{1/TURN}:[{CB:1} & Choose a face down card with the same card name as this unit from your G Zone, and turn it "
                "face up] Choose up to the number of face up cards in your G Zone +1 cards from your drop zone, call them to separate "
                "{RC} as hollowed, and if you called three or more cards, this unit gets {CRIT}1.",
                "{AUTO}{{VC}}:At the beginning of your battle phase, choose one of your units for each card with \"Nightrose\" in its card "
                "name in your drop zone, and they get {POWER}5000 until end of turn."],
}
OLD_STATS = {"PR/0740": {"shield": 10000}, "PR/0739": {"shield": 10000}}  # the scans: 10000 shield (errata 15000)
NATIONS = {"United Sanctuary": 11, "Dragon Empire": 1, "Star Gate": 12, "Brandt Gate": 12, "Keter Sanctuary": 11, "Dark Zone": 13, "Dark States": 13, "Magallanica": 14, "Zoo": 15}
TYPES = {"Normal Unit": 1, "Trigger Unit": 2, "G Unit": 22}
RARITY = {"PR": 17, "C": 1, "R": 2, "RR": 4, "RRR": 5, "GR": 5, "ЯЯЯ": 5, "SP": 9, "LR": 9, "TD": 7, "LD": 7}          # TD = rarity byte of every game trial deck card
SKILL = {"Boost": 1, "Intercept": 2, "Twin Drive": 3, "Triple Drive!!!": 4}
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


def g_power(pow_text) -> int:
    """'15000+' (a G unit: the heart's power + 15000) -> -15001 as the game stores it, as u32; plain numbers as they are."""
    text = str(pow_text or 0)
    return (-int(text[:-1]) - 1) & 0xFFFFFFFF if text.endswith("+") else int(text)


def stats_of(x: dict, races: dict) -> dict:
    race = x.get("race") or []
    out = {
        # Cray Elemental (PR/043 Atmos) has no clan in the game: nation 0 / clan 1 as the Super mod stores it (unverified)
        "nation": NATIONS[x["nation"]] if x.get("nation") else 0,
        "clan": 1 if x["clan"] == "Cray Elemental" else modtool.CLANS[x["clan"].lower()],
        "grade": int(x.get("g") or 0),
        "power": g_power(x.get("pow")),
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


def super_en(code: str):
    """the card's EN paragraphs from the Super mod (F:/DD2 Super Mod Data cards.tsv: already in our markup), or None"""
    import csv
    sc = SUPER_OF.get(code)
    if not sc:
        return None
    folder = {"PR/": "7_Promos/PR - Vintage promo cards", "MB/": "6_Collabs_and_events/MB"}[sc[:3]]
    tsv = Path("F:/DD2 Super Mod Data/sets") / folder / "cards.tsv"
    row = next((r for r in csv.DictReader(tsv.open(encoding="utf-8"), delimiter="	") if r["code"] == sc), None)
    if row is None or not row["text"].strip():
        return None
    # a keyword name may lead the paragraph ("Time Leap-{ACT}"): split before it too; the G unit's "(cannot be in your main
    # deck)" line is its own paragraph in the JP
    text = re.sub(r"^\(This card cannot be in your main deck\) ", "(This card cannot be in your main deck)\n", row["text"])
    return [p.strip() for p in re.split(r"\n|(?<=[.)\]]) (?=(?:[A-Z][A-Za-z ]+-)?\{(?:AUTO|ACT|CONT)\})", text) if p.strip()]


def jp_tidy(p: str) -> str:
    """G-set JP style: 【Gブレイク】(N) -> {GB:N}; stray spaces after 【 / before {VC} (DingDongDB slips on PR/0312, 0327)"""
    p = re.sub(r"【Gブレイク】\((\d)\)", r"{GB:\1}", p)
    return p.replace("【 {", "【{").replace("あなたの {", "あなたの{")


def match_order(en_p: list, jp_p: list, code: str) -> list:
    """EN paragraphs in the JP order of kinds (PR/0318: the Super text lists CONT before AUTO)"""
    kind = lambda p: re.search(r"\{(AUTO|ACT|CONT)\}", p[:40]).group(1) if re.search(r"\{(AUTO|ACT|CONT)\}", p[:40]) else p[:4]   # noqa: E731
    if len(en_p) != len(jp_p) or [kind(p) for p in en_p] == [kind(p) for p in jp_p]:
        assert len(en_p) == len(jp_p), f"{code}: {len(en_p)} EN vs {len(jp_p)} JP paragraphs"
        return en_p
    left, out = list(en_p), []
    for j in jp_p:
        e = next(p for p in left if kind(p) == kind(j))
        left.remove(e)
        out.append(e)
    return out


def tidy_en(t: str) -> str:
    """BT12's DingDongDB English has typing slips the game's text does not (BT09/BT11 calibrated without them)."""
    t = re.sub(r"(\]) ?(?=[A-Za-z])", r"\1 ", t)                         # "[{CB:1}]When" -> "[{CB:1}] When"
    t = re.sub(r"(boosts|boosted|boosting|intercept|Boost|Intercept)\(\{i:", r"\1 ({i:", t)    # "boosts({i:38})"
    t = re.sub(r":\{REST\} this unit\] ?", ":[{REST} this unit] ", t)         # missing "["
    t = t.replace("Silver thorn", "Silver Thorn").replace("if your have", "if you have").replace('"rides', '" rides')
    return t


def main():
    force = "--force" in sys.argv
    modtool.set_home(tempfile.mkdtemp(prefix="prvintage_specs_"), str(HERE.parents[3]))
    arc = modtool.Archive(modtool.APP_DIR)
    game = game_cards(arc)
    by_name = {}
    for g in game:
        by_name.setdefault(g["name"].lower(), []).append(g)
    races = {k: v for k, v in json.loads((HERE / "races_en.json").read_text(encoding="utf-8")).items()}
    data = {CODE_OF[n]: p["recs"] for n, p in PAGES.items() if CODE_OF[n] not in PARKED}
    (HERE / "dingdongdb.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    written = kept = 0
    for v in VANILLA.values():
        v.update(rar="PR", txt="", txtJa="")
    for code in CODES:
        recs = data.get(code) or [{"id": code, "lang": "jp", **VANILLA[code]}]
        x = next((r for r in recs if r.get("id") == code), None)
        code_en = code if code.endswith("EN") else code + "EN"
        stats = {**stats_of(x, races), **OLD_STATS.get(code, {})}
        has_jp = any(r.get("id") == code and r.get("lang") == "jp" for r in recs)   # BT11/055: EN only in DDB
        jp_rec = next((r for r in recs if r.get("lang") == "jp" and r.get("nj") and r.get("n") == x["n"]), None) if not x.get("txtJa") else None
        txt, txt_ja = OLD_TEXT.get(code, (x.get("txt"), x.get("txtJa") or (jp_rec or {}).get("txtJa")))
        if txt_ja is None:              # heal triggers: DDB's JP minus its "アップデート" line
            txt_ja = "\n".join(l for l in x["txtJa"].split("\n") if "アップデート" not in l).strip()
        assert code in OLD_TEXT or "Updated" not in (txt or ""), f"{code}: errata text in DingDongDB, add its printed text to OLD_TEXT"
        en_p, jp_p = [tidy_en(t) for t in vt.en(txt)], vt.jp(txt_ja)
        if x.get("txt") and code not in OLD_TEXT and super_en(code):
            # DingDongDB's EN of these promos has slips (lost header icons on JP records, "[Generation Break 1]" left raw, Pansy
            # "<;Neo Nectar>;"): the Super mod's EN (our markup, matches the JP wording) for all but PR/0080EN (official EN record)
            en_p = super_en(code)
        jp_p = [jp_tidy(p) for p in jp_p]
        if code == "PR/0296":
            en_p = [*re.split(r" (?=\{i:30\})", en_p[0], maxsplit=1), *en_p[1:]]
        if EN_FIX.get(code):
            en_p = EN_FIX[code]
        try:
            en_p = match_order(en_p, jp_p, code)
        except (AssertionError, StopIteration):        # Super splits the G unit's Stride text differently: DingDongDB's EN
            ddb_en = [tidy_en(t) for t in vt.en(txt)]
            if len(en_p) == len(jp_p):       # same count, kinds read differently ("(This card" vs "（Ｇユニット"): by position
                pass
            elif len(ddb_en) == len(jp_p):
                print(code, "EN from DingDongDB (Super paragraphs do not pair)")
                en_p = ddb_en
            else:
                print(code, f"PARAGRAPHS DO NOT PAIR ({len(en_p)} Super / {len(ddb_en)} DDB EN vs {len(jp_p)} JP): hand fix")
                en_p = (en_p + [""] * len(jp_p))[:len(jp_p)]
        if not jp_p:                  # DingDongDB has no JP text for a few cards (BT11/055): the EN text shows there
            jp_p = en_p
        reprint = next((g for g in by_name.get(x["n"].lower(), []) if g["clan"] == stats["clan"]), None)
        if stats["type"] == 22:          # no vintage G unit: a vintage grade 3 normal unit of the clan (see the docstring)
            base, score = pick_base({**stats, "type": 1, "grade": 3, "power": 11000, "skill": 3}, game)
        elif reprint:
            base, score = reprint["code"], 999
        else:
            base, score = pick_base(stats, game)
        abilities = [{"text": e, "text_jp": j, "_todo": True} for e, j in zip(en_p, jp_p)]
        # DingDongDB slip: the EN record often lacks the Japanese name (name parts match on it): any record, then NAME_JP
        nj = next((r["nj"] for r in recs if r.get("nj")), None) or NAME_JP.get(code) or x["n"]
        spec = {
            "code": code, "id": IDS[code], "base": base,
            "ability_table": "BT09",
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
