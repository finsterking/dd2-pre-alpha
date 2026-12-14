# RESET 2026-12-01: new chat, new team (read this first)

The user (Tristen) closed every chat on 2026-12-01 and asked for a fresh start. His words:

> "here is what i want vgsim to mirror eveything it should be like its playing the real game with out being open thats why
> we emulated the exe. also it needs to adusted all towards the authers stuff no more mod loader test mods stay but mod
> loader and mods folder go! next after that is done i want an oddit of all g cards to find any holes and reported to me
> so stop and close all chats open a new chat and a new team! keep it clean keep it orinzed keep it good"

Why: on 2026-12-01 he found 7+ G bugs in game in one evening that vgsim had passed (list below). vgsim checks our work
against our own encodings and counts "fired" as a pass, so it agreed with our mistakes.

## The three goals, in this order
1. **vgsim mirrors the real game.** It should behave like the game would, with the game closed: the game's own rules,
   select screens and filters, zone sources, costs (incl. alternative Stride costs), name parts (an undeclared name part
   reads as an EMPTY string in game), keyword gates, chooser, "when X Strides" events. Every user bug below must fail in
   vgsim BEFORE its fix (a test per bug). A test passes only if the RESULT the text promises happened, never just "fired".
   Idea already agreed with the user: a replay oracle. The engine records his real fights as .vgr (memory
   vgdd2-replays.md). vgsim replays them step by step and stops at the first difference from the real game.
