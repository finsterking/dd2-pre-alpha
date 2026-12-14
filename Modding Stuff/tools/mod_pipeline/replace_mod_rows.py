"""Copy a few cards' rows from a scratch build of a mod (compare_donor_package.py --scratch) into the installed mod:
their ability rows (by card id), card rows and abilities.json entries, then mod.json's hashes, version and a note.
For adopting an author's fix of single cards without rebuilding the whole mod (art, assets). Game closed; quick_install after.

python -E -X utf8 replace_mod_rows.py --mod dzbt10 --from SCRATCH/dzbt10 --version 1.2.1 --why "..." DZ-BT10/027 DZ-BT10/FR17
"""
import argparse
import hashlib
import json
import shutil
from pathlib import Path

GAME = Path(__file__).resolve().parents[3]
CARD_ROW, ABILITY_ROW = 172, 7144


def rows(path, size):
    data = path.read_bytes()
    return [data[k:k + size] for k in range(0, len(data), size)]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mod", required=True)
    p.add_argument("--from", dest="src", required=True, type=Path)
    p.add_argument("--version", required=True)
    p.add_argument("--why", required=True)
    p.add_argument("codes", nargs="+")
    a = p.parse_args()
    mod = GAME / "Modding Stuff" / "source" / "mods" / a.mod
    info = json.loads((mod / "mod.json").read_text(encoding="utf-8-sig"))
    cards = json.loads((mod / "data" / "cards.json").read_text(encoding="utf-8-sig"))
    new_cards = json.loads((a.src / "data" / "cards.json").read_text(encoding="utf-8-sig"))
    if [c["card_id"] for c in cards] != [c["card_id"] for c in new_cards]:
        raise SystemExit("the scratch build has other cards or another order")
    want = {c["card_id"]: c["card_number"] for c in cards if c["card_number"] in a.codes}
    if len(want) != len(a.codes):
        raise SystemExit(f"not all of {a.codes} are in {a.mod}")
    backup = GAME / "Modding Stuff" / "output" / "backups" / f"before_rows_{a.mod}_{a.version}"
    backup.mkdir(parents=True, exist_ok=True)
    for rel in ("mod.json", "data/abilities.json", "compiled/card_rows.bin", "compiled/ability_rows.bin"):
        shutil.copyfile(mod / rel, backup / rel.replace("/", "_"))
    # card rows: same order in both builds
    old_c, new_c = rows(mod / "compiled" / "card_rows.bin", CARD_ROW), rows(a.src / "compiled" / "card_rows.bin", CARD_ROW)
    changed_c = 0
    for i, c in enumerate(cards):
        if c["card_id"] in want and old_c[i] != new_c[i]:
            old_c[i] = new_c[i]
            changed_c += 1
    # ability rows: every row of a wanted card is replaced by the scratch build's rows for that card, in place
    old_a, new_a = rows(mod / "compiled" / "ability_rows.bin", ABILITY_ROW), rows(a.src / "compiled" / "ability_rows.bin", ABILITY_ROW)

    def cid(row):
        return int.from_bytes(row[:4], "little")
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
        if k not in done:                      # the card had no rows before: append its new ones
            out_a.extend(x for x in new_a if cid(x) == k)
    # abilities.json: entries keyed by card_id
    old_j = json.loads((mod / "data" / "abilities.json").read_text(encoding="utf-8-sig"))
    new_j = json.loads((a.src / "data" / "abilities.json").read_text(encoding="utf-8-sig"))
    by_id = {e["card_id"]: e for e in new_j}
    out_j = [by_id.get(e["card_id"], e) if e["card_id"] in want else e for e in old_j]
    (mod / "compiled" / "card_rows.bin").write_bytes(b"".join(old_c))
    (mod / "compiled" / "ability_rows.bin").write_bytes(b"".join(out_a))
    (mod / "data" / "abilities.json").write_text(json.dumps(out_j, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for key, rel in (("precompiled_card_rows", "compiled/card_rows.bin"), ("precompiled_ability_rows", "compiled/ability_rows.bin")):
        info[key]["sha256"] = hashlib.sha256((mod / rel).read_bytes()).hexdigest()
    info["content_counts"]["abilities"] = len(out_a)
    info["version"] = a.version
    info.setdefault("notes", []).append(f"{a.version}: rows of {', '.join(sorted(want.values()))} replaced ({a.why})")
    (mod / "mod.json").write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{a.mod} {a.version}: {changed_c} card row(s), ability rows {len(old_a)} -> {len(out_a)} ({sorted(want.values())}); backup {backup}")


if __name__ == "__main__":
    main()
