"""Kaleb's 40 cards in a -K pack vs Tristen's -T pack (read from its ZIP: the user tidies unzipped folders away).

  python -E -X utf8 kaleb_cards_vs_t.py K_ADDON_JSON T_ZIP [FIXED_CODES]

Compares both the addon.json card entries (metadata) and each card's rows file data/addon/cards/<CODE with _>.json (the
addon.json entries carry no rows: until 2026-12-12 this check compared metadata only). FIXED_CODES = comma list of Kaleb card
codes fixed since that -T pack: their rows may differ (listed); any other difference, or a count other than 40, exits 1.
2026-12-12 (Kaleb's first report): Tristen's I: gets fixes card by card (fix_card.py), so his -T zip keeps the old rows.
"""
import json
import sys
import zipfile
from pathlib import Path


def kaleb(cards):
    return {c["code"]: c for c in cards if 27901 <= c["id"] <= 27960}


def main():
    k_json, t_zip = Path(sys.argv[1]), sys.argv[2]
    fixed = {c.strip().upper() for c in (sys.argv[3] if len(sys.argv) > 3 else "").split(",") if c.strip()}
    k = kaleb(json.load(open(k_json, encoding="utf8"))["cards"])
    with zipfile.ZipFile(t_zip) as z:
        names = {n.replace("\\", "/"): n for n in z.namelist()}
        name = next(n for n in names if n.endswith("data/addon/addon.json"))
        t = kaleb(json.loads(z.read(names[name]).decode("utf8"))["cards"])
        root = name[: -len("addon.json")]
        rows_k, rows_t = {}, {}
        for code in sorted(set(k) | set(t)):
            f = code.replace("/", "_") + ".json"
            kp = k_json.parent / "cards" / f
            rows_k[code] = json.loads(kp.read_text(encoding="utf8")) if kp.exists() else None
            tn = root + "cards/" + f
            rows_t[code] = json.loads(z.read(names[tn]).decode("utf8")) if tn in names else None
    differ = [c for c in sorted(set(k) | set(t)) if k.get(c) != t.get(c) or rows_k[c] != rows_t[c]]
    unexpected = [c for c in differ if c.upper() not in fixed]
    missing = [c for c in sorted(set(k) | set(t)) if rows_k[c] is None or rows_t[c] is None]
    print(f"kaleb cards -K {len(k)}, -T {len(t)} ({t_zip}); differ (entry or rows) {differ}; not in the fixed list {unexpected}; "
          f"rows file missing {missing}")
    sys.exit(1 if unexpected or missing or len(k) != 40 else 0)


if __name__ == "__main__":
    main()