2. **Everything moves to the author's way.** No more ModLoader. `output/test_mods` STAYS. `I:\Dear Days 2 Modded\modloader`
   (6.4 GB) and `I:\Dear Days 2 Modded\mods` (37 GB) GO. **But plan first: mods/ holds the only copy of things we need.**
   - `mods/shared/native/donor_bt10_111/*.c` = OUR engine sources (cardfilter.c, collabnat.c, egalt.c, declare.c, csleeve.c,
     markers.c, ...). make_addon_engine.py reads them from there.
   - `mods/shared/data` (text_fixes.json etc.), `mods/shared/resources` (icon sheets), `mods/fighters`, `ex_fighters`,
     `dd2_rp_fighters`, `updated_fighters`, `skins`, `own_cpu_ai`, `collabs`, `customs`.
   - 111 .py files under `tools/` reference mods/shared paths; vgsim, run_set, build_mods and quick_install use mods/ too.
   - `output/addon/selftest_exe/app` is a junction to `I:\Dear Days 2 Modded\app` (the ModLoader game's app).
   Migrate each into Modding Stuff (sources / data) or prove it is a rebuildable output, repoint every tool, run the
   checks, and only then remove modloader/ and mods/ (Recycle Bin, or a move to a backup drive the user names; it is
   43 GB). Ask the user before deleting.
3. **Audit every G card.** Find the holes and report to the user: text vs encoding (text lint), vgsim result checks,
   parked list, INEXACT rows. A report he can read, not a fix-everything run.

## Suggested team (keep it small)
- **Commander** (the new chat): plans, packs and installs, routes the user's reports. Writes no card fixes itself.
- **vgsim lead**: goal 1. Owns tools/vgsim. Writes the failing test for each user bug, then makes vgsim match the game.
- **Migration lead**: goal 2. Owns the mods/ -> Modding Stuff move and the tool repointing. Nothing deleted without the user's yes.
- **G auditor / card fixer**: goal 3 after 1 and 2 (or alongside, read only). Fixes encodings only when a vgsim test
  shows them failing.
Rules: one owner per file set; every change says how it was checked; no "done" without a result check; reports to the
commander; nothing outward (author PRs, Discord) without the user's yes; never launch the game.

## Open user bugs (in game on I: 1.8.38-T, 2026-12-01)
1. **Denial Griffin** (Flame Wing Steel Beast, Kagero G guardian): "choose one of your opponent's attacking REAR-GUARDS,
   retire it" can retire the attacking VANGUARD -> player stuck in a ride loop. Missing RC-only filter. SEVERE.
2. **Chronojet Dragon Z** (G-BT14/014 + S09): bind-from-drop Stride cost. FIXED in source by g-gaps-9 (gc1.c
   gc1_p2_stride_cost copied the wrong owner key +4/+8; engine pushed to engine_g_test, self test 0 failed). Also fixes
   every P2 alternative Stride cost (G-CB07/040, G-BT13/006 + S02, G-BT11/005 + S03, G-BT14/054, G-EB02/046).
   NOT packed, NOT seen in game.
3. **Chronodragon Gearnext**: ACT [SB1 & a face-down card with the same name from the G zone, turn face up]. The G zone
   picker lists EVERY face-down card (Heritage, Iliasu, Uluru...). Same-name filter missing.
4. **Pulsar, Spearhead Unicorn**: CONT (RC) GB1 "if you have a vanguard with 'Chronojet' in its card name" -> +2000 and
   an AUTO. Never happens.
5. **Lightning of Triumphant Return, Reseph**: "if you have a grade 3 or greater vanguard with 'Vanquisher' in its card
   name" never true with VBUSTER strided on SPARKING. Lead for 4 + 5: name parts (memory vgdd2-name-parts*.md).
6. **Dragonic Vanquisher "SPARKING"**: AUTO (VC) [CB1] "When your G unit Strides, ... opponent binds from drop ... if the
   G unit has thunderstrike, retire + bind a rear-guard". Does nothing.
7. **Every G-guard heal trigger** (e.g. Star-vader, Magellanic Stream G-EB03/022, Tara G-BT10, the G-BT14 heals): cost
   "[Bind this card & choose ANOTHER card with Heal from your DROP zone, bind it]". In game the second picker opens
   "Your Bind Zone" offering the card itself, and the CC1-or-SC1 choice never comes.
Reported later on 2026-12-01 (same evening, 1.8.38-T, with screenshots), all Kagero, deck with Blademaster "Kouen"
strided into Flare Arms, Ziegenburg:
8. **Divine Dragon Knight, Abd Salam** (G-BT11/033 + S29, G guardian): AUTO [CB1] "when placed on GC during the battle
   that your vanguard was attacked by your opponent's vanguard ... +10000 shield for each of your opponent's open RC".
   The user paid CB1 and got no +10000. Check first: was the attacker the vanguard, and did the opponent have open RCs?
   (the screenshot shows empty RCs on their side).
9. **Dragon Knight, Jannat** (G-BT03/014, G-BT07/S24, crit trigger): AUTO (RC) [put this unit into soul] "when your
   vanguard attacks, if you have a grade 3 or greater vanguard with 'Dragonic Blademaster' in its card name" never
   offered while Ziegenburg (heart = Blademaster "Kouen") is the vanguard. Same family as bugs 4 + 5: the game treats a
   strided G unit as also having its heart's name, our encoding/vgsim does not (or a name part is missing).
10. **Flare Arms, Ziegenburg** (G-BT11/006 + S04): AUTO (VC) 1/Turn GB3 [CB1 & choose the same number of cards from
   your hand as your opponent's rear-guards, discard them]. Opponent had 1 rear-guard; the user picked a card and it
   was NOT discarded (and the rest of the effect did not happen).
11. **Supreme Heavenly Emperor Dragon, Dragonic Blademaster "Taiten"** (G-BT07/005, G-BT07/S03, G-BT11/S31; G unit):
   ACT (VC) 1/Turn GB2 [CB1 & choose a face-down card from your G zone, turn it face up] "retire up to the same number of
   opponent's rear-guards as face-up 'Taiten' in your G zone, + CONT crit +1 while blazing". The user: "isn't paying the
   cost" (screenshot, same Kagero deck). Same cost family as bug 3 (Gearnext: G zone face-up cost) and maybe bug 10.
12. **Supreme Heavenly Emperor Dragon, Ascend Grave Dragon** (G-BT13/036; our file name spells it "accend": check the
   name too): ACT (VC) 1/Turn [CB1 & choose a face-down card from your G zone, turn it face up] "until end of turn gets
   AUTO: when this blazing unit attacks, draw, retire an opponent's rear-guard". User: "also not working" (screenshot).
   Same G zone face-up cost family as bugs 3 + 11: likely ONE shared cause.
Tests and fixes cover bugs 1-12 (the team briefs say 7: this list wins).

Not bugs (user misread, checked against the Japanese): Chrono Dran Z "grade 3 or 1"; Metal Party Dragon.
Fixed 2026-12-01, not packed: G Guardian badge words mid-sentence (make_tester_addon.py BADGE_WORDS unanchored, test OK).

## Where things stand
- **I: (play install)**: DZ-BT13.2.3 + vintage add-on 1.8.38-T (installed 08:33; engine vt99 with the full sprite guard
  swapped in 08:34). The 1.8.38-T zip still holds the draw-only vt99. 1.8.37-T zip = backup.
- **Testers**: they have 1.8.35 (user sent it). H:\DD2 Tester pack = the user's own testers' install (1.8.35 files + the
  vt100 crash-fix DLL). Patch for testers: `output/share/touken_crash_patch_1_8_37.zip` (vt100 dinput8.dll + recovery
  script + readme). Not sent by Claude.
- **Crash fix**: cardfilter.c bounds the game's 4 sheet sprite routines (memory sprite-bound-guard.md).
- **make_addon_engine.py**: Tristen vt99 / 1.8.38-T, testers vt100 / 1.8.37. Next pack = 1.8.39-T (scripts
  output/addon/*_1_8_38* are the newest; copy by text replace as before).
- **Waiting for 1.8.39-T**: g-gaps-9 engine pieces (915 marker 0x103, event 1967, P2 owner-key fix) + test_mods
  vintage_g_bt13 0.1.8, vintage_g_cb07 0.1.8 (batch 4) + the G Guardian badge fix.
- **Park file** `notes/sets/g_parked_abilities.json`: 98 parked.
- **Magus**: fix tested by the user, added to the author's PR 20 (https://github.com/Shonagon-Sei/VGDD2-Fan-Mod/pull/20).
  The full "name zone" design: not started.
- **Booster pack list**: the user wants "another way" to organise it (not era tabs). Open.
- **Shared save**: I: and H: use the same Saved Games\VGDD2 save; shop bought marks are rows of EACH install's layout
  (I: rows 48-50 = other decks than H:'s Touken rows 48-50). Memory save-flag-bits.md has the warning.
- **Self-test trap**: output/addon/selftest_exe/VGDD2.exe can be mapped low by Windows -> ~49 false "no near stub"
  failures; fix = fresh copy (README there).

## Memory / notes to read
MEMORY.md index; vgsim.md, vgsim-notes.md, feedback-private-tests-model-the-game.md, feedback-hunt-models-the-game.md,
vgdd2-modloader.md, feedback-release-pipeline.md, feedback-i-is-the-play-folder.md, sprite-bound-guard.md,
donor-history.md, handoff-g-gaps-20261129.md (G work log).
