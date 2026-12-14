# Commander handoff: commander #4 -> #5 (2026-11-27 ~17:00)

Commander #4 `local_550abfd4-9bf5-4711-b9a7-eec2b73f18cf` went RED (35 exchanges).

Read in this order:
1. this file
2. the plan `notes/handoffs/plan_dzbt13_then_c3_20261127.md` (user-approved)
3. the team briefs `notes/handoffs/team_briefs_commander4_20261127.md` (rules, every helper's job)
4. the board `notes/sets/g_era_status.md`: block "2026-11-27 ~12:20: commander #4", newest entries at the bottom of that block
5. MEMORY.md, especially feedback-standing-yes-improvements, feedback-author-first, feedback-red-chat-handoff

Turn Remote Control ON. Tell every helper your id first.

## Team (all fresh, `I:\Dear Days 2 Modded`, no worktree)
| name | id | state at handoff |
|---|---|---|
| adopt-13 | local_3cd7e95e-b999-46c3-8013-9a1cb5053921 | 13.0.5 clean base VERIFIED; build/install scripts point at 13.0.5; waits for ids-sprites' map, then rebuilds the SHIPPED sets + builds 1.8.28-T / 1.8.28 + installs -T on I: |
| ids-sprites | local_bfafc52e-a69f-40d7-be2a-272494a7b065 | running the ONE renumber tool (map json + backups); also badge {i:63}->{i:64} texts, Durable Pacifist 18701->21288 save/deck convert |
| g-engine-2 | local_52f6300e-1136-4467-988b-bdfc882f702d | port on 13.0.5 done in bench_genginee (all non-map pieces + declare.c); waits for the map json to apply to .c, then push request |
| bug-desk-3 | local_ab66152d-b6a6-4730-92c3-927f9f1281f2 | addon_install pushed, install-addon.exe a086351c (verified); vgsim Magus mirror HOLD until the renumber window ends |
| c3-builder-a-2 | local_3bc6ee29-6d6d-4478-966e-82bf55584aee | idle: G-BT13 prep done (output/c3_builder_a/g_bt13_prep), waits for the map + GO; BT12 rebuild + set_check fights after |
| c3-builder-b-2 | local_ebb9c52e-de0f-478b-b9b9-eb5f540fd7c4 | idle: BT11 0.1.4 / TD13 0.1.1 accepted; waits for the map; then BT11 + BT07 (047/050 heart fix) rebuilds; 2 engine.py follow-ups held |

## Decisions made (final)
- **Target:** DZ-BT13.0.5, not 13.0.3. Its engine is 10.6.229, and it adds no new numbers over 13.0.3.
- **Renumber, author first:**
  - Our actions / events in his blocks go +1000 (9NN -> 19NN), and history 370 -> 1370. This covers ONLY actions / events / history, not dynamic numbers, filters or statuses.
  - Harmony keyword 46 -> 146, and the 47 marker -> 147. KW_OPEN = (50-99, 146-255).
  - Buddyfight: row dispatch cut; the file stays compiled but unreachable.
- **Shop:** our tiles start at 76; his DZ-BT13 = 75 (our EB11 also sat on 75, now fixed).
- **Badges:** G Guardian badge = 64 on our sheet (the engine accepts 50-113).
- **Ranked ban (user: "do what auther has"):** our list is EMPTY, since all 2723 add-on cards are real printings.
- **Durable Pacifist:** our DZ-BT13/088 (18701) is dropped; it's his 21288.
- **G engine fork:** NOT merged. The build-time combine is enough; a guard checks that the self test lists csleeve / egalt / pr04 / speed.
- **New guards (g-engine-2):**
  - HIS_REVIEWED: sha1 pin on every file of his we replace
  - "Numbers of E..." block guard
  - self test after every compile
- **Rebuild split:** adopt-13 = SHIPPED sets (21 + the heart-948 vintage BT16 / 17, EB11 / 12, TD14 / 16 / 17 + G-BT01 / 02 / 03, G-CB01 / 02, G-CMB01, G-EB01, G-TCB01; to confirm). Builders = test-only sets. Source of truth = the map tool's printed list.
- **The vgsim end-phase edit** stays UNCOMMITTED: engine.py holds ~348 uncommitted lines from many sessions.
- **vgsim 302 fix accepted.** NEW BASELINE: 967 tests, the same 6 failures by name, 0 errors.

## USER items
- **Fixed faces** for older sets (`B:\Cardfight Vanguard\Cardfight Sets FIxed`): WAIT until after 1.8.28 (user).
  - A slip applied them, and they were REVERTED (sha1 1248/1248). The new faces are kept in output/fixed_faces/applied_20261127.
  - After 1.8.28: rebuild only bt16 / bt17 / eb11 / eb12 (+ bt15 if it carries TD14). Faces for the author's own sets = a possible PR (user's yes).
- **Magus:** the user (Tristen) picked "quick fix, then zone". Zone research: notes/bugs/magus_declare_zone_research_20261127.md. In-game proof after 1.8.28: one Magus declare, then vgdd2_engine.log "declare: ... deck hidden".
- **A PR to the author** (declare.c + lpkg pair lookup; maybe the fixed faces) only on the user's yes. Ask after 1.8.28.
- New author packages are ALWAYS in `I:\Dear Days 2 Author Package`. Don't search elsewhere (user correction).
- The user cleared a stale hand-made heavy.lock at ~16:27. lane.py never clears pid-less locks.

## Next steps
1. ids-sprites reports the map applied. Check: map json path, test_number_clash vs 13.0.5, main suite BY NAME vs 967/6, the rebuild list.
2. Then:
   - Tell builders A-2 / B-2 + bug-desk-3 the window is over (B-2 engine.py follow-ups, bug-desk-3 vgsim push with Magus bench fights + suite).
   - g-engine-2 applies the map to .c -> push request (both sha1s, self test 0, suite by name). Approve per rule 5.
3. adopt-13: shipped-set rebuilds -> 1.8.28-T + 1.8.28 build.
   - Checks: check_addon_build clean, name_parts 0, self test 0, suite by name, CPU regression Tristen / Leon / Harvey.
   - Install -T on I: (standing yes): backups, decks kept, sha1 read back, <= 6 zips. H: built only.
   - Report to the user what to check in game, incl. the Magus log and G-BT11/102 art if BT11 ships.
4. Phase 2:
   - G-BT13 GO to A-2 (ids 25801-25910 / SP 25921-25932 / Re: 25941-25945)
   - BT12 rebuild + fights
   - B-2: BT11 / BT07, then FC04 after g-engine-2's G guardian package
   - g-engine-2 queue: AUTO_KNOWN 950 fix -> G guardian package -> Delete -> end-phase answer -> D -> ranked list; plus Dominate vgsim gaps (battle before 302 triggers; no battle record -> cond 140)
5. After 1.8.28: the fixed-faces job, then the PR ask.
