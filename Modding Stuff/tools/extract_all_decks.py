"""Every deck list in the Vanguard games, sorted by clan, read only -> Modding Stuff/decks/from_games/<Clan>/*.txt + INDEX.csv.

Dear Days 2, Dear Days 1: deck_recipe tables. Vanguard EX: DeckRecipe, TrialDeckRecipe, GetDeck tables from the Switch dump. 3DS games: the deck records
inside their code, found by shape: name pointer, description pointer, first vanguard, then (card, count) pairs adding up to 50. Ride to Victory packs count<<28 | id;
Lock On Victory and the G game hold the count in the low byte of the second word. The 3DS card tables come from output/<game>_rom (re/extract_3ds_ai.py).
Clan: most common clan of the cards, by matching Japanese names to Dear Days 2; else a clan named in the deck's name. Output is game-derived: keep it local.

python -E -X utf8 extract_all_decks.py
"""
import collections
import csv
import re
import shutil
import struct
import sys
import tempfile
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parent
GAME = WORK.parent
sys.path[:0] = [str(HERE), str(HERE / "donor_modtool")]
import cards as card_tables  # noqa: E402
import modtool  # noqa: E402
import tbb  # noqa: E402

OUT = WORK / "decks" / "from_games"
DD1 = Path("E:/Program Files/Steam/steamapps/common/VGDD/app")
EX = Path.home() / "AppData" / "Roaming" / "eden" / "dump" / "01009B600B9AA000" / "romfs" / "App" / "Table"
ROMS = {"Ride to Victory (3DS)": ("rtv_rom", "A"), "Lock On Victory (3DS)": ("lov_rom", "B"), "G game VGG (3DS)": ("vgg_rom", "B")}
BASE = 0x100000
RUBY = re.compile(r"<\|([^|]*)\|[^|]*\|>")
JP_TEXT = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff\uff00-\uffef]")
JP_CLANS = {"ロイヤルパラディン": "Royal Paladin", "オラクルシンクタンク": "Oracle Think Tank", "シャドウパラディン": "Shadow Paladin", "ゴールドパラディン": "Gold Paladin",
            "エンジェルフェザー": "Angel Feather", "ジェネシス": "Genesis", "かげろう": "Kagero", "ぬばたま": "Nubatama", "たちかぜ": "Tachikaze", "むらくも": "Murakumo",
            "なるかみ": "Narukami", "ノヴァグラップラー": "Nova Grappler", "ディメンジョンポリス": "Dimension Police", "エトランジェ": "Etranger", "リンクジョーカー": "Link Joker",
            "ダークイレギュラーズ": "Dark Irregulars", "スパイクブラザーズ": "Spike Brothers", "ペイルムーン": "Pale Moon", "グランブルー": "Granblue", "バミューダ": "Bermuda Triangle",
            "アクアフォース": "Aqua Force", "メガコロニー": "Megacolony", "グレートネイチャー": "Great Nature", "ネオネクタール": "Neo Nectar", "ギアクロニクル": "Gear Chronicle"}
NATIONS = {v: k.title() for k, v in modtool.NATIONS.items()}
ANIME = {"先導アイチ": "Aichi Sendou", "櫂トシキ": "Toshiki Kai", "戸倉ミサキ": "Misaki Tokura", "葛木カムイ": "Kamui Katsuragi", "雀ヶ森レン": "Ren Suzugamori", "新田シン": "Shin Nitta",
         "三和タイシ": "Taishi Miwa", "鳴海アサカ": "Asaka Narumi", "新城テツ": "Tetsu Shinjou", "蒼龍レオン": "Leon Soryu", "光定ケンジ": "Kenji Mitsusada", "伊吹コウジ": "Kouji Ibuki",
         "立凪タクト": "Takuto Tatsunagi", "森川カツミ": "Katsumi Morikawa", "井崎ユウタ": "Yuta Izaki", "大文字ゴウキ": "Gouki Daimonji", "大文字ナギサ": "Nagisa Daimonji", "矢作キョウ": "Kyou Yahagi",
         "立凪スイコ": "Suiko Tatsunagi", "立凪コーリン": "Kourin Tatsunagi", "立凪レッカ": "Rekka Tatsunagi", "新導クロノ": "Chrono Shindou", "安城トコハ": "Tokoha Anjou", "綺場シオン": "Shion Kiba"}


