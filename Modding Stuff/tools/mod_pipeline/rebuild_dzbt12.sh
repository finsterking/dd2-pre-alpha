#!/usr/bin/env bash
# Rebuild mods/dzbt12 from sets/dzbt12/cards and stage all presets. THE GAME MUST BE CLOSED: it keeps the mod's
# assets.lpkg.0 open, and a swap while it runs leaves mods/dzbt12 half deleted (2026-10-28). Install afterwards with
# tools/install_presets.ps1 -Staging <printed folder>.
#   bash rebuild_dzbt12.sh VERSION "NOTE"
set -euo pipefail
if tasklist 2>/dev/null | grep -qi vgdd2; then echo "Close the game first."; exit 1; fi
VERSION="$1"; NOTE="$2"
GAME="I:/Dear Days 2 Modded"
TOOLS="$GAME/Modding Stuff/tools/mod_pipeline"
SCRATCH="${SCRATCH:-$TEMP/dd2_rebuild_dzbt12}"
STAGE="$SCRATCH/dzbt12_$VERSION"; PRESETS="$SCRATCH/presets_$VERSION"
rm -rf "$STAGE" "$PRESETS"; mkdir -p "$SCRATCH"
cd "$TOOLS"
python -E -X utf8 ../../sets/dzbt12/_data/build_list.py | tr -d '\r' > "$STAGE.list"
mapfile -t files < "$STAGE.list"
python -E -X utf8 make_mod.py --id dzbt12 --name "DZ-BT12 Chasm of Lost Souls" --set DZ-BT12 --version "$VERSION" \
    --priority 25 --out "$STAGE" --extra-assets "../../sets/dzbt12/pack/assets" --quiet "${files[@]}" | tail -1
# mod.json fields make_mod does not write: carried over from the installed mod, plus a note for this version
python -E -X utf8 - "$STAGE" "$GAME/mods/dzbt12/mod.json" "$VERSION ($(date +%F)): $NOTE" <<'EOF'
import json, sys
from pathlib import Path
stage, old_path, note = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
old = json.loads(old_path.read_text(encoding="utf-8-sig"))
new = json.loads((stage / "mod.json").read_text(encoding="utf-8-sig"))
for k in ("tokens", "decklog_aliases", "name_parts", "pack", "notes"):
    if k in old:
        new[k] = old[k]
n = new.get("notes", [])
new["notes"] = (n + [note]) if isinstance(n, list) else (str(n) + " | " + note)
(stage / "mod.json").write_bytes((json.dumps(new, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n").encode("utf-8"))
EOF
cp -r "$GAME/mods/dzbt12/shared_updates" "$STAGE/" 2>/dev/null || true
backup="$GAME/Modding Stuff/output/backups/dzbt12_before_$VERSION"
rm -rf "$backup"; mkdir -p "$backup"; cp -r "$GAME/mods/dzbt12" "$backup/"
rm -rf "$GAME/mods/dzbt12"; cp -r "$STAGE" "$GAME/mods/dzbt12"
python -E -X utf8 merge_shared.py "$GAME/mods/dzbt12" | tail -1
python -E -X utf8 build_presets.py --out "$PRESETS" | tail -1
echo "STAGED $PRESETS (backup $backup)"
