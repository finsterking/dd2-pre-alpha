"""Update zip between two add-on builds: only the files that are new or changed in NEW against OLD (byte compare), plus an
UPDATE-README.txt. Testers who extracted OLD extract this over the same folder and run install-addon.bat again. Files that
NEW no longer has are listed in the readme (the add-on never reads them, so they may stay).

python -E -X utf8 make_addon_update.py OLD_VERSION NEW_VERSION      e.g. 1.0.3 1.0.4  -> output/addon/VGDD2-Vintage-Addon-update-OLD-to-NEW.zip
"""
import filecmp
import json
import sys
import zipfile
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "output" / "addon"


def main():
    old_v, new_v = sys.argv[1], sys.argv[2]
    old, new = OUT / f"VGDD2-Vintage-Addon-{old_v}", OUT / f"VGDD2-Vintage-Addon-{new_v}"
    if not old.is_dir() or not new.is_dir():
        raise SystemExit(f"need both build folders: {old} and {new}")
    changed, added = [], []
    for f in sorted(new.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(new)
        o = old / rel
        if not o.exists():
            added.append(rel)
        elif not filecmp.cmp(o, f, shallow=False):
            changed.append(rel)
    gone = sorted(f.relative_to(old) for f in old.rglob("*") if f.is_file() and not (new / f.relative_to(old)).exists())
    addon = json.loads((new / "data" / "addon" / "addon.json").read_text(encoding="utf-8"))
    readme = (
        f"VGDD2 Vintage add-on: update {old_v} -> {new_v}  (for testers, by Tristen)\n"
        f"{'=' * 60}\n"
        f"For the author's package {addon['for_author_version']}. Only for a folder that already has the add-on {old_v} "
        f"extracted\n(with its data/addon/chars files). Without it, use the full zip VGDD2-Vintage-Addon-{new_v}.zip instead.\n\n"
        "  1. Update the author's package to " + addon["for_author_version"] + " in that folder (their update zip).\n"
        "  2. Close the game. Extract this zip INTO the same folder (next to install.exe), replacing files.\n"
        "  3. Double-click install-addon.bat.\n\n"
        f"{len(changed)} changed and {len(added)} new files; the full list is in UPDATE-FILES.txt. "
        "What is new: see ADDON-README.txt (in this zip).\n")
    files = [f"changed {r.as_posix()}" for r in changed] + [f"new     {r.as_posix()}" for r in added] + \
            [f"gone    {r.as_posix()} (not read any more; may stay)" for r in gone]
    zpath = OUT / f"VGDD2-Vintage-Addon-update-{old_v}-to-{new_v}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in changed + added:
            z.write(new / rel, rel.as_posix())
        z.writestr("UPDATE-README.txt", readme)
        z.writestr("UPDATE-FILES.txt", "\n".join(files) + "\n")
    print(f"{len(changed)} changed, {len(added)} new, {len(gone)} gone -> {zpath} ({zpath.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
