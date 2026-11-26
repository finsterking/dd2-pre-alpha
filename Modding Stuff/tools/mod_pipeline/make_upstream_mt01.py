"""PR: VGE-MT01 "Rise to Royalty" (7 new cards + the shop deck) into the author's repo, worktree authors_repo/wt-mt01, branch
vintage-mt01 (cut from his origin/main). Cards as the tester add-on converts them (make_tester_addon.convert); the deck as the
tester add-on lists it (recipe 171 kept; index = 100 + its recipe row, his deck_updates demands it).

Our MT01 rows are 'super:<id>#n' refs (DD2 Super mod rows); his installer only knows 'CODE#n'. Each one becomes
`from` a retail row + `set` of every named field that differs, and is PROVED byte-equal: his build_ability on the super ref
(add-on patch) vs on the converted spec, both on the pristine retail archive. Read only on every game folder; nothing pushed.

python -E -X utf8 make_upstream_mt01.py           (writes the worktree; prints the proof)
"""
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
UP = WORK / "authors_repo" / "wt-mt01"
SET = WORK / "sets" / "mt01_rise_to_royalty"
PRISTINE = Path(r"I:\Dear Days 2 Modded\app")          # retail app/ (his installer builds from pristine files too)
INSTALLED = Path(r"I:\Dear Days 2 Author\app")         # his 1.5 + tester pack 1.8.12: MT01 rows as testers have them
RETAIL_MAX_ID = 8720                                   # his README: fan blocks start at 8721
SOURCE = "fan contribution MT01 (Tristen with Claude, vintage_mt01 0.1.1 / tester pack 1.8.12, 2026-11-18)"
sys.path.insert(0, str(UP))
sys.path.insert(0, str(WORK / "tools" / "addon"))
import abilities as A  # noqa: E402  (his)
import modtool  # noqa: E402  (his)
import make_tester_addon as ta  # noqa: E402
import addon_install  # noqa: E402


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as out:
        json.dump(data, out, ensure_ascii=False, indent=2)
        out.write("\n")


def candidates(arc):
    """[(ref, row)] of retail ability rows that find_ability gives back for their own ref."""
    names = {i: c for c, i in modtool.code_ids(arc).items() if i <= RETAIL_MAX_ID}
    out = []
    for _, e in modtool.ability_tables(arc):
        for r in modtool.load_table(arc, e).sections[0].rows:
            cid = modtool.card_id_of(r)
            if cid in names:
                out.append((f"{names[cid]}#{A.get(r, 'index')}", r))
    return out


def as_set(target, ref, arc, new_id, index):
    """{field: value} turning `ref` into `target`, or None if an unnamed offset differs."""
    base, _ = modtool.build_ability(arc, {"from": ref}, new_id, index)
    t, b = A.decode(target), A.decode(base)
    diff = {k: t.get(k, 0) for k in set(t) | set(b) if t.get(k, 0) != b.get(k, 0)}
    if any(k.startswith("raw+") for k in diff):
        return None
    return dict(sorted(diff.items(), key=lambda kv: A.field_offset(kv[0])))


def convert_super(spec, arc, pool, real_find, super_find):
    """spec's abilities with every super: ref replaced by a proved retail from + set (in place)."""
    for index, a in enumerate(spec.get("abilities") or []):
        if not str(a.get("from", "")).startswith("super:"):
            continue
        modtool.find_ability = super_find
        target, _ = modtool.build_ability(arc, a, spec["id"], index)
        modtool.find_ability = real_find
        kind, ev, steps = (A.get(target, k) for k in ("kind", "triggers[0].event", "steps"))
        # same kind / event / steps (else same kind), fewest differing bytes first
        group = ([c for c in pool if (A.get(c[1], "kind"), A.get(c[1], "triggers[0].event"), A.get(c[1], "steps")) == (kind, ev, steps)]
                 or [c for c in pool if A.get(c[1], "kind") == kind])
        ranked = sorted(group, key=lambda c: sum(x != y for x, y in zip(c[1], target)))
        best = None
        for ref, _ in ranked[:200]:
            try:                               # a few retail rows have counts his build_ability cannot read: not a base
                s = as_set(target, ref, arc, spec["id"], index)
                if s is None:
                    continue
                row, _ = modtool.build_ability(arc, {"from": ref, "set": s}, spec["id"], index)
            except (KeyError, SystemExit):
                continue
            if row == target and (best is None or len(s) < len(best[1])):
                best = (ref, s)
        if best is None:
            raise SystemExit(f"{spec['code']}#{index}: no retail row reaches the super row")
        old = a["from"]
        a["from"], a["set"] = best
        a.pop("_note", None)
        a["_note"] = f"DD2 Super mod row ({old}) rebuilt as {best[0]} + set: byte-equal (make_upstream_mt01.py proof)"
        a.pop("steps", None), a.pop("entries", None), a.pop("clear", None)
        print(f"  {spec['code']}#{index}: {old} -> {best[0]} + {len(best[1])} fields, byte-equal")
    return spec


