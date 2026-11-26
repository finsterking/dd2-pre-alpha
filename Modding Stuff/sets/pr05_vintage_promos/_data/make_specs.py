"""Vintage promos our deck lists need and the game lacks (2026-11-21, user: "add the promos to its own promo pack") ->
donor-style card specs (skeletons) in sets/pr05_vintage_promos/cards/<clan>/<CODE>_slug.json. Copied from the G-set make_specs
(new_g_set.py), keyed by the codes in dingdongdb.json (fetch_dingdongdb.py) + VANILLA (no DingDongDB page: Super mod stats).

Ids: IDS below, block 27201-27299. Rarity PR = byte 17, as all 93 of the game's own PR cards.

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
# VINTAGE-PR05 = the user's "Legion" promo rows (notes/sets/promo_list_user_20261124.tsv), 2026-11-24. JP PR numbers plain;
# Nazel / Grossvile have no PR printing (MBD3 = their DingDongDB / Super product code), Evo's promo = MB/022 (user: "Yes, add
# both promos" for Taffy PR/0261 + Evo MB/022). Ids 27201+ (g_ids_free.py 27201-27299: free, 2026-11-24).
CODES = ["PR/0191", "PR/0192", "PR/0194", "PR/0195B", "PR/0195W", "PR/0199", "PR/0200", "PR/0201", "PR/0202", "PR/0204", "PR/0207", "PR/0208", "PR/0210", "PR/0211", "PR/0212", "PR/0214", "PR/0215", "PR/0248", "PR/0250", "PR/0251", "PR/0252", "PR/0253", "PR/0255", "PR/0256", "PR/0257", "PR/0261", "MBD3/001", "MBD3/006", "MB/022"]
IDS = {c: 27201 + i for i, c in enumerate(CODES)}
VANILLA = {}
# PR/0250 Harmonics Messiah: printed (pre-errata, 2015) text from the HD scan of its EN printing PR/0145EN (B:/Cardfight Vanguard/
# Hd Cardfight logos/Updated Removed Erratas/PR): a vanilla all-clans G unit. DingDongDB and Super carry the D-era errata.
# "From all clans and nations" = Cray Elemental (nation 0 / clan 1), as G-BT01/043 Atmos.
CLAN_FIX = {"PR/0250": {"clan": "Cray Elemental", "nation": None, "race": ["Messiah"]}}
STRIDE_EN = ("(This card cannot be in your main deck)\n[Stride](Released when both players' vanguards are grade 3 or greater!)-Stride Step-"
             "[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] [Stride] this "
             "card on your (VC) from face down. (When this card strides, it gains the power and card name of one heart. At the end of "
             "the turn, return it face up)")
STRIDE_JP = ("（このカードはメインデッキに入れることができない）\n【超越】（お互いのヴァンガードがグレード３以上で解放！）-ストライドステップ-"
             "[あなたの手札からグレードの合計が３以上になるように1枚以上選び、捨てる]裏のこのカードを(V)に【超越】する。"
             "（超越した時、ハーツ１枚のパワーとカード名を得る。このユニットは、ターンの終わりに表で戻る）")
# PR prints only the Stride paragraph (no "(cannot be in your main deck)" line, scans #6-#8), as DingDongDB has it
STRIDE_BT01_EN = ("[Stride](Released when both players' vanguards are grade 3 or greater!)-Stride Step-[Choose one or more cards with "
                  "the sum of their grades being 3 or greater from your hand, and discard them] [Stride] this card on your (VC) from face down.")
STRIDE_BT01_JP = ("【超越】（お互いのヴァンガードがグレード３以上で解放！）-ストライドステップ-[あなたの手札からグレードの合計が３以上に"
                  "なるように１枚以上選び、捨てる]裏のこのカードを(V)に【超越】する。")
W_IDS = {}   # {"SET/003W": id}: the W print of a B / W pair (the B print takes ID_BASE + N)
OLD_TEXT = {"PR/0250": ("(This card cannot be in your main deck)\n[Stride](If the conditions and costs are fulfilled, you may Stride "
                        "until end of turn)\n[CONT]:This card is from all clans and nations.",
                        "（Ｇユニットはメインデッキに入れることができない）\n【超越】（条件とコストを満たすとそのターンの終わりまで超越できる）\n"
                        "【永】：このカードはすべての、クランと国家に属する。")}   # printed text of errata'd cards
OLD_STATS = {}  # printed stats of errata'd cards ({code: {"shield": 10000}}), read off the same scans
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


def super_en(code: str) -> list:
    """the card's EN paragraphs from the Super mod (F:/DD2 Super Mod Data cards.tsv: already in our markup)"""
    import csv
    root = Path("F:/DD2 Super Mod Data/sets")
    tsvs = [root / "7_Promos/PR - Vintage promo cards/cards.tsv", root / "6_Collabs_and_events/MBD3/cards.tsv",
            root / "6_Collabs_and_events/MB/cards.tsv"]
    row = next(r for tsv in tsvs for r in csv.DictReader(tsv.open(encoding="utf-8"), delimiter="\t") if r["code"] == code)
    return [p.strip() for p in re.split(r" (?=\{(?:AUTO|ACT|CONT)\})", row["text"]) if p.strip()]


