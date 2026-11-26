#!/usr/bin/env bash
# Installs donor DZ-BT10.1.6 engine v10.6.16 into the project game copy (never the Steam game):
# core engine (our build of mods/shared/native/donor_bt10_111 with DD2_DISABLE_FIGHTERS, 4ba562c2...), fighters engine
# (the donor's own DLL, 32db4c17...), the loader's engine pins, then rebuilds and installs the loader.
# Backup of the previous state: Modding Stuff/output/backups/before_donor_1_1_6_20261028_115810
set -euo pipefail
GAME="I:/Dear Days 2 Modded"
STAGE="C:/Users/finst/AppData/Local/Temp/claude/I--Dear-Days-2-Modded/c7217c8d-a432-48fc-985c-57edc176cd60/scratchpad/engine_10616"
DONOR="C:/Users/finst/Downloads/VGDD2-Fan-Mod-DZ-BT10.1.6/VGDD2-Fan-Mod-DZ-BT10.1.6/data/engine/dinput8.dll"
if tasklist 2>/dev/null | grep -qi vgdd2; then echo "Close the game first."; exit 1; fi
cd "$GAME"
cp "$STAGE/core_a.dll" mods/shared/native/dinput8_test.dll
cp "$DONOR" mods/fighters/native/dinput8_test.dll
c=$(sha256sum mods/shared/native/dinput8_test.dll | cut -d' ' -f1)
f=$(sha256sum mods/fighters/native/dinput8_test.dll | cut -d' ' -f1)
[ "$c" = 4ba562c2ad224bfb1cc3bff6d6c51c8447fd1cf3d067eb12ff77e0f5eaf3c63a ] || { echo "core engine hash differs"; exit 1; }
[ "$f" = 32db4c178736a671172dfd1e9ecb0e13133ca0bffe61f35b24a27b59b5e91965 ] || { echo "fighters engine hash differs"; exit 1; }
printf '#pragma once\n#include <string_view>\n// Generated from the staged, approved engine variants. Card rules are v10.6.16 (donor DZ-BT10.1.6, 2026-10-28):\n// core = mods/shared/native/donor_bt10_111 built with DD2_DISABLE_FIGHTERS /Brepro, fighters = the donor'"'"'s own DLL.\nconstexpr std::string_view kDonorBT1011CoreEngineSha = "%s";\nconstexpr std::string_view kDonorBT1011FightersEngineSha = "%s";\n' "$c" "$f" > modloader/native/donor_bt10_111_engines.h
OUT="$STAGE/loader"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "modloader/native/build_standalone.ps1" -OutputDirectory "$(cygpath -w "$OUT" 2>/dev/null || echo "$OUT")"
cp "$OUT/dinput8_standalone.dll" dinput8.dll
echo "installed: loader $(sha256sum dinput8.dll | cut -c1-16), core ${c:0:16}, fighters ${f:0:16}"
