"""Super mod card pool: what is new since the last pull, and its pool against ours (user 2026-12-03).

Matches by card CODE (ids differ between the mods). "Ours" = the author's package as installed (carddb_author.pkl, what our
players run, our tester pack included) + our plain pool (carddb.pkl) + every code in our set specs (sets/*/cards, test mods too).
Writes F:\\DD2 Super Mod Data\\00_comparison\\{card_pool_vs_ours.md,.tsv, whats_new_since_<old>.md,.tsv}.
cd "Modding Stuff/tools" && python -X utf8 capped.py -- python -E -X utf8 super_pool_compare.py [old_pool.pkl]
"""
import gc
import hashlib
import json
import pickle
import sys
from collections import Counter, defaultdict
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
WORK = TOOLS.parent
sys.path[:0] = [str(TOOLS)]
CACHE = TOOLS / "vgsim" / "cache"
OUT = Path(r"F:\DD2 Super Mod Data") / "00_comparison"
SUPER_MANIFEST = Path(r"F:\DD2 Super mod\manifest.json")   # the last patch applied


def compact(pkl):
    """{code: (id, name, ability hash, has text)} - one pool at a time keeps RAM low"""
    cards = pickle.load(open(pkl, "rb"))["cards"]
    out = {}
    for c in cards.values():
        code = (c.code or "").strip()
        if code and code not in out:
            ab = hashlib.sha1(repr(getattr(c, "abilities", None)).encode()).hexdigest()[:12]
            out[code] = (c.id, c.name or "", ab, bool((c.text or "").strip()))
    del cards
    gc.collect()
    return out


def set_of(code):
    return code.split("/")[0] if "/" in code else code.split("-")[0]


def spec_codes():
    codes = {}
    for p in (WORK / "sets").glob("*/cards/**/*.json"):
        try:
            s = json.loads(p.read_text(encoding="utf-8-sig"))
        except (ValueError, OSError):
            continue
        if isinstance(s, dict) and s.get("code"):
            codes[s["code"].strip()] = p.relative_to(WORK / "sets").parts[0]
    return codes


