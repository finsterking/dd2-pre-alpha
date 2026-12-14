"""Tester Pack 1.8.15 (user 2026-11-19: only the Legion heart-pick fix): stage the 9 installed sets that have Legion leaders as
mods/<id> EXACTLY as 1.8.14 shipped them (mods/ unchanged since 2026-11-17) + one hidden row per Legion leader: the
g_grants.legion_heart_row (event 186, 2+ cards of grade <= 3 by filter 19 on zone 0x360000, choose one -> action 948), so
nothing else of the sets changes. The row bytes come from output/legion_heart_948/<id> (built by rebuild_legion_heart.py from
the same template rows), re-owned to the card's next ability index here, with the filter-19 fields of g_grants. Writes
output/addon/legion_staging_1_8_15/<id>; make_tester_addon.py reads it through VGDD2_ADDON_MOD_OVERRIDE.

    cd "Modding Stuff/tools" && python -E -X utf8 addon/stage_legion_heart.py
"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]
GAME = WORK.parent
sys.path[:0] = [str(WORK / "tools" / "donor_modtool")]
import abilities  # noqa: E402

ROW = 7144
MODS = ["vintage_bt15", "vintage_bt16", "vintage_bt17", "vintage_eb11", "vintage_eb12", "vintage_fc02", "vintage_g_bt01",
        "vintage_g_bt02", "vintage_g_eb01"]
SRC = WORK / "output" / "legion_heart_948"
OUT = WORK / "output" / "addon" / "legion_staging_1_8_15"
FIX = {"steps[0].conditions[0].grade": 0, "steps[0].conditions[0].grade_compare": 0, "steps[0].conditions[0].filters": 1,
       "steps[0].conditions[0].filter": 19, "steps[0].conditions[0].filter_value": 3,
       "steps[0].selects[0].grade": 0, "steps[0].selects[0].grade_compare": 0, "steps[0].selects[0].filters": 1,
       "steps[0].selects[0].filter": 19, "steps[0].selects[0].filter_value": 3}


def rows_of(blob):
    return [bytearray(blob[k:k + ROW]) for k in range(0, len(blob), ROW)]


def is_heart(row):
    d = abilities.decode(bytes(row))
    return d.get("steps[0].effects[0].action") == 948 and d.get("triggers[0].event") == 186


def bump(v):
    a, b, c = (v.split(".") + ["0", "0"])[:3]
    return f"{a}.{b}.{int(c) + 1}"


def stage(mod):
    src = GAME / "Modding Stuff" / "source" / "mods" / mod
    dst = OUT / mod
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    built = rows_of((SRC / mod / "compiled" / "ability_rows.bin").read_bytes())
    templates = {abilities.get(bytes(r), "card_id"): r for r in built if is_heart(r)}
    rows = rows_of((dst / "compiled" / "ability_rows.bin").read_bytes())
    assert not any(is_heart(r) for r in rows), f"{mod}: already has a heart row"
    out, added = [], 0
    for i, r in enumerate(rows):
        out.append(r)
        cid = abilities.get(bytes(r), "card_id")
        last = i + 1 == len(rows) or abilities.get(bytes(rows[i + 1]), "card_id") != cid
        if last and cid in templates:
            n = sum(1 for x in rows if abilities.get(bytes(x), "card_id") == cid)
            h = bytes(templates[cid])
            for path, v in FIX.items():
                h = abilities.put(h, path, v)
            h = abilities.normalize_owner(abilities.put(h, "index", n), cid, n)
            out.append(bytearray(h))
            added += 1
    missing = sorted(set(templates) - {abilities.get(bytes(r), "card_id") for r in rows})
    assert not missing, f"{mod}: Legion leaders not in the installed rows: {missing}"
    blob = b"".join(bytes(r) for r in out)
    (dst / "compiled" / "ability_rows.bin").write_bytes(blob)
    mj = dst / "mod.json"
    info = json.loads(mj.read_text(encoding="utf-8-sig"))
    old = info["version"]
    info["version"] = bump(old)
    info["content_counts"]["abilities"] = len(out)
    info["precompiled_ability_rows"]["sha256"] = hashlib.sha256(blob).hexdigest()
    info.setdefault("notes", []).append(f"{info['version']}: = {old} + the hidden Legion heart row on {added} Legion leader(s) "
                                        "(action 948, engine 10.6.200 / add-on vt49; tools/addon/stage_legion_heart.py)")
    mj.write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n").encode("utf-8"))
    print(f"{mod}: {old} -> {info['version']}, +{added} heart rows ({len(rows)} -> {len(out)} rows)")
    return added


def check(mod):
    rows = rows_of((OUT / mod / "compiled" / "ability_rows.bin").read_bytes())
    ids = [abilities.get(bytes(x), "card_id") for x in rows]
    for r in rows:
        if is_heart(r):
            d = abilities.decode(bytes(r))
            assert d["steps[0].conditions[0].filter"] == 19 and d["steps[0].selects[0].filter"] == 19
            assert d["steps[0].conditions[0].zone"] == 0x360000 and d["steps[0].effects[0].target"] == 0x1B0000
            same = [x for x in rows if abilities.get(bytes(x), "card_id") == d["card_id"]]
            assert d["index"] == len(same) - 1, f"{mod}: heart row index {d['index']} is not the card's last"
    assert ids == sorted(ids), f"{mod}: rows not sorted by card id"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    total = sum(stage(m) for m in MODS)
    for m in MODS:
        check(m)
    print(f"staged {len(MODS)} mods, {total} heart rows -> {OUT}")


if __name__ == "__main__":
    main()
