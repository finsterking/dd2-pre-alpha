"""Quick install for testing: rebuild only the preset the game will load (set_mods.json) instead of all of them.

    python -E quick_install.py --changed vintage_bt11 [vintage_td10_td11 ...]

1. builds the live preset and, when the fighters mod is on, its twin without fighters (the loader pins the twin's
   card registry / ability rows, which the fighters preset shares) into modloader/presets
2. updates preset_manifest.json + native/donor_bt10_111_presets.h for those two, rebuilds the loader
   (build_standalone.ps1) and installs it as dinput8.dll
3. makes the live preset the cache and checks its pins
4. lists the other presets that still hold the old data of the --changed mods in modloader/stale_presets.json:
   switching to one of them (Launch-Set-Mods) gives the old cards until a full build_presets.py + install_presets.ps1
   (or quick_install.py again with that selection on). Run time: about a minute, most of it the loader compile.
The game must be closed.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_presets as bp  # noqa: E402

GAME = bp.GAME
ML = GAME / "modloader"


def game_running() -> bool:
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq VGDD2.exe", "/NH"], capture_output=True)
    return b"vgdd2.exe" in out.stdout.lower()


def live_selection() -> list[str]:
    chosen = json.loads((ML / "set_mods.json").read_text(encoding="utf-8-sig"))
    return [g for g in bp.groups() if chosen.get(g)]


def step(msg: str, t0: float):
    print(f"[{time.time() - t0:5.1f}s] {msg}", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--changed", nargs="+", required=True, help="mods whose data changed (for the stale list); all = every mod that is on")
    args = p.parse_args()
    if game_running():
        raise SystemExit("Close the game first.")
    t0 = time.time()
    live = live_selection()
    if args.changed == ["all"]:         # Quick Install.cmd without arguments: not sure what changed
        args.changed = list(live)
    chain = [m for m in ("fighters", "dd2_rp_fighters", "ex_fighters") if m in live]    # each needs the ones before it
    if chain != ["fighters", "dd2_rp_fighters", "ex_fighters"][:len(chain)]:
        raise SystemExit("DD2_Rp fighters needs the fighters mod on, Vanguard EX + ZERO fighters needs both.")
    # a dangling reference (undeclared name part, missing choice label / choice row / card id / own row) crashes the game
    # when first touched (TD14's 284 Seeker, 2026-11-06): refuse to install one
    if subprocess.run([sys.executable, "-E", "-X", "utf8", str(HERE / "check_refs_all.py")]).returncode:
        raise SystemExit("dangling references in the selection (see above): nothing installed")
    # a card that fails its own '"X" in its card name' checks works in vgsim and not in the game (testers 2026-11-10: every
    # Deletor / Seeker / Bluish Flame / Liberator check): refuse to install one
    if subprocess.run([sys.executable, "-E", "-X", "utf8", str(HERE / "check_name_parts.py"), "--installed"]).returncode:
        raise SystemExit("name parts the game cannot match (see above): nothing installed")
    targets = [live]
    for k in range(len(chain) - 1, -1, -1):      # switching a fighter mod off in the launcher lands here (and drops the ones after it)
        targets.append([g for g in live if g not in chain[k:]])
    # Updated_Fighters and Own CPU AI (no cards) are ONE launcher switch, "CPU opponents" (user, 2026-11-07): it flips without a
    # rebuild, so each target is built with both on and with both off
    groups = bp.groups()
    cpu = [m for m in (bp.pd.UPDATED, bp.pd.OWN_AI) if m in groups]
    if cpu:
        flipped = [[g for g in sel if g not in cpu] if cpu[0] in sel else [g for g in groups if g in sel or g in cpu]
                   for sel in targets]
        targets += [sel for sel in flipped if sel not in targets]
    retail = bp.tokens.dl.Archive(GAME).by_path(bp.tokens.LOGICAL)
    manifest_path = ML / "preset_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    # staged on the modloader's drive: the copy into modloader/presets below is then a rename (2026-11-14: copying 8 presets
    # across drives from the temp folder took ~160 s of every install)
    stage = Path(tempfile.mkdtemp(prefix="dd2_quick_", dir=GAME))
    for sel in targets:
        name = bp.preset_name(sel)
        manifest[name] = bp.build_preset(sel, stage, retail)
        step(f"built {name}", t0)
    for sel in targets:
        name = bp.preset_name(sel)
        dest = ML / "presets" / name
        if dest.exists():
            shutil.rmtree(dest)
        (stage / name).replace(dest)
    shutil.rmtree(stage, ignore_errors=True)
    if not bp.pins_unique(manifest):       # the loader finds a preset by these counts: a stale twin would block this one
        raise SystemExit("two presets have the same card and ability counts: run a full build_presets.py instead")
    bp.write_json(manifest_path, manifest)
    (ML / "native" / "donor_bt10_111_presets.h").write_bytes(bp.loader_header(manifest).encode("ascii"))
    step("presets + pins updated", t0)

    cache = ML / "cache"
    if cache.exists():
        shutil.rmtree(cache)
    shutil.copytree(ML / "presets" / bp.preset_name(live) / "cache", cache)
    step("live cache = " + bp.preset_name(live), t0)

    out = Path(tempfile.gettempdir()) / "dd2_loader_build"
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                        str(ML / "native" / "build_standalone.ps1"), "-OutputDirectory", str(out)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("loader build failed:\n" + r.stdout[-2000:] + r.stderr[-2000:])
    shutil.copyfile(out / "dinput8_standalone.dll", GAME / "dinput8.dll")
    step("loader rebuilt + installed", t0)

    header = (ML / "native" / "donor_bt10_111_presets.h").read_text(encoding="ascii")
    for f in ("card_registry.bin", "ability_rows.bin"):
        if bp.pd.sha((cache / "runtime" / f).read_bytes()) not in header:
            raise SystemExit(f"live cache {f} is not pinned")
    rebuilt = {bp.preset_name(s) for s in targets}
    stale = sorted(n for n in manifest if n not in rebuilt     # mix_ names: the record's selection
                   and any(m in (manifest[n].get("selection") or n.replace("v_", "vintage_").split("__")) for m in args.changed))
    old = json.loads((ML / "stale_presets.json").read_text(encoding="utf-8")) if (ML / "stale_presets.json").exists() else []
    stale = sorted((set(old) | set(stale)) - rebuilt)
    bp.write_json(ML / "stale_presets.json", stale)
    step(f"done: pins OK; {len(stale)} other presets still have older card data (modloader/stale_presets.json)", t0)
    # the fan CPU AI's card knowledge (FAN AI versions, engine aibridge.c) from the live cache; extra, so never fatal
    if subprocess.run([sys.executable, "-E", "-X", "utf8", str(HERE / "make_ai_cards.py")]).returncode:
        print("warning: vgdd2_ai_cards.txt not rebuilt (make_ai_cards.py failed): the FAN AI versions know older cards")
    # sets' build_mods.py rmtree the mod folder, which drops its desktop.ini (the Explorer name): put the names back
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                    str(Path(__file__).resolve().parent / "mod_folder_names.ps1")], capture_output=True)


if __name__ == "__main__":
    main()
