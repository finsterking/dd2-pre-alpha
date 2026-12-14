"""Our Harmony keyword numbers at IMPORT time (g-gaps 2026-11-29; the 1.8.33-T scan gate found keyword 47 back in G-CB07 0.1.3).

The Super mod marks Harmony with header keyword 46 and "in harmony" with 47; since 2026-11-27 those are the author's (46 [Fantome
Skill], 47 [Rebirth], vgr_flip.c) and ours are 146 / 147 (renumber_author_1303.py KW_MAP). That tool rewrote the import outputs
once, but every set's import_super.py writes super_rows.json / super_hand.json again from the Super pool, so a re-import brought
46 / 47 back. Each import_super.py now passes both through these functions before writing them.
"""
import re
import sys
from pathlib import Path

_DM = Path(__file__).resolve().parent / "donor_modtool"
if str(_DM) not in sys.path:
    sys.path.append(str(_DM))
import abilities  # noqa: E402

KW_MAP = {46: 146, 47: 147}        # same map as mod_pipeline/renumber_author_1303.py
FILTERS = (8, 916)                 # "has / has no a row with header keyword V"


def _filter_paths():
    """every (filter, filter value) field pair of a row: the trigger slots + every step entry (as renumber_author_1303)"""
    out = [(f"triggers[{t}].{f}", f"triggers[{t}].{f}_value") for t in range(3) for f in ("filter", "filter2")]
    for st in range(abilities.STEPS):
        for part, (_, _, slots, fields) in abilities.ARRAYS.items():
            out += [(f"steps[{st}].{part}[{i}].{f}", f"steps[{st}].{part}[{i}].{f}_value") for i in range(slots) for f in fields
                    if re.fullmatch(r"(cond_|target_)?filter[23]?", f) and f + "_value" in fields]
    return out


_PATHS = None


def fix_rows(rows):
    """super_rows.json {key: row hex}: header keyword 46 / 47 -> 146 / 147, filter 8 / 916 value 47 -> 147 (in place, returned)"""
    global _PATHS
    if _PATHS is None:
        _PATHS = _filter_paths()
    for k, h in rows.items():
        r = r0 = bytes.fromhex(h)
        if abilities.get(r, "keyword") in KW_MAP:
            r = abilities.put(r, "keyword", KW_MAP[abilities.get(r, "keyword")])
        for f, v in _PATHS:
            if abilities.get(r, f) in FILTERS and abilities.get(r, v) == 47:
                r = abilities.put(r, v, 147)
        if r != r0:
            assert len(r) == len(r0)
            rows[k] = r.hex()
    return rows


def fix_hand(obj):
    """super_hand.json encodings: the same two numbers in "set" fields (in place, returned)"""
    if isinstance(obj, dict):
        for k, v in list(obj.items()):
            last = k.split(".")[-1]
            if isinstance(v, int) and not isinstance(v, bool):
                if last == "keyword" and v in KW_MAP:
                    obj[k] = KW_MAP[v]
                elif re.search(r"filter[23]?$", last) and v in FILTERS and obj.get(k + "_value") == 47:
                    obj[k + "_value"] = 147
            else:
                fix_hand(v)
    elif isinstance(obj, list):
        for v in obj:
            fix_hand(v)
    return obj


if __name__ == "__main__":         # self-check: a row with keyword 47 and a filter 8 = 47 comes out as 147 / 147
    h ={"a": {"set": {"keyword": 46, "steps[0].effects[0].target_filter": 8, "steps[0].effects[0].target_filter_value": 47}}}
    assert fix_hand(h)["a"]["set"] == {"keyword": 146, "steps[0].effects[0].target_filter": 8,
                                       "steps[0].effects[0].target_filter_value": 147}
    import json
    rows = json.loads((Path(__file__).resolve().parents[1] / "sets" / "g_cb07_divas_festa" / "_data" / "super_rows.json")
                      .read_text(encoding="utf-8"))
    before = sum(abilities.get(bytes.fromhex(h), "keyword") in KW_MAP for h in rows.values())
    fix_rows(rows)
    after = sum(abilities.get(bytes.fromhex(h), "keyword") in KW_MAP for h in rows.values())
    print(f"author_kw self-check ok: G-CB07 super_rows keyword 46/47 rows {before} -> {after}")
    assert after == 0
