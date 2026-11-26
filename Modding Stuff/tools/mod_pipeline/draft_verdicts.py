"""Draft a set's audit_verdicts.json from its audit record (output/vgsim/<SET>_vgsim/audit/*.md) and its hand encodings
(2026-11-19, builder A): every audited row gets a verdict; rows whose hand entry says INEXACT / text only keep that label,
rows the forced board changed get "ok: <what the log shows>", rows that resolved with no change get the usual "ok (row
read; condition / target not met on the forced board)". Verdicts already in audit_verdicts.json are KEPT (hand-written
reviews win); --force rewrites the drafted ones only. Review the "ok" lines of rows you hand-encoded before trusting them.

python -E -X utf8 draft_verdicts.py SET_FOLDER [--force]
"""
import collections
import json
import re
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]


def records(audit_dir):
    """{(code, para): (header line, [lines])} from the audit markdown"""
    out, code, cur = {}, None, None
    for md in sorted(audit_dir.glob("*.md")):
        for line in md.read_text(encoding="utf-8").splitlines():
            m = re.match(r"## (\S+) ", line)
            if m:
                code, cur = m.group(1), None
                continue
            m = re.match(r"- #(\d+)(.*)", line)
            if m and code:
                cur = out.setdefault((code, int(m.group(1))), [m.group(2).strip(), []])
                continue
            if cur is not None and line.startswith("    "):
                cur[1].append(line.strip())
    return out


def main():
    folder = sys.argv[1]
    data = WORK / "sets" / folder / "_data"
    sys.path.insert(0, str(data))
    import hand_encodings as h  # noqa: E402
    specs = {}
    for p in (WORK / "sets" / folder / "cards").glob("*/*.json"):
        s = json.loads(p.read_text(encoding="utf-8"))
        specs[s["code"]] = s
    rec = records(WORK / "output" / "vgsim" / f"{folder}_vgsim" / "audit")
    path = data / "audit_verdicts.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    out = {}
    for (code, i), (head, lines) in sorted(rec.items()):
        key = f"{code}#{i}"
        if key in old and "--force" not in sys.argv and not old[key].startswith("draft"):
            out[key] = old[key]
            continue
        spec = specs.get(code, {})
        main_code = spec.get("_printing_of", code)
        n_printed = len(spec.get("abilities", []))
        enc = (h.HAND.get(main_code, {}).get(i) if i < n_printed else
               ((h.HIDDEN.get(main_code) or [None] * 99)[i - n_printed] if i - n_printed < len(h.HIDDEN.get(main_code) or []) else None)) or {}
        close = str(enc.get("_close", ""))
        note = str(enc.get("_note", ""))
        text = spec.get("abilities", [{}] * 99)[i].get("text", "") if i < n_printed else "(hidden row) " + note
        sp = f"as {main_code}#{i}; " if main_code != code else ""
        changes = [ln[len("CHANGE: "):] for ln in lines if ln.startswith("CHANGE:")]
        logs = [ln[len("log: "):] for ln in lines if ln.startswith("log:") and "pays" not in ln and "plays" not in ln]
        if close.startswith("INEXACT"):
            v = f"{close} ({sp}{note[:160]})" if note else close
        elif "no row (text only" in head:
            if re.search(r"Sentinel|Harmony$|Forerunner|Heal|HEAL|up to four cards with|cannot be in your main deck|"
                         r"this card is from all clans|Stride Step|^\s*$", text):
                v = f"ok: {sp}no-effect marker / text row the game reads elsewhere ({text[:60]})"
            else:
                v = f"INEXACT: {sp}text only ({text[:120]})"
        elif "kind 8" in head:
            v = "ok: Stride (kind 8, discard grade sum 3), G unit to VC, heart"
        elif changes:
            v = f"ok: {sp}" + " ; ".join(re.sub(r"^T\d+\s+", "", x) for x in logs[1:4] or changes[:3])[:300]
        else:
            v = f"ok (row read; condition / target not met on the forced board) {sp}".rstrip()
        out[key] = v
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    kinds = collections.Counter("INEXACT" if v.startswith("INEXACT") else "ok" for v in out.values())
    print(f"{folder}: {len(out)} verdicts ({len(old)} kept from before): {dict(kinds)} -> {path}")
    for k, v in out.items():
        if v.startswith("INEXACT"):
            print("  ", k, v[:150])


if __name__ == "__main__":
    main()
