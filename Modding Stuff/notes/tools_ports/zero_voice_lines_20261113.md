# ZERO voice lines in Dear Days 2 fights (2026-11-13; user: "we need to find a place for all of them: triggers, stride, drive check...")

Where they come from: tools/voices/apply_zero_vomap.py (FIGHT / COM tables: DD2 line number -> ZERO cues, first one the skin has);
ZERO folder Characters/<id name>/Skins/Skin NNN/Voices/<group>/<kind>/<cue> - <text>.ogg. 36 fan fighters are ZERO-voiced
(build_ex_fighters "zero:" rows) and 13 outfits take their Reverse skin's own lines (build_skins.OUTFIT_VOICES).

## Already placed (DD2 line <- ZERO cue)
stand up / vanguard (1, 2 <- fv00000 / fv00001), final turn (3-12, 36, 37, 121, 133 <- em50000 / em00002), thinking (13-16),
my turn (17, 18 <- fv05000 / 1), stand and draw (20-23 <- fv01000), attack vanguard / rear / attack (24-35 <- fv06000 / 6100 / 6200),
ride (38-40 <- fv02000), signature rides (41, 130-132 <- fv02001-3), call (42-45 <- fv03000-3), superior ride / call (46, 47),
skill (48-51, 135 <- fv04000), perfect guard (55, 56 <- sk00000), DRIVE CHECK (60, 61 <- fv07000), damage check (62, 63 <- fv08000 / 1),
TRIGGERS heal / draw / critical / stand (64-69, 73, 74 <- fv09300 / 9400 / 9100 / 9000 / 9200), damage shouts (79-81 <- dm...),
lock / unlock / bind (86, 87, 89), STRIDE GENERATION (96 <- sk10000), limit break / ultimate break / break ride (117-119),
win / lose / greeting (122-129).
## Added 2026-11-13 (data only, in the next build): reactions for lines ZERO has no words for
guard 52-54 <- em09000 / em09001 "Do your best!" (em17001 "I'll do it!"), no guard 57, 58 <- em08000 "This is bad" / em05000
"No way!", intercept 59 <- em25000 "I'm counting on you", front / over trigger 70-72 <- fv07100 "I got it!", power plus 75, 76
<- em00000 "Nice flow" / em17000, critical plus 77, 78 <- em03000 / em17000. build_ex_fighters now rewrites ZERO voices of built
sets on every run so a table change reaches all 36.
## No DD2 line exists for these (need an engine voice event; free DD2 line numbers 136-147, and 97-116 are D-era mechanics)
- skill calls: sk02000 Soul Charge, sk03000 Mega Blast, sk03001 Persona Blast, sk04000 Cross Ride, sk07000 Legion, sk07001
  Seek mate, sk09000 Quintet Wall, sk10001 and sk13000-sk32000 (G era, per character; texts not read yet)
- fv07200 "Second check", fv07300 "3rd check!" (drive check 2 / 3), fv07400
- fv02004-fv02028: ride calls for ONE named unit each (the text names it: Gekitan, Perfect Raizer, ...); DD2 has 3 signature
  ride lines per fighter. fv10000-6 / fv11000-2: more unit lines (Legion calls, attack calls).
- gt1xxxx / gt2xxxx / gt5xxxx: greetings for ONE opponent (the number is the opponent's ZERO id: gt10100 = to Aichi 101);
  tt..... "Calling names" (250 cues): the same idea.
- cd00000 deck running out, cd10000 / cd11000 hand overflow, tl00000 time running out, fe00004 / 5, dm10001 / 2,
  about 55 reaction emotes (em01000-em26001).
Engine idea (10.6.158+): play fight line N for the acting player at our own events (Legion event 483 / 908, soul charge,
cross ride, 2nd / 3rd drive check, quintet wall, facing a given opponent at fight start, riding a given card). Needs: how the
game plays a fight line (fan fight voice hook 0x14016c4b0 is the entry we already wrap). Not started.
## 2026-11-14: engine 10.6.160 places 136 Legion (sk07000), 138 Soul Charge (sk02000), 139 / 140 2nd / 3rd drive check (fv07200 /
fv07300); 137 kept for Seek Mate (sk07001, not fired yet). Details: fighter_skins_20261113.md "Engine 10.6.160". Still open: Mega /
Persona Blast, Cross Ride, Quintet Wall, unit ride calls, opponent greetings.
## 2026-11-14: every line filled (user: "all the zero and ex to have all voice lines we can find even if we need to make some")
- apply_zero_vomap.fill(out, zero_folder): writes only missing / silent lines (peak < 200): first the ZERO twin's cue (skin 001),
  then FALLBACK = a fitting line of the same fighter (15/16 thinking, 72 over <- front trigger, EX 73/74 stand trigger <- EX "Stand!",
  EX 75-78 power / critical plus <- EX "Lucky!", orders / equip / D-era 82-119 + 120 + 136 Legion <- skill line 48, 139/140 <- drive
  check). build() runs it for ZERO sets (not outfits: own_only keeps the fighter's lines). 137 <- sk07001 Seek Mate added.
- build_ex_fighters.fill_ex_voices() runs it on every EX voice folder before make_custom_fighter (twins found by ZERO folder name,
  Gouki = Other unnamed/109). Applied 2026-11-14 to the source folders (backup output/backups/voices_before_fill_20261114):
  20 EX fighters with a ZERO twin 140/147 fight + 19/20 menu lines, 11 EX-only 138/147, ZERO sets 106 -> 139 (next build).
  misaki_tokura's folder is shared with Misaki 57 (mods/fighters): she gets the ZERO fills on that mod's next build.
- Still empty: 19 turn end on ZERO sets (no cue), Soul Charge 138 on EX-only, 141-147 (kept for signature lines).
- No source anywhere: Minami Kawanami 93 (no EX or ZERO voice), Reverse Takuto 115 (none; ZERO unnamed 105/115/118 are others),
  Shin Nitta 92 (EX 11 lines, ZERO 208 is the shop keeper: home lines only) -> 22 lines. rv_koutei 113 has no voice_dir (hidden,
  Kenji's outfit voice covers it in game). NOT built / installed yet.
## Signature card lines (plan, not built)
- ZERO fv02001-fv020NN = ride lines naming ONE unit (Aichi: 22, Blaster Blade, Alfred, ... text in Voice lines.csv).
- Retail 41 / 130-132: not found how the game picks them (fight_say has 6 direct callers, data-driven voice lists, StandUpUI /
  PremiumRide side tracks). Plan without it: the engine voice hook already sees every fan fighter line; when the game asks a ride line
  (38-41 / 130-132) and the side's VC card is on that fighter's list, play our line instead (skins.tsv rows "c <fighter> <outfit>
  <card id> <line>"). Lines 141-147 free, keys allow up to 199 per fighter (check group rows, max 1024 per group).
- Data side: match the cue text's unit name against the card DB (installed sets) -> card id; skip units with no card.
## 2026-11-14 build speed (user: "we need a way to speed up these builds")
- Installed run took 32 min (quick_install 7). Measured: fighter art 1.3 s + voices 1 s + lip sync 0.2 s per fighter (not the cost);
  ZERO voice conversion 16.8 s per fighter (one ffmpeg per line, redone every run) = ~10 min.
- apply_zero_vomap.convert caches converted wavs in output/cache/zero_wav (key = source path / size / mtime): cached rerun 2.7 s,
  output byte-identical (151/151 checked on Valeos).
- quick_install stages presets on the game folder's drive and renames them into modloader/presets (was a ~160 s cross-drive copy).
  Not yet exercised by a real install.
