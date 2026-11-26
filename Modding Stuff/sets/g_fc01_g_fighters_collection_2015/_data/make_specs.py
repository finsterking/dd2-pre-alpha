"""G-FC01 Generation Stride (vintage, Mar 2015; built like sets/g_td01_td03) -> donor-style card specs (skeletons) in
sets/g_fc01_g_fighters_collection_2015/cards/<clan>/<SET>_NNN_slug.json. Same as sets/bt17/_data/make_specs.py, plus G units (type 22).

G units (fixed 2026-11-12): base = a VINTAGE grade 3 of the clan (pick_base as a normal unit), stats type 22 / grade 4, so the
card is vintage from its base in our builder AND in the author's installer (the tester add-on: no regulation stat exists;
the first build took the standard DZ-BT06/005 and the add-on's G units came out standard). Engine 10.6.126+ gunits.c: master
type 22 + vintage = G deck, Stride, G guard. Power "15000+" = -15001 as the game's own G units (DZ-BT06/005, D-SS03/017):
the heart's power + 15000 after a Stride; written as its u32 (4294952295) because both builders pack power unsigned.
Old printed text (user rule 2026-11-12, notes/sets/g_errata_scans_map_20261112.md): a DingDongDB text starting "Updated:" is the
errata; OLD_TEXT holds the printed text read off the HD scan (EN) and written in the printed JP style.

Ids (G era plan C1 = 20000-21999, checked 2026-11-12: nothing used above 18702): G-FC01/NNN = 31470+N (001-115);
special printings (S / SP / Re) later in 31520+.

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
ID_BASE = {"G-FC01": 31470}
STRIDE_EN = ("(This card cannot be in your main deck)\n[Stride](Released when both players' vanguards are grade 3 or greater!)-Stride Step-"
             "[Choose one or more cards with the sum of their grades being 3 or greater from your hand, and discard them] [Stride] this "
             "card on your (VC) from face down. (When this card strides, it gains the power and card name of one heart. At the end of "
             "the turn, return it face up)")
STRIDE_JP = ("（Ｇユニットはメインデッキに入れることができない）\n【超越】（お互いのヴァンガードがグレード３以上で解放！）-ストライドステップ-"
             "[あなたの手札からグレードの合計が３以上になるように1枚以上選び、捨てる]裏のこのカードを(V)に【超越】する。"
             "（超越した時、ハーツ１枚のパワーとカード名を得る。このユニットは、ターンの終わりに表で戻る）")
# G-FC01 prints only the Stride paragraph (no "(cannot be in your main deck)" line, scans #6-#8), as DingDongDB has it
STRIDE_BT01_EN = ("[Stride](Released when both players' vanguards are grade 3 or greater!)-Stride Step-[Choose one or more cards with "
                  "the sum of their grades being 3 or greater from your hand, and discard them] [Stride] this card on your (VC) from face down.")
STRIDE_BT01_JP = ("【超越】（お互いのヴァンガードがグレード３以上で解放！）-ストライドステップ-[あなたの手札からグレードの合計が３以上に"
                  "なるように１枚以上選び、捨てる]裏のこのカードを(V)に【超越】する。")
def _g(en, jp):
    return STRIDE_BT01_EN + "\n[AUTO](VC):" + en, STRIDE_BT01_JP + "\n【自】【(V)】：" + jp


# printed text of errata'd cards (notes/sets/g_errata_scans_map_20261112.md; scans read full size 2026-11-13): Stride + the AUTO,
# the errata's G-zone ACT / CONT are not on the cards. 027 (scan #15): DingDongDB's record text is broken ("$48").
W_IDS = {}   # {"SET/003W": id}: the W print of a B / W pair (the B print takes ID_BASE + N)
OLD_TEXT = {
    "G-FC01/027": _g("When this unit's attack hits a vanguard, look at three cards from the top of your deck, search for up to one card "
                     "from among them, put it face up into your damage zone, and shuffle your deck. If you put a card into your damage "
                     "zone this way, choose a face up grade 2 or less card from your damage zone, call it to (RC), and that unit gets "
                     "[Power] +2000 until end of turn.",
                     "このユニットのアタックがヴァンガードにヒットした時、あなたの山札を上から３枚見て、１枚まで探し、表でダメージゾーンに"
                     "置き、その山札をシャッフルする。この効果でダメージゾーンにカードを置いたら、あなたのダメージゾーンから表のグレード２"
                     "以下のカードを１枚選び、(R)にコールし、そのユニットはそのターン中、パワー＋2000。"),
    "G-FC01/032": _g("When this unit's attack hits a vanguard, your opponent chooses a card from his or her hand, and discards it.",
                     "このユニットのアタックがヴァンガードにヒットした時、相手は自分の手札から１枚選び、捨てる。"),
    "G-FC01/033": ("{0}\n[AUTO](VC):[Choose one of your rear-guards, and retire it] When this unit attacks a vanguard, you may pay the "
                   "cost. If you do, until end of that battle, this unit gets [Power] +5000, and \"[AUTO](VC):When this unit's attack hits "
                   "a vanguard, choose one of your opponent's rear-guards, and retire it.\".".format(STRIDE_BT01_EN),
                   "{0}\n【自】【(V)】：[あなたのリアガードを１枚選び、退却させる]このユニットがヴァンガードにアタックした時、コストを払って"
                   "よい。払ったら、そのバトル中、このユニットのパワー＋5000し、『【自】【(V)】：このユニットのアタックがヴァンガードに"
                   "ヒットした時、相手のリアガードを１枚選び、退却させる。』を得る。".format(STRIDE_BT01_JP)),
    "G-FC01/039": _g("[Choose a card from your hand, and put it into your soul] When this unit's attack hits a vanguard, you may pay the "
                     "cost. If you do, search your deck for up to one card, call it to (RC), shuffle your deck, and that unit gets "
                     "[Power] +5000 until end of turn.",
                     "[あなたの手札から１枚選び、ソウルに置く]このユニットのアタックがヴァンガードにヒットした時、コストを払ってよい。"
                     "払ったら、あなたの山札から１枚まで探し、(R)にコールし、その山札をシャッフルし、そのユニットはそのターン中、パワー＋5000。"),
    "G-FC01/041": _g("When this unit's attack hits a vanguard, choose a grade 2 or less card from your soul, call it to (RC), and that "
                     "unit gets [Power] +2000 until end of this turn.",
                     "このユニットのアタックがヴァンガードにヒットした時、あなたのソウルからグレード２以下のカードを１枚選び、(R)にコール"
                     "し、そのユニットはそのターン中、パワー＋2000。"),
    "G-FC01/046": _g("When this unit's attack hits a vanguard, choose a rear-guard in your opponent's front row and back row, and those "
                     "units cannot [Stand] during your opponent's next stand phase.",
                     "このユニットのアタックがヴァンガードにヒットした時、相手の前列と後列のリアガードをそれぞれ１枚ずつ選び、それらの"
                     "ユニットは相手の次のスタンドフェイズ中、【スタンド】できない。"),
    # scan #25: GB1 RC AUTO (opponent attacks: a vanguard of 10000 or less +1000) + "from all clans"; the errata made it a CONT +
    # an AUTO for 11000-or-less vanguards
    "G-FC01/050": ("[AUTO](RC)[Generation Break 1](This ability is active if you have one or more face up G units in total on your (VC) "
                   "or G zone):When your opponent's unit attacks a vanguard, choose one of your vanguards, and if that unit's [Power] "
                   "is 10000 or less, that unit gets [Power] +1000 until end of that battle.\n[CONT]:This card is from all clans and "
                   "nations.",
                   "【自】【(R)】【Gブレイク】(1)（あなたの(V)かGゾーンに表のGユニットが合計１枚以上で有効）：相手のユニットがヴァンガード"
                   "にアタックした時、あなたのヴァンガードを１枚選び、そのユニットのパワーが10000以下なら、そのバトル中、パワー＋1000。\n"
                   "【永】：このカードは全てのクランと国家に属する。"),
    # scan #10 = DingDongDB's English (not marked "Updated"), but its Japanese is the errata (G-zone ACT + CONT): the printed AUTO
    "G-FC01/047": _g("When this unit's attack hits a vanguard, choose one of your rear-guards, until end of turn, it gets [Power] "
                     "+4000, and \"[AUTO](RC):When this unit attacks a vanguard, if this unit's [Power] is 20000 or greater, draw a card.\".",
                     "このユニットのアタックがヴァンガードにヒットした時、あなたのリアガードを１枚選び、そのターン中、パワー＋4000し、"
                     "『【自】【(R)】：このユニットがヴァンガードにアタックした時、このユニットのパワーが20000以上なら、１枚引く。』を与える。"),
}
OLD_STATS = {}  # printed stats of errata'd cards ({code: {"shield": 10000}}), read off the same scans
NATIONS = {"United Sanctuary": 11, "Dragon Empire": 1, "Star Gate": 12, "Brandt Gate": 12, "Keter Sanctuary": 11, "Dark Zone": 13, "Dark States": 13, "Magallanica": 14, "Zoo": 15}
TYPES = {"Normal Unit": 1, "Trigger Unit": 2, "G Unit": 22}
RARITY = {"C": 1, "R": 2, "RR": 4, "RRR": 5, "GR": 5, "ЯЯЯ": 5, "SP": 9, "LR": 9, "TD": 7, "LD": 7}          # TD = rarity byte of every game trial deck card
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
        # Cray Elemental (G-FC01/043 Atmos) has no clan in the game: nation 0 / clan 1 as the Super mod stores it (unverified)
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


def tidy_en(t: str) -> str:
    """BT12's DingDongDB English has typing slips the game's text does not (BT09/BT11 calibrated without them)."""
    t = re.sub(r"(\]) ?(?=[A-Za-z])", r"\1 ", t)                         # "[{CB:1}]When" -> "[{CB:1}] When"
    t = re.sub(r"(boosts|boosted|boosting|intercept|Boost|Intercept)\(\{i:", r"\1 ({i:", t)    # "boosts({i:38})"
    t = re.sub(r":\{REST\} this unit\] ?", ":[{REST} this unit] ", t)         # missing "["
    t = t.replace("Silver thorn", "Silver Thorn").replace("if your have", "if you have").replace('"rides', '" rides')
    return t


def main():
    force = "--force" in sys.argv
    modtool.set_home(tempfile.mkdtemp(prefix="gfc01_specs_"), str(HERE.parents[3]))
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
        m = re.fullmatch(r"(G-FC01)/(\d+)EN(-[BW])?", code_en)   # -B / -W: the two prints of a Duo (G-CB01)
        if not x or not m:            # SP / LR printings come from make_sp.py
            continue
        code = code_en[:-4] + code_en[-1] if m.group(3) else code_en[:-2]          # G-CB01/003EN-B -> G-CB01/003B
        stats = {**stats_of(x, races), **OLD_STATS.get(code, {})}
        has_jp = any(r.get("id") == code and r.get("lang") == "jp" for r in recs)   # BT11/055: EN only in DDB
        txt, txt_ja = OLD_TEXT.get(code, (x.get("txt"), x.get("txtJa")))
        assert code in OLD_TEXT or "Updated" not in (txt or ""), f"{code}: errata text in DingDongDB, add its printed text to OLD_TEXT"
        en_p, jp_p = [tidy_en(t) for t in vt.en(txt)], vt.jp(txt_ja)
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
            "code": code, "id": W_IDS[code] if code in W_IDS else ID_BASE[m.group(1)] + int(m.group(2)), "base": base,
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
