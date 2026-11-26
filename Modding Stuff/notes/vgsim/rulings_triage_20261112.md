# Official Q&A (rulings) triage, 2026-11-12

Tool: `python -E -X utf8 -m vgsim.rulings fetch|report [SET..]` (from Modding Stuff/tools). Data: references/rulings_jp/<set>.json.
`report` now dedupes, prints every Q&A a test does not name, and counts `references/rulings_jp/reviewed.txt` entries (Q read, nothing a test can observe) separately.
A ruling test names its Q number in the docstring: `vgsim/tests/test_rulings_<set>.py`.

## Fetch state (after the name-search fallback; rows = Q&A rows, many repeat across cards)
BT10 36, BT11 89, BT12 60, BT13 84, BT14 61, BT15 84, BT16 176, BT17 91, EB06 22, EB07 23, EB08 20, EB09 25, EB11 26, EB12 15, FC02 32, TD10 4, TD11 9, TD12 6, TD13 3, TD14 0, TD16 7, TD17 3. `report` = 495 to read (BT13 included).
The English sets merge several JP sets (BT16 here = parts of several JP boosters), so the same number is another card on the JP site: fetch looks the card up by its Japanese name (list?keyword=).
EB10 fetched after the regex fix (codes like EB10/001B): 70 cards, 84 Q&A rows. Not read yet.

