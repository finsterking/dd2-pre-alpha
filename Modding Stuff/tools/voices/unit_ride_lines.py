"""ZERO lines that name ONE unit (ride calls fv02001+, Legion / unit calls fv10xxx / fv11xxx) -> the card ids of that unit in our
card pool, matched on the Japanese text (the English transcripts are machine translations). Data for the engine's "ride a given
card -> play its line" (notes/tools_ports/unit_ride_lines_plan_20261116.md).

python -E -X utf8 unit_ride_lines.py       -> output/unit_ride_lines/unit_ride_lines.csv (+ a summary on screen)
"""
import csv
import pickle
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

from rapidfuzz import fuzz, process

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
sys.path.insert(0, str(WORK / "tools"))
CSV_IN = Path(r"B:\Cardfight Vanguard\Cardfight Vanguard Zero\Vanguard ZERO\Characters\All voice lines.csv")
OUT = WORK / "output" / "unit_ride_lines" / "unit_ride_lines.csv"
CUE = re.compile(r"fv(02(?!000)\d{3}|1[01]\d{3})$")
# the transcripts are speech-to-text: names come out close, not exact (後期の獅子 for 光輝の獅子), so the line is cut into pieces at
# punctuation and call words and each piece is scored against every card name; the best piece wins
SPLIT = re.compile(r"[!！?？、。,.\s]|ライト|ライド|レギオン|レギアン|ストライド|ジェネレーション|コール")
CALL = re.compile(r"ライト|ライド|レギオン|レギアン")
MIN_SCORE = 76
# card names write these in kanji with a katakana reading; the transcripts hear the reading (normalized: no ー)
READINGS = {"リベレイタ": "解放者", "リベレタ": "解放者", "リベンジャ": "撃退者", "スタベイダ": "星輝兵", "スターベイダ": "星輝兵",
            "イレイザ": "抹消者", "ジュエルナイト": "宝石騎士", "ブロウラ": "喧嘩屋",
            "極光の騎士": "旭光の騎士"}      # Taiyou's ride line: the transcript hears 旭光 (Sunrise Ray) as 極光
EN_SPLIT = re.compile(r"[!?.]|,\s(?=[A-Z])|(?:Ride|Legion|Stride|Generation|Call),?")
EN_MIN = 90                    # the English line is a translation: only near-exact official names count


def norm(s):
    """Japanese name in one comparable form: width folded, no spaces / dots / punctuation / long-vowel variants."""
    s = unicodedata.normalize("NFKC", s)
    return re.sub(r"[\s・･、。,.!！?？「」『』〜~\-‐－ー—()（）:：'\"“”=＝]", "", s)


# ZERO characters filed without a name (2026-11-16, told by their own lines): 109 Gouki, 201 Katsumi ("この森川勝美"), 118 Takuto
# (skin 002 Takuto, 003 Reverse Takuto with Star-vaders: our Reverse Takuto 115)
ZERO_ALIAS = {"Other unnamed/109": "gouki daimonji", "Other unnamed/201": "katsumi morikawa", "Other unnamed/118": "takuto tatsunagi"}
SKIN = {"Other unnamed/118": "Skin 002", "507 Taiyou Asukawa": "Skin 003"}   # Tristen 59 speaks with Taiyou skin 003 (user 2026-11-23)      # normal Takuto 153 (2026-11-16); his Reverse skin 003 comes in by reverse_skins()


def reverse_skins():
    """ZERO character -> its Reverse skin (build_skins.OUTFIT_VOICES, the outfits' voices): their ride lines name the "Я" units
    (2026-11-16 user: "dont forget the reverse fighters lines"); a unit both skins name gets both recordings in one row."""
    sys.path.insert(0, str(WORK / "tools" / "mod_pipeline"))
    import build_skins
    return {character: f"Skin {skin}" for character, skin in build_skins.OUTFIT_VOICES.values()}
# fighters outside sets/fighters that are ZERO characters too (DD1 fighters 48-50, Misaki 57 and Reverse Kai 61 in mods/fighters)
OTHER = {"aichi sendou": [48], "toshiki kai": [49, 61], "ren suzugamori": [50], "misaki tokura": [57], "chrono shindou": [47],
         # friends' RP fighters = ZERO characters since 2026-12-01 (user): Matt 510, Tristen 509, Hao 531, Harvey 535
         "yuichirou kanzaki": [58], "shouma shinonome": [59], "kazuma toukairin": [60], "saori fuchitaka": [62]}
# stride chants that name no unit ("Stride Generation!" after a speech): a row for every G unit of the fighter's CPU deck instead
STRIDE_ANY = {"507 Taiyou Asukawa": ["Sunrise Ray Radiant Sword, Gurguit", "Golden Dragon, Spearcross Dragon", "Golden Dragon, Scourge Point Dragon",
                                     "Absolution Lion King, Mithril Ezel", "Sacred Heaven Prayer Master, Reia", "Golden Beast, Sleimy Flare",
                                     "Fast Chase Golden Knight, Cambell", "Golden Dragon, Ray Breath Dragon", "Golden Knight of Incandescence, Ebraucus"]}


def fighter_numbers():
    """ZERO character name (lower case) -> our fighter numbers: every set whose name is that character, also its Reverse / Season /
    Link Joker pictures (they share the character's voice)."""
    import json
    out = defaultdict(list, {k: list(v) for k, v in OTHER.items()})
    for f in (WORK / "sets" / "fighters").glob("*/fighter.json"):
        s = json.loads(f.read_text(encoding="utf-8"))
        if s.get("number"):
            en = re.sub(r"^(Reverse|Link Joker) |\s*\(.*\)$", "", s.get("name", {}).get("en", "")).lower()
            en = {"reverse kamui": "kamui katsuragi", "link joker aichi": "aichi sendou"}.get(s["name"]["en"].lower(), en)
            out[en].append(s["number"])
    return out