def english_label(s):
    """Deck names: the clan part in English. The rest of a story deck's own title stays Japanese."""
    for jp, en in sorted(JP_CLANS.items(), key=lambda x: -len(x[0])):
        s = s.replace(jp, en + " ")
    s = s.replace("オラクル", "Oracle Think Tank ")
    return unicodedata.normalize("NFKC", s).strip()


def wiki_names():
    """lookup_card_names.py: Japanese name -> English, code, clan. Clans and nations in Dear Days 2's spelling."""
    path = WORK / "decks" / "from_games_names.json"
    out = {}
    if path.exists():
        import json
        nations = {v.lower(): v for v in NATIONS.values()}
        for jp, v in json.loads(path.read_text(encoding="utf-8")).items():
            if v:
                clan = re.sub(r"\s*<.*$|\{\{.*$", "", v.get("clan") or "").strip()
                if clan.lower() in nations:
                    clan = f"Nation - {nations[clan.lower()]}"
                out[norm(jp)] = {"code": v.get("code") or "", "en": v["name"], "jp": jp, "clan": clan or None}
    return out


class Dd2Names:
    """Japanese name -> English name, code, clan or nation, from Dear Days 2."""

    def __init__(self, arc, master=None):
        en, jp = (tbb.Tbb(arc.read(arc.by_h1(modtool.TEXT_TABLES[k]))).sections[0] for k in ("en", "jp"))
        self.by_id, self.by_jp = {}, {}
        for r in tbb.Tbb(arc.read(master or arc.by_path(modtool.MASTER_PATH))).sections[0].rows:
            cid = struct.unpack_from("<I", r, 0)[0]
            clan = modtool.CLAN_NAMES.get(struct.unpack_from("<I", r, 0x2C)[0])
            nation = NATIONS.get(struct.unpack_from("<I", r, 0x1C)[0])
            card = {"id": cid, "code": r[4:24].split(b"\0")[0].decode(), "en": en.get(cid) or "", "jp": jp.get(cid) or "", "clan": clan or (f"Nation - {nation}" if nation else None)}
            self.by_id[cid] = card
            if card["jp"]:
                self.by_jp.setdefault(norm(card["jp"]), card)
        self.wiki = wiki_names()

    def find(self, jp, fallback_code):
        """Dear Days 2's card first, then the English from lookup_card_names.py, then the game's own id and Japanese name."""
        card = self.by_jp.get(norm(jp))
        if card:
            return card
        card = self.wiki.get(norm(jp))
        if card:
            return {**card, "code": card["code"] or fallback_code}
        return {"code": fallback_code, "en": "", "jp": jp, "clan": None}


def norm(s):
    s = unicodedata.normalize("NFKC", s)      # some games write CEO in full-width letters
    return re.sub(r"[\s\u3000・]", "", RUBY.sub(r"\1", s))


def clan_of(cards, hint=""):
    votes = collections.Counter()
    for count, card in cards:
        if card.get("clan"):
            votes[card["clan"]] += count
    if votes and votes.most_common(1)[0][1] * 2 >= sum(count for count, _ in cards if True) * 0.6:
        return votes.most_common(1)[0][0]
    for jp, en in JP_CLANS.items():
        if jp in hint:
            return en
    return votes.most_common(1)[0][0] if votes else "Unknown clan"


def dd_decks(game, arc, tables, names, chars):
    out = []
    for regulation, path in tables:
        t = tbb.Tbb(arc.read(arc.by_path(path)))
        for k, row in enumerate(t.sections[0].rows):
            f = struct.unpack_from(f"<{len(row) // 2}H", row)
            cards = []
            for r in t.sections[k + 1].rows:
                c, n = struct.unpack("<HH", r[:4])
                cards.append((n, names.by_id.get(c, {"code": f"id {c}", "en": "", "jp": "", "clan": None})))
            top = max(cards, key=lambda x: x[0])[1] if cards else {}
            key = names.by_id.get(f[3], {}).get("en") or top.get("en") or top.get("code", "")
            who = chars.get(f[4], "")
            clan = modtool.CLAN_NAMES.get(f[2]) or clan_of(cards)
            out.append({"game": game, "name": f"recipe {f[0]} {key}", "fighter": who, "regulation": regulation, "first": names.by_id.get(f[9], {}).get("en", "") if len(f) > 9 else "",
                        "about": "", "clan": clan, "cards": cards})
    return out


