# Commander handoff: #5 -> #6 (2026-11-28 ~15:00 EST)

Commander #5 = `local_b6ec9497-b398-4e86-ac63-da8d909a4aa4` (chat too long). Read in order:
1. this file
2. the board `notes/sets/g_era_status.md`, block "commander #5" (newest at its bottom)
3. MEMORY.md (feedback-standing-yes-improvements, feedback-author-first, feedback-no-blind-build-loops, face-sources-fixed-errata)
Turn Remote Control ON. Message every helper your id first.

## USER ORDERS (2026-11-28 ~14:50)
- "after all that is done u have my permison acrive all the chat atart a new commander and lets get g done i want c4 done by 10pm tonoght and installed"
  - "all that" = 1.8.30-T installed on I: (list below) + the icon bug fixed.
  - Then ARCHIVE the old chats: every helper below + commander #5. Start a fresh team for C4.
  - **C4 installed in Tristen's pack on I: by 22:00 EST tonight.**
- Testers' zip: only sets the user approves. NO C3 / C4 for testers until they say.
- Never launch the game. Outward (PR to the author, Discord) needs the user's yes. The author's numbers always win.
- OPEN QUESTION for the user: does 1.8.30-T move onto **DZ-BT13.1.1**? It's a full download, extracted at `I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-DZ-BT13.1.1`.
  - New in 13.1.1: Counter Charger + Shirley booster, Mira deck fix, Flip button, controller support, a COLLAB NATIONS deck-list tab (may overlap our deckfilter / collab nation tabs), 5-player room lag fix.
  - Not yet compared with 13.1.0. Ask the user first.

## State now (all verified by commander #5)
- **1.8.29-T INSTALLED on I: 14:30**
  - Base: author DZ-BT13.1.0 + 16 C3 sets (RC01, TD11-15, LD03, CHB01-03, BT10, BT11, BT12, CB05, CB06 0.1.3, FC04 0.1.3).
  - dinput8 sha1 3CA005DD (vt80), install-addon.exe 9e3f811a.
  - status: 11773 files, 7769 cards, 64 fighters, DD1 faces / music / supply / foil all in. Real saves: 0 diff.
- Testers 1.8.29 zips BUILT (no C3), not installed. 6 zips in Tester Pack.
- **USER BUG (open, top):** "a lot of the gb8 icons are broken same with the g-guard icons" (G-BT08 card-text icons + our G Guardian badge 65). ids-sprites-2 is on it. A screenshot was requested from the user.
- DD1: the user only needs Options rows set to DD1. Omega Glendios recolour 14/16: bug-desk-3-b is looking.

## 1.8.30-T contents (all handed to adopt-13-b)
- G-BT13 0.1.1: 74 parks; g-engine-3's sort = 31 A + 27 A-hand + 2 name part + 14 rows / 10 engine pieces.
- FC04 0.1.4: 39 G guardian rows unparked.
- CB06 0.1.4: 7 Delete rows, retail encodings.
- NEW BADGE: the user sent an "ULTIMATE STRIDE" card-text badge picture (`output/badges/ultimate_stride_from_user.webp`, 66x20). ids-sprites-2 adds it as our 2nd badge after G Guardian (66 on 13.1.0) for G-BT13's Ultimate Stride text.
- Witch 2nd spelling partalt.c (main, vt82 0a43b2fc / vt83 c6efe7c6).
- BADGE_PX[65] = 134 px (main addon_install.py; exe rebuilt in output/addon/exe).
- Plus the icon-bug fix when found.
- adopt-13-b is building the faster pre-install check (measure -> content cache -> overlap) + a frozen park-file copy in the pack. Today's check took 98 min.

## Team (all in `I:\Dear Days 2 Modded`)
| name | id | job |
|---|---|---|
| adopt-13-b | local_100d15c7-0d81-49fa-82dc-b1796a0e0ed4 | pack / install lead: 1.8.30-T, faster check |
| g-engine-3 | local_f5b6e5d7-1c20-4cf6-9f1a-fdc9d7637890 | engine writer: BT13 A-row hand-off json + probes to A-2 -> keyword-gate fix (kw > 34, Rescue / engorge) -> pieces 1-3. Will re-port if 13.1.1 is a yes |
| ids-sprites-2 | local_7ec65b85-e876-4820-ae19-fc1729e188ca | the ICON BUG; Witch checker half; part 773 Blademaster |
| c3-builder-a-2 | local_3bc6ee29-6d6d-4478-966e-82bf55584aee | idle: BT13 re-encodes from g-engine-3 |
| bug-desk-3-b | local_e166475b-fcb7-4206-a6d7-e575e4077040 | Omega Glendios 14/16; DD1 prompt question (user didn't answer) |
| c3-builder-b-2 | local_ebb9c52e-de0f-478b-b9b9-eb5f540fd7c4 | STOPPED (RED), archive |

## C4 (G 2018), the next target
- G-EB02 The AWAKENING ZOO (91), G-EB03 The GALAXY STAR GATE (91), G-BT14 Divine Dragon Apocrypha (121), G-CB07 Divas' Festa (59) = 362 cards. None started.
- Ids 26000-26999 (free, checked), shop tiles from 114, new faces in `B:\Cardfight Vanguard\Cardfight Sets FIxed` (G-EB02, G-EB03, G-BT14, G-CB07); errata folder wins for stamped ones.
- Recipe: notes/tools_ports/mod_schedule_to_end_of_G_20261107.md "How each mod is done" + the C3 builders' notes (sets/*/_data, output/c3_builder_*).
- Rows needing a missing engine piece get PARKED with a named reason + a board post. Shipping beats perfect.

## Lessons from today (keep them)
- Never skip the pre-install check_addon_build. Our badge 64 broke the 1.8.28-T install after a 70-min card build.
- The park file is read at INSTALL time. No park edits between pack and install.
- Build candidates into side folders, not the folders the pack reads.
- Give the user times only from real progress (logs), never guesses. They called this out.
- Helpers hit chat limits fast: each one writes a handoff; the commander updates the board ids.
- Our author-avoid number table: notes/donors/our_reserved_numbers_for_author_20261128.md (+ _SHORT). The user is sending it to the author.
