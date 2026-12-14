"""Contribution package for the original mod author: BT12, TD12, EB07, EB08, cards only, in the author's data format.
BT11 / TD10 / TD11 are left out: the author ships them and has edited our rows. Same layout as sets/bt11/_data/make_contrib.py. Numbers are checked
against the author's package. Nothing is sent anywhere: the user hands the zip over.

python -E -X utf8 make_contrib_vintage.py [AUTHOR_PACKAGE.zip]     -> Modding Stuff/output/contrib/<name>/ + .zip
"""
import ast
import datetime
import importlib.util
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
WORK = HERE.parents[1]
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "donor_modtool")]
import modtool  # noqa: E402

AUTHOR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Downloads" / "VGDD2-Fan-Mod-DZ-BT11.0.6.zip"
SETS = {"bt12": "vintage_bt12", "eb07": "vintage_eb07_eb08_td12"}
KEEP = ("code", "id", "base", "ability_table", "name", "name_jp", "reading_jp", "flavor", "illustrator", "art", "art_jp",
        "illust_crop", "stats", "copies", "_printing_of", "name_parts", "abilities")
ABILITY_KEEP = ("from", "steps", "entries", "clear", "set", "kind", "text", "text_jp", "_note", "_close")
NATION_NAMES = {v: k.title() for k, v in modtool.NATIONS.items()}
ENGINE = GAME / "Modding Stuff" / "engine" / "src"


def versions():
    return {m: json.loads((GAME / "Modding Stuff" / "source" / "mods" / m / "mod.json").read_text(encoding="utf-8-sig"))["version"] for m in SETS.values()}


def assignment(path, name):
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == name for t in node.targets):
            return ast.literal_eval(node.value)
    raise SystemExit(f"{name} not in {path}")


def name_parts(key):
    data = WORK / "sets" / key / "_data"
    spec = importlib.util.spec_from_file_location(f"hand_{key}", data / "hand_encodings.py")
    hand = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(data))
    spec.loader.exec_module(hand)
    sys.path.remove(str(data))
    jp = assignment(data / "build_mods.py", "PART_JP")
    parts = {**json.loads((data / "new_name_parts.json").read_text(encoding="utf-8")), **hand.EXTRA_PARTS}
    return {en: (pid, jp.get(en, en)) for en, pid in parts.items()}


def status(a):
    if a.get("_placeholder"):
        return "text only"
    if a.get("_hand"):
        return "approx" if a.get("_close", "").startswith(("APPROX", "GUESS")) else "hand"
    return "shape" if a.get("_auto") else "exact"


def convert(spec):
    s = {k: spec[k] for k in KEEP if k in spec}
    for key in ("art", "art_jp"):
        if s.get(key):
            s[key] = "art/" + Path(s[key]).name
    st = dict(s["stats"])
    if "nation" in st:         # SP printings hold only what differs from their main card
        st["nation"] = NATION_NAMES.get(st["nation"], st["nation"])
    if "clan" in st:
        st["clan"] = modtool.CLAN_NAMES.get(st["clan"], st["clan"])
    s["stats"] = st
    abilities = []
    for a in spec.get("abilities", []):         # SP printings copy their main card's rows
        b = {k: a[k] for k in ABILITY_KEEP if k in a}
        if a.get("_auto"):
            b["_note"] = a["_auto"]
        if a.get("_hidden"):
            b["_note"] = "hidden row (no printed text): " + b.get("_note", "")
        if a.get("_preview") and "_note" not in b:
            b["_note"] = a["_preview"]
        abilities.append(b)
    if "abilities" in spec:
        s["abilities"] = abilities
    s["_status_by_ability"] = [status(a) for a in spec.get("abilities", []) if not a.get("_hidden")]
    return s