def main():
    from lpkg import Archive
    arc = Archive(str(PRISTINE))
    real_find = modtool.find_ability
    rows_path = SET / "_data" / "super_rows.json"
    addon_install.super_rows_patch(modtool, str(rows_path))
    super_find = modtool.find_ability
    modtool.find_ability = real_find
    pool = candidates(arc)
    print(f"{len(pool)} retail rows to start from")

    specs = {}
    for path in sorted((SET / "cards").glob("*/*.json")):
        spec = json.loads(path.read_text(encoding="utf-8"))
        specs[spec["code"]] = (path, spec)
    by_code = {c: s for c, (_, s) in specs.items()}
    installed = Archive(str(INSTALLED))
    out_dir, art_dir = UP / "cards" / "mt01", UP / "art" / "mt01" / "printed"
    ids = []
    for code, (path, spec) in specs.items():
        conv = ta.convert(spec, by_code)
        for ch in conv.get("choices") or []:
            ch.pop("label_ids", None)
        convert_super(conv, arc, pool, real_find, super_find)
        if ta.abilities_without_from(conv) or any(str(a["from"]).startswith("super:") for a in conv["abilities"]):
            raise SystemExit(f"{code}: an ability his installer cannot build")
        # second proof: the rows testers have installed (his 1.5 + tester pack 1.8.12)
        mine = sorted(modtool.card_ability_rows(installed, spec["id"], "BT09"), key=lambda r: A.get(r, "index"))
        for index, a in enumerate(conv["abilities"]):
            row, _ = modtool.build_ability(arc, a, spec["id"], index)
            if row != mine[index]:
                raise SystemExit(f"{code}#{index}: differs from the row installed in {INSTALLED}")
        art_dir.mkdir(parents=True, exist_ok=True)
        for key in ("art", "art_jp"):
            if spec.get(key):
                src = (path.parent / spec[key]).resolve()
                shutil.copyfile(src, art_dir / src.name)
                conv[key] = f"../../art/mt01/printed/{src.name}"
        conv["_source"] = SOURCE
        write_json(out_dir / path.name, conv)
        ids.append(spec["id"])
    print(f"{len(ids)} specs, rows equal to the installed tester pack rows")

    lines = (SET / "decks" / "mt01_royal_paladin.txt").read_text(encoding="utf-8").splitlines()
    first = next(ln.split(":", 1)[1].strip() for ln in lines if ln.startswith("first:"))
    cards = [[m.group(2), int(m.group(1))] for m in (re.match(r"^(\d+) (\S+)", ln) for ln in lines) if m]
    assert sum(n for _, n in cards) == 50, "MT01 list is not 50 cards"
    shutil.copyfile(SET / "pack" / "mt01_deck.png", UP / "packs" / "mt01_deck.png")
    name = {"en": "[MT01] Rise to Royalty", "jp": "【MT01】\nライズ・トゥ・ロイヤルティ"}
    desc = {"en": "Constructed deck of Royal Paladin with \"Sanctuary Guard Dragon.\"\nCards and the deck recipe are available by purchasing.",
            "jp": "「サンクチュアリガード・ドラゴン」を軸とした\nロイヤルパラディンの構築済みデッキです\n購入するとカードとデッキレシピが入手できます"}
    for n in (name, desc):
        n["zh-hans"] = n["zh-hant"] = n["jp"]
    packs_path = UP / "packs" / "packs.json"
    data = json.loads(packs_path.read_text(encoding="utf-8"))
    data["decks"] = [d for d in data["decks"] if d["code"] != "MT01"]
    index = max(d["index"] for d in data["decks"] if d["regulation"] == "vintage") + 1   # appended: his deck_updates checks it
    data["decks"].append({
        "code": "MT01", "index": index, "recipe": 171, "price": 500, "tab": 5, "group": 4, "regulation": "vintage",
        "clan": "Royal Paladin", "key": "MT01/001", "first_vanguard": first, "cards": cards, "art": "mt01_deck.png",
        "name": name, "description": desc,
        "_about": f"VGE-MT01 Mega Trial Deck (EN print of DG01), fan contribution by Tristen: deck index {index} (= 100 + its "
                  "vintage recipe row), recipe 171 (the id the tester pack used, so bought decks stay bought); 7 new MT01 cards + "
                  "10 reprints by their retail / BT10 codes; box art = the box stood on end"})
    raw = packs_path.read_text(encoding="utf-8")
    with open(packs_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1 if "\n \"" in raw[:200] else 2)
        f.write("\n")

    reg = out_dir / "_data"
    reg.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SET / "_data" / "coverage.md", reg / "coverage_mt01.md")
    write_json(reg / "registry.json", {
        "source": "DingDongDB (official EN/JP names, texts, stats) + official EN card images; abilities = DD2 Super mod DG01 rows "
                  "rebuilt from retail rows (byte-equal), by Tristen with Claude",
        "set": "MT01", "cards": len(ids), "ids": [min(ids), max(ids)], "ability_table": "BT09",
        "name_parts_new": {}, "labels": "none pinned (no choices)",
        "deck": f"shop trial deck MT01: index {index}, vintage recipe 171 (packs/packs.json decks)",
        "engine": "none (no engine change)",
        "coverage": "coverage_mt01.md: how each ability is built"})
    print(f"deck MT01 index {index} recipe 171; branch files written in {UP}")


if __name__ == "__main__":
    main()