def character_names(arc):
    try:
        s = tbb.Tbb(arc.read(arc.by_path("language/en/table/common/common.mbb"))).sections[1]
        return {i: s.get(i) or "" for i in range(0, 80)}
    except Exception:
        return {}


def ex_decks(names):
    text = tbb.Tbb((EX / "MBB" / "Card" / "Card.mbb").read_bytes()).sections[0]
    out = []

    def add(label, rows):
        cards = []
        for r in rows:
            c, n = struct.unpack_from("<II", r)
            jp = text.get(c) or ""
            cards.append((n, names.find(jp, f"EX {c}")))
        if sum(n for n, _ in cards) >= 40:
            top = max(cards, key=lambda x: x[0])[1]
            out.append({"game": "Vanguard EX", "name": f"{label} {top['en'] or top['jp']}", "fighter": "", "regulation": "", "first": "", "about": "", "clan": clan_of(cards), "cards": cards})

    for table, label, first in (("Common/DeckRecipe/DeckRecipe.tbb", "recipe", 1), ("Shop/TrialDeck/TrialDeckRecipe.tbb", "trial deck", 0), ("Story/GetDeck/GetDeck.tbb", "story deck", 1)):
        t = tbb.Tbb((EX / "TBB" / table).read_bytes())
        for k, s in enumerate(t.sections[first:]):
            add(f"{label} {k + 1}", s.rows)
    return out