def main():
    old_pkl = Path(sys.argv[1]) if len(sys.argv) > 1 else CACHE / "carddb_super_20261113.pkl"
    new = compact(CACHE / "carddb_super.pkl")
    old = compact(old_pkl) if old_pkl.exists() else {}
    author = compact(CACHE / "carddb_author.pkl")
    plain = compact(CACHE / "carddb.pkl")
    specs = spec_codes()
    ours = set(author) | set(plain) | set(specs)
    OUT.mkdir(parents=True, exist_ok=True)
    import datetime
    try:
        label = json.load(open(SUPER_MANIFEST, encoding="utf-8")).get("label", "?")
    except (OSError, ValueError):
        label = "?"
    tag = datetime.date.fromtimestamp(old_pkl.stat().st_mtime).strftime("%Y%m%d") if old_pkl.exists() else "nothing"

    # 1. what is new / changed / gone since the old pull
    added = sorted(set(new) - set(old))
    gone = sorted(set(old) - set(new))
    changed = sorted(c for c in set(new) & set(old) if new[c][2] != old[c][2])
    by = defaultdict(Counter)
    for k, lst in (("new", added), ("rows_changed", changed), ("gone", gone)):
        for c in lst:
            by[set_of(c)][k] += 1
    rows = sorted(by.items(), key=lambda kv: -sum(kv[1].values()))
    (OUT / f"whats_new_since_{tag}.tsv").write_text(
        "status\tcode\tname\tsuper_id\tin_ours\n" + "".join(
            f"{k}\t{c}\t{(new.get(c) or old.get(c))[1]}\t{(new.get(c) or old.get(c))[0]}\t{c in ours}\n"
            for k, lst in (("new", added), ("rows_changed", changed), ("gone", gone)) for c in lst), encoding="utf-8")
    md = [f"# Super mod pool: what changed since {tag}", "",
          f"Pool now {len(new):,} card codes (was {len(old):,}). **{len(added):,} new**, **{len(changed):,} with changed ability rows** "
          f"(their FIX patches), {len(gone):,} gone. Data: the archive as installed ({label}). "
          f"Per card: `whats_new_since_{tag}.tsv`.", "",
          "| set | new | rows changed | gone | new cards we also have |", "| --- | ---: | ---: | ---: | ---: |"]
    md += [f"| {s} | {n['new']} | {n['rows_changed']} | {n['gone']} | {sum(1 for c in added if set_of(c) == s and c in ours)} |"
           for s, n in rows]
    (OUT / f"whats_new_since_{tag}.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    # 2. their pool against ours, per set
    sets = defaultdict(lambda: Counter())
    for c in set(new) | ours:
        s = set_of(c)
        sets[s]["super"] += c in new
        sets[s]["author"] += c in author
        sets[s]["our_specs"] += c in specs
        sets[s]["ours"] += c in ours
        sets[s]["only_super"] += c in new and c not in ours
        sets[s]["only_ours"] += c not in new and c in ours
        sets[s]["both"] += c in new and c in ours
    order = sorted(sets, key=lambda s: (-sets[s]["only_super"], s))
    head = "set\tsuper\tours\tboth\tonly_super\tonly_ours\tauthor_pkg\tour_set_specs\tour_set_folders"
    folders = defaultdict(set)
    for c, f in specs.items():
        folders[set_of(c)].add(f)
    (OUT / "card_pool_vs_ours.tsv").write_text(head + "\n" + "".join(
        f"{s}\t{sets[s]['super']}\t{sets[s]['ours']}\t{sets[s]['both']}\t{sets[s]['only_super']}\t{sets[s]['only_ours']}\t"
        f"{sets[s]['author']}\t{sets[s]['our_specs']}\t{','.join(sorted(folders[s]))}\n" for s in order), encoding="utf-8")
    tot = Counter()
    for s in sets:
        tot.update(sets[s])
    gaps = [s for s in order if sets[s]["only_super"]]
    md = ["# Super mod card pool vs ours", "",
          "Matched by card code. Ours = the author's package as installed (`carddb_author.pkl`, our tester pack in it) + our plain pool "
          "(`carddb.pkl`) + every code in our set specs (`Modding Stuff/sets`, test mods included).", "",
          f"- Super: {len(new):,} codes. Ours: {len(ours):,} (author package {len(author):,}, our set specs {len(specs):,}).",
          f"- Both: {tot['both']:,}. **Only in Super: {tot['only_super']:,}** across {len(gaps)} sets. Only in ours: {tot['only_ours']:,}.",
          "- The cards themselves (rows, text, faces) for every Super-only card are in `../sets/` (see `../INDEX.md`).", "",
          "## Sets where Super has cards we lack (most first)", "",
          "| set | super | ours | only super | only ours | our set folder |", "| --- | ---: | ---: | ---: | ---: | --- |"]
    md += [f"| {s} | {sets[s]['super']} | {sets[s]['ours']} | {sets[s]['only_super']} | {sets[s]['only_ours']} | "
           f"{', '.join(sorted(folders[s])) or '-'} |" for s in gaps]
    mine = [s for s in order if sets[s]["only_ours"] and not sets[s]["only_super"]]
    md += ["", "## Sets where ours has cards Super lacks (and Super has none we lack)", "",
           "| set | ours | super | only ours |", "| --- | ---: | ---: | ---: |"]
    md += [f"| {s} | {sets[s]['ours']} | {sets[s]['super']} | {sets[s]['only_ours']} |"
           for s in sorted(mine, key=lambda s: -sets[s]["only_ours"])]
    (OUT / "card_pool_vs_ours.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"super {len(new)} old {len(old)} new {len(added)} changed {len(changed)} gone {len(gone)} | ours {len(ours)} "
          f"both {tot['both']} only_super {tot['only_super']} only_ours {tot['only_ours']}")


if __name__ == "__main__":
    main()
