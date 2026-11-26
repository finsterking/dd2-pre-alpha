#!/usr/bin/env bash
# Finish the BT11 booster pack (2026-10-29) once the game is closed: pack textures into mods/vintage_bt11, the rate
# file into the mounted shared package, both engines (g_extra_shop {61, "BT11", 200, 9}) + their pins, then all
# presets. Install afterwards with tools/install_presets.ps1 -Staging "$PRESETS" (the progress window follows it).
set -euo pipefail
if tasklist 2>/dev/null | grep -qi vgdd2; then echo "Close the game first."; exit 1; fi
GAME="I:/Dear Days 2 Modded"
SCRATCH="C:/Users/finst/AppData/Local/Temp/claude/I--Dear-Days-2-Modded/c7217c8d-a432-48fc-985c-57edc176cd60/scratchpad"
ENG="$SCRATCH/engine_bt11"; PRESETS="$SCRATCH/presets_bt11pack"; P="$GAME/Modding Stuff/sets/bt11/pack"
cd "$GAME/Modding Stuff/sets/bt11/_data"
# hand encodings (TD10 Revengers + Mordred Phantom, TD11 Infinite Zero Dragon, BT11 Break Rides Ramiel / Dauntless
# Drive / Trans-core / Spinodriver): rebuild both vintage mods; their rebuilt asset packages need the shop art again
python -E -X utf8 build_mods.py 0.1.3
cd "$GAME/Modding Stuff/tools/mod_pipeline"
python -E -X utf8 replace_pack_art.py --mod vintage_td10_td11 --deck TD10 "$P/td10_deck.png" --deck TD11 "$P/td11_deck.png"
python -E -X utf8 replace_pack_art.py --mod vintage_bt11 --code BT11 --logo "$P/bt11_logo.png" --art "$P/bt11_pack.png" --rates-from BT09
python -E -X utf8 make_shared_assets.py
cp "$ENG/core/dinput8.dll" "$GAME/mods/shared/native/dinput8_test.dll"
cp "$ENG/fighters/dinput8.dll" "$GAME/mods/fighters/native/dinput8_test.dll"
c=$(sha256sum "$GAME/mods/shared/native/dinput8_test.dll" | cut -d' ' -f1)
f=$(sha256sum "$GAME/mods/fighters/native/dinput8_test.dll" | cut -d' ' -f1)
printf '#pragma once\n#include <string_view>\n// Generated from the staged, approved engine variants. Card rules are v10.6.16 (donor DZ-BT10.1.6) + shop rows\n// DZ-BT12 (60) / BT11 (61) + number 141 + English name parts + fight token table (2026-10-29): both built from\n// mods/shared/native/donor_bt10_111 with /Brepro (core with DD2_DISABLE_FIGHTERS).\nconstexpr std::string_view kDonorBT1011CoreEngineSha = "%s";\nconstexpr std::string_view kDonorBT1011FightersEngineSha = "%s";\n' "$c" "$f" > "$GAME/modloader/native/donor_bt10_111_engines.h"
echo "engines ${c:0:16} ${f:0:16}"
rm -rf "$PRESETS"
python -E -X utf8 build_presets.py --out "$PRESETS" | tail -1
echo "STAGED $PRESETS"
