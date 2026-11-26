"""Start a G-era set folder from sets/g_bt01/_data (2026-11-13): copies the scripts with the set strings swapped and
G-BT01's own card fixes emptied (OLD_TEXT, OWN, its DingDongDB slips, its image skip list, new name parts).
Data files (dingdongdb.json, super_*.json, audit_verdicts.json, coverage.md, logs) are not copied.

python -E -X utf8 new_g_set.py SET FOLDER MOD_ID ID_BASE SP_BASE      e.g.  G-EB01 g_eb01_cosmic_roar vintage_g_eb01 20240 20280
Refuses to overwrite a script that already exists in FOLDER/_data (hand work lives there).
"""
import re
import shutil
import sys
from pathlib import Path

SETS = Path(__file__).resolve().parents[2] / "sets"
SRC = SETS / "g_bt01" / "_data"
COPY = sorted(p.name for p in SRC.glob("*.py")) + ["races_en.json"]

# G-BT01's paragraph #0 is the Stride text; G-TD01..03 print "(This card cannot be in your main deck)" first: the kind-8 row
# goes on #0 either way and a Stride paragraph after that line gets the text-only row (STRIDE_TEXT), as on G-TD01..03.
G_UNITS = '''def _g_units():
    """every G unit's paragraph #0 gets the kind-8 Stride row DZ-BT06/005#0 (engine gunits.c). When #0 is the "(This card
    cannot be in your main deck)" line (trial-deck layout, G-TD01..03), the Stride paragraph #1 gets STRIDE_TEXT."""
    out = {}
    for p in (Path(__file__).resolve().parent.parent / "cards").glob("*/*.json"):
        spec = json.loads(p.read_text(encoding="utf-8"))
        if spec["stats"]["type"] == 22 and not spec["abilities"][0]["text"].startswith(("[G Guardian]", "{i:60}")):   # G guardians: no Stride
            enc = out[spec["code"]] = {0: {"from": "DZ-BT06/005#0", "_note": "Stride (kind 8, cost 0x3001b), on paragraph #0"}}
            if "main deck" in spec["abilities"][0]["text"]:
                enc[1] = STRIDE_TEXT
    return out
'''


def main():
    set_code, folder, mod, base, sp = sys.argv[1:6]
    slug = folder.split("_")[0] + folder.split("_")[1]          # g_eb01_cosmic_roar -> geb01
    out = SETS / folder / "_data"
    out.mkdir(parents=True, exist_ok=True)
    for name in COPY:
        if (out / name).exists():
            print("kept", name)
            continue
        t = (SRC / name).read_text(encoding="utf-8")
        t = t.replace("ids 31101-31215, specials 31220+", f"ids {base}+N, specials {sp}+nn")
        t = t.replace("31100", base).replace("31220", sp)    # G-BT01 moved 20100 -> 31100 (renumber); the swap below is the old one
        t = t.replace("vintage_g_bt01", mod).replace("g_bt01_vgsim", folder + "_vgsim")
        t = t.replace("sets/g_bt01", "sets/" + folder).replace('"g_bt01"', f'"{folder}"').replace("gbt01_specs_", slug + "_specs_")
        t = t.replace("G-BT01", set_code).replace("20100", base).replace("20220", sp)
        if name == "make_specs.py":
            t = re.sub(r"OLD_TEXT = \{.*?\n\}\n", "OLD_TEXT = {}   # printed text of errata'd cards (notes/sets/g_errata_scans_map_20261112.md)\n"
                       "OLD_STATS = {}  # printed stats of errata'd cards ({code: {\"shield\": 10000}}), read off the same scans\n", t, flags=re.S)
            t = t.replace("        stats = stats_of(x, races)\n", "        stats = {**stats_of(x, races), **OLD_STATS.get(code_en[:-2], {})}\n")
        if name == "hand_encodings.py":
            t = re.sub(r"OWN = \{.*?\n\}\n", "OWN = {}\n", t, flags=re.S)
            t = re.sub(r"def _g_units\(\):.*?\n    return out\n", G_UNITS, t, flags=re.S)
        if name == "encode_lib.py" and "g_era_parts" not in t:     # earlier G sets' name parts (sets/g_era_parts.json)
            t += (Path(__file__).resolve().parent / "g_era_parts_block.txt").read_text(encoding="utf-8")
        if name == "fix_texts.py":
            t = "\n".join(ln for ln in t.split("\n") if f"{set_code}/060" not in ln and f"{set_code}/070" not in ln)
        if name == "fetch_images.py":
            t = re.sub(r'code_en in \("[^)]*"\)', "code_en in SKIP", t)
            t = t.replace('UA = {', 'SKIP = ()          # codes whose face is an HD old-text scan (copied by hand into art/printed)\nUA = {', 1)
        left = [ln.strip() for ln in t.split("\n") if "g_bt01" in ln or "gbt01" in ln]
        if left:
            print(f"  {name}: still mentions G-BT01: {left[:3]}")
        (out / name).write_text(t, encoding="utf-8")
    if not (out / "new_name_parts.json").exists():
        (out / "new_name_parts.json").write_text("{}\n", encoding="utf-8")
    if not (out / "run_set.json").exists():
        (out / "run_set.json").write_text('{"with": ["vintage_g_td01_td03", "vintage_g_bt01"]}\n', encoding="utf-8")
    shutil.rmtree(out / "__pycache__", ignore_errors=True)
    print(f"{folder}/_data: {len(COPY)} files from g_bt01")


if __name__ == "__main__":
    main()
