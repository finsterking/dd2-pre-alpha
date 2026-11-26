"""Every fan fighter's fight voice lines 1-147: which are real (loud enough) and which are silent / missing, per moment.
Reads the set folders (what build_ex_fighters / make_custom_fighter pack), not the game.

python -E -X utf8 audit_fight_lines.py   -> output/voice_review/_fight_lines_audit.csv + a per-moment summary
"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
sys.path.insert(0, str(HERE))
from apply_zero_vomap import quiet  # noqa: E402

# the moments the user asked about (2026-11-16: "1st 2nd 3rd check, stride ect"), by DD2 file line
MOMENTS = {"stand up": [1, 2], "my turn": [17, 18], "stand and draw": [20, 21, 22, 23], "ride": [38, 39, 40],
           "signature ride": [41, 130, 131, 132], "call": [42, 43, 44, 45], "superior ride / call": [46, 47],
           "skill": [48, 49, 50, 51], "guard": [52, 53, 54], "perfect guard": [55, 56], "no guard": [57, 58],
           "intercept": [59], "drive check": [60, 61], "damage check": [62, 63], "heal trigger": [64, 65],
           "draw trigger": [66, 67], "critical trigger": [68, 69], "front / over trigger": [70, 71, 72],
           "stand trigger": [73, 74], "power / critical plus": [75, 76, 77, 78], "damage": [79, 80, 81],
           "lock / unlock / bind": [86, 87, 89], "stride": [96], "limit / ultimate break, break ride": [117, 118, 119],
           "win / lose": [122, 123, 124, 125, 126, 127, 128], "legion": [136], "seek mate": [137], "soul charge": [138],
           "2nd check": [139], "3rd check": [140]}


def main():
    rows = []
    for f in sorted((WORK / "sets" / "fighters").glob("*/fighter.json")):
        s = json.loads(f.read_text(encoding="utf-8"))
        if not s.get("number") or not s.get("voice_dir"):
            continue
        d = (f.parent / s["voice_dir"]).resolve()
        files = {int(w.stem[-3:]): w for w in d.glob("VO_*_FIGHT_*.wav")}      # prefix 057 / 000 / own number by builder
        have = {n: n in files and not quiet(files[n]) for n in range(1, 148)}
        rows.append({"number": s["number"], "key": f.parent.name, "missing": sum(not v for v in have.values()),
                     **{m: sum(have[n] for n in ns) for m, ns in MOMENTS.items()}})
    out = WORK / "output" / "voice_review" / "_fight_lines_audit.csv"
    with open(out, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} fighters -> {out}")
    for m, ns in MOMENTS.items():
        lacking = [r["number"] for r in rows if r[m] == 0]
        print(f"{m:36s} {len(rows) - len(lacking):3d}/{len(rows)} have it" + (f"   none: {lacking}" if lacking else ""))


if __name__ == "__main__":
    main()
