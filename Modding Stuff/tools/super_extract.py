"""Extract every set of the DD2 Super mod that has cards we lack into F:\\DD2 Super Mod Data (user 2026-11-14, OK to use
everything from the Super mod since 2026-11-13). Read-only on the Super install.

Per set: OUT/sets/<n_era>/<SET> - <product name>/   (name from their supply_list; older-layout folders are moved)
  cards.json  every card of the set (Super id, code, names, stats, text, master row hex, in_ours, ability numbers)
  cards.tsv   the same for reading
  rows.json   raw ability rows {"<their id>#<index>": hex} - the format sets/g_bt01/_data/super_rows.json and the
              modtool "super:<id>#<n>" source use
  how.md      how the set is done: which cards use only numbers our cards already use, which numbers are new / clash
  faces/      512px face PNGs of the cards we lack (--faces)
OUT/INDEX.md + OUT/sets_index.tsv: one line per set.

Needs vgsim/cache/carddb_super.pkl (VGSIM_POOL=super) and the normal vgsim/cache/carddb.pkl.
cd "Modding Stuff/tools" && python -X utf8 capped.py -- python -E -X utf8 super_extract.py [--faces]
"""
import json
import pickle
import re
import shutil
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
WORK = TOOLS.parent
sys.path[:0] = [str(TOOLS), str(TOOLS / "donor_modtool"), str(TOOLS / "re"), str(WORK / "authors_repo" / "VGDD2-Fan-Mod")]
SUPER_GAME = r"F:\DD2 Super mod"
OUT = Path(r"F:\DD2 Super Mod Data")

# what we know their own numbers mean (sets/g_bt01/_data/import_super.py, notes/sets/g_era_engine_backlog.md)
KNOWN = {
    ("cond", 699): "Generation Break N (count = N); ours: header keyword 15/16/31",
    ("cond", 748): "their Stride machinery (we Stride from the kind-8 row)",
    ("action", 848): "their Stride machinery", ("action", 950): "their Stride machinery",
    ("action", 951): "their Stride machinery",
    ("action", 833): "grade +2 while paying for Stride (ours: retail DZ-SS02/009#0 row, action 206 amount 3)",
    ("event", 499): "catalogue of their own events; filter 9 0x780002xx / the trigger grade picks one (import_super.py EV499)",
    ("action", 904): "their Time Leap (OUR 904 = Yatagarasu: clash)",
}
AUTO_KNOWN = {("cond", 733), ("cond", 393), ("cond", 717)}   # import_super.py maps these when it drafts a set


def meaning(k, v):
    if (k, v) in KNOWN:
        return KNOWN[(k, v)]
    if k == "event" and v > 0xFFFF:
        return f"event {v & 0xFFFF} with high half {v >> 16} (trigger grade / side flags, e.g. EVENT25_GRADE in import_super.py)"
    return "drafted by import_super.py (AUTO_KNOWN)" if (k, v) in AUTO_KNOWN else "not reversed"


ERA_DIR = {"VIN": "1_Vintage", "G": "2_G_era", "V": "3_V_era", "D": "4_D_era", "DZ": "5_DZ_era",
           "OTHER": "6_Collabs_and_events", "PR": "7_Promos"}   # numbered so Explorer lists them in release order
# product type by the code's letters (after the era prefix): INDEX.md sections
TYPES = [("Boosters", ("BT", "LBT", "MBT")), ("Extra boosters", ("EB",)),
         ("Clan / character / fighters boosters", ("CB", "CHB", "CMB", "TCB", "FC")),
         ("Title boosters (collabs)", ("TB", "TBP")),
         ("Trial / start / legend decks", ("TD", "SD", "LTD", "FTD", "TTD", "THD", "LD", "DG", "MTD")),
         ("Special series / collections", ("SS", "VS", "PS", "PV", "MB", "MBX", "GM", "SM")), ("Promos", ("PR", "VPR"))]
