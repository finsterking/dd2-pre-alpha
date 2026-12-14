# Card-fixer handoff 2026-12-05 ~23:40 (3rd card-fixer chat; replaces handoff-card-fixer-20261205b.md)

Role, team rules, ids: as in handoff-card-fixer-20261205b.md (commander local_c5d1474b-aac4-478a-979b-b0cd25f0168c, vgsim-lead
local_c5981195-eb92-43fc-83a6-931f3916dbc6, AI lead local_935a7674-bcec-45c5-b33a-b1ee5b65bc17). Never launch the game, never E:,
nothing outward, no commits, heavy jobs via tools/lane.py in a visible Terminal tab, Python C:\Python314\python.exe -E -X utf8.

## State
- 1.8.45-T INSTALLED on I: 22:27 (vt111 82d7704e, rc=0, saves unchanged). Testers' 1.8.45 built 22:55. Both have TWO gaps:
  1. make_tester_addon never applied g_grants EOT_TARGETS / EOT_HOLD / ROW_SETS (only donor_build does): the end-of-turn
     round never reached I: (G-EB02/061 #3 still 0x86). Bugtests_1_8_45_T: Stationery Hero + Balaurl red for this reason.
     FIXED in tools/addon/make_tester_addon.py: add_eot_rows() after add_legion_heart_row (checked on G-EB02/061, G-FC03/047).
  2. User's Touken GB bug: Super GB cond 699 imported as kind 7 / 0x470002 (face-up G zone only; VC G unit NOT counted) where
     the header keyword slot is taken (148/149/56 ...). modtool._gb_single_gate only cleans GB-keyword rows. FIX = condition 1095:
     - engine_g_test/gc1.c GC1_COND_GB + gc1_gb_cond (gc1_gb_hook; card = ability's live card, else VC) + self test lines;
       engine_g_test/vgdd2_engine.c dispatcher; tools/addon/addon_gpieces.py CONDS (+1095 both profiles). NOT compiled yet:
       the 1.8.46 engine build (vt113 / vt114) is the first compile + self test.
     - vgsim interp.py kind 1095 + cond table; tests/test_gb_cond_1095_20261205.py green (red without the piece).
     - data: 129 super_hand rows in 17 sets (scratchpad patch_gb_1095.py) + 62 import_super.py fallback lines; then 4 hand /
       _flagged rows (G-BT07/025 #1 hand_encodings, _flagged 14679#0 TB02/008, 14764#0 BT09/025, 16869#1 BT12/067).
       Deliberately left: G-BT09/001 #1, G-BT12/006 #2 (+S04) = on the VC G unit, 2 face-up = GB3; G-BT09/001 #2 named count;
       DZ-BT12/001 = author's. vgsim-lead has test_gb_shape_20261206 (I: scan, told which are allowed).
- RUNNING (23:30): tab "card-fixer gb1095 rebuild": output/addon/rebuild_gb1095_sets.py on 16 sets (heavy2 lane). g_tb02 0.1.8
  built earlier (before its _flagged fix).

## Next
1. When the loop ends ("REBUILD GB1095 DONE"): rerun for the 4 late fixes:
   lane.py run heavy --who card-fixer -- python ..\output\addon\rebuild_gb1095_sets.py vintage_g_tb02 vintage_g_bt07 vintage_g_bt09 vintage_g_bt12
   Check: mod_vs_installed.py vintage_g_tb02 shows G-TB02/008 #0 conditions[1].kind 7->1095.
2. Game closed, lanes free: powershell -NoProfile -ExecutionPolicy Bypass -File output\addon\run_all_1_8_46.ps1 in a visible tab.
   Scripts from output/addon/make_scripts_1_8_46.py (already run: make_addon_engine bumped vt113 / vt114, 1.8.46(-T); Tristen
   recycles 1.8.44-T pair, testers recycle 1.8.45 pair). New gate check_eot_gb_1_8_46.py in pack_install + testers chain (it
   FAILS on 1.8.45-T: 62/62 EOT values missing, 124 GB rows left = proof it checks). Bugtests 1.8.46 include test_gb_cond_1095.
3. Read bugtests (Stationery + Balaurl must be green; commander asked green before install = the gate covers the add-on side).
   Tell commander + AI lead "1.8.46-T on I:" + vgsim-lead.
4. Morning note for the user in the shared notes folder (commander asked): what was installed, the two gaps found, what's left.
5. Then commander's queue: Super port (notes/tools_ports/super_port_plan_20261205.md; user: "go to super and add anything ...
   keywords to zeroth dragons gyze"), Ideal Ego Messiah after.
Memory to save: build base can be written into by installs (check clean before a pack); make_tester_addon must mirror every
donor_build spec transform (EOT gap 1.8.45).

## Update 2026-12-06 02:30
- 1.8.46-T INSTALLED on I: 01:58 (vt113 530921978f36, rc=0, saves unchanged); bugtests 26/26 OK; test_gb_shape green;
  testers' 1.8.46 built 02:16 (gate OK, 6 zips). Commander, AI lead and vgsim-lead told. Morning note filled in.
- Super port batch 1 done (see super_port_plan_20261205.md). NEXT: batch 2 Ultima (998 piece), then 3, 4 ...; Ideal Ego Messiah = batch 9.
- 2026-12-06 ~02:40: AI lead (local_935a7674) runs lists that read I: for about 1.5 h. Tell them BEFORE any I: install; they'll ask before their own AI install.
- 02:50: AI lead says the 1.8.46-T install put OLD AIs on 6248/6294/6295/6725 (own_cpu_ai source was rebuilt after it); source is now current, so the next pack carries the right files. The testers' 1.8.46 (02:16) may have the old ones too. Wait for the AI lead before any I: install (3 lists runs, ~30-40 min).
- 02:55: AI lead wants the testers' 1.8.46 zip REBUILT, but only after they say the AI round is final (install + own_ai.py + make_tristen_ai, adds guard_fit2; ~45 min). Then run the testers' chain again (chain_1_8_46_testers.ps1, or a 1.8.47 bump).
- 2026-12-06: Buddyfight removal = bf-removal worker (NOT me). It messages before any I: install. I'm on the Touken alpha bugs (notes/bugs/touken_alpha_report_20261206.md); testers' 1.8.46 rebuild (new AIs) running in tab c3.
- vt numbers: bf-removal ([Remove all Buddyfight code](local_4ece13e0)) takes vt115/vt116; card-fixer next = vt117/vt118. Don't edit engine_g_test gc1.c / vgdd2_engine.c / interp.py until bf-removal lands (it edits those). Tell bf-removal when the testers' rebuild (tab c3) finishes.
- bf-removal acked: lands nothing in make_addon_engine.py / engine/src / engine_g_test / tools/vgsim until I say the testers' 1.8.46 rebuild is done. Its changes: bf_* dispatch out of vgdd2_engine.c + install_gc1_live() next to install_gunits(); gc1_live.c 917 own retire_allowed detour; interp.py Buddyfight 922-943 / filters 920-924 / zone 0x2D removed.
- ~08:10 bf-removal LANDED in make_addon_engine.py (vt115/vt116) + engine/src + engine_g_test (vgsim not yet). vt115 dll-only install on I: approved by me. engine_g_test link fails on dzbt11_e4.c -> dzbt13_e5_perx (pre-existing). My next engine round = vt117/vt118 on top.
- 09:00 vt117 (Tristen) built on bf-removal's vt115: check-window text + B5 id; self test 0 failed; NOT installed. 1.8.47(-T) in make_addon_engine.py. See notes/bugs/touken_alpha_report_20261206.md.
- bf-removal landed tools/vgsim too; vt115 installed on I: (vt113 = dinput8.vt113.bak.dll); 1.8.46 zips now carry vt115/vt116. interp TAROUTACHI_GUNITS += 28419 done.
- 09:10: 1.8.47 build + I: install handed to adopt-1333 (local_871077f6, on DZ-BT13.3.3). I run the Touken checks after it's on I:.
- ~09:30 adopt-1333 STARTED 1.8.47-T + testers' 1.8.47 on DZ-BT13.3.3 (engines vt119 / vt120, scripts *_1_8_47*). HOLD set rebuilds / I: writes / heavy lane until it reports done (~1-2 h). Then: VGSIM_POOL=author test_touken_alpha_20261206 + test_gb_shape_20261206 + test_gb_cond_1095 on I:.
