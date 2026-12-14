"""Scan every built G set against printed abilities and shipped engine support.

Run from Modding Stuff/tools: python -E -X utf8 -m vgsim g-scan --gate
The report keeps known reviewed exceptions separate from new failures. It cannot
prove behaviour the simulator does not model; in-game repros remain necessary.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
from pathlib import Path


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, help="Markdown report path")
    ap.add_argument("--gate", action="store_true", help="fail on unreviewed findings or unbuilt source cards")
    args = ap.parse_args(argv)

    work = Path(__file__).resolve().parents[2]
    mods = sorted((work / "output" / "test_mods").glob("vintage_g_*"))
    mods = [p for p in mods if p.is_dir() and (p / "compiled" / "ability_rows.bin").exists()]
    os.environ["VGSIM_POOL"] = "author"
    os.environ["VGSIM_EXTRA_MODS"] = ",".join(p.name for p in mods)
    from . import carddb as cdb, text_row_gate as gate  # import after selecting pool

    db = cdb.load_db()
    cards = [c for c in db["cards"].values() if c.code.startswith("G-")]
    findings = [f for f in gate.findings(db) if f["code"].startswith("G-")]
    guardians = [c for c in cards if c.type == 22 and c.power == 0 and c.shield >= 15000
                 and "[g guardian]" in c.text.casefold()]
    for c in guardians:
        call = any(22 in a.circles and any(e[0] == 299 for s in a.steps for e in s["effects"])
                   for a in c.abilities)
        ret = any(47 in a.events and any(e[0] == 207 for s in a.steps for e in s["effects"])
                  for a in c.abilities)
        if not call or not ret:
            findings.append({"key": f"g-guardian-shape {c.code}", "code": c.code,
                             "clause": "g-guardian-shape",
                             "message": f"G guardian missing {'circle 22 call' if not call else 'event 47 face-up return'} row"})
    baseline = gate.load_baseline()
    new = [f for f in findings if f["key"] not in baseline]

    source = {}
    for p in (work / "sets").glob("g_*/cards/*/*.json"):
        try:
            spec = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if str(spec.get("code", "")).startswith("G-"):
            source[spec["code"]] = p
    built = set()
    stale = []
    for mod in mods:
        data = mod / "data" / "cards.json"
        if data.is_file():
            codes = {c["card_number"] for c in json.loads(data.read_text(encoding="utf-8-sig"))}
            built.update(codes)
        else:
            codes = set()
        rows_mtime = (mod / "compiled" / "ability_rows.bin").stat().st_mtime
        for code in codes:
            p = source.get(code)
            if p and p.stat().st_mtime > rows_mtime:
                stale.append(str(p.relative_to(work)))
    unbuilt = sorted(set(source) - built)
    gguard_native = (work / "output" / "engines" / "engine_g_test" / "gunits.c").read_text(encoding="utf-8")
    runtime_gaps = []
    if "shortcut: one G guard offer per guard step" in gguard_native:
        runtime_gaps.append("Native CPU offers at most one G guardian per guard step; rules allow multiple in one battle")

    groups = collections.Counter(f["clause"] for f in new)
    lines = ["# G set ability audit", "", f"Built mods: {len(mods)}. G cards in pool: {len(cards)}. "
             f"Source cards: {len(source)}. Unbuilt: {len(unbuilt)}. Stale specs: {len(stale)}.", "",
             f"New findings: {len(new)}. Reviewed exceptions: {len(findings) - len(new)}. "
             f"G guardians checked: {len(guardians)}. Runtime rule gaps: {len(runtime_gaps)}.", "",
             "## New findings", ""]
    lines.extend(f"- {kind}: {count}" for kind, count in sorted(groups.items()))
    lines.extend(["", "## Cards", ""])
    lines.extend(f"- {f['key']}: {f['message']}" for f in new)
    lines.extend(["", "## Unbuilt source cards", ""])
    lines.extend(f"- {code}: {source[code].relative_to(work)}" for code in unbuilt)
    lines.extend(["", "## Stale source specs", ""])
    lines.extend(f"- {p}" for p in stale)
    lines.extend(["", "## Runtime rule gaps", ""])
    lines.extend(f"- {gap}" for gap in runtime_gaps)
    out = args.out or work / "output" / "vgsim" / "g_set_audit.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    out.with_suffix(".json").write_text(json.dumps({"built_mods": [p.name for p in mods], "cards": len(cards),
        "source_cards": len(source), "g_guardians_checked": len(guardians), "unbuilt": unbuilt, "stale_specs": stale, "new_findings": new,
        "reviewed_findings": [f for f in findings if f["key"] in baseline], "runtime_rule_gaps": runtime_gaps}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    print(f"G scan: {len(mods)} mods, {len(cards)} cards, {len(new)} new findings, {len(unbuilt)} unbuilt, "
          f"{len(stale)} stale specs -> {out}")
    for kind, count in sorted(groups.items()):
        print(f"  {kind}: {count}")
    return int(args.gate and bool(new or unbuilt or stale or runtime_gaps))


if __name__ == "__main__":
    raise SystemExit(main())
