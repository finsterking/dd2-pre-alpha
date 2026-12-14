"""Rebuild a few cards from their specs (no art, scratch folder) and put ONLY their ability rows (+ abilities.json entries)
into the installed mods that hold them (found by card code in mods/*/data/cards.json): an author's fix of single cards
without rebuilding a whole mod. Card rows are left alone (reported when the scratch build's differs). mod.json: hash, count,
version +0.0.1, note. Game closed; quick_install.py --changed <mods> after.

python -E -X utf8 splice_card_rows.py --why "..." SPEC.json [SPEC.json ...]
"""
import argparse
import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
CARD_ROW, ABILITY_ROW = 172, 7144


def rows(path, size):
    data = path.read_bytes()
    return [data[k:k + size] for k in range(0, len(data), size)]


def cid(row):
    return int.from_bytes(row[:4], "little")


def main():
    sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "donor_modtool")]
    import make_mod  # noqa: E402
    p = argparse.ArgumentParser()
    p.add_argument("--why", required=True)
    p.add_argument("specs", nargs="+")
    a = p.parse_args()
    scratch = Path(tempfile.mkdtemp(prefix="splice_"))
    args = argparse.Namespace(specs=a.specs, id="splice", name="splice", set="SPLICE", version="0.0.0", priority=99,
                              out=scratch / "out", scratch=scratch / "work", extra_assets=None, no_art=True, quiet=True)
    make_mod.make_mod(args)
    new_cards = json.loads((scratch / "out" / "data" / "cards.json").read_text(encoding="utf-8-sig"))
    new_c = rows(scratch / "out" / "compiled" / "card_rows.bin", CARD_ROW)
    new_a = rows(scratch / "out" / "compiled" / "ability_rows.bin", ABILITY_ROW)
    new_j = {e["card_id"]: e for e in json.loads((scratch / "out" / "data" / "abilities.json").read_text(encoding="utf-8-sig"))}
    by_code = {c["card_number"]: c["card_id"] for c in new_cards}
    todo = {}
    for mod_json in sorted((GAME / "Modding Stuff" / "source" / "mods").glob("*/mod.json")):
        cj = mod_json.parent / "data" / "cards.json"
        if not cj.exists():
            continue
        have = {c["card_number"]: c["card_id"] for c in json.loads(cj.read_text(encoding="utf-8-sig"))}
        for code, k in by_code.items():
            if code in have:
                if have[code] != k:
                    raise SystemExit(f"{code}: id {k} in the spec, {have[code]} in {mod_json.parent.name}")
                todo.setdefault(mod_json.parent, {})[k] = code
    missing = set(by_code) - {c for m in todo.values() for c in m.values()}
    if missing:
        raise SystemExit(f"not in any mod: {sorted(missing)}")
    stamp = hashlib.sha256(a.why.encode()).hexdigest()[:6]
    for mod, want in todo.items():
        info = json.loads((mod / "mod.json").read_text(encoding="utf-8-sig"))
        backup = GAME / "Modding Stuff" / "output" / "backups" / f"before_splice_{mod.name}_{info['version']}_{stamp}"
        backup.mkdir(parents=True, exist_ok=True)
        for rel in ("mod.json", "data/abilities.json", "compiled/ability_rows.bin"):
            shutil.copyfile(mod / rel, backup / rel.replace("/", "_"))
        old_c = rows(mod / "compiled" / "card_rows.bin", CARD_ROW)
        for r in old_c:
            if cid(r) in want:
                nr = next(x for x in new_c if cid(x) == cid(r))
                if nr != r:
                    diff = [k for k in range(CARD_ROW) if nr[k] != r[k]]
                    print(f"  note: {want[cid(r)]} card row differs in the scratch build at bytes {diff[:12]} (kept as installed)")
        old_a = rows(mod / "compiled" / "ability_rows.bin", ABILITY_ROW)
        out_a, done = [], set()
        for r in old_a:
            k = cid(r)
            if k in want:
                if k not in done:
                    out_a.extend(x for x in new_a if cid(x) == k)
                    done.add(k)
            else:
                out_a.append(r)
        for k in want:
            if k not in done:
                out_a.extend(x for x in new_a if cid(x) == k)
        old_j = json.loads((mod / "data" / "abilities.json").read_text(encoding="utf-8-sig"))
        out_j = [new_j.get(e["card_id"], e) if e["card_id"] in want else e for e in old_j]
        (mod / "compiled" / "ability_rows.bin").write_bytes(b"".join(out_a))
        (mod / "data" / "abilities.json").write_text(json.dumps(out_j, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        info["precompiled_ability_rows"]["sha256"] = hashlib.sha256((mod / "compiled" / "ability_rows.bin").read_bytes()).hexdigest()
        info["content_counts"]["abilities"] = len(out_a)
        major, minor, patch = (int(x) for x in info["version"].split("."))
        info["version"] = f"{major}.{minor}.{patch + 1}"
        notes = info.get("notes", [])
        info["notes"] = (notes if isinstance(notes, list) else [notes]) + [
            f"{info['version']}: ability rows of {', '.join(sorted(want.values()))} replaced ({a.why})"]
        (mod / "mod.json").write_bytes((json.dumps(info, ensure_ascii=False, indent=2) + "\n").replace("\n", "\r\n").encode("utf-8"))
        print(f"{mod.name} {info['version']}: ability rows {len(old_a)} -> {len(out_a)} for {sorted(want.values())}; backup {backup.name}")
    shutil.rmtree(scratch, ignore_errors=True)


if __name__ == "__main__":
    main()