# codes with no row in their supply_list (checked 2026-11-14): label from the card list, no guessed product names
NO_PRODUCT = {"PR": "Vintage promo cards", "V-PR": "V era promo cards", "VPR": "V era promo card", "D-PR": "D era promo cards",
              "V-GM": "Imaginary Gift markers I", "V-GM2": "Imaginary Gift markers II", "D-MBX": "Monster BOX cards",
              "V-SM": "Astral Plane cards", "VZ": "Vanguard ZERO cards", "CP": "campaign point card"}


def era(set_code):
    if set_code.endswith("PR"):                  # PR, D-PR, V-PR, VPR and the "<SET>-PR" promo printings
        return "PR"
    if set_code.startswith("G-"):
        return "G"
    if set_code.startswith("V-") or set_code in ("VPR", "VZ"):
        return "V"
    if set_code.startswith("DZ-"):
        return "DZ"
    if set_code.startswith("D-"):
        return "D"
    if re.match(r"(BT|EB|TD|FC)\d|PR$", set_code):
        return "VIN"
    return "OTHER"


def kind(set_code):
    if set_code.endswith("PR"):
        return "Promos"
    letters = re.match(r"[A-Z]*", re.sub(r"^(DZ|D|G|V)-", "", set_code)).group()
    return next((t for t, ls in TYPES if letters in ls), "Other")


def product_names(arc):
    """{set code: English product name} from their supply_list: boosters (tbb sec 0 -> mbb sec 0), decks (sec 1 -> sec 2)."""
    import struct
    import tbb
    st = tbb.Tbb(arc.read(arc.by_path("table/common/supply/supply_list.tbb")))
    en = tbb.Tbb(arc.read(arc.by_path("language/en/table/common/supply/supply_list.mbb")))
    out = {}
    for sec, msec in ((0, 0), (1, 2)):
        for r in st.sections[sec].rows:
            r = bytes(r)
            name = en.sections[msec].get(struct.unpack_from("<H", r, 32)[0]) or ""
            out.setdefault(r[:32].split(b"\0")[0].decode(), re.sub(r"^\[[^\]]*\]\s*", "", name).strip())
    return out


def set_dir(sc, name):
    safe = re.sub(r'[<>:"/\\|?*\s]+', " ", name).strip(" .")[:70].rstrip(" .")
    folder = sc.replace("/", "_") + (f" - {safe}" if safe else "")
    d = OUT / "sets" / ERA_DIR[era(sc)] / folder
    if not d.exists():   # an older layout: move it (keeps the faces, which take long to cut)
        old = [p for p in (OUT / "sets").glob("*/*") if p.is_dir() and p.name.split(" ")[0] == sc.replace("/", "_")]
        if old:
            d.parent.mkdir(parents=True, exist_ok=True)
            old[0].rename(d)
    return d


def values(a):
    out = {("event", e) for e in a.events}
    for st in a.steps:
        out |= {("cond", c[0]) for c in st["conditions"]} | {("cost", c[0]) for c in st["costs"]}
        out |= {("action", e[0]) for e in st["effects"]}
    return out


def test_builds():
    """{set code: our sets/<folder>} for sets we built as test mods (not in the game, so not in carddb.pkl)."""
    out = {}
    for p in (WORK / "sets").glob("*/cards/*/*.json"):
        try:
            code = json.loads(p.read_text(encoding="utf-8"))["code"]
        except Exception:                       # noqa: BLE001 (a spec without a code)
            continue
        out.setdefault(code.split("/")[0].upper(), f"sets/{p.parents[2].name}")
    return out