def pack_entries(eb07_packs):
    packs = [{"code": "BT12", "sort": 1012, "cards": ["BT12/"], "logo": "bt12_logo.png",
              "name": {"en": "[BT12] Binding Force of the Black Rings", "jp": "【BT12】\n黒輪縛鎖"},
              "description": {"en": "Booster pack with Link Joker, Shadow Paladin, Gold Paladin, Narukami, Dark Irregulars and Pale Moon. (fan-made)",
                              "jp": "リンクジョーカー・シャドウパラディン・ゴールドパラディン・なるかみ・ダークイレギュラーズ・ペイルムーンを収録したブースターパックです（ファンメイド）"},
              "shop": {"art": "bt12_pack.png", "featured": ["BT12/005", "BT12/001", "BT12/007"], "rates_from": "BT09",
                       "_about": "vintage booster like BT10 (200 VP, shop tab 9): needs an engine g_extra_shop row; the row is yours to pick"}}]
    for code, p in eb07_packs.items():
        low = code.lower()
        packs.append({"code": code, "sort": int(p["sort"]), "cards": [code + "/"], "logo": f"{low}_logo.png",
                      "name": {"en": p["name_en"], "jp": p["name_jp"].replace("\\n", "\n")},
                      "description": {"en": p["desc_en"], "jp": p["desc_jp"]},
                      "shop": {"art": f"{low}_pack.png", "featured": list(p["featured"]), "rates_from": "EB05",
                               "_about": "extra booster (200 VP, shop tab 10): needs an engine g_extra_shop row; the row is yours to pick"}})
    listing = assignment(WORK / "sets" / "eb07" / "_data" / "quick_fix.py", "TD12_LIST")
    cards = [[c.split(":")[0], int(c.split(":")[1])] for c in listing.split(",")]
    if sum(n for _, n in cards) != 50:
        raise SystemExit("TD12 is not 50 cards")
    deck = {"code": "TD12", "index": 131, "recipe": 171, "price": 500, "tab": 5, "group": 4, "regulation": "vintage", "clan": "Dimension Police",
            "key": "TD12/001", "first_vanguard": "TD12/013", "cards": cards, "art": "td12_deck.png",
            "name": {"en": "[TD12] Dimensional Brave Kaiser", "jp": "【TD12】\n超次元の勇者"},
            "description": {"en": "Trial deck with Dimension Police. (fan-made)", "jp": "ディメンジョンポリスのトライアルデッキです（ファンメイド）"},
            "_about": "after your TD11 (129 / 160): we used index 131 / recipe 171 because our Ren recipe sits at 170; renumber freely"}
    return {"packs": packs, "decks": [deck]}


def author_numbers(z, root):
    package = json.loads(z.read(root + "data/package.json"))
    ids, parts = {c["id"] for c in package["cards"]}, {}
    for name in z.namelist():
        if name.startswith(root + "data/cards/") and name.endswith(".json"):
            parts.update({int(k): v["en"] for k, v in (json.loads(z.read(name)).get("name_parts") or {}).items() if str(k).isdigit()})
    return ids, parts, {c["code"].split("/")[0] for c in package["cards"]}


README = """VGDD2 vintage BT12 + TD12 + EB07 + EB08
=======================================
Fan contribution for the VGDD2 Fan Mod, in the same format as your data/ folder (made by Tristen with Claude).
{date}. Built on your DZ-BT11.0.6 data and engine: BT12 mod {bt12}, TD12 + EB07 + EB08 mod {eb07}. You already ship BT11 / TD10 / TD11, so they are not here.

WHAT IS IN HERE
  data/cards/*.json        {n_cards} card specs ({counts_by_set}), your spec format
  data/cards/art/          printed card faces EN + JP
  data/packs/              logos, pack art and the TD12 box
  data/packs/packs_additions.json      BT12, EB07, EB08 tiles and the TD12 trial deck, to merge into packs.json
  data/package_cards_additions.json    entries for package.json "cards"
  data/name_parts_additions.json       name parts these cards use (our numbers)
  engine/declare.c         declaring a card name, see ENGINE / TOOL NEEDS
  CARDS.txt                every card with its id and how each ability is built
  notes/                   coverage per set: what an approximation leaves out

NUMBERS (checked free against your DZ-BT11.0.6; change them if they clash with your plans)
  card ids   BT12/NNN = 14200+N, BT12/Snn = 14400+nn, TD12 = 14600+N, EB07 = 14650+N, EB07 SP = 14700+N, EB08 = 14750+N, EB08 SP = 14800+N
  name parts {parts}
  our tiles  BT12 62, EB07 64, EB08 65 (yours to pick); TD12 deck index 131, vintage recipe 171

HOW THE ABILITIES ARE BUILT ({n_ab} abilities)
  {counts}
  exact = copied from a game card with the same text; shape = same shape, names / numbers changed; hand = put together from real rows;
  approx = close, "_close" says what differs; text only = no effect yet.
  Engine features in rows: {features}

ENGINE / TOOL NEEDS
  - Shop: one engine g_extra_shop row each for BT12, EB07, EB08, like BT10's. Ours were 62, 64, 65.
  - EB07/004 and EB07/014 declare a card name: engine/declare.c adds conditions 1050-1053 and action 520.
    In vgdd2_engine.c: #include "declare.c"; in your condition dispatch, kinds 1050-1053 -> declare_condition(ctx, kind); in your action dispatch,
    action 520 -> declare_effect(targets) and action 8 -> declare_note_reveal(targets).
  - The name parts above need your usual engine name tables.

HOW FAR THIS IS TESTED
  Little of this is fully play-tested. BT12: the Revengers deck has been played against as a CPU opponent; the other clans have had less. TD12 / EB07 / EB08: played
  only partly, many hand-built abilities are still guesses: check notes/coverage_eb07.md. Every spec here was loaded with modtool.load_spec and every ability built with
  build_ability; that proves they load, not that they play right.
  Not as printed: EB07/003 "search for two" is up to two. EB08/027 keeps SB1, as every card of its shape prints.
"""