## BT13: done to the depth below (tests/test_rulings_bt13.py, 14 tests; suite 535+ OK, 1 expected failure)
Covered: Q472 Q503 (damage check is not a drive check, 003/036/041/061/088, with a drive-check control), Q485 (corrected 2024-09-05),
Q471, Q504 Q505, Q506 Q507 (all 28 g2 attackers / g1 boosters of the BT10 / BT12 / BT13 "LB4 unit" trios, = Q306 Q431), Q494 (018 power only; Q493's critical is NOT asserted),
Q496, Q516 Q476 (007 only; Q512 = 081 Palladium is NOT tested), Q520 (vgsim test; the engine event 900 fires once per bound card in oppbind.c, source read not run), Q474 Q521.
Reviewed, no test possible: Q469 Q475 Q508 Q511 Q519.
**ROW FIX FOUND, NOT REBUILT: BT13/010 Kabukicongo (Q485).** Fewer than 3 bound -> the cards must stay bound (nothing after the condition resolves). The row scheduled the
return (step 2 action 65) unconditionally; interp skips only the failed step, so vgsim gave them back (the game's exe is assumed the same, not proven). Fixed in
sets/bt13/_data/hand_encodings.py (step 2 repeats the count>=3 condition); needs `cd sets/bt13/_data && python -E -X utf8 quick_fix.py` + quick_install + build-db,
then delete the `@expectedFailure` on test_q485 (it reports an unexpected success). Testers use the AUTHOR's BT13/010 unless it is on the add-on REPLACE list
(tools/addon/make_tester_addon.py): the author's own row was NOT checked.
Bug-class scan (conditional step followed by an unconditional schedule step, action 65), all vintage rows: 10 hits, only BT13/010 has the condition on a MIDDLE step; the other nine gate
from step 0 (a failed step 0 cancels the whole ability), so they are fine.
Still "to read" in BT13 (not tested): Q465 Q466 Q467 Q468 Q470 Q473 Q477-Q479 Q486-Q492 Q495 Q497-Q502 Q509 Q510 Q512 Q513 Q515 Q517 Q518 Q526.
Likely real failures first: Q468 Q486 Q489 Q491 Q495 (BT12 Q420 Q422): vgsim's lock() calls reset() on the same uid, so a scheduled "retire at end of turn" may still find the unit after unlock.

## Other sets: listed (qa.py dedupe), NOT yet turned into tests
BT10 and BT12 were read once: row-specific candidates are BT12 Q416-Q418 (002 repeat-call order), Q419 (003/004 power even without a retire),
Q433/Q434 (052/054 two Gold Paladins placed together both rise), Q435/Q436 (soul charge all or nothing), Q429 (029 Dungarie 11000), Q427/Q428 (021),
BT10 Q303/Q304 (030 the extra SC counts when Artemis arrives by the first SC), Q300-Q302 (019), Q396 (007/038 critical after damage).
Same ruling in three sets: Q299 / Q426 / Q487 ("the battle where the ability is used: the opponent still drive checks").
BT11, BT14, BT15, EB06-EB12, FC02, TD10-TD17: not read yet.

## Rules of thumb used
- vgsim models the exe: a failing ruling test = (a) row wrong -> fix hand_encodings, (b) interp differs from the exe -> fix interp + oracle, (c) the exe cannot do it -> note, do not bend interp.
- A comment naming a Q in a test counts as covered (report greps tests/*.py): keep Q numbers in real tests' docstrings only.


## BT16 (tests/test_rulings_bt16.py, 13 tests; suite 548 OK, 2 expected failures)
126 unique Q&A; many are the standard-era card of the same name (DZ-BT12/002 = BT16/005, "D-Legion" Q12780-Q12819: only the multi-battle ones apply to our Legion card).
Covered: Q857 Q880 (delete twice), Q746 Q747 Q864 (Legion mate counts as a unit, 012), Q868 (001 critical), Q765 Q876 (called copy of 015/021 does not call again),
Q841 Q851 (LB4 enablers: all 8 BT16/BT17 ones, LB5 stays off), Q776 Q769 (Legion mate in the boosted column: 100, 031),
Q816 Q12784 Q12785 Q814 Q818 Q12782 (005 battles all front row: no vanguard-only choice, attacked units cannot intercept, normal drive checks, hit stays decided).
**FOUND, FIXED AND INSTALLED 2026-11-12 (engine 10.6.139 core e8d932ca / fighters 9e38883f, vintage_bt13 0.1.22, vintage_bt16 0.1.18; selftest fighters 0 failed, core's only failure = the known 'fan characters' one; suite 548 OK, 0 expected failures; not seen in game):**
1. **Engine delete.c (Q857 / Q880):** deleting an already deleted vanguard did nothing in the rules, but the DLL fired event 909 every time (Progue BT16/120 +2000 twice, Oksizz ACT used twice).
   Fixed in mods/shared/native/donor_bt10_111/delete.c (skip when delete_is_deleted, + self-test check) and in vgsim's bt16_mirror.py. Needs engine 10.6.139 (build_engines.ps1 + install_engines + quick_install; add-on engine too).
2. **BT16/100 Brawler, Igo (Q776):** was marked APPROX ("boosts X"); the boosted card is the Legion leader, so a Knuckle Dragon MATE never triggered it. Row re-encoded in sets/bt16/_data/hand_encodings.py
   with the BT16/031 shape (kind 7 zone 0x1000a, name in this unit's column). Needs `quick_fix.py` for bt16 (+ patch_mod_faces for L03) + install; test_q776 is @expectedFailure until then.
3. BT13/010 Kabukicongo (Q485): see above, same rebuild round (vintage_bt13).
Rebuild list for one round: vintage_bt13, vintage_bt16, engine 10.6.139, add-on (REPLACE for BT13/010 if the author's row has the same shape; BT16 is ours).
Still to read in BT16 (107): Q753 Q754 (007 twin / damage check), Q759 (023), Q778 (Gildas), Q812-Q817 + Q850 (006 four chosen, Helena three hits), Q820 (010 055 144), Q842 Q844 Q852 Q853 (LB timing),
Q843 (071 count), Q855-Q863 (delete details: power mods kept, twin drive kept, LB lost on ride), Q874 (013 resolution time), Q7038-Q7044 (002), Q7116 Q7117 (004), Q9724-Q9728, D-Legion rules Q12786-Q12821 (standard card, mostly n/a).

## Rebuild round 2026-11-12: done
Installed: engine 10.6.139 (delete.c Q857/Q880), vintage_bt13 0.1.22 (Kabukicongo), vintage_bt16 0.1.18 (Igo, L03 face re-patched). Both row-fix tests turned into passes (expectedFailure lines removed).
**Add-on: NOT rebuilt.** The author's BT13/010 row has the SAME bug (identical recipe, step 2 schedule without the count condition), so ("BT13/010","ours","bt13") is now in REPLACE (tools/addon/make_tester_addon.py).
The add-on engine (vt17) also needs the delete.c change: make_addon_engine.py copies delete.c, so the next `make_addon_engine.py` + `make_tester_addon.py references/donor_dzlbt02_2_0` build (1.6.6, folder must not exist) picks both up. Not run (432 MB, version bump = your call).


## BT15 / BT14 / BT11 first pass (2026-11-12; tests/test_rulings_bt15.py 9, test_rulings_bt14.py 3, test_rulings_bt11.py 2; suite 563 OK, 3 expected failures)
Clean (row + vgsim agree with the ruling): Q634 (027 shield fixed at resolution), Q614 Q615 (005 one CB for five locks, five-or-more at resolution), Q626 (014 cost order),
Q619 Q620 (trigger unit put into the damage zone does nothing; 6 damage loses), Q632 first half (023 returns to the deck bottom), Q581 (008 locked circle is not an open RC),
Q593 Q594 (037 / 090 move to any open circle, not a locked one), Q576 Q577 (BT14/006 granted AUTO fires per qualifying drive check), Q329 Q341 (BT11 004 / 016 bonus without a target).
**OPEN, three @expectedFailure tests, none fixed (need an in-game or exe check first; do not bend interp):**
1. Q608 / Q651-Q652 / BT12 Q433-Q434 (003, 078, 052, 054): units called at the same time should each see the others. vgsim fires the placed event card by card (mirrors the exe's FightActCall), so the last Geraint
   ends at 9000, not 21000. If the exe does the same, testers see it too; check by calling five Liberators with Monarch Sanctuary Alfred (BT15/003).
2. Q632 (023; same class Q588 / Q589 BT14 014 / 015 / 036, BT13 Q468 Q486 Q489 Q490): a "called unit" that left the field before the delayed row runs is another card. vgsim target 0x6B (inferred) ignores the zone change.
   Retail DZ-SS02/001 ("at the end of that turn put it into the soul") uses the same target, so the exe has an answer: read it with the oracle / disassembly, then fix interp or write it down.
3. Q638 / Q635 (031): the circle the opponent chooses may hold a locked card in vgsim (and probably in the DLL's select shape); the ruling forbids it.
Still unread / untested: BT11 (Q323 Q324-Q328 extra drive checks, Q333 Q334, Q338 Q339 Q347 cost-resolution order, Q355, Q356-Q358, Q600), BT14 (Q568-570, Q578-579, Q582, Q597-598), BT15 (Q602, Q629-631, Q640-646 redirect attacks of 032),
BT16 rest (see above), BT17, EB06-EB12, FC02, TD10-TD17, BT10 / BT12 rest.


## The three open items, checked against the exe (2026-11-12; vgre = authors_repo/VGDD2-Fan-Mod/re/vgre.py --exe "I:/Dear Days 2 Modded/VGDD2.exe"); all three fixed in vgsim, suite 564 OK, 0 expected failures
1. **Simultaneous calls (Q608 / Q651-Q652 / BT12 Q433-Q434): the exe follows the ruling.** FightActCall's last state sub_14032faf0 calls sub_1403152e0 ONCE; it loops over the act's whole card list (stride 0xb98) and fires the RC-placed
   events sub_140315350 per card, after every card is placed (fire_event 0x140313080 -> event_core_walk walks the field at that moment). vgsim fired them card by card. Fixed: Game.call_batch + interp action 4 / 29 wrap
   (engine.py `_call` split into `_call_events`). So the DLL / game is right and testers see 21000; no engine change.
2. **Called unit that left the field (Q632, Q588 / Q589, Q489 / Q491 / Q495, Q490, ...): the exe follows the ruling.** target_collect case 107 (0x1400b2e39) reads the act's history snapshots and keeps one only while the live card's
   version +0x60 equals the snapshot's (0x14011a090); the card reset 0x1401178c0 (zone change, lock, unlock) bumps it. vgsim target 0x6B ignored it; now `Inst.version` / `called_ver` (interp 0x6B marked "exe").
3. **Choosing a locked circle (Q638): a vgsim bug, not the exe.** vgsim's last-pick circle prompt used the ability owner's circles instead of the card's owner (Cold Death put the opponent's deck card, but offered MY circles).
   Fixed (interp circle select); with the right side free_circles already excludes a circle holding a locked card.
No DLL / row change needed for any of the three. These vgsim changes alter fights: hunt / training numbers from before today used the old rules (hunt smoke run after the change: see below).


## 2026-11-12 late: Blaster Joker retire effect + Misaki trigger log (both INSTALLED, both untested in game)
- Engine 10.6.140 (core 09ad37c1, fighters 6dea6533), bt17.c bt17_retire_anim: when action 908 notes the opponent's Legion mate, the game's retire animation (FightAnim kind 0x18 through anim_queue 0x14034b060,
  descriptor copied from FightActRetreat's state 0x140339920, filled by 0x1400f94f0) is queued for the mate before action 264 unattaches it to the drop zone. Act word +0x194 unknown (0 used). If it shows nothing, glitches
  or crashes: engine log lines "Legion break: retire animation queued / no animation manager" (mods/fighters/native log) tell which; drop the call (one line in bt17_break_effect).
- Misaki AI (6173 / 6292 / 6296): tools/vgsim/ai_patches/legion_trigger_log.lua writes TRIGLOG lines (candidates of the Critical / Power / StandTrigger hooks: id, pos, unit, ukind, pow, crit, w) to vgdd2_ai_debug.log next to the exe.
  Diagnostic only, no weights changed; skipped in vgsim. Next: read the log after a fight where she reveals a trigger with a Legion pair, write the leader-first rule (crit on the leader; power may go to either),
  and add the Legion mate to vgsim's trigger candidates so training sees the choice (vgsim's units() excludes the mate today).
