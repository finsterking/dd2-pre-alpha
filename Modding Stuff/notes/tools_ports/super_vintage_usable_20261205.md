# Super mod: what we can use for vintage + G (2026-12-05)

User asked: "look over the super mod for anything usable to us for vintage". The user's OK covers everything in it.
Source: `F:\DD2 Super Mod Data` (FIX56 pull of 12-04), checked against our sets / engine/src / notes as of 12-05 evening.
All static reading: nothing ran in game or in vgsim. **inferred** = worked out, not seen.
"DLL fn" = a function in `F:\DD2 Super Mod Data\engine_dll\decompiled\all_functions.c` (FIX56 names). A DLL fn taken from a
"README only" row of `engine_dll/ext_numbers.tsv` is a **candidate** (it touches that number), not proven to be the whole implementation.

## Top 10

| # | what | where (theirs) | ours today | effort |
|---|---|---|---|---|
| 1 | **Dragfall, Luard** G-BT14/008 #0 (+S03, PR/0735): Ritual X alternative Stride cost (CB4 reduced by 1 per grade 1 in drop + drop -> deck) | row super `17527#0`; FIX28-1 keyword 22 empty-param gate (techniques.md **A1**: vtable slot exe+0x8026D0 -> `W2P9_sub_17bc80`); FIX28-2 `op 1283` CB reduction (DLL fn candidate `FUN_2261edf50`); alternative cost = their `936` (W2P10 "costs936", see #6) | #0 text only. Three missing parts: kw 22 gate (only this row still has an empty-param 22 header: Dragabyss 007 #2 was moved to header 17, card-fixer note 12-01), 1283, and a two-part P2 alt cost | medium-big |
| 2 | **Ideal Ego Messiah** G-EB03/009 #0 (+S05, G-EB03/070 #0): cost "put a hand card on RC as locked", then draw + VC +5000 | their `cost 990` (DLL fn candidates `FUN_225fb83f0`, `FUN_226045470`, `FUN_226158f70`, `FUN_22615cd50`, `FUN_2261b5be0`, `FUN_2261fa6c0`); FIX38-7 (placing locked onto an OCCUPIED RC sends the old unit to drop); FIX55-3 (their own bug: cost paid, effect lost) | #0 text only (parked, cost 990). card-fixer plan: action 241 + select mode 25, and the lock cost resets the card (version +1). Read FIX38-7 + FIX55-3 first: both are traps they already hit | medium |
| 3 | **132 of our imported G/PR cards changed in Super after we imported them** (review list) | `00_comparison/whats_new_since_20261113.tsv` + `_20261203.tsv`, status rows_changed, joined with our `from: super:<id>` rows. Most: G-BT14 (21+9), G-CB06 (21), G-EB03 (12+7), G-CB07 (11), G-EB02 (9), pr06 (9+2), G-FC01 (8). Includes Ideal Ego Messiah, Dragfall, Rinne, Sigma, Dokukakuji, Pulsar | **inferred** that our imports (11-26 .. 11-30) came from the 11-13 pool. Some changes are fixes we already made ourselves (Pulsar 048). Diff our row vs their current row per card; never re-import over a hand-edited row. Code list at the bottom | medium (review) |
| 4 | **op 65 delayed snapshot** (zone 134/135): exe 0x1400B14A7 snapshots only retail ids 16200/16600 | techniques.md **B1** | NOT ported (commander: "after proof"). Hits vintage: FIX33-1 Wily Revenger, Mana BT15/023 / EB11/021 (called G1- Revenger must go to deck bottom at end of turn); our BT13_020 "chosen unit comes up empty" note | medium |
| 5 | **Mouse click in the simultaneous-AUTO order popup** ignores the picked order (retail PC bug; FIX11-1) | install code at all_functions.c ~221672: exe 0x1401A7B85 (+0xD jmp -> stub -> `W2P9_sub_8280`), helpers 0x14015C0D0 / 0x14015C0B0 / 0x140194A90 / 0x1400C00E0. Same block fixes "granted text clamp" 0x14019F3CB and "granted card art" 0x1401A1844 | nothing in engine/src. Every mouse player, vintage + G | small-medium |
| 6 | **Their alt-cost / count / prohibition package W2P10** (numbers 812-939: `costs936`, `counted938`, `prohibitions934/935`, `attack939`, `Success929`) | `features/premium_vintage_rules/W2P10.md`; DLL fns `W2P10_success929_state812_timing763_replacement930` (0x2260a8c10, hooks 0x1400B1090 / 0x1400C10C0 / 0x140113220 / 0x140119780 ...), `hk_p10_keyword_apply`, `W2P10_sub_*` | parked on these: 936 (G-BT12/066 #0, G-BT13/066 #1, G-BT14/008 #0 + S03, G-EB02/020 #1 + S11), 938 (G-BT12/014 #0 + S10, G-FC04/003 #1), 935 (G-TD15/008 #0). Our 936 blocker (g-gaps 11-29): P2 takes ONE cost entry, these are two-part costs. See how W2P10 holds a multi-part alternative cost before changing P2 | medium-big |
| 7 | **Parked rows with a Super fix that explains the mechanic** | `1053` = `P12R_O_HEALGG`: hooks SearchCondition::MatchTerm 0x14011CB70 + p9_filter_entry 0x1400B1E20 while a G guardian cost is checked (FIX42-1) -> G-CB07/015 #0 + S11 Sandy. `1306` = `P12PR_FACEUP_FD` (turn a face-down damage / locked / deleted card face up, FIX44-7) -> G-EB03/024 #2, /055 #0, G-BT13/047 #2. `1328` Drachma: retire + bind all opponent units up front, Dominate queue gets priority at 0x1400D4E6A (FIX41-3) -> G-BT13/001 #1, G-BT14/SR02. `982` dominated guardian: hook Card::CanMoveTo 0x140118A50 (FIX41-4) -> G-BT11/018 #1. `435` ShamanExt E5 -> G-CHB02/037 #0. `688` extra battle phase W2M16 -> G-FC04/018 #1 (688 CLASHES with our dzbt12_e5.c number) | all in `notes/sets/g_parked_abilities.json` | medium each |
| 8 | **Ultima G-BT14/002 #1 (+SR01) does not need op 1040** | FIX45-5: they REPLACED op 1040 with native select mode 5 ordering over zone 63 (EXF 2) + op 39, so the player orders the 2 remaining top cards | parked as "998 + 1040": only 998 (DLL fn candidate `FUN_226192470`) is left | small-medium |
| 9 | **Lock ring VFX left behind** when a locked card leaves (FIX52-1, CardView::ClearLock exe 0x14033FC50) | features_vs_ours.md | "none known" in ours. Lock = Link Joker (vintage BT08+) and G Messiah | small |
| 10 | **G rulings for cards we still build by hand**: Gyze G-BT14/001 (parked #1/#2): FIX12-3 [Power] replacement on all 6 trigger types, FIX12-4 Neon Gyze face-up G flag after ride, FIX13-2 Gyze CONT must not block GC calls. Metallia Messiah G-TD15/008: FIX23-3 native FightActUnlock raises an unlock event (also what G-TD15/003 #1 "unlocked this turn", their cond 891, needs). Rinne G-BT14/010: FIX36-4 2nd Dominate attack (exe 0x14014FB24 zeroes FightMgr[0x2D40]) | `changelog/fixes.tsv` | rows parked or untested | small each (test / read) |

## Also usable (lower value)

- **Clan 27 / nation 19 emblem overrun** (techniques.md C3: main-menu deck panel 0x140382FDF, CPU Fight clan emblem
  0x14027E870). collabnat.c covers the nation flag/emblem helpers (0x14027D720 / 0x14027E5E0), not these two clan reads.
  Touken (clan 27) decks. Commander has it queued "after proof". Small-medium.
- **CONT array limit 184** (FIX47-6, FightActAbilityUpdateContAbility 0x1400C10C0): our G boards add hidden kind-0 rows and
  grants; not checked whether a long G fight passes 184. Small check.
- **Deck lists**: 2,062 Super lists use only BT/EB/TD/G/PR/MB codes; 1,548 build in our pool by exact code. 355 are real
  2013-14 tournament tops (`vr`, `vr-en`, `vr-vgtrio`, `vr-vangasai`, `vr-vfac`), all buildable; 1,012 G lists in `prem-cov`
  (585 buildable). Files: `cpu_ai/deck_pool/Vintage/*.txt`. Already in ours as `tools/vgsim/data/super_decks.json` (3,752
  lists, 11-23, needs `vgsim.super_decks build`). Use: vgsim opponents now, CPU decks later (CPU AI is on hold).
- **Reprint codes (no new cards):** MBT01 (63), MBD1 (14), MBD3 (10), MB (31), TD15 (17, = BT16 Brawlers), FC01 (12),
  G-FTD01 (18, JP printing of our G-SD02), G-DG01 (16), most missing PR / BT1x-PR / G-xx-PR codes and the G "SGR" / "Re:" /
  "SP" printings. Matched by English name to a card in our pool (text not compared; FC01/005 Pretty Celeb, Charlotte is a NEW
  name, ready). As reprint specs (`sets/*/_data/reprints.py`) they make more lists build by code (MBD3 codes block 35 lists,
  TD15 about 20) and bring their 512 px faces. Small per set.
- **Code-format trap:** Super writes Duo B/W as `G-CB05/034 B`, we write `G-CB05/034B`. Most of the "29 lacked" in G-CB05 /
  "18" in G-CB03 are this or SP/Re: printings. Not new cards.
- **New-name cards (99):** mostly vanilla collab / celebrity promos (Role of ..., Garo, Keroro, Kumamon, Aisai-chan,
  Pleasure Stride ...). With rows: Guardian Shield PR/0860-0863 (ready), PR/0190 Giga Road (ready), PR/0512-0514 (need cond
  802 / 699), PR/0521 Metapulsar, Altered Dragon (912 + 936), Duo Absolute Sister, Meer PR/0400 = G-CB05/Re:01 (cond 733;
  blocks 34 Super lists).
- **Vintage Legion checks:** FIX33-2 (2nd G3 ride over a Legion pair; Heart [ACT](VC) while Stridden; Delete on a Legion
  vanguard), FIX18-4 Seek Mate with 0 mates: test vs legion.c.
- **FIX51.3 target recovery** (techniques.md B3, exe 0x1400B1090): already on card-fixer's "scan our rows" list.
- **Same-name vintage rulings** (section C of `00_comparison/vintage_fixes_to_check.md`): CEO Yggdrasil / Norn EB12, Infinite
  Zero / Palladium lock duration, Chaos Breaker / Spark Arrow, Idvarious BT11/001-002, Jewel Knight circle replacement ...
  each a "check our row", no known bug.
- **CPU AI** (`cpu_ai/lua_explained/port_to_ours.md`): ride-keep, take-or-guard by damage budget, gdTrim. On hold (user).
  Their switchable rules flipped 0 of 24,000 vintage games on top of our CPUs (11-15 test): port single decisions only.

## Already done / nothing to take

- FIX44-1 Legion heart pick: ported (gunits.c, 0x14015BC90), on I: 12-04.
- FIX52-3 Koralia PR/0343: in 1.8.43-T.
- 12-03 G-row bugs: Pulsar G-BT14/048 #1 on event 107 and Sigma G-BT12/007 #1 / Dokukakuji G-BT12/077 #1 on cond 1077
  (read in our specs); Dragabyss G-BT14/007 #2 header 17 (card-fixer note 12-01, spec not re-read).
- Kundalini G-FC03/047: our rows are their rows (super 31141); their changelog has no Kundalini fix.
- G-BT05/004 #2 Globe Magus alt trigger: their event 499 sub-event is not in their DLL number table either.
- Faces for cards we have: theirs are 512 px game textures; ours came from HD scans (11-27).
- FIX29, FIX41-5, FIX55-4, FIX56-4/5: not applicable (vintage_fixes_to_check.md).

## Not checked

- Super's current rows for #1-#3 (needs `tools/vgsim/cache/carddb_super.pkl`, 406 MB; skipped for RAM). Dump them with the
  modtool `super:<id>#<n>` source when someone picks a card up.
- Numbers missing from their DLL table and from W2P10 (905, 912, 914, 808, 802 ...): not traced.

## #3 code list (132 imported cards whose Super rows changed since 11-13)

G-BT01/025 /030 /035; G-BT02/023; G-BT03/002 /026 /032 /039; G-BT04/010 /032 /035 /082; G-BT05/001 /017; G-BT06/103;
G-BT07/022 /050; G-BT08/006 /016; G-BT09/029; G-BT11/006 /008 /014; G-BT12/003 /007 /077; G-BT13/009 /016 /047 /087 /105 /106;
G-BT14/003 /008 /010 /011 /013 /014 /020 /025 /048 /049 /060 /077 /081 /098; G-CB01/013; G-CB03/023; G-CB04/007; G-CB05/014;
G-CB06/001 /002 /005 /007 /008 /009 /011 /013 /014 /016 /017 /025 /026 /027 /029 /035 /038 /039; G-CB07/002 /013 /014 /016 /019
/035 /045B /045W /046; G-CHB02/012 /016; G-EB02/001 /006 /007 /015 /050 /058 /070; G-EB03/001 /007 /009 /010 /017 /020 /024 /037
/038 /039 /041; G-FC01/004 /008 /027 /032 /033 /039 /041 /046 /047; G-FC03/018 /030 /042; G-LD01/001; G-LD03/010; G-TCB02/026;
G-TD04/001; G-TD05/001 /010; G-TD09/002; G-TD14/011; G-TD15/003 /005 /013; G-THD01/022; MB/028 /069 /074 /079 /083;
PR/0302 /0354 /0576 /0583 /0685 /0691.