def main():
    faces = "--faces" in sys.argv
    sup = pickle.load(open(TOOLS / "vgsim/cache/carddb_super.pkl", "rb"))
    ours = pickle.load(open(TOOLS / "vgsim/cache/carddb.pkl", "rb"))["cards"]
    our_codes = {c.code.upper() for c in ours.values()}
    # 2026-12-03: our players run the author's package (+ our tester pack): its cards are not "missing" either
    author = TOOLS / "vgsim/cache/carddb_author.pkl"
    if author.exists():
        our_codes |= {c.code.upper() for c in pickle.load(open(author, "rb"))["cards"].values() if c.code}
    retail, mod = set(), set()
    for c in ours.values():
        for a in c.abilities:
            (retail if a.source in ("retail", "donor-add", "donor-replace") else mod).update(values(a))
    known = retail | mod
    clash = mod - retail                        # our engine's own numbers: the same number in their rows means something else
    del ours
    built = test_builds()

    import modtool
    import struct
    modtool.set_home(tempfile.mkdtemp(prefix="super_extract_"), SUPER_GAME)
    arc = modtool.Archive(modtool.APP_DIR)
    master = {struct.unpack_from("<I", bytes(r), 0)[0]: bytes(r).hex() for r in modtool.master_rows(arc)}
    rows = defaultdict(dict)
    for _p, e in modtool.ability_tables(arc):
        for r in modtool.load_table(arc, e).sections[0].rows:
            r = bytes(r)
            cid, idx = struct.unpack_from("<II", r, 0)
            rows[cid][f"{cid}#{idx}"] = r.hex()
    products = product_names(arc)

    by_set = defaultdict(list)
    for c in sup["cards"].values():
        sc, _, num = c.code.upper().partition("/")
        # promo printings inside a product (BT16/021PR) get their own "<SET>-PR" folder under 7_Promos (user 2026-11-14);
        # DZ-TBP01 is a promo pack product of its own, so it stays whole
        by_set[f"{sc}-PR" if "PR" in num and sc != "DZ-TBP01" and not sc.endswith("PR") else sc].append(c)
    index = []
    for sc in sorted(by_set):
        cards = sorted(by_set[sc], key=lambda c: c.code)
        missing = [c for c in cards if c.code.upper() not in our_codes]
        if not missing:
            continue
        name = products.get(sc) or NO_PRODUCT.get(sc, "")
        if sc.endswith("-PR") and sc[:-3] in by_set:   # D-PR / V-PR are real sets: "D" / "V" never are
            name = f"promo printings of {sc[:-3]} {products.get(sc[:-3], '')}".strip()
        d = set_dir(sc, name)
        d.mkdir(parents=True, exist_ok=True)
        new_use, clash_use = defaultdict(list), defaultdict(list)
        status, recs = {}, []
        for c in cards:
            vals = set().union(*(values(a) for a in c.abilities)) if c.abilities else set()
            new = sorted(vals - known)
            cl = sorted(vals & clash)
            if c.code.upper() in our_codes:
                st = "in ours"
            elif not c.abilities:
                st = "no abilities" if not c.text else "text only (no rows)"
            elif new or cl:
                st = "needs: " + ", ".join(f"{k} {v}" for k, v in new + cl)
            else:
                st = "ready (only numbers our cards use)"
            status[c.id] = st
            if c.code.upper() not in our_codes:
                for v in new:
                    new_use[v].append(c.code)
                for v in cl:
                    clash_use[v].append(c.code)
            recs.append(dict(super_id=c.id, code=c.code, name=c.name, name_jp=getattr(c, "jp_name", ""), in_ours=c.code.upper() in our_codes,
                             status=st, reg=c.reg, nation=c.nation, clan=c.clan, type=c.type, grade=c.grade,
                             power=c.power, shield=c.shield, trigger=c.trigger, trigger_power=c.trigger_power,
                             skill=c.skill, persona=c.persona, races=list(c.races), text=c.text,
                             abilities=[dict(index=a.index, kind=a.kind, keyword=a.keyword, circles=list(a.circles),
                                             events=list(a.events), steps=a.steps) for a in c.abilities],
                             master_row=master.get(c.id, "")))
        (d / "cards.json").write_text(json.dumps(recs, ensure_ascii=False, indent=1), encoding="utf-8")
        cols = ["super_id", "code", "name", "name_jp", "in_ours", "status", "grade", "power", "shield", "trigger", "text"]
        (d / "cards.tsv").write_text("\t".join(cols) + "\n" + "".join(
            "\t".join(str(r[k]).replace("\t", " ").replace("\n", " ") for k in cols) + "\n" for r in recs), encoding="utf-8")
        set_rows = {k: v for c in cards for k, v in rows.get(c.id, {}).items()}
        (d / "rows.json").write_text(json.dumps(set_rows, indent=0), encoding="utf-8")

        cnt = Counter("ready" if s.startswith("ready") else "needs" if s.startswith("needs") else s
                      for c in missing for s in [status[c.id]])
        label = name or f"no product name in their data; first card: {cards[0].name}"
        md = [f"# {sc} - {label} (from the DD2 Super mod)", "",
              f"- Era: {ERA_DIR[era(sc)][2:].replace('_', ' ')}; type: {kind(sc)}.",
              f"- Cards in the Super mod: {len(cards)}; we lack {len(missing)} (the rest have the same code in our install or the author package our players run).",
              f"- Our test build: {built.get(sc, 'none')}" + (" (vgsim only, not in the game)" if sc in built else ""),
              f"- Of the cards we lack: {cnt['ready']} ready (their rows use only event / condition / cost / action numbers our "
              f"own cards already use), {cnt['needs']} need numbers we do not have, "
              f"{cnt['text only (no rows)']} text only (no ability rows), {cnt['no abilities']} vanilla.",
              "", "## How it is done in the Super mod", "",
              "- Card data: one master row per card in their rebuilt `app/data.lpkg` (hex in cards.json `master_row`), "
              "names / texts in its English and Japanese text tables, ability rows in the set's ability table (rows.json).",
              "- Card ids are THEIR ids (super_id): 2,211 of them are other cards in ours. Remap ids by code and name parts by "
              "Japanese text before use (`sets/g_bt01/_data/import_super.py` does both; the modtool `super:<id>#<n>` source "
              "reads rows.json-shaped files).",
              "- Faces: `ui/card/<SET>/{256,512}/<SET>_<NUM>.tpc` (2NBF RGBA); faces/ has the 512 ones as PNG.", ""]
        if new_use:
            md += ["## Numbers our cards never use (new engine / vgsim work)", "", "| kind | number | cards | known meaning | examples |",
                   "| --- | --- | --- | --- | --- |"]
            md += [f"| {k} | {v} | {len(cs)} | {meaning(k, v)} | {', '.join(cs[:4])} |"
                   for (k, v), cs in sorted(new_use.items(), key=lambda x: -len(x[1]))]
            md.append("")
        if clash_use:
            md += ["## Numbers that CLASH with our engine's own (same number, different meaning in ours)", "",
                   "| kind | number | cards | known meaning | examples |", "| --- | --- | --- | --- | --- |"]
            md += [f"| {k} | {v} | {len(cs)} | {meaning(k, v)} | {', '.join(cs[:4])} |"
                   for (k, v), cs in sorted(clash_use.items(), key=lambda x: -len(x[1]))]
            md.append("")
        md += ["## Cards we lack", "", "| code | name | status |", "| --- | --- | --- |"]
        md += [f"| {c.code} | {c.name} | {status[c.id]} |" for c in missing]
        (d / "how.md").write_text("\n".join(md) + "\n", encoding="utf-8")
        index.append((sc, label, ERA_DIR[era(sc)], kind(sc), d.relative_to(OUT).as_posix(), len(missing), len(cards), cnt["ready"], cnt["needs"],
                      cnt["text only (no rows)"] + cnt["no abilities"], built.get(sc, ""),
                      ", ".join(f"{k} {v}" for (k, v), _ in sorted(new_use.items(), key=lambda x: -len(x[1]))[:3])))

        if sc.endswith("-PR"):                  # faces cut while these cards were in their product's folder: move them
            for od in (OUT / "sets").glob(f"*/{sc[:-3]} */faces"):
                for c in missing:
                    n = c.code.replace("/", "_").replace(":", "-") + ".png"
                    if (od / n).exists():
                        (d / "faces").mkdir(exist_ok=True)
                        (od / n).replace(d / "faces" / n)
        if faces:
            fd = d / "faces"
            fd.mkdir(exist_ok=True)
            for c in missing:
                f = fd / (c.code.replace("/", "_").replace(":", "-") + ".png")   # "Re:01" would be an NTFS stream
                if f.exists():
                    continue
                cs, num = c.code.split("/", 1)
                e = next((x for p in (f"language/en/ui/card/{cs}/512/{cs}_{num}.tpc", f"ui/card/{cs}/512/{cs}_{num}.tpc",
                                      f"language/en/ui/card/{cs}/256/{cs}_{num}.tpc", f"ui/card/{cs}/256/{cs}_{num}.tpc")
                          for x in [arc.by_path(p)] if x), None)
                if e is None:
                    continue
                raw = arc.read(e)
                try:
                    if raw[:4] == b"LTXF":
                        import ltxf
                        img = ltxf.decode(raw).convert("RGBA")
                    else:
                        img = modtool.decode(raw)
                    img.crop(img.getchannel("A").getbbox() or (0, 0, img.width, img.height)).save(f, optimize=False)
                except Exception as ex:          # noqa: BLE001 (an odd texture: listed, run goes on)
                    print("face failed", c.code, ex)
            keep = {c.code.replace("/", "_").replace(":", "-") + ".png" for c in missing}
            for f in fd.glob("*.png"):          # a card we have since the last pull
                if f.name not in keep:
                    f.unlink()
            print(sc, "faces", len(list(fd.glob("*.png"))), "/", len(missing), flush=True)

    made = {r[4] for r in index}
    for p in (OUT / "sets").glob("*/*"):        # a product whose only missing cards moved to its -PR folder: nothing left
        if p.relative_to(OUT).as_posix() not in made:   # -PR faces were moved above; the rest are cards we now have
            shutil.rmtree(p)
    for p in (OUT / "sets").iterdir():          # era folders of an older layout, emptied by set_dir
        if p.is_dir() and not any(p.iterdir()):
            p.rmdir()
    head = "set\tname\tera\ttype\tfolder\tmissing\ttotal\tready\tneeds_numbers\ttext_or_vanilla\tour_test_build\ttop_new_numbers"
    (OUT / "sets_index.tsv").write_text(head + "\n" + "".join("\t".join(map(str, r)) + "\n" for r in index), encoding="utf-8")
    md = ["# DD2 Super mod: sets we do not have", "",
          f"Extracted {__import__('datetime').date.today()} by `Modding Stuff/tools/super_extract.py` from F:\\DD2 Super mod (read-only). "
          f"{len(index)} sets, {sum(r[5] for r in index)} cards we lack. Features: see [features/INDEX.md](features/INDEX.md).", "",
          "Folders: `sets/<n_era>/<CODE> - <product name>/`. Names are the game's own (their supply_list); sets it does not "
          "list say what their cards are. \"ready\" = its rows only use numbers our own cards already use; it does NOT prove "
          "the rows match the text.", ""]
    for e in ERA_DIR.values():
        rs = [r for r in index if r[2] == e]
        if not rs:
            continue
        md += [f"## {e[2:].replace('_', ' ')} ({len(rs)} sets, {sum(r[5] for r in rs)} cards we lack)", ""]
        for t in [t for t, _ in TYPES] + ["Other"]:
            ts = sorted((r for r in rs if r[3] == t), key=lambda r: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", r[0])])
            if ts:
                md += [f"### {t}", "", "| set | name | lack / total | ready | needs numbers | text / vanilla | our test build | top new numbers |",
                       "| --- | --- | --- | --- | --- | --- | --- | --- |"]
                md += [f"| [{r[0]}](<{r[4]}/how.md>) | {r[1]} | {r[5]} / {r[6]} | {r[7]} | {r[8]} | {r[9]} | {r[10]} | {r[11]} |"
                       for r in ts]
                md.append("")
    (OUT / "INDEX.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(len(index), "sets", sum(r[5] for r in index), "cards")


if __name__ == "__main__":
    main()
