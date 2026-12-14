"""Merge a card mod's shared contributions into the shared mod's resources (mods/shared/resources).

    python -I merge_shared.py MOD_DIR [--shared DIR] [--dry-run]

- MOD_DIR/shared_updates/<path>: the choice table and labels make_mod.py built on top of the shared
  ones (so they already hold every other mod's rows) -> copied over the shared files.
- table/common/dlc/dlc.tbb section 0: one row (1, card id, copies) per card of the mod with copies,
  which the loader's presets keep only while the mod is on (preset_data.dlc_table). The mod's old rows
  are replaced. Run build_presets.py afterwards.
"""

from __future__ import annotations

import argparse
import json
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "donor_modtool"))
import tbb  # noqa: E402

GAME = HERE.parents[2]
DLC = "table/common/dlc/dlc.tbb"


def merge(mod_dir: Path, shared: Path, dry_run: bool = False) -> list[str]:
    lines = []
    updates = mod_dir / "shared_updates"
    if updates.exists():
        for f in sorted(p for p in updates.rglob("*") if p.is_file()):
            rel = f.relative_to(updates).as_posix()
            lines.append(f"replace {rel}")
            if not dry_run:
                (shared / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(f, shared / rel)
    cards = json.loads((mod_dir / "data" / "cards.json").read_text(encoding="utf-8-sig"))
    ids = {c["card_id"] for c in cards}
    t = tbb.Tbb((shared / DLC).read_bytes())
    rows = t.sections[0].rows
    kept = [r for r in rows if struct.unpack_from("<I", r, 4)[0] not in ids]
    new = [struct.pack("<3I", 1, c["card_id"], c["copies"]) for c in cards if c.get("copies")]
    if len(rows[0]) != 12:
        raise SystemExit(f"unexpected {DLC} row size {len(rows[0])}")
    t.sections[0].rows = kept + new
    lines.append(f"{DLC}: {len(rows) - len(kept)} old row(s) of this mod -> {len(new)} row(s)")
    if not dry_run:
        (shared / DLC).write_bytes(t.build())
    return lines


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("mod_dir", type=Path)
    p.add_argument("--shared", type=Path, default=GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    print("\n".join(merge(args.mod_dir, args.shared, args.dry_run)))


if __name__ == "__main__":
    main()