def main():
    numbers = fighter_numbers()
    cards = pickle.load(open(WORK / "tools" / "vgsim" / "cache" / "carddb.pkl", "rb"))["cards"]
    author = WORK / "tools" / "vgsim" / "cache" / "carddb_author.pkl"   # 2026-11-23: the add-on's G sets (Tristen = Taiyou's
    if author.exists():                                                  # Gurguit lines) are only in the pool as installed on I:
        cards = {**pickle.load(open(author, "rb"))["cards"], **cards}
    by_name = defaultdict(list)
    for c in cards.values():
        if c.jp_name and len(norm(c.jp_name)) >= 3:
            by_name[norm(c.jp_name)].append(c)
    names = list(by_name)
    by_en = defaultdict(list)
    for c in cards.values():
        if len(c.name) >= 6:
            by_en[c.name.lower()].append(c)
    en_names = list(by_en)
    rows, hit = [], 0
    reverse = reverse_skins()
    for r in csv.DictReader(open(CSV_IN, encoding="utf-8-sig")):
        if r["Skin"] not in (SKIN.get(r["Character"], "Skin 001"), reverse.get(r["Character"])) or not CUE.match(r["Code"]):
            continue
        # the unit is the whole name after the last call word ("ライド! 孤高の騎士、ガンスロット!"); a line without one (Stride / Legion
        # lines name the unit first) is tried piece by piece. A short piece alone would match any longer name (アルフレッド -> Alfred Early)
        call = CALL.split(r["Japanese"])
        tail = norm("".join(call[-1:])) if len(call) > 1 else ""
        for heard_as, written in READINGS.items():
            tail = tail.replace(heard_as, written)
        pieces = [tail] if len(tail) >= 3 else [norm(s) for s in SPLIT.split(r["Japanese"]) if len(norm(s)) >= 3]
        best = max((process.extractOne(s, names, scorer=fuzz.ratio) + (s,) for s in pieces), key=lambda m: m[1], default=None)
        found = by_name[best[0]] if best and best[1] >= MIN_SCORE else []
        heard = best[3] if best else ""
        if not found:              # second opinion: the English line against the English card names
            tail_en = re.split(r"(?:Ride|Legion)", r["English"])
            en = [s.strip(" ,!?.").lower() for s in (tail_en[-1:] if len(tail_en) > 1 else EN_SPLIT.split(r["English"]))
                  if len(s.strip(" ,!?.")) >= 6]
            m = max((process.extractOne(s, en_names, scorer=fuzz.ratio) + (s,) for s in en), key=lambda m: m[1], default=None)
            if m and m[1] >= EN_MIN:
                found, best, heard = by_en[m[0]], m, m[3]
        if not found and r["Code"].startswith("fv11") and r["Character"] in STRIDE_ANY:
            found = [c for n in STRIDE_ANY[r["Character"]] for c in by_en[n.lower()]]
            best, heard = (None, 100), "any stride"
        hit += bool(found)
        name = ZERO_ALIAS.get(r["Character"]) or re.sub(r"^\d+ ", "", r["Character"]).lower()
        rows.append({"fighters": " ".join(map(str, sorted(numbers.get(name, [])))),
                     "zero_char": r["Character"], "skin": r["Skin"], "cue": r["Code"], "japanese": r["Japanese"], "english": r["English"],
                     "unit_jp": found[0].jp_name if found else "", "unit_en": found[0].name if found else "",
                     "score": round(best[1]) if best else 0, "heard": heard,
                     "card_ids": " ".join(str(c.id) for c in sorted(found, key=lambda c: c.id)),
                     "file": r["File"]})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} unit lines, {hit} matched to cards -> {OUT}")


FIRST_LINE, LAST_LINE = 148, 199     # past the game's 147; menu keys start at line 200 (fanchars.sound_ids)
KINDS = {"fv02": 13, "fv11": 49}     # fight_cardlink UniqueVoice event kinds: 13 = ride, 49 = stride (0x1401096a2 / 0x1401be53d)
ZERO_ROOT = CSV_IN.parent


def ace_lines():
    """{fighter number: (lines, rows)} from the CSV: lines = [(file line, ZERO ogg)] from 148 on in cue order; rows = UniqueVoice rows
    [(kind, [card ids], [file lines])]: one per unit (its lines together, up to 4, the game picks one at random). Legion calls
    (fv10) have no card event in the game: skipped."""
    out = {}
    for r in csv.DictReader(open(OUT, encoding="utf-8-sig")):
        kind = KINDS.get(r["cue"][:4])
        if not (kind and r["card_ids"] and r["fighters"]):
            continue
        for n in map(int, r["fighters"].split()):
            lines, rows = out.setdefault(n, ([], {}))
            if FIRST_LINE + len(lines) > LAST_LINE:
                print(f"fighter {n}: more than {LAST_LINE - FIRST_LINE + 1} unit lines, {r['cue']} left out")
                continue
            line = FIRST_LINE + len(lines)
            lines.append((line, ZERO_ROOT / r["file"]))
            voices = rows.setdefault((kind, r["card_ids"]), [])
            if len(voices) < 4:
                voices.append(line)
    return {n: (lines, [(k, [int(c) for c in ids.split()], v) for (k, ids), v in rows.items()]) for n, (lines, rows) in out.items()}


if __name__ == "__main__":
    main()
