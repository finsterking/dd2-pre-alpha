# G-BT13 Ultimate Stride (究極超越): vintage_g_bt13 0.1.1 (c3-builder-a-2, 2026-11-28)

vgsim TEST build in output/test_mods/vintage_g_bt13; handed to adopt-13-b for 1.8.29-T. Not installed by me, nothing committed.

## Release report
- Ids: mains 25801-25910, SP 25921-25932, Re: 25941-25945 (127 cards: 110 + 12 SP + 5 Re:). Folder sets/g_bt13_ultimate_stride.
- Audit: 305 rows, 229 ok / 76 INEXACT (sets/g_bt13_ultimate_stride/_data/audit_verdicts.json, drafted, not hand-reviewed).
- Fights: 18 decks, 5,400 fights, 0 crashes. Coverage 302 / 305 (3 rows filter 0). Negatives 10 checks, 0 failed.
  AUTO / ACT never completed: 15.
- name_parts 0 (after two test not-list lines: Stark / Prospective Starkie, Diablo / Diablocannon; and KNOWN "ADDON G-CHB02/052").
- Text gate: 0 unparked, 72 parked here (74 keys incl. 001 / 002 #0 "rough"). Header keyword > 34: 0.
- vgsim keyword gate: OPEN for keywords 50-99 / 146-255 (G test engine (gc1_kw_active)).
- Rows waiting on g-engine-2: the 74 parks in notes/sets/g_parked_abilities.json (list with reasons:
  output/c3_builder_a/g_bt13_parked_20261128.txt). Super-only actions 1328 / 1329 / 1334 / 1336 / 1337 / 1306 / 1058 / 1059 /
  936 / 938 / 964, conds 1338 / 1340 / 1341 / 1344 / 369 / 892 / 1061 / 762, EV499 G-sentinel filters (0x780002xx), filter 9
  0x28000002, 905 counts (-7 / -10), cond 808 / 802 sub-conditions, name part 773 Blademaster.

## What is special here
- Ultimate Stride (001 / 002 #0): DZ-BT06/005#0 with cost zone 0x4002E + cost 0x10003 (discard 1 with the vanguard's name; the
  cost amount lives in costs[0].cost = amount << 16 | type, there is no `amount` field) and step-0 cond kind 7 / 0x470002 / 3 / cmp 1
  (GU_ULTIMATE). Probe output/c3_builder_a/scripts/bt13_ultimate_probe.py: 2 face-up -> no stride move, 3 -> stride, the same-name
  card is discarded: OK. Never strode in the 5,400 fights. INEXACT + parked: "when it returns to the G zone, remove your G zone"
  has no row (event 1955 + a G zone removal effect; no proven select shape).
- 001 / 002 have no clan: clan 0 + nation (as the author's DZ cards), folder cards/zeroth_dragon (make_specs patched). Text "U{i:30}"
  from DingDongDB fixed to "Ultimate {i:30}" in the two specs (make_specs keeps existing specs; --force would bring the U back).
- ZR rarity = 5 (make_specs RARITY).
- Errata cards 015 / 017-020 / 023 / 027 (Heal triggers): printed text + shield 10000 (make_specs OLD_TEXT from DDB minus its
  "Updated" line); faces = Hd Cardfight logos\Updated Removed Erratas (the official / Fixed scans carry the UPDATED stamp). Their
  #0 = event 1963 (discarded for a G guardian's call cost), no name filter: fires ~1,500 times per card in fights.
- 016 / S10 #0: "Liberator" or "Garmore" would be ANDed by the exe: Liberator only (INEXACT).
- G guardians 029 / 045 / 047 / 052: booster layout, #0 is the G Guardian row (no Stride row): checked.
- Pack art: pack/gbt13_logo.png + gbt13_pack.png (bug-desk-3), pack_step.py names fixed to gbt13.
