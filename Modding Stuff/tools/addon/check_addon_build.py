"""Dry build of a merged add-on package: every card of the author's package + the add-on, in the merged package.json order,
with this project's make_mod (no art) into a scratch folder. Nothing in the game or in mods/ is written. Proves the specs
load and every ability row builds against the retail game files; it does not run the author's installer.

python -E -X utf8 check_addon_build.py MERGED_PACKAGE_DATA_DIR SCRATCH_DIR
(MERGED_PACKAGE_DATA_DIR: a data/ folder holding package.json after addon_install's merge, the author's cards/ and addon/)
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent / "mod_pipeline"
sys.path[:0] = [str(PIPE), str(PIPE.parent), str(PIPE.parent / "donor_modtool")]
import make_mod  # noqa: E402
import modtool  # noqa: E402

# rows only: no_art still renders every NEW card's faces and keeps them all in memory (~4 MB a card: 3213 cards froze the PC,
# 2026-11-13), so the encoded texture becomes an empty payload
modtool.encode = lambda raw, new: b""
modtool.renamed_texture = lambda data, name: data
# a card whose base is another card of this package (DZ-BT12.0.0's T01 token on DZ-BT11/EX35) would take its face layout
# from that card's empty stand-in faces: it takes the layout that card was built from instead (same size and mask)
TEX_FROM = {}
_load_spec = modtool.load_spec


def _load_spec_tex(path):
    spec, ns = _load_spec(path)
    TEX_FROM[spec["code"]] = spec.get("texture_base") or TEX_FROM.get(spec["base"], spec["base"])
    if not getattr(ns, "texture_donor", None) and spec["base"] in TEX_FROM:
        ns.texture_donor = TEX_FROM[spec["base"]]
    return spec, ns


modtool.load_spec = _load_spec_tex


def use_shipped_super_rows(data):
    """the install's patches of their modtool: 'super:' rows only from the add-on's super_rows.json, token rows it adds"""
    import addon_install
    addon_install.super_rows_patch(modtool, str(data / "addon" / "super_rows.json"))
    addon_install.token_rows_patch(modtool, json.loads((data / "addon" / "addon.json").read_text(encoding="utf-8")).get("token_rows", []))


def main():
    data, scratch = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    pkg = json.loads((data / "package.json").read_text(encoding="utf-8"))
    use_shipped_super_rows(data)
    specs = [str(data / c["spec"]) for c in pkg["cards"]]
    missing = [s for s in specs if not Path(s).exists()]
    if missing:
        raise SystemExit(f"{len(missing)} spec files missing, e.g. {missing[:3]}")
    import text_only_gate                                # GATE (2026-11-21): no unparked text-only / TODO G row ships
    parked, seen = text_only_gate.load_parked(), []
    bad = text_only_gate.unparked(specs, parked, text_only_gate.lb4_ids(), seen)
    text_only_gate.report_parked(seen, parked)
    for key, kind, name in bad:
        print(f"  {key} {name}: {kind}, not parked (notes/sets/g_parked_abilities.json)")
    if bad:
        raise SystemExit(f"text-only gate: {len(bad)} unparked text-only / TODO G row(s) in the package - not shippable")
    print(f"text-only gate: 0 unparked text-only / TODO G rows in {len(specs)} specs; {len(seen)} parked")
    args = argparse.Namespace(specs=specs, id="addon_check", name="add-on check", set="ADDON", version="0.0.0", priority=99,
                              out=scratch / "out", scratch=scratch / "work", extra_assets=None, no_art=True, quiet=True)
    # the plain game's choice tables, as the author's installer starts from: our mods' shared tables hold rows of
    # cards the package builds itself (2026-11-14: the installed author DZ-BT12 rows made its label 151 "taken")
    make_mod.SHARED = scratch / "no_shared_overlay"
    make_mod.make_mod(args)
    out = json.loads((scratch / "out" / "data" / "cards.json").read_text(encoding="utf-8-sig"))
    print(f"built {len(out)} of {len(specs)} cards; ability rows "
          f"{(scratch / 'out' / 'compiled' / 'ability_rows.bin').stat().st_size // 7144}")


if __name__ == "__main__":
    main()