def rom_decks(game, folder, kind, names):
    c = (WORK / "output" / "rom_research" / folder / "code_dec.bin").read_bytes()
    arr = struct.unpack(f"<{len(c) // 4}I", c[:len(c) // 4 * 4])

    def ustr(ptr):
        o = ptr - BASE
        if not 0 <= o < len(c) - 2 or o % 2:
            return ""
        e = o
        while c[e:e + 2] != b"\0\0" and e - o < 300 and e + 2 < len(c):
            e += 2
        return c[o:e].decode("utf-16le", "replace")

    def label(ptr):
        s = ustr(ptr)
        return s if s and JP_TEXT.search(s) and "\ufffd" not in s else ""

    found = []
    for i in range(0, len(arr) - 6):
        if not BASE < arr[i] < BASE + len(c) or not BASE < arr[i + 1] < BASE + len(c):
            continue
        if not arr[i + 2] or arr[i + 2] > 0x7FFFFFF:
            continue
        pairs, total, j = [], 0, i + 3
        while j + 1 < len(arr) and total < 60 and len(pairs) < 50:
            if kind == "A":
                n, cid = arr[j] >> 28, arr[j] & 0xFFFFFFF
                if not 1 <= n <= 4 or arr[j + 1] != 0x1111:
                    break
            else:
                cid, n = arr[j], arr[j + 1] & 0xFF
                if not 1 <= n <= 4 or not cid or cid > 0x7FFFFFF or arr[j + 1] >> 24:
                    break
            pairs.append((cid, n))
            total += n
            j += 2
        if total == 50 and len(pairs) >= 5:
            name, about = label(arr[i]), label(arr[i + 1])
            if name and len(name) < 60:
                found.append((RUBY.sub(r"\1", name), RUBY.sub(r"\1", about).replace("\n", ""), arr[i + 2], pairs))
    wanted = {cid for _, _, first, pairs in found for cid, _ in pairs} | {first for _, _, first, _ in found}
    id_names = {}
    for j in range(len(arr) - 2):
        if arr[j] in wanted and arr[j] not in id_names:
            s = label(arr[j + 2])
            if s and len(s) < 60 and not s.startswith("@"):
                id_names[arr[j]] = RUBY.sub(r"\1", s)
    out = []
    for name, about, first, pairs in found:
        cards = []
        for cid, n in pairs:
            jp = id_names.get(cid, "")
            cards.append((n, names.find(jp, f"3DS {cid}")))
        who = next((en + " (anime deck)" for jp, en in ANIME.items() if jp in about), "")
        out.append({"game": game, "name": english_label(name), "fighter": who, "regulation": "vintage", "first": names.find(id_names.get(first, ""), "").get("en") or id_names.get(first, ""), "about": about, "clan": clan_of(cards, name + about), "cards": cards})
    print(f"{game}: {len(found)} deck records, {len(id_names)} of {len(wanted)} card ids named")
    return out


def main():
    modtool.set_home(tempfile.mkdtemp(prefix="all_decks_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    names = Dd2Names(arc)
    decks = dd_decks("Dear Days 2", arc, [("vintage", "table/common/deck_recipe/deck_recipe_vintage.tbb"), ("standard", "table/common/deck_recipe/deck_recipe_standard.tbb")], names, character_names(arc))
    print("Dear Days 2:", len(decks))
    a1 = modtool.Archive(str(DD1))
    before = len(decks)
    dd1_names = Dd2Names(a1, a1.by_h1(card_tables.MASTER_DD1))
    for card in dd1_names.by_id.values():       # the Dear Days 1 card table has its own layout: the clan or nation comes from Dear Days 2
        card["clan"] = (names.by_jp.get(norm(card["jp"])) or {}).get("clan") or card["clan"]
    decks += dd_decks("Dear Days 1", a1, [("standard", "table/common/deck_recipe/deck_recipe.tbb")], dd1_names, character_names(a1))
    print("Dear Days 1:", len(decks) - before)
    before = len(decks)
    decks += ex_decks(names)
    print("Vanguard EX:", len(decks) - before)
    for game, (folder, kind) in ROMS.items():
        decks += rom_decks(game, folder, kind, names)
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.iterdir():             # the contents only: an open window on the folder would stop its removal
        shutil.rmtree(old) if old.is_dir() else old.unlink()
    seen, index, used = set(), [], collections.Counter()
    for d in decks:
        same = (d["game"], tuple(sorted((c["code"], n) for n, c in d["cards"])))
        if same in seen:
            continue
        seen.add(same)
        folder = OUT / re.sub(r'[<>:"/\\|?*]', "", d["clan"])
        folder.mkdir(parents=True, exist_ok=True)
        base = re.sub(r'[<>:"/\\|?*\n\r\t]', "", f"{d['game']} - {d['name']}")[:110].strip()
        used[(folder, base)] += 1
        stem = base if used[(folder, base)] == 1 else f"{base} ({used[(folder, base)]})"
        total = sum(n for n, _ in d["cards"])
        lines = [f"# {d['game']}" + (f", {d['regulation']}" if d["regulation"] else "") + (f", {d['fighter']}" if d["fighter"] else ""), f"name: {d['name']}"]
        if d["about"]:
            lines.append(f"# {d['about']}")
        if d["first"]:
            lines.append(f"first: {d['first']}")
        for n, c in d["cards"]:
            lines.append(f"{n} {c['code']}   # {c['en'] or c['jp'] or '?'}" + (f" / {c['jp']}" if c["en"] and c["jp"] else ""))
        (folder / f"{stem}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        key = sorted(d["cards"], key=lambda x: -x[0])
        index.append([d["clan"], d["game"], d["name"], d["fighter"], d["regulation"], total, d["about"], "; ".join((c["en"] or c["jp"]) for _, c in key[:6]), f"{folder.name}/{stem}.txt"])
    index.sort(key=lambda r: (r[0], r[1], r[2]))
    with open(OUT / "INDEX.csv", "w", newline="", encoding="utf-8-sig") as h:
        w = csv.writer(h)
        w.writerow(["Clan", "Game", "Deck", "Fighter", "Regulation", "Cards", "About", "Main cards", "File"])
        w.writerows(index)
    print(len(index), "decks in", OUT)
    print(collections.Counter(r[1] for r in index).most_common())
    print(collections.Counter(r[0] for r in index).most_common())


if __name__ == "__main__":
    main()