def jp_tidy(p: str) -> str:
    """G-set JP style: 【Gブレイク】(N) -> {GB:N}; stray spaces after 【 / before {VC} (DingDongDB slips on PR/0312, 0327)"""
    p = re.sub(r"【Gブレイク】\((\d)\)", r"{GB:\1}", p)
    return p.replace("【 {", "【{").replace("あなたの {", "あなたの{")


def match_order(en_p: list, jp_p: list, code: str) -> list:
    """EN paragraphs in the JP order of kinds (PR/0318: the Super text lists CONT before AUTO)"""
    kind = lambda p: re.match(r"\{(AUTO|ACT|CONT)\}", p).group(1) if re.match(r"\{(AUTO|ACT|CONT)\}", p) else p[:4]   # noqa: E731
    if len(en_p) != len(jp_p) or [kind(p) for p in en_p] == [kind(p) for p in jp_p]:
        assert len(en_p) == len(jp_p), f"{code}: {len(en_p)} EN vs {len(jp_p)} JP paragraphs"
        return en_p
    left, out = list(en_p), []
    for j in jp_p:
        e = next(p for p in left if kind(p) == kind(j))
        left.remove(e)
        out.append(e)
    return out


def legion_markup(t: str) -> str:
    """the Super / DingDongDB Legion wording -> ours (BT16 / BT17 specs): "[Legion 20000]"Mate"" -> {i:55} "Mate" , "[Legion]" -> Legion"""
    t = re.sub(r'\[Legion 20000\] ?"([^"]+)" ?\(', r'{i:55} "\1" (', t)
    t = re.sub(r"【双闘20000】「", "{i:55} 「", t)
    return t.replace("[Legion]", "Legion").replace("【双闘】", "双闘")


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
    data = json.loads((HERE / "dingdongdb.json").read_text(encoding="utf-8"))
    written = kept = 0
    for v in VANILLA.values():
        v.update(rar="PR", txt="", txtJa="")
    for code in CODES:
        recs = data.get(code) or [{"id": code, "lang": "jp", **VANILLA[code]}]
        x = next((r for r in recs if r.get("id") == code), None)
        x = {**x, **CLAN_FIX.get(code, {})}
        code_en = code if code.endswith("EN") else code + "EN"
        stats = {**stats_of(x, races), **OLD_STATS.get(code_en[:-2], {})}
        has_jp = any(r.get("id") == code and r.get("lang") == "jp" for r in recs)   # BT11/055: EN only in DDB
        jp_rec = next((r for r in recs if r.get("lang") == "jp" and r.get("nj") and r.get("n") == x["n"]), None) if not x.get("txtJa") else None
        txt, txt_ja = OLD_TEXT.get(code, (x.get("txt"), x.get("txtJa") or (jp_rec or {}).get("txtJa")))   # PR/0080EN: JP PR/0143
        assert code in OLD_TEXT or "Updated" not in (txt or ""), f"{code}: errata text in DingDongDB, add its printed text to OLD_TEXT"
        en_p, jp_p = [tidy_en(t) for t in vt.en(txt)], vt.jp(txt_ja)
        if code not in OLD_TEXT and x.get("txt"):
            # DingDongDB's EN of these promos has slips (lost header icons on JP records, "[Generation Break 1]" left raw, Pansy
            # "<;Neo Nectar>;"): the Super mod's EN (our markup, matches the JP wording) for all but PR/0080EN (official EN record)
            en_p = super_en(code)
        jp_p = [legion_markup(jp_tidy(p)) for p in jp_p]
        en_p = [legion_markup(p) for p in en_p]
        en_p = en_p if code in OLD_TEXT else match_order(en_p, jp_p, code)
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
