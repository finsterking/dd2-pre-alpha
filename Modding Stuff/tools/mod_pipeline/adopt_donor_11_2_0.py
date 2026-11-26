"""Donor package DZ-BT11.2.0 (their engine 10.6.49-51, tag dd2fan.43). The package is read only, install.exe is never run.
Their changes since DZ-BT11.1.2: ranked seasons (ranked.c), a self-refreshing Room list (roomlist.c), a Steam Cloud test (diagcloud.c,
debug builds only); Risatt Peach (DZ-BT11/086) draws for you; the Frieren collab (DZ-BT11/EX*) has its official English pictures, names,
flavor and text; 78 of the 2025 promos have English pictures (4 new names). Packs, patches, text fixes, icons, characters and their
tools are unchanged. No vintage set of ours changed.
The engine was merged by hand first (git merge-file against references/donor_dzbt11_1_2, our 10.6.62; backup
output/backups/before_donor_11_2_0_20261104): see notes/donors/donor_11_2_0_adopted_20261104.md.

  specs    sets/dzbt11: their specs where they differ (ours equalled DZ-BT11.1.2 exactly); sets/pr: their pictures and names,
           OUR abilities (D-PR/1261, 1441, 1442 are our own fixes). New art files are copied into each set's cards/art.
  build    mods/dzbt11 and mods/pr rebuilt from the specs, then OUR faces patched back on (stamp-free VCC / clean-scan faces;
           many of their new English pictures still carry the SAMPLE stamp), so only cards without a face of ours show theirs.
  engine   ENGINE_DIR (built by build_engines.ps1): install_engines.py, make_shared_assets.py, quick_install.py.

python -E -X utf8 adopt_donor_11_2_0.py specs
python -E -X utf8 adopt_donor_11_2_0.py build ENGINE_DIR          (the game must be closed)
"""
import glob
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
PY = [sys.executable, "-E", "-X", "utf8"]
PACKAGE = Path(r"C:\Users\finst\Downloads\VGDD2-Fan-Mod-DZ-BT11.2.0\VGDD2-Fan-Mod-DZ-BT11.2.0")
PR_VERSION = "1.2.3"
# our faces, patched back on after the rebuild (order matters: frieren_clean replaced some vcc_frieren faces on 2026-11-03)
FACES = [("dzbt11", WORK / "output" / "faces" / "vcc_frieren" / "faces_install.json", WORK / "sets" / "dzbt11" / "cards"),
         ("dzbt11", WORK / "output" / "faces" / "frieren_clean" / "faces_install.json", WORK / "sets" / "dzbt11" / "cards"),
         ("pr", WORK / "output" / "faces" / "vcc_promos" / "faces_install.json", WORK / "sets" / "pr" / "cards")]


def package_specs():
    out = {}
    for f in glob.glob(str(PACKAGE / "data" / "cards" / "*.json")):
        d = json.load(open(f, encoding="utf-8"))
        if isinstance(d, dict) and d.get("code"):
            out[d["code"]] = (Path(f), d)
    return out


def copy_art(src_spec, d, set_cards):
    for value in d.values():
        if isinstance(value, str) and value.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            src = src_spec.parent / value
            dst = set_cards / value
            if not dst.exists() or dst.read_bytes() != src.read_bytes():
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dst)


def specs():
    theirs = package_specs()
    for key, keep in (("dzbt11", ()), ("pr", ("abilities",))):
        cards = WORK / "sets" / key / "cards"
        changed = []
        for f in sorted(cards.glob("*.json")):
            ours = json.loads(f.read_text(encoding="utf-8"))
            if ours.get("code") not in theirs:
                continue
            src, t = theirs[ours["code"]]
            new = {**t, **{k: ours[k] for k in keep if k in ours}}
            if new == ours:
                continue
            copy_art(src, t, cards)
            f.write_text(json.dumps(new, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            changed.append((ours["code"], sorted(k for k in set(ours) | set(new) if ours.get(k) != new.get(k))))
        print(key, len(changed), "specs taken:", changed)
    b = WORK / "sets" / "dzbt11" / "_data" / "build_mods.py"
    raw = b.read_bytes().decode("utf-8")
    old = next(s for s in ("VGDD2-Fan-Mod-DZ-BT11.0.9", "VGDD2-Fan-Mod-DZ-BT11.2.0") if s in raw)
    b.write_bytes(raw.replace(old, "VGDD2-Fan-Mod-DZ-BT11.2.0").encode("utf-8"))


def build_pr():
    """sets/pr/_data/build_mod.py without its specs() step (that one copies every promo spec from the package, which would
    drop our own ability fixes)."""
    sys.path[:0] = [str(WORK / "sets" / "pr" / "_data")]
    import build_mod as pr  # noqa: E402
    info = json.loads((pr.GAME / "mods" / "pr" / "mod.json").read_text(encoding="utf-8-sig"))
    order = {c["code"]: i for i, c in enumerate(json.load(open(PACKAGE / "data" / "package.json", encoding="utf-8"))["cards"])}
    files = sorted((str(p) for p in pr.CARDS.glob("*.json")),
                   key=lambda f: (order.get(json.load(open(f, encoding="utf-8")).get("code"), 1 << 30), f))
    out, _, got = pr.bm.build("pr", info["name"], "D-PR", info["priority"], PR_VERSION, files)
    pr.bm.install(out, "pr")
    print("pr:", len(got), "cards")


def build(engine_dir):
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    b = WORK / "sets" / "dzbt11" / "_data" / "build_mods.py"
    subprocess.run([*PY, str(b), "dzbt11"], cwd=b.parent, check=True)
    build_pr()
    for mod, faces, cards in FACES:
        subprocess.run([*PY, str(WORK / "tools" / "vcc" / "patch_mod_faces.py"), mod, str(faces)],
                       cwd=WORK / "tools" / "vcc", check=True)
    subprocess.run([*PY, str(HERE / "install_engines.py"), engine_dir, "v10.6.62: donor DZ-BT11.2.0 (their 10.6.49-51)"],
                   cwd=HERE, check=True)
    subprocess.run([*PY, str(HERE / "make_shared_assets.py")], cwd=HERE, check=True)
    subprocess.run([*PY, str(HERE / "quick_install.py"), "--changed", "dzbt11", "pr", "shared", "fighters", "dd2_rp_fighters"],
                   cwd=HERE, check=True)
    print("ALL DONE")


if __name__ == "__main__":
    if sys.argv[1:2] == ["specs"]:
        specs()
    elif sys.argv[1:2] == ["build"] and len(sys.argv) == 3:
        build(sys.argv[2])
    else:
        sys.exit(__doc__)