def main():
    ver = versions()
    name = f"VGDD2-Vintage-BT12-TD12-EB07-EB08-{ver['vintage_bt12']}-{ver['vintage_eb07_eb08_td12']}"
    out = WORK / "output" / "contrib" / name
    if out.exists():
        shutil.rmtree(out)
    cards_dir, packs_dir = out / "data" / "cards", out / "data" / "packs"
    (cards_dir / "art").mkdir(parents=True)
    packs_dir.mkdir(parents=True)
    (out / "notes").mkdir()
    z = zipfile.ZipFile(AUTHOR)
    root = z.namelist()[0].split("/")[0] + "/"
    their_ids, their_parts, their_sets = author_numbers(z, root)
    modtool.set_home(tempfile.mkdtemp(prefix="contrib_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    files, entries, lines, counts, features, problems, parts, by_set = [], [], [], {}, set(), [], {}, {}
    for key in SETS:
        part_table = name_parts(key)
        parts.update(part_table)
        shutil.copyfile(WORK / "sets" / key / "_data" / "coverage.md", out / "notes" / f"coverage_{key}.md")
        for path in sorted((WORK / "sets" / key / "cards").glob("*/*.json")):
            spec = json.loads(path.read_text(encoding="utf-8"))
            code = spec["code"]
            prefix = code.split("/")[0]
            by_set[prefix] = by_set.get(prefix, 0) + 1
            if prefix in their_sets or spec["id"] in their_ids:
                problems.append(f"{code}: id {spec['id']} or set already in the author's package")
            conv = convert(spec)
            for field in ("art", "art_jp"):
                if spec.get(field):
                    src = (path.parent / spec[field]).resolve()
                    if not src.exists():
                        problems.append(f"{code}: missing {src.name}")
                    else:
                        shutil.copyfile(src, cards_dir / "art" / src.name)
            f = cards_dir / path.name
            f.write_text(json.dumps(conv, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            files.append(f)
            entries.append({"code": code, "id": spec["id"], "name": spec["name"], "spec": f"cards/{path.name}", "copies": spec.get("copies", 4)})
            for s in conv["_status_by_ability"]:
                counts[s] = counts.get(s, 0) + 1
            st = spec["stats"]
            lines.append(f"{code:<9} {spec['id']:>5}  G{st.get('grade', '-')} {modtool.CLAN_NAMES.get(st.get('clan'), ''):<17} {spec['name']:<46} {', '.join(conv['_status_by_ability']) or '(no abilities)'}")
    clash = sorted(pid for en, (pid, _) in parts.items() if their_parts.get(pid, en) != en)
    parts = {en: v for en, v in parts.items() if v[0] not in their_parts}      # the rest they already have, from the TD10 / TD11 zip
    if clash:
        problems.append(f"name parts already used by the author: {clash}")
    for f in files:
        spec, ns = modtool.load_spec(str(f))
        for i, a in enumerate(ns.abilities or []):
            row, _ = modtool.build_ability(arc, a, spec["id"], i)
            features |= set(modtool.engine_features(row))
    if problems:
        print("\n".join(problems))
        raise SystemExit(f"{len(problems)} problem(s): not zipped")
    (out / "data" / "package_cards_additions.json").write_text(json.dumps({"cards": entries}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "data" / "name_parts_additions.json").write_text(json.dumps({str(pid): {"en": en, "jp": jp} for en, (pid, jp) in parts.items()}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    eb07_packs = assignment(WORK / "sets" / "eb07" / "_data" / "quick_fix.py", "PACKS")
    (packs_dir / "packs_additions.json").write_text(json.dumps(pack_entries(eb07_packs), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for key, names in (("bt12", ("bt12_logo.png", "bt12_pack.png")), ("eb07", ("eb07_logo.png", "eb07_pack.png", "eb08_logo.png", "eb08_pack.png", "td12_deck.png"))):
        for n in names:
            shutil.copyfile(WORK / "sets" / key / "pack" / n, packs_dir / n)
    (out / "engine").mkdir()
    shutil.copyfile(GAME / "Modding Stuff" / "engine" / "src" / "declare.c", out / "engine" / "declare.c")
    (out / "CARDS.txt").write_text("code        id    grade/clan          name                                           abilities\n" + "\n".join(lines) + "\n", encoding="utf-8")
    (out / "README.txt").write_text(README.format(
        date=datetime.date.today().isoformat(), bt12=ver["vintage_bt12"], eb07=ver["vintage_eb07_eb08_td12"], n_cards=len(files),
        counts_by_set=", ".join(f"{k} {v}" for k, v in sorted(by_set.items())), n_ab=sum(counts.values()),
        parts=", ".join(f"{pid} {en}" for en, (pid, _) in sorted(parts.items(), key=lambda x: x[1][0])),
        counts=", ".join(f"{k} {v}" for k, v in sorted(counts.items(), key=lambda x: -x[1])), features=", ".join(sorted(map(str, features))) or "none"), encoding="utf-8")
    zpath = out.parent / f"{name}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as archive:
        for f in sorted(out.rglob("*")):
            if f.is_file():
                archive.write(f, Path(name) / f.relative_to(out))
    print(f"{len(files)} cards {by_set}, {sum(counts.values())} abilities {counts}, engine features {sorted(map(str, features))} -> {zpath} ({zpath.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
