# Commander handoff: commander #5 -> #6 (2026-11-28 ~01:15 EST)

Commander #5 `local_b6ec9497-b398-4e86-ac63-da8d909a4aa4` hit RED (35 exchanges). Read in order:
1. this file
2. the board `notes/sets/g_era_status.md`, block "commander #5" (near the top, newest at its bottom)
3. `notes/handoffs/handoff-commander-c3-20261127c.md` (team, decisions)
4. MEMORY.md (face-sources-fixed-errata, feedback-standing-yes-improvements, feedback-author-first)
Turn Remote Control ON. Tell every helper your id first.

## USER FINAL ORDERS (2026-11-27 ~23:40, user asleep, "permission to do whatever you need")
- EVERY face upgraded: `B:\Cardfight Vanguard\Cardfight Sets FIxed` + `B:\Cardfight Vanguard\Hd Cardfight logos\Updated Removed Erratas`
  (the clean replacements for faces with the "UPDATED" errata watermark; folder 2 wins for its codes).
- ALL of C3 INSTALLED in Tristen's pack on I: by 06:00 (overrides "G test pieces out of the game").
- PC shut down by 06:00 EST: `shutdown /s` already scheduled for 05:58 (cancel = `shutdown /a`). Installs read back by 05:30.
- Outward (PR to the author, Discord) still needs the user's yes. Never launch the game.

## Team (same 6, `I:\Dear Days 2 Modded`)
| name | id | job now |
|---|---|---|
| adopt-13 | local_3cd7e95e-b999-46c3-8013-9a1cb5053921 | GO given ~01:05: 28 rebuilds -> scan gate 0 -> packs (vt78 07675ed8 / vt79 5a176465) -> checks -> install 1.8.28-T on I: (~02:00) + testers 1.8.28 on H: built only; step 0b save_convert_1303.py. Then 1.8.29-T = Tristen + every C3 set handed over by 04:30. Writing make_tester_addon SETS / G_PACKS + C3 release order |
| ids-sprites | local_bfafc52e-a69f-40d7-be2a-272494a7b065 | DONE renumber (vgsim pushed, main suite 973 / 6 / 0). Asked: check C3 ids vs his 13.0.5 as sets come in |
| g-engine-2 | local_52f6300e-1136-4467-988b-bdfc882f702d | TOP: Tristen add-on engine dispatches EVERY G test piece C3 uses (make_tester_addon gates 913_is / gz_counts / stride_effect must pass) + C3 SHOP_ROWS from 103 -> sha1 + self test to adopt-13. Then patch 11 C3 import_super copies (AUTO_KNOWN 950, OK'd), then G guardian package (FC04). BIGGEST RISK |
| bug-desk-3 | local_ab66152d-b6a6-4730-92c3-927f9f1281f2 | Magus vgsim PUSH OK'd ~01:10. Next: C3 pack art (logo + pack png per C3 pack set, from B:\...\Hd Cardfight logos). PR draft written (NOT sent): notes/handoffs/pr_draft_magus_pairlookup_20261128.md |
| c3-builder-a-2 | local_3bc6ee29-6d6d-4478-966e-82bf55584aee | faces applied 23:40 (1,252); errata 2nd pass ordered (33 kept faces must be APPLIED). G-BT13 build (25801-25910 / SP 25921-25932 / Re: 25941-25945, event 955 -> 1955), then BT12 rebuild if time. Hand-off to adopt-13 by 04:30 |
| c3-builder-b-2 | local_ebb9c52e-de0f-478b-b9b9-eb5f540fd7c4 | rebuild + vgsim-test BT07 0.1.13, g_bt11 0.1.5, bt10 0.1.12, cb05 0.1.5, chb01 0.1.7, chb02 0.1.8, chb03 0.1.7, rc01 0.1.2; then CB06, TD15, TD11-13; FC04 after G guardian. Each green set -> adopt-13 |

## Hand-off format to adopt-13
mod id + version in output/test_mods + "vgsim-tested" + pack code / EN title / JP title.

## Remaining steps
1. 1.8.28-T installed on I: (backups, decks kept, sha1 read back, <= 6 zips), testers built on H:.
2. g-engine-2's G-piece Tristen engine + C3 tiles on main -> adopt-13 builds 1.8.29-T with every handed C3 set -> install on I: by 05:30, read back.
3. Morning report for the user (write it to notes/handoffs/morning_report_20261128.md AND SendUserFile it):
   what's installed, sha1s, which C3 sets are in / left out and why, what to check in game (Magus: one declare, then
   vgdd2_engine.log "declare: ... deck hidden"; G-BT11/102 art; new faces), the PR draft waiting for a yes.
4. Let the 05:58 shutdown happen (or shut down earlier once everything is read back).
