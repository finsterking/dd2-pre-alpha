"""G test engine pieces in the tester add-on engine (1.8.16 vt50 / 1.8.16-T vt51, 2026-11-20).

User 2026-11-20: "G-CB01 + G-BT04" for the testers, "for testers that is fine for Tristen's Pack install eveything". The G test
pieces (output/engines/engine_g_test, owned by the engine session, compiled there with DD2_G_TEST) go into the add-on only for
the sets whose rows use them (static scan of the built rows: Modding Stuff/output/addon/gpieces_scan_1_8_16.json):
  tester (vt50)  G-BT04 only: actions 915 / 916, conditions 1071 / 1075, trigger filter 908. gc1.c is compiled whole but NO
                 gc1 hook is installed and only those numbers are dispatched; otherev.c / bt17.c / gpower.c keep their
                 mainline DD2_G_TEST lines (1075's soul-drop turn, 916's LB5-as-LB4 check, the resets; the two G-TCB01 card ids in
                 bt17.c's list are inert without those cards).
  tristen (vt51) every piece the 23 C1 / C2 sets use (PIECES below), the G test copies of the files listed in G_FILES.
Left out of both: filter 910, condition 1073 (no shipped row), clanfmt.c "all clans and nations" text piece (as 1.8.14; since vt52 / vt53 make_addon_engine.py adds the
clan-1 rule to their clanfmt.c instead).
Every hunk asserts its anchor in the author's (already vt49-patched) vgdd2_engine.c: a changed engine stops the build."""
import hashlib
from pathlib import Path

# DD2_GTEST_SRC: a bench's private copy of engine_g_test (g-engine-2 2026-11-27, like DD2_ENGINE_SRC for ours)
GTEST = Path(__import__("os").environ.get("DD2_GTEST_SRC") or Path(__file__).resolve().parents[2] / "output" / "engines" / "engine_g_test")
# files copied from the G test engine for the Tristen profile: each is the mainline / author file + its DD2_G_TEST blocks
# (checked 2026-11-20 by stripping the blocks and comparing with mainline: otherev.c / tleap.c / gunits.c add a few unguarded
# lines of their own pieces; the author's bt12_e1.c / dzbt11_e4.c / eb09.c equal ours)
G_FILES = ("otherev.c", "tleap.c", "gunits.c", "eb09.c", "bt12_e1.c", "dzbt11_e4.c")
# 1.8.25 (user 2026-11-25 "add it": the testers' PR06 G promos need the C2 pieces): the testers' engine takes every G piece and
# file Tristen's takes, EXCEPT the G test gunits.c (testers keep the G GUARD button) and DD2_GFIX (no gfix rows in their sets)
TESTER_ALL_G = True
TESTER_SKIP_FILES = set()   # 1.8.44 (adopt-1332 2026-12-05, user: the testers' G guard must match I:): testers take the G test gunits.c too (G guard pick + glow, G GUARD tab, CPU G guard, Legion heart pick)


def _pp(profile):
    """the piece profile: the testers' engine = Tristen's pieces since 1.8.25"""
    return "tristen" if profile == "tester" and TESTER_ALL_G else profile


def gc1_source(profile):
    """engine_g_test's gc1.c without its old copy of condition 1076 (moved to gc1_live.c in ours 10.6.199; the G test engine
    was not resynced): the three replacements mainline gc1.c made. + number 951's face-up name count (the author's count_named
    has no face_up argument). tester: the self test runs only its own checks of the C1 functions (1071-1075, 904, 907, 908,
    910-912, 915, 916), not the C2 sub-tests (their pieces are not dispatched / hooked in vt50)."""
    c = (GTEST / "gc1.c").read_bytes().decode("utf-8").replace("\r\n", "\n")

    def cut(old, new):
        nonlocal c
        if c.count(old) != 1:
            raise SystemExit(f"engine_g_test gc1.c changed: 1076 anchor found {c.count(old)}x: {old[:70]!r}")
        c = c.replace(old, new)
    cut("static int gc1_heart_damage(uint16_t me);\nstatic int (*gc1_heart_fn)(uint16_t me);                /* the self test swaps it */\n",
        "/* gc1_heart_damage / gc1_heart_fn: gc1_live.c (v10.6.199) */\n")
    cut("typedef uint8_t (*Gc1ShareFn)(void *a, void *b, int32_t mode, uint8_t original, uint8_t with84);\n"
        "static Gc1ShareFn gc1_share;                                   /* the self test sets it; NULL = the game's */\n",
        "/* Gc1ShareFn / gc1_share: gc1_live.c (v10.6.199) */\n")
    i = c.index("\n/* condition 1076 \"your damage zone has a face up card with the same card name as your heart card\"")
    j = c.index("\n/* number 950 (E20,", i)
    if "static int gc1_heart_damage(uint16_t me)\n{" not in c[i:j] or c[i:j].count("\nstatic ") != 3:
        raise SystemExit("engine_g_test gc1.c changed: the 1076 block is not the three functions any more")
    c = c[:i] + "\n/* gc1_heart_match / gc1_collect / gc1_heart_damage: gc1_live.c (v10.6.199) */\n" + c[j:]
    cut("    return card_name_of ? count_named(ctx, 0x10, id, 1) : 0;\n",
        "    return card_name_of ? gc1_addon_named_up(ctx, 0x10, id) : 0;   /* add-on: the author's count_named has no face_up */\n")
    cut("static int gc1_named_up(void *ctx, uint32_t id)\n",
        "static int gc1_addon_named_up(void *ctx, int zone, uint32_t card)   /* add-on: ours count_named(ctx, zone, card, 1) */\n"
        "{\n    static uint8_t q[0x700];\n    uint32_t id = card;\n    cq_init(q);\n    *(uint16_t *)q = *(uint16_t *)((uint8_t *)ctx + 4);\n"
        "    cq_zone(q, zone, -1);\n    cq_name(q, 2, 1, (void *)card_name_of(&id), 0, 0);\n    q[0x602] = 1;\n    return cq_count(q);\n}\n\n"
        "static int gc1_named_up(void *ctx, uint32_t id)\n")
    # g-engine-2 2026-11-27 (DZ-BT13.0.x): his dzbt13_e5.c detours cost_request_build 0x1402dbad0 too (action 961) and
    # installs after us, so ours goes in behind his trampoline (both are post-call wrappers); own detour only without his
    cut('    gc1_costreq_orig = (Gc1CostReqFn)hook("cost request (Hyakko 953)", RVA(0x1402dbad0), c_bytes, sizeof c_bytes, (void *)gc1_costreq_hook);\n',
        "    (void)c_bytes;   /* add-on: hooked by gc1_costreq_chain after DZ-BT13 E5 */\n")
    cut("/* eff_hook, every action: 953 arms; any effect of a qualifying vanguard ability uses the [0] up */\n",
        "/* add-on (g-engine-2 2026-11-27): called after install_dzbt13_e5 with his trampoline slot (NULL slot / empty = his hook\n"
        " * is not in: our own detour as before) */\n"
        "static void gc1_costreq_chain(void **slot)\n{\n"
        "    static const uint8_t c_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18};\n"
        "    if (slot && *slot) {\n        gc1_costreq_orig = (Gc1CostReqFn)*slot;\n        *slot = (void *)gc1_costreq_hook;\n    } else\n"
        '        gc1_costreq_orig = (Gc1CostReqFn)hook("cost request (Hyakko 953)", RVA(0x1402dbad0), c_bytes, sizeof c_bytes, (void *)gc1_costreq_hook);\n'
        '    elog("gc1.c cost request (Hyakko 953 / Stride note 956): %s", !gc1_costreq_orig ? "NOT hooked" : slot && *slot == (void *)gc1_costreq_hook ? "chained behind DZ-BT13 E5" : "own detour");\n'
        '    CHECK(gc1_costreq_orig != NULL, "add-on: gc1.c cost request wrapper in place (behind DZ-BT13 E5 or own detour)");\n}\n\n'
        "/* eff_hook, every action: 953 arms; any effect of a qualifying vanguard ability uses the [0] up */\n")
    # adopt-1357 2026-12-13: his dresslock.c (DZ-BT13.5.7) wraps FightTableAbility vf2 only while 0x1400b0270's prologue is
    # the game's; our Fenrir detour rewrites that prologue, so apply() installs it after install_dresslock (it chains under his wrap)
    cut("    install_gc1_fenrir();        /* gfix-engine-4: table_ability_can_trigger detour, Fenrir replaces Revelation (G-BT08/001) */\n",
        "    /* install_gc1_fenrir(): addon_gpieces.apply puts it after install_dresslock() */\n")
    if profile == "tester" and not TESTER_ALL_G:
        a = c.index("    self_test_gc1_events();\n")
        b = c.index("    self_test_gc1_success();\n") + len("    self_test_gc1_success();\n")
        if c[a:b].count("self_test_gc1_") != c[a:b].count("\n"):
            raise SystemExit("engine_g_test gc1.c changed: the C2 sub-test calls are not one block")
        c = c[:a] + "    /* add-on vt50 (testers): the C2 sub-tests are left out, their pieces are not in this engine */\n" + c[b:]
    return c


def gtest_decls():
    """the G test engine's gc1 / tleap prototypes block (vgdd2_engine.c), as it is"""
    t = (GTEST / "vgdd2_engine.c").read_bytes().decode("utf-8").replace("\r\n", "\n")
    a = t.index("static uint8_t gc1_condition(void *ctx, uint16_t kind, int count, uint16_t cmp);")
    b = t.index("#endif", a)
    return t[a:b]


# piece: (name, profiles, cards using it, [(anchor, text inserted after it | before it)])
#   anchors are lines of the vt49-patched author file; "{V}" = ADDON_VERSION; "<" in front of the anchor = insert BEFORE it
CONDS = {"tester": (1071, 1075, 1095), "tristen": (1071, 1072, 1074, 1075, 1077, 1078, 1079, 1080, 1081, 1082, 1083, 1084,
                                                1085, 1086, 1087, 1088, 1089, 1090, 1091, 1092,
                                                1094, 1095, 1096, 1097)}   # vt59: gfix round 2; 1094 = g-gaps piece R (2026-11-29); 1095 = GB count (card-fixer 2026-12-05, both packs)
# vt59 (2026-11-21, gfix round 2): the gfix hooks / fires of gc1.c (events 954 / 955 / 958-962, the 176 / 25 / damage turn counts
# behind 1088 / 1089 / 1092 / 957, Gear Groovy's status patch, Dogetts' cost trim) compile only with DD2_GFIX. Tristen's profile
# defines it unless VGDD2_ADDON_GFIX=0 (coordinator / user's call); the testers' profile never does.
import os
GFIX = os.environ.get("VGDD2_ADDON_GFIX", "1").strip() != "0"
PIECES = [
    ("conditions (gc1.c)", ("tester", "tristen"),
     "1071 BT04/099; 1072 CB02/013; 1074 TD06/014, BT05, BT06, TD08, BT07/099, CB04, BT09, TD10; 1075 BT04/016; 1077 BT05, FC03/018, "
     "BT07, TCB02, BT08/033, BT09; 1078 TCB01, FC03/015; 1079 BT06/090; 1080 BT06/079; 1081 BT06/104; 1082 FC03/010; 1083 FC03/020; "
     "1084 BT07/050", None),   # rows built per profile in apply()
    ("action 915 regarded as the chosen card", ("tester", "tristen"), "G-BT04/042, G-BT06/021",
     [("    if (action == 914) { tleap_remember(); return NULL; }   /* +{V}: Time Leap remembers select 0 (tleap.c) */\n",
       "    if (action == 915) return gc1_regard_effect(x, a, b, c, row, eff, targets, addl);   /* +{V}: gc1.c regarded as the chosen card */\n")]),
    ("action 916 LB5 as LB4", ("tester", "tristen"), "G-BT04/104 (bt17.c reads it)",
     [("    if (action == 914) { tleap_remember(); return NULL; }   /* +{V}: Time Leap remembers select 0 (tleap.c) */\n",
       "    if (action == 916) { gc1_lb5_note(targets); return NULL; }   /* +{V}: gc1.c LB5 as LB4 while this unit is on the field */\n")]),
    ("trigger filter 908 previous position mask", ("tester", "tristen"), "G-BT04/055, BT05, FC02/048, BT07, CB04/015, BT09/023",
     [("    if (type == 905) return tleap_filter(rec ? LIVE(rec) : NULL);   /* +{V}: tleap.c */\n",
       "    if (type == 908) return gc1_prev_mask_filter(rec, value);   /* +{V}: gc1.c previous position mask (trigger filter) */\n")]),
    ("gc1.c + its self test; geb01.c action 913 (ours 10.6.158, live in the loader: the add-on never had it, gc1.c uses it)",
     ("tester", "tristen"), "(every gc1 piece); 913 G-EB01/004 Omega",
     [('#include "tleap.c"        /* +{V}: ours 10.6.199 Time Leap action 914 / filter 905 (G-FC01) */\n',
       '#include "geb01.c"        /* +{V}: ours 10.6.158 action 913 (G-EB01/004 Omega) */\n'
       '#include "gc1.c"          /* +{V}: G test pieces (addon_gpieces.py: only the shipped rows\' numbers are dispatched) */\n'),
      ("    self_test_tleap();          /* +{V} */\n", "    self_test_geb01();          /* +{V}: geb01.c */\n    self_test_gc1();            /* +{V}: gc1.c */\n"),
      ("    if (action == 914) { tleap_remember(); return NULL; }   /* +{V}: Time Leap remembers select 0 (tleap.c) */\n",
       "    if (action == 913) return geb01_effect(x, a, b, c, row, eff, targets, addl);   /* +{V}: geb01.c power - the chosen card's original power */\n")]),
    # ---- Tristen's pack only ----
    ("trigger filters 907 / 911 / 912 / 915 / 930", ("tristen",), "907 CB02/002, TCB01, BT08, BT09/072; 915 CB04/006 011 012 023; 930 BT14/001 #7 (Gyze, 701 pair)",
     [("    if (type == 905) return tleap_filter(rec ? LIVE(rec) : NULL);   /* +{V}: tleap.c */\n",
       "    if (type == 907) return gc1_pos_filter(rec ? LIVE(rec) : NULL, value);   /* +{V}: gc1.c position mask */\n"
       "    if (type == 911) return gc1_face_down_filter(rec ? LIVE(rec) : NULL);   /* +{V}: gc1.c face down */\n"
       "    if (type == 912) return gc1_rest_filter(rec ? LIVE(rec) : NULL, value);   /* +{V}: gc1.c {REST} (1) / {STAND} (0) */\n"
       "    if (type == 915) return tleap_placed_filter(rec, value);   /* +{V}: tleap.c placed by the resolving Time Leap */\n"
       "    if (type == 930) return (uint8_t)!recpair_orig(rec, 7, value);   /* +{V}: gc1.c NOT race V (G-BT14/001 Gyze call ban, 701 pair) */\n")]),
    ("select filters 904 / 907 / 911 / 912 / 913 / 914", ("tristen",),
     "904 TD06/010; 907 CMB01, BT05, FC02, TCB01, FC03, BT07, CB03, TCB02, BT08, CB04, BT09; 911 CMB01/001, BT08/032; "
     "912 FC02, FC03, BT07, TCB02, BT09; 913 FC03/014 019, BT07/091; 914 BT07/048 051 052, BT09/045 047",
     [("    if (*(int16_t *)pair == 905) { add_criterion(query, 905, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* +{V}: tleap.c */\n",
       "    if (*(int16_t *)pair == 904 || *(int16_t *)pair == 907 || *(int16_t *)pair == 911 || *(int16_t *)pair == 912 || *(int16_t *)pair == 913 || *(int16_t *)pair == 914) { add_criterion(query, *(int16_t *)pair, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* +{V}: gc1.c */\n"),
      ("    if (crit && crit[0] == 905) return tleap_filter(card);   /* +{V}: tleap.c */\n",
       "    if (crit && crit[0] == 907) return gc1_pos_filter(card, crit[2]);   /* +{V}: gc1.c */\n"
       "    if (crit && crit[0] == 904) return gc1_grade_rel_filter(card, crit[2]);   /* +{V}: gc1.c */\n"
       "    if (crit && crit[0] == 911) return gc1_face_down_filter(card);   /* +{V}: gc1.c */\n"
       "    if (crit && crit[0] == 912) return gc1_rest_filter(card, crit[2]);   /* +{V}: gc1.c {REST} / {STAND} */\n"
       "    if (crit && crit[0] == 913) return gc1_not_chosen_filter(card, crit[2]);   /* +{V}: gc1.c not chosen in select N */\n"
       "    if (crit && crit[0] == 914) return gc1_rescued_filter(card, crit[2]);   /* +{V}: gc1.c put into the drop by a Rescue row */\n")]),
    ("actions 207 off VC / 918 / 919 / 944 / 946 / 947 / 949 / 950 / 951-953 (+ the action-18 blazing note)", ("tristen",),
     "207 G guardian returns (G-BT01/073 ..); 918 BT05, FC02, FC03, BT07, CB03, TCB02, BT08, CB04, TD09, BT09; 919 TCB01, FC03/015; 944 BT06/079, BT07/054; 946 BT06/104; "
     "947 FC03/020; 949 FC03/019, TCB02, BT09; 950 BT08/036; 951 BT07/010 S08 Chronofang; 952 BT08/104 Pichan; 953 BT07/104 Hyakko; blazing BT07/068 072",
     [("    if (action == 914) { tleap_remember(); return NULL; }   /* +{V}: Time Leap remembers select 0 (tleap.c) */\n",
       "    if (action == 918) return gc1_per_zone_effect(x, a, b, c, row, eff, targets, addl);   /* +{V}: gc1.c stat per card in a zone */\n"
       "    if (action == 18) GUARDED(\"event 951 (blazing)\", gc1_blaze_note(eff, targets));   /* +{V}: gc1.c a kw-54 grant = becomes blazing; the grant still runs */\n"
       "    GUARDED(\"Hyakko [0] (953 arm / use up)\", gc1_hyakko_effect(action));   /* +{V}: gc1.c G-BT07/104 */\n"
       "    if (action == 1952) { GUARDED(\"Pichan (952)\", gc1_pichan_note()); return NULL; }   /* +{V}: gc1.c G-BT08/104: column loses Resist */\n"
       "    if (action == 1951 || action == 1953) return NULL;   /* +{V}: gc1.c 951 = Chronofang CONT status 591; 953 armed above */\n"
       "    if (action == 1950) return gc1_power_per_retire_effect(x, a, b, c, row, eff, targets, addl);   /* +{V}: gc1.c power per retired card */\n"
       "    if (action == 1947) return gc1_power_per_soul_effect(x, a, b, c, row, eff, targets, addl);   /* +{V}: gc1.c power per soul (1083) */\n"
       "    if (action == 1944) return gc1_plus_orig_effect(x, a, b, c, row, eff, targets, addl);   /* +{V}: gc1.c + the chosen card's original power */\n"
       "    if (action == 1946) return gc1_to_gzone_effect(x, a, b, c, row, eff, targets, addl);   /* +{V}: gc1.c into the G zone face up */\n"
       "    if (action == 207) return gc1_unstride_207_effect(x, a, b, c, row, eff, targets, addl);   /* +{V}: gc1.c a G guardian's return off the VC -> G zone face up */\n"
       "    if (action == 919) { gc1_engorge_effect(targets); return NULL; }   /* +{V}: gc1.c Engorge count + event 915 */\n"
       "    if (action == 1949) { gc1_successful_effect(eff, targets); return NULL; }   /* +{V}: gc1.c becomes successful / charging */\n")]),
    ("CONT statuses 945 (590) / 918", ("tristen",), "945 LD02/001; 918 in a CONT BT05/030 ..",
     [("    if (a == 594) return 550;   /* COLLAB MK: 594 -> 550 */\n",
       "    if (a == 1945) return 590;   /* +{V}: gc1.c all of that player's trigger effects nullified (G-LD02/001) */\n"
       "    if (a == 1951) return 591;   /* +{V}: gc1.c Chronofang, Stride-cost discards grade +3 and bound face up (G-BT07/010) */\n"
       "    if (a == 918) {             /* +{V}: gc1.c per card in a zone, in a CONT -> the stat action's status kind */\n"
       "        int32_t st = *(int32_t *)(eff + 0x6C) & 0xFF;\n"
       "        return ((st >= 1 && st <= 3) || st == 23) ? ((int32_t *)RVA(0x140802920))[st] : -1;   /* 23 drive: G-BT13/003 */\n"
       "    }\n")]),
    ("events 915 / 916 / 917 / 944-953", ("tristen",),
     "915 TCB01, FC03; 916 BT06/079; 917 BT06/058; 944 BT07, BT09; 945 BT07/048 051; 946 / 947 TCB02; 948 / 949 BT09; "
     "950 BT08/089; 951 / 952 / 953 BT07 (914 / 918 / 919 / 941 fall to the default match)",
     [("    if (ev == 913) return (uint8_t)(self && extra && OWNER(self) <= 1 && OWNER(self) == OWNER(extra));   /* +{V}: your RG to your deck by your card (gbt01.c) */\n",
       "    if (ev == 915) return hi == 0x103   /* +{V}: gc1.c this unit becomes engorged; marker 0x103 = your OTHER unit (g-gaps-9, G-BT13/079 + filter 907) */\n"
       "        ? (uint8_t)(self && extra && OWNER(self) <= 1 && OWNER(self) == OWNER(extra) && LIVE(self) && LIVE(extra) && LIVE(self) != LIVE(extra))\n"
       "        : subj_this_card(self, trig, extra, list);\n"
       "    if (ev == 944 || ev == 945 || ev == 1950) return gc1_dmg_drop_dispatch(self, trig, ev, extra);   /* +{V}: gc1.c damage / deck -> drop */\n"
       "    if (ev == 1951 || ev == 1952 || ev == 1953) return 1;   /* +{V}: gc1.c blazing / any card bound / opponent's RG to drop (player-wide) */\n"
       "    if (ev == 946) return gc1_success_dispatch(self, trig, extra);   /* +{V}: gc1.c your RG's power becomes N or more */\n"
       "    if (ev == 947) return subj_this_card(self, trig, extra, list);   /* +{V}: gc1.c this unit becomes successful */\n"
       "    if (ev == 948) return subj_this_card(self, trig, extra, list);   /* +{V}: gc1.c this unit becomes charging */\n"
       "    if (ev == 949) return gc1_other_charging_dispatch(self, trig, extra);   /* +{V}: gc1.c your other RG becomes charging */\n"
       "    if (ev == 916) return otherev_dispatch(self, trig, ev, extra, list);   /* +{V}: otherev.c your RG into your soul */\n"
       "    if (ev == 917) return otherev_dispatch(self, trig, ev, extra, list);   /* +{V}: otherev.c your other RG retired for a cost */\n")]),
    ("numbers 950-957", ("tristen",), "950 BT06/016; 951 FC03, BT07, BT09; 952 FC03/010, BT08/036; 953 BT07/009; 954 BT08/004; 955 FC02/003; "
     "956 BT08/009 Goauche; 957 BT09/002 Thavas",
     [("    if (value >= 99 && value <= 129) return dzbt11_e4_counted_number(ctx, value, a3, a4);   /* DZ-BT11 E4: soul-locked cards still count */\n",
       "    if (value >= 950 && value <= 957) return gc1_number(ctx, value);   /* +{V}: gc1.c G zone / retired (yours 952, opponent's 955) / bind zone counts; 956 PutDrop results, 957 RG attacks this turn (gfix round 2) */\n")]),
    ("numbers 1801-1863 / 1901-1963 (g-gaps piece R: this ability's results as a number), 965-970 (P6: open rear-guard circles), 971 (opponent's rear-guards, card-fixer)", ("tristen",),
     "G-BT14/035 Muspell, G-FC04/006 Pallas Athena, G-BT10/002 Victor (2026-11-29)",
     [("    if (value >= 99 && value <= 129) return dzbt11_e4_counted_number(ctx, value, a3, a4);   /* DZ-BT11 E4: soul-locked cards still count */\n",
       "    if ((value > 1900 && value < 1964) || (value > 1800 && value < 1864) || (value >= 965 && value <= 972)) return gc1_number(ctx, value);   /* +{V}: gc1.c g-gaps: R this ability's results of type value % 100 (19xx yours, 18xx the opponent's); P6 965-970 open rear-guard circles */\n")]),
    ("gfix round 2 zone lows 0x1A0-0x1A3 / 0x1A4", ("tristen",), "0x1A0 BT09/009 Split Pegasus; 0x1A1 CB04/016 Slow Divider; "
     "0x1A2 BT08/091 Raistutor; 0x1A3 FC03/006 Warp Drive; 0x1A4 BT08/068 Gemingar",
     [("        uint64_t r = zonehigh_orig(player, ctx, a3, sel, q);\n",
       "        if (sel && *(uint16_t *)sel == 0x1A4) r = gc1_locked_column_zone(player, ctx, a3, sel, q);   /* +{V}: gc1.c gfix round 2 Gemingar (replaces the game's zone) */\n"),
      ('        if (sel && q && *(uint16_t *)sel == 0xED) GUARDED("zone low 0xED", lockpick_zone_low(q));   /* v10.6.143: locked cards allowed (lockpick.c, DZ-BT11/EX29) */\n',
       "        if (sel && q && *(uint16_t *)sel >= 0x1A0 && *(uint16_t *)sel <= 0x1A3)   /* +{V}: gc1.c gfix round 2: chosen / milled grade, time-leap count */\n"
       "            GUARDED(\"zone low 0x1A0-0x1A3\", gc1_r2_zone_low(player, sel, q));\n")]),
    ("gfix round 2 Dogetts Legion cost trim", ("tristen",), "BT05/044 Dogetts",
     [("<static CostSetupFn costsetup_orig;\n",
       "static void gc1_dogetts_cost_setup(uint8_t *entry, uint8_t *out, int32_t index);   /* +{V}: gc1.c gfix round 2 */\n"
       "#if defined(DD2_GFIX)\n#define GC1_DOGETTS_COST(e, o, i) gc1_dogetts_cost_setup((e), (o), (i))\n#else\n#define GC1_DOGETTS_COST(e, o, i) ((void)0)\n#endif\n"),
      ("            dzbt12_e4_cost_setup(self, ctx, step, index, e, out, _ReturnAddress());   /* DZ-BT12 E4: actions 670/671 reductions, action 672 bind candidates */\n",
       "            GC1_DOGETTS_COST(e, out, index);   /* +{V}: gc1.c gfix round 2: Dogetts on an RC -> Legion cost grade 2+ only, to the deck top (vt61, DD2_GFIX) */\n")]),
    ("gfix-engine-5 heart place 963 / 964 (gunits.c, vt62) + 965 (next vt after vt63)", ("tristen",), "BT09/020 Artiom #2, BT04/035 Balih granted ACT",
     [("<static void unlock_fill_targets(uint8_t *eff, uint8_t *targets);",
       "#if defined(DD2_G_TEST) && defined(DD2_GFIX)   /* +{V}: gunits.c 963 place a card as a heart, 964 the other hearts to the drop */\n"
       "static void *gu_art_place(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl);\n"
       "static void *gu_art_drop(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl);\n"
       "static void *gu_art_bottom(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl);   /* +{V}: 965 Balih */\n"
       "static int gu_art_pass(uint8_t *rec);\nstatic int gu_art_drop_grants(uint8_t *act);\n"
       "#define GU_ART_PASS(rec) gu_art_pass(rec)\n#define GU_ART_GRANTS(act) gu_art_drop_grants(act)\n#else\n"
       "#define GU_ART_PASS(rec) 0\n#define GU_ART_GRANTS(act) 0\n#endif\n"),
      ("    if (action == 914) { tleap_remember(); return NULL; }   /* +{V}: Time Leap remembers select 0 (tleap.c) */\n",
       "#if defined(DD2_G_TEST) && defined(DD2_GFIX)\n"
       "    if (action == 1963) { void *rh = NULL; GUARDED(\"heart place (963)\", rh = gu_art_place(x, a, b, c, row, eff, targets, addl)); return rh; }   /* +{V}: gunits.c Artiom */\n"
       "    if (action == 1964) { void *rh = NULL; GUARDED(\"heart drop (964)\", rh = gu_art_drop(x, a, b, c, row, eff, targets, addl)); return rh; }\n"
       "    if (action == 1965) { void *rh = NULL; GUARDED(\"heart bottom (965)\", rh = gu_art_bottom(x, a, b, c, row, eff, targets, addl)); return rh; }   /* +{V}: gunits.c Balih */\n"
       "#endif\n"),
      ("    if (g_dl_act && g_cur_attach == g_dl_act && rec && g_dl_pending && LIVE(rec) == g_dl_pending) return 1;\n",
       "    if (GU_ART_PASS(rec)) return 1;                         /* +{V}: gunits.c the card 963 places as a heart */\n"),
      ("    if (st == 0) GUARDED(\"D-Legion grants\", dl_drop_mate_grants(act));\n",
       "    if (st == 0) GUARDED(\"heart place grants\", GU_ART_GRANTS(act));   /* +{V}: gunits.c no 141 / 142 for a card 963 places */\n")]),
    ("circle 23 face up in the G zone", ("tristen",), "BT06/104 #2, BT09/009 S07",
     [("<    if (code == 22) {   /* +{V}: gunits.c, face down in the G zone, first such copy, while a G guard is asked for */\n",
       "    if (code == 23) {   /* +{V}: gc1.c this card is face up in the G zone */\n"
       "        uint8_t *live = *(uint8_t **)((uint8_t *)card + 0xD0);\n"
       "        return *(int16_t *)((uint8_t *)card + 0x10) == 0x12 && live && (*(uint32_t *)(live + 0x5C) & 2);\n"
       "    }\n")]),
    ("Success status-append (event 946)", ("tristen",), "G-TCB02 Success rows",
     [('    GUARDED("DZ-BT11 E3 critical history", bt11e3_status_append(act));   /* DZ-BT11 E3 */\n',
       '    GUARDED("Success (before)", gc1_success_before(act));   /* +{V}: gc1.c the power before the act */\n'),
      ('    GUARDED("G-EB01 event 912", gpower_status_appended(act));   /* +{V}: gpower.c */\n',
       '    GUARDED("Success (after)", gc1_success_after(act));   /* +{V}: gc1.c event 946 */\n')]),
    ("event 914 Afterimage (history)", ("tristen",), "G-TCB01 Afterimage rows",
     [('    GUARDED("G-BT01 event 911", gbt01_history(list, rec));   /* +{V}: gbt01.c */\n',
       '    GUARDED("gc1 event 914", gc1_history(list, rec));   /* +{V}: gc1.c Afterimage, the opponent\'s card bind -> hand */\n')]),
    ("places 37 / 38", ("tristen",), "37 BT06/083; 38 BT06/018 S10",
     [("<    if (place && *place >= 20 && *place <= 29) {\n",
       "    if (place && (*place == 37 || *place == 38) && gc1_place(player, place, cs, &mk_r))   /* +{V}: gc1.c an RC this unit is not on / any front RC */\n"
       "        return mk_r;\n")]),
    ("zone lows 0xE4-0xE7 / 0xEE / 0xEF", ("tristen",), "0xE4 TCB02 (Dark Device); 0xE5 BT06/079; 0xE6 BT06/081, FC03/044; "
     "0xE7 TD09/014; 0xEE CB04/035; 0xEF BT07/010, CB04/S14",
     [("        uint64_t r = zonehigh_orig(player, ctx, a3, sel, q);\n",
       "        if (sel && *(uint16_t *)sel == 0xE4) r = gc1_dark_device_zone(player, ctx, a3, sel, q);   /* +{V}: gc1.c Dark Device (replaces the game's zone) */\n"),
      ('        if (sel && q && *(uint16_t *)sel == 0xED) GUARDED("zone low 0xED", lockpick_zone_low(q));   /* v10.6.143: locked cards allowed (lockpick.c, DZ-BT11/EX29) */\n',
       "        if (sel && q && (*(uint16_t *)sel == 0xE5 || *(uint16_t *)sel == 0xE6 || *(uint16_t *)sel == 0xE7 ||\n"
       "                         *(uint16_t *)sel == 0xEE || *(uint16_t *)sel == 0xEF))   /* +{V}: gc1.c same grade as the triggering / revealed / chosen card */\n"
       "            GUARDED(\"zone low 0xE5-0xEF\", gc1_grade_zone_low(player, sel, q));\n")]),
    ("E22 Sebreeze (gunits.c second Stride row; reads gc1.c's 1081 turn note)", ("tristen",), "G-FC03/049",
     [('<#include "gunits.c"      /* +{V}: G units in vintage (deck builder, Stride, G guardians on circle 22) */\n',
       "#define GC1_NO_TURN (-100)                   /* +{V}: gc1.c (included after gunits.c here) */\n"
       "static int32_t g_gc1_ride_vc_turn[2];        /* +{V}: gc1.c condition 1081, defined there */\n")]),
    ("gc1 hooks: Unstride / GB count (946), damage -> drop (944 / 945 / 950 / 914), put into damage (1084), lower events 951-953, cost pieces (Stride cost weight 951, cost request 953, Resist 952)",
     ("tristen",), "BT06/104, BT07, BT08/089, BT09",
     [("static void install_bt17(void);", "\nstatic void install_gc1(void);          /* +{V}: gc1.c */\nstatic void install_gc1_lower(void);    /* +{V}: gc1.c */"),
      ("    install_bt17();", "\n    install_gc1();           /* +{V}: gc1.c Unstride / GB count / damage -> drop / put into damage */"),
      ("    install_oppbind();        /* v10.6.81: event 900 through the DZ-BT11 E1 bind listener (oppbind.c) */\n",
       "    install_gc1_lower();      /* +{V}: gc1.c events 951 / 952 / 953 (952 needs the bind hook above) */\n"
       "    install_gc1_cost_pieces();   /* +{V}: gc1.c actions 951 Chronofang / 952 Pichan / 953 Hyakko */\n"),
      ("static void install_bt17(void);", "\nstatic void install_gc1_cost_pieces(void);   /* +{V}: gc1.c */")]),
    # ---- gfix-engine 2026-11-21 (Tristen's pack; gc1.c's own hooks come with the gc1.c copy: put_soul_events 958 / 959 in
    # install_gc1_rescue, the Unstride state 955 in install_gc1, the 428 re-fire 960 in gc1_event via the markers.c hunk) ----
    ("gfix actions 955 / 956 (statuses 592 / 593) / 957 / 960", ("tristen",), "955 BT09/024 Bahariya; 956 LD01/003 Diablo; 957 SD01/001, BT09/104; 960 CB04/003 S02 Gear Groovy",
     [("    if (action == 914) { tleap_remember(); return NULL; }   /* +{V}: Time Leap remembers select 0 (tleap.c) */\n",
       "    if (action == 1957) { GUARDED(\"face down (957)\", gc1_face_down_effect(targets)); return NULL; }   /* +{V}: gc1.c gfix: turn the targets face down */\n"
       "    if (action == 1960) { GUARDED(\"Gear Groovy (960)\", gc1_copy_auto_effect(targets)); return NULL; }   /* +{V}: gc1.c gfix: the chosen cards' AUTO for the next grants */\n"
       "    if (action == 1955 || action == 1956 || action == 1961 || action == 1971) return NULL;   /* +{V}: gc1.c gfix: CONT statuses 592 / 593 / 594 (status_of_effect) */\n"),
      ("    if (a == 594) return 550;   /* COLLAB MK: 594 -> 550 */\n",
       "    if (a == 1955) return 592;   /* +{V}: gc1.c gfix: Stride-cost discards grade +2 */\n"
       "    if (a == 1956) return 593;   /* +{V}: gc1.c gfix: Stride-cost discards grade +3, not bound */\n"
       "    if (a == 1971) return 622;   /* +{V}: gc1.c touken: Stride-cost discards grade +2 for a Taroutachi G unit (G-TB01/015) */\n"
       "    if (a == 1961) return 594;   /* +{V}: gc1.c gfix-engine-3: not put into your deck by your cards matching the pair (G-CB04/040; effect_put_deck detour, DD2_GFIX) */\n")]),
    ("gfix events 954 / 955 / 958 / 959 / 960 / 961 / 967", ("tristen",), "954 BT09/046; 955 SD01/001; 967 CB07/012 S10; 958 / 959 BT08/056 057 014; 960 BT09/079; 961 BT08/061",
     [("    if (ev == 913) return (uint8_t)(self && extra && OWNER(self) <= 1 && OWNER(self) == OWNER(extra));   /* +{V}: your RG to your deck by your card (gbt01.c) */\n",
       "    if (ev == 1954 || ev == 1955 || ev == 1961 || ev == 1967) return subj_this_card(self, trig, extra, list);   /* +{V}: gc1.c gfix: this card into damage / G zone from VC / rests by your ability; 967 g-gaps-9: into the G zone face up */\n"
       "    if (ev == 1958 || ev == 1959 || ev == 1962) return gc1_soul_dispatch(self, trig, extra);   /* +{V}: gc1.c gfix: your card into your soul (any / Revelation); 962 your card chosen by the opponent's effect */\n"
       "    if (ev == 1960) return gc1_opp_gc_dispatch(self);   /* +{V}: gc1.c gfix: opponent's GC during this unit's battle */\n")]),
    ("gfix select filters 916 / 917", ("tristen",), "916 CB03/001; 917 BT09/083",
     [("    if (*(int16_t *)pair == 905) { add_criterion(query, 905, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* +{V}: tleap.c */\n",
       "    if (*(int16_t *)pair == 916 || *(int16_t *)pair == 917) { add_criterion(query, *(int16_t *)pair, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* +{V}: gc1.c gfix */\n"),
      ("    if (crit && crit[0] == 905) return tleap_filter(card);   /* +{V}: tleap.c */\n",
       "    if (crit && crit[0] == 916) return gc1_no_keyword_filter(card, crit[2]);   /* +{V}: gc1.c gfix: no row with keyword N */\n"
       "    if (crit && crit[0] == 917) return gc1_trig_column_filter(card);   /* +{V}: gc1.c gfix: same column as the event card */\n")]),
    # g-engine-2 2026-11-27: the G guardian package (FC04/025-072), gc1.c event 1963 + filter 919
    ("G guardian package: event 1963 (discarded for a G guardian's call cost) + filter 919 (is a G guardian)", ("tristen",),
     "FC04/025-048 #1 (919), FC04/049-072 #1 (1963)",
     [("    r = discard_orig(act);\n",
       "    GUARDED(\"G guardian discard (1963)\", gc1_gguard_discard(act));   /* +{V}: gc1.c G guardian package */\n"),
      ("<    if (ev == 477)\n        return subj_this_card(self, trig, extra, list);\n",
       "    if (ev == 1963) return subj_this_card(self, trig, extra, list);   /* +{V}: gc1.c discarded for a G guardian's call cost (source = the G guardian) */\n"),
      ("    if (*(int16_t *)pair == 905) { add_criterion(query, 905, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* +{V}: tleap.c */\n",
       "    if (*(int16_t *)pair == 919) { add_criterion(query, 919, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* +{V}: gc1.c is a G guardian */\n"),
      ("    if (crit && crit[0] == 905) return tleap_filter(card);   /* +{V}: tleap.c */\n",
       "    if (crit && crit[0] == 919) return gc1_g_guardian_filter(card);   /* +{V}: gc1.c is a G guardian (no Stride row) */\n")]),
    # g-engine-2 2026-11-28 (commander: C3 in Tristen's pack): the G test pieces C3's rows use, compiled in by C3_FLAGS below;
    # make_tester_addon gates 913_is / gz_counts / stride_effect check their self test strings in the dll
    ("C3 pieces: P1 numbers 958-962, G zone counts 963 / 964, Stride by an effect 1968, P3 statuses 1969 / 1970, P7 place 39 "
     "(+ GC1_913_IS / GU_ULTIMATE inside gc1.c / gunits.c)", ("tristen",),
     "P1 FC04/004 ..; 963 / 964 BT11/011, CB05/004, BT12/010; 1968 CHB02/019, S11, 061, CB05/007, S07; 1969 / 1970 TCB02/006, "
     "035, 009; 39 P7 rows; 913 IS C3 'chosen in step N'; Ultimate BT13",
     [("static void self_test_geb01(void);\n",
       "static void *gu_stride_effect(uint8_t *targets);   /* +{V}: gunits.c action 1968, Stride by an effect (GU_STRIDE_EFFECT) */\n"),
      ("<    if (value >= 950 && value <= 957) return gc1_number(ctx, value);",
       "    if (value >= 958 && value <= 964) return gc1_number(ctx, value);   /* +{V}: gc1.c P1 958-962 (step n's condition 0 count), 963 / 964 G zone x2 / +1 (GC1_GZ_COUNTS) */\n"),
      ("<    if (action == 1963) { void *rh = NULL; GUARDED(\"heart place (963)\"",
       "    if (action == 1968) { void *rh = NULL; GUARDED(\"stride by effect (1968)\", rh = gu_stride_effect(targets)); return rh; }   /* +{V}: gunits.c Stride by an effect */\n"),
      ("    if (a == 1951) return 591;   /* +{V}: gc1.c Chronofang, Stride-cost discards grade +3 and bound face up (G-BT07/010) */\n",
       "    if (a == 1969) return 620;   /* +{V}: gc1.c P3: its owner's card effects do nothing to it (G-TCB02/006, 035) */\n"
       "    if (a == 1970) return 621;   /* +{V}: gc1.c P3: its owner's trigger effects do nothing to it (G-TCB02/009) */\n"),
      ("<    if (place && *place >= 20 && *place <= 29) {\n",
       "    if (place && *place == 39 && gc1_place(player, place, cs, &mk_r))   /* +{V}: gc1.c P7: the open RC chosen earlier in this ability */\n"
       "        return mk_r;\n")]),
    # g-gaps P2 2026-11-30: alternative Stride cost (gc1.c 1972 -> 623; the vf34 label hook rides in install_gc1_cost_pieces)
    ("P2 alternative Stride cost: action 1972 / status 623 + the Stride step toggle in costs_payable_hook", ("tristen",),
     "G-BT13/006 S02, G-BT14/014 S09 054, G-EB02/046, G-BT11/005 S03 (rows not built yet); g-gaps-5 action 1973 / status 624: G-THD01/018, G-THD02/018, G-CB06/027, 029",
     [("    if (action == 1955 || action == 1956 || action == 1961 || action == 1971) return NULL;   /* +{V}: gc1.c gfix: CONT statuses 592 / 593 / 594 (status_of_effect) */\n",
       "    if (action == 1972 || action == 1973) return NULL;   /* +{V}: gc1.c g-gaps P2: CONT status 623; g-gaps-5 1973: 624 (status_of_effect) */\n"),
      ("    if (a == 1971) return 622;   /* +{V}: gc1.c touken: Stride-cost discards grade +2 for a Taroutachi G unit (G-TB01/015) */\n",
       "    if (a == 1972) return 623;   /* +{V}: gc1.c g-gaps P2: an alternative Stride cost offer (the offering card's hidden row) */\n"
       "    if (a == 1973) return 624;   /* +{V}: gc1.c g-gaps-5: this hand card may be discarded as grade N for a named G unit's Stride (G-THD01/018) */\n"),
      ('<    GUARDED("Heartblaze stride cost", {\n',
       '    GUARDED("P2 alt Stride cost (1972)", gc1_p2_stride_cost(ab, cctx, step));   /* +{V}: gc1.c g-gaps P2, before Heartblaze */\n')]),
    # g-text-only 2026-12-07: action 1974 -> status 625 (Super 935: 4 cannot be locked / 5 cannot be put into soul); the lock
    # strip rides in bt12_e1.c (G_FILES), the FightActPutSoul detour in install_gc1 (DD2_GFIX)
    ("g-text-only: action 1974 / status 625 (cannot be locked / put into soul), action 1975 (trigger effects to all units)", ("tristen",),
     "G-TD15/008 #0 (kind 4), G-CHB03/035 #3, 037 #3 (kind 5); 1975 G-BT14/002 / SR01 #1 (Ultima); number 972 G-BT14/008 / S03 #2 (Luard); "
     "1977 / 1097 G-BT14/005 #1 / #2 (Heritage)",
     [("    if (action == 1955 || action == 1956 || action == 1961 || action == 1971) return NULL;   /* +{V}: gc1.c gfix: CONT statuses 592 / 593 / 594 (status_of_effect) */\n",
       "    if (action == 1974) return NULL;   /* +{V}: gc1.c g-text-only: CONT status 625 (status_of_effect) */\n"
       "    if (action == 1975) { GUARDED(\"trigger effects to all (1975)\", gc1_trig_all_note()); return NULL; }   /* +{V}: gc1.c g-text-only: Ultima, trigger statuses copied to all units (status-list append detour) */\n"
       "    if (action == 1977) { GUARDED(\"Heritage additional turn (1977)\", gc1_heritage_effect()); return NULL; }   /* +{V}: gc1.c g-text-only: G-BT14/005 Heritage, additional turn without its ride phase */\n"),
      ("    if (a == 1971) return 622;   /* +{V}: gc1.c touken: Stride-cost discards grade +2 for a Taroutachi G unit (G-TB01/015) */\n",
       "    if (a == 1974) return 625;   /* +{V}: gc1.c g-text-only: cannot be locked (4) / put into soul (5), the Super's 935 */\n"),
      ('    if (ev == 1954 || ev == 1955 || ev == 1961 || ev == 1967) return subj_this_card(self, trig, extra, list);   /* +{V}: gc1.c gfix: this card into damage / G zone from VC / rests by your ability; 967 g-gaps-9: into the G zone face up */\n',
       "    if (ev == 1976) return subj_this_card(self, trig, extra, list);   /* +{V}: gc1.c g-text-only: Neon Gyze's trigger [Power] replaced (event card = the Neon Gyze) */\n")]),
    # 2026-12-07 Zeroth Dragons: gc1.c install_gc1_out_of_game (card_valid_in_zone 0x1401181e0 detour) rides in install_gc1 under
    # DD2_GFIX (event 1955 needs it too) and ships with the gc1.c copy; no number to dispatch, so no anchor hunk
    ("Zeroth Dragons' 'remove your G zone': a G unit removed from the game (164 / cost 33) goes out, not back to the G zone face up",
     ("tristen",), "G-BT13/001 002, G-EB02/001, G-EB03/001, G-BT14/002 003 SR01-SR06, G-CB07/001 hidden row (1955 -> 164 on 0x470001); "
     "G-BT14/001 Neon Gyze #5 (164)", []),
    # 2026-12-07 (High Flame follow-up): gc1.c install_gc1_free_stride (4 mid hooks, from install_gc1_cost_pieces) + its self test
    # ride in gc1.c itself: no vgdd2_engine.c hunk. The filtered rows below need it (an engine without it = the High Flame bug)
    ("filtered free Stride: status 168 asked with the striding G unit (cost count / use-up / cost UI / pay request)", ("tristen",),
     "312 + name filter: G-BT13/073 #1 (Overlord), G-BT09/037 #0 (Dudley), G-CHB01/040 #0 (Musketeer); G-EB03/019 #1 (card id, "
     "with circle 24)", []),
    # 2026-12-07: a CONT that works face down in the G zone (cont_collect walks every card of the fighter and asks the circles);
    # gc1.c's self test calls circle_hook(rec, 24, ..) (gc1.c is #included after circle_hook)
    ("circle 24 face down in the G zone", ("tristen",), "G-EB03/019 #1 (Gaoield: CONT may Stride without paying the cost)",
     [("<    if (code == 22) {   /* +{V}: gunits.c, face down in the G zone, first such copy, while a G guard is asked for */\n",
       "    if (code == 24) {   /* +{V}: face down in the G zone, any copy, any turn (G-EB03/019 Gaoield's CONT) */\n"
       "        uint8_t *live = *(uint8_t **)((uint8_t *)card + 0xD0);\n"
       "        return *(int16_t *)((uint8_t *)card + 0x10) == 0x12 && live && !(*(uint32_t *)(live + 0x5C) & 2);\n"
       "    }\n")]),
    # g-gaps-7 2026-11-30 (commander: Tristen-only log build): G-FC03/002 Wakahirume #1 trace, log lines only (gc1.c
    # DD2_TRACE_WAKA: can-trigger / GB / costs payable for that one row, capped); remove after the in-game answer
    ("Wakahirume + user-bug trace (DD2_TRACE_WAKA): log lines for G-FC03/002 #1 and the card-fixer's bug cards", ("tristen",),
     "G-FC03/002 #1, G-BT12/009, G-BT11/033, G-BT11/006, G-EB03/022, G-BT13/018 ... (trace only, no row change)",
     [("<static uint8_t costs_payable_hook(uint8_t *ab, uint8_t *cctx, int32_t step, void *opts)\n",
       "#ifdef DD2_TRACE_WAKA\nstatic void tw_payable(uint8_t *ab, int32_t step, uint8_t r);   /* +{V}: gc1.c g-gaps-7 trace */\n#endif\n"),
      ("<static CostSetupFn costsetup_orig;\n",
       "#ifdef DD2_TRACE_WAKA\nstatic void tw_cost(uint8_t *self, int32_t step, int32_t index, uint8_t *e, uint8_t *out);   /* +{V}: gc1.c card-fixer trace */\n"
       "#define TW_COST(s, st, i, e, o) tw_cost((s), (st), (i), (e), (o))\n#else\n#define TW_COST(s, st, i, e, o) ((void)0)\n#endif\n"),
      ("            dzbt13_e1_cost_setup(self, player, ctx, step, index, e, out);   /* DZ-BT13 E1: cost places 100 / 101, statuses 650 / 651 trim cost candidates */\n",
       "            TW_COST(self, step, index, e, out);   /* +{V}: card-fixer 2026-12-01 trace: cost part candidates (gc1.c) */\n"),
      ("<    return costs_payable_orig(ab, cctx, step, opts);\n",
       "#ifdef DD2_TRACE_WAKA   /* +{V}: g-gaps-7 G-FC03/002 trace (gc1.c tw_payable) */\n"
       "    { uint8_t r_ = costs_payable_orig(ab, cctx, step, opts); GUARDED(\"trace waka\", tw_payable(ab, step, r_)); return r_; }\n"
       "#endif\n")]),
]
# the engine_g_test build flags of those pieces (GC1_KW_GATE never: his ms3_kw_active owns that jump, make_addon_engine refuses it)
C3_FLAGS = ("GC1_P3", "GC1_P7", "GU_ULTIMATE", "GC1_913_IS", "GC1_GZ_COUNTS", "GU_STRIDE_EFFECT", "DD2_TRACE_WAKA")
# markers.c is the author's: two hunks (place 37's check, events 919 / 941 after 58 / 82) instead of a copy
MARKERS = [("        GUARDED(\"place 30 check\", r = (uint8_t)(pos >= 2 && pos <= 6 && !bomb_at(player, pos)));\n",
            "    r = gc1_placecrit(q, player, pos, r);   /* +{V}: gc1.c place 37, not the RC this unit is on */\n"),
           ('    GUARDED("events 905-907", otherev_event(player, ev, card, list));   /* v10.6.95: 905 / 906 / 907 after 307 / 395 / 192 (otherev.c) */\n',
            '    GUARDED("gc1 event 919", gc1_event(player, ev, card, list));   /* +{V}: gc1.c 919 after 58, 941 after 82 */\n')]


def _put(t, anchor, text, V, what):
    before = anchor.startswith("<")
    a = anchor[1:] if before else anchor
    a, text = a.replace("{V}", V), text.replace("{V}", V)
    if t.count(a) != 1:
        raise SystemExit(f"{what}: anchor found {t.count(a)}x: {a[:90]!r}")
    return t.replace(a, text + a if before else a + text)


# F3 events (DZ-G gx_events.c, user-approved 2026-12-09): events 1978-1981, conditions 1265-1267. Wire notes (one per hook):
#   include + prototypes : after the DD2_G_TEST gc1.c include, inside its #ifdef (vgdd2_engine.c, anchor = the gc1.c line)
#   install / self test  : next to install_gc1() / self_test_gc1() (vgdd2_engine.c)
#   disp_hook  0x1402d5280 : events 1978-1981 -> gx_events_dispatch (first line of the body; the hook already exists)
#   cond_hook  0x1402e3410 : conditions 1265-1267 -> gx_events_condition (first line of the body; existing hook)
#   eff_hook                : action 18 -> gx_events_grant_note (1980), action 12 -> gx_events_shuffle_note (1981) (existing hook)
#   hist_append_hook        : every history append -> gx_events_history (1265 stamp) (existing hook)
#   firecore_hook 0x140313200 (markers.c): after firecore_orig -> gx_events_event (1978 / 1979) (existing hook)
# Only Tristen (the testers keep their G pieces via TESTER_ALL_G; F5 precedent). All anchors are unique in the add-on source.
GX_EVENTS_PROTOS = (
    "static void gx_events_event(uint16_t player, uint16_t ev, uint8_t *card, void *list);   /* +{V}: F3 gx_events.c */\n"
    "static uint8_t gx_events_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list);\n"
    "static uint8_t gx_events_condition(void *ctx, uint16_t kind, int count, uint16_t cmp);\n"
    "static void gx_events_history(uint8_t *list, uint8_t *rec);\n"
    "static void gx_events_grant_note(uint8_t *eff, uint8_t *targets);\n"
    "static void gx_events_shuffle_note(uint8_t *eff);\n"
    "static void install_gx_events(void);\n"
    "static void self_test_gx_events(void);\n")


def _events_wire(t, V):
    """F3: the nine insertions of wire_events (vgdd2_engine.c side; markers.c firecore line is in apply_files)"""
    t = _put(t, "static uint8_t tleap_placed_filter(uint8_t *rec, int32_t value);   /* +{V}: tleap.c filter 915 */\n", GX_EVENTS_PROTOS, V, "F3 prototypes")
    t = _put(t, '#include "gc1.c"', '\n#ifdef DD2_G_TEST\n#include "gx_events.c"   /* +{V}: F3 events 1978-1981, conditions 1265-1267 (gx_events.c); after gc1.c */\n#endif\n', V, "F3 include")
    t = _put(t, "<    install_gc1_live();", "#ifdef DD2_G_TEST\n    install_gx_events();   /* +{V}: F3 */\n#endif\n", V, "F3 install")
    t = _put(t, "<    self_test_gc1();", "#ifdef DD2_G_TEST\n    self_test_gx_events();   /* +{V}: F3 */\n#endif\n", V, "F3 self test")
    t = _put(t, "static uint8_t disp_hook(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)\n{\n",
             "    if (ev >= 1978 && ev <= 1981) return gx_events_dispatch(self, trig, ev, extra, list);   /* +{V}: F3 gx_events.c */\n", V, "F3 disp_hook")
    t = _put(t, "static uint8_t cond_hook(void *ctx, void *a2, void *a3, void *a4, uint16_t kind, uint8_t *sel,\n"
                "                         uint8_t *subj, int count, uint16_t cmp)\n{\n",
             "    if (kind >= 1265 && kind <= 1267) return gx_events_condition(ctx, kind, count, cmp);   /* +{V}: F3 gx_events.c */\n", V, "F3 cond_hook")
    t = _put(t, "    int16_t action = eff ? *(int16_t *)(eff + 0x68) : 0;\n",
             "    if (action == 18) gx_events_grant_note(eff, targets);   /* +{V}: F3 event 1980 (Harmony) */\n"
             "    if (action == 12) gx_events_shuffle_note(eff);   /* +{V}: F3 event 1981 */\n", V, "F3 eff_hook")
    t = _put(t, "static void *hist_append_hook(uint8_t *list, uint8_t *rec)\n{\n",
             "    gx_events_history(list, rec);   /* +{V}: F3 condition 1265 stamp */\n", V, "F3 hist_append_hook")
    return t

def apply(t, V, profile):
    """vgdd2_engine.c text (vt49-patched) -> + the G pieces of this profile"""
    t = _put(t, "static uint8_t gc1_live_condition(void *ctx, uint16_t kind, int count, uint16_t cmp);   /* +{V}: gc1_live.c 1076 */\n",
             "/* +{V}: G test engine prototypes (addon_gpieces.py) */\n" + gtest_decls()
             + "static uint8_t tleap_placed_filter(uint8_t *rec, int32_t value);   /* +{V}: tleap.c filter 915 */\n"
             "static void *geb01_effect(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl);   /* +{V}: geb01.c */\n"
             "static void self_test_geb01(void);\n", V, "prototypes")
    # the add-on compiles the DD2_G_TEST lines of the copied files (gc1.c has none of its own)
    t ="#define DD2_G_TEST 1   /* +" + V + ": the G test pieces of the shipped sets (addon_gpieces.py) */\n" + t
    if profile == "tristen" and not GFIX and os.environ.get("VGDD2_ADDON_GFIX_TEST_OFF", "") != "1":
        # coordinator 2026-11-21: a compiled-out gfix hook = dead rows in Tristen's pack (vt56 / vt57 shipped that way). Only a
        # test build may turn it off, and it must say so (build_engine_vt60.ps1 nogfix sets VGDD2_ADDON_GFIX_TEST_OFF=1)
        raise SystemExit("Tristen's pack ships gfix rows (events 954/955/958-962, conditions 1088/1089/1092, number 957, actions "
                         "960/961, Dogetts): DD2_GFIX must be ON. VGDD2_ADDON_GFIX=0 needs VGDD2_ADDON_GFIX_TEST_OFF=1 (test build only)")
    if profile == "tristen" and GFIX:
        t = "#define DD2_GFIX 1     /* +" + V + ": gfix hooks / fires on (addon_gpieces.py, VGDD2_ADDON_GFIX=0 turns them off) */\n" + t
    if profile == "tristen":
        t = "".join(f"#define {f} 1   /* +{V}: C3 G test piece (addon_gpieces.C3_FLAGS) */\n" for f in C3_FLAGS) + t
    elif profile == "tester":   # commander 2026-11-29: the testers' vintage_g_ttd01 ships filter 913 IS rows (G-TTD01 28112 #1)
        t = "#define GC1_913_IS 1   /* +" + V + ": 913 IS in the testers' sets (addon_gpieces.py) */\n" + t
    conds = " || ".join(f"kind == {k}" for k in CONDS[_pp(profile)])
    t = _put(t, "    if (kind == 1076) return gc1_live_condition(ctx, kind, count, cmp);   /* +{V}: heart name in damage (gc1_live.c) */\n",
             f"    if ({conds}) return gc1_condition(ctx, kind, count, cmp);   /* +{{V}}: gc1.c */\n", V, "conditions")
    used = []
    for name, profiles, cards, hunks in PIECES:
        if _pp(profile) not in profiles:
            continue
        used.append((name, cards if hunks is not None else f"dispatched {CONDS[_pp(profile)]}; {cards}"))
        for anchor, text in hunks or []:
            t = _put(t, anchor, text, V, name)
    t = _costreq_chain(t, V)
    if profile == "tristen" and GFIX:   # adopt-1357: Fenrir's detour after his dresslock.c (see gc1_source); old bases: next to bt17
        late = "    install_dresslock();" in t
        t = _put(t, "static void install_dresslock(void);" if late else "static void install_bt17(void);",
                 "\nstatic void install_gc1_fenrir(void);   /* +{V}: gc1.c */", V, "Fenrir prototype")
        t = _put(t, "    install_dresslock();" if late else "    install_bt17();",
                 "\n    install_gc1_fenrir();     /* +{V}: gc1.c Fenrir veto, after dresslock.c: it wraps vf2 only while 0x1400b0270 is the game's */",
                 V, "Fenrir install")
    if profile == "tristen":
        t = _cardmods_wire(t, V)
        t = _events_wire(t, V)   # F3 (2026-12-09)
    return t, used


def _cardmods_wire(t, V):
    """Wire F5 card modifiers into existing G detours (see wire_cardmods.md)."""
    edits = [
        ("static uint8_t gc1_lb5_as_4(void *fighter);", """static int32_t gx_cardmods_status_of(int16_t action);
static int gx_cardmods_effect(int16_t action, uint8_t *targets);
static int gx_cardmods_crit(void *query, uint8_t *card, int32_t *crit);
static int gx_cardmods_power_locked(const uint8_t *list, int32_t kind);
static uint8_t gx_cardmods_lb54(void *fighter);
static void install_gx_cardmods(void);
static void self_test_gx_cardmods(void);
"""),
        ('#include "gc1.c"', '#include "gx_cardmods.c"  /* F5: Valeos power lock and G card modifiers */\n'),
        ('if (action == 1977)', '    if (gx_cardmods_status_of(action) > 0) return status_apply(x, a, targets, addl);\n    if (gx_cardmods_effect(action, targets)) return NULL;\n'),
        ('if (a == 1974) return 625;', '    if (gx_cardmods_status_of(a) > 0) return gx_cardmods_status_of(a);\n'),
        ('if (crit && crit[0] == 914)', '    if (crit && (crit[0] == 2 || crit[0] == 5 || crit[0] == 6 || crit[0] == 7 || crit[0] == 13)) {\n        int gx = gx_cardmods_crit(query, card, crit);\n        if (gx >= 0) return (uint8_t)gx;\n    }\n'),
        ('    install_gc1();', '    install_gx_cardmods();   /* F5 */\n'),
        ('    self_test_gc1();', '    self_test_gx_cardmods();   /* F5 */\n'),
    ]
    for needle, insert in edits:
        lines = [line for line in t.splitlines(keepends=True) if needle in line]
        if len(lines) != 1:
            raise SystemExit(f"cardmods: expected one anchor for {needle!r}, got {len(lines)}")
        t = t.replace(lines[0], lines[0] + insert, 1)
    return t


def _costreq_chain(t, V):
    """g-engine-2 2026-11-27: gc1.c's cost_request_build wrapper behind his DZ-BT13 E5 detour (gc1_costreq_chain); an
    author source without E5 gets our own detour from the same call"""
    def after_line(t, start, text):
        if t.count(start) != 1:
            raise SystemExit(f"cost request chain: anchor found {t.count(start)}x: {start!r}")
        j = t.index("\n", t.index(start)) + 1
        return t[:j] + text + t[j:]
    proto = f"static void gc1_costreq_chain(void **slot);   /* +{V}: gc1.c behind DZ-BT13 E5's cost_request_build detour */\n"
    t = _put(t, "static uint8_t gc1_live_condition(void *ctx, uint16_t kind, int count, uint16_t cmp);   /* +{V}: gc1_live.c 1076 */\n",
             proto + "static void gc1_costreq_after_e5(void);\n", V, "cost request chain")
    if "    install_dzbt13_e5();" in t:
        t = after_line(t, "    install_dzbt13_e5();", f"    gc1_costreq_after_e5();   /* +{V}: gc1.c Hyakko 953 / 956 wrapper chained behind E5 */\n")
        t = after_line(t, '#include "dzbt13_e5.c"', f"static void gc1_costreq_after_e5(void) {{ gc1_costreq_chain((void **)&q5_req_orig); }}   /* +{V} */\n")
    else:
        t = after_line(t, "    install_gc1_cost_pieces();", f"    gc1_costreq_chain(NULL);   /* +{V}: no DZ-BT13 E5: own detour */\n")
    return t


def apply_files(src: Path, V, profile):
    """gc1.c (+ the G test copies for the Tristen profile) into the add-on source; returns {file: sha1} of what was taken"""
    taken = {}
    gc1 = gc1_source(profile)
    import shutil
    shutil.copyfile(Path(__file__).resolve().parents[3] / "Modding Stuff" / "engine" / "src" / "geb01.c", src / "geb01.c")
    (src / "gc1.c").write_bytes(gc1.replace("\n", "\r\n").encode("utf-8"))
    taken["gc1.c (1076 block cut)"] = hashlib.sha1((GTEST / "gc1.c").read_bytes()).hexdigest()[:12]
    if _pp(profile) == "tristen":
        for f in G_FILES:
            if profile == "tester" and f in TESTER_SKIP_FILES:
                continue
            (src / f).write_bytes((GTEST / f).read_bytes())
            taken[f] = hashlib.sha1((GTEST / f).read_bytes()).hexdigest()[:12]
        m = src / "markers.c"
        c = m.read_bytes().decode("utf-8")
        nl = "\r\n" if "\r\n" in c else "\n"
        c = c.replace("\r\n", "\n")
        for anchor, text in MARKERS:
            c = _put(c, anchor, text, V, "markers.c")
        m.write_bytes(c.replace("\n", nl).encode("utf-8"))
    if profile == "tristen":
        for f in ("gx_events.c",):   # F3 (2026-12-09): copied whole from the G test engine
            (src / f).write_bytes((GTEST / f).read_bytes())
            taken[f] = hashlib.sha1((GTEST / f).read_bytes()).hexdigest()[:12]
        m3 = src / "markers.c"   # F3: firecore_hook -> gx_events_event after firecore_orig (the existing hook)
        raw3 = m3.read_bytes().decode("utf-8")
        c3 = _put(raw3.replace("\r\n", "\n"), "    uint64_t r = firecore_orig(player, ev, card, list);\n",
                  "#ifdef DD2_G_TEST\n    gx_events_event(player, ev, card, list);   /* +{V}: F3 events 1978 / 1979 (gx_events.c) */\n#endif\n", V, "F3 markers firecore")
        m3.write_bytes(c3.replace("\n", "\r\n" if "\r\n" in raw3 else "\n").encode("utf-8"))
        f = "gx_cardmods.c"
        (src / f).write_bytes((GTEST / f).read_bytes())
        taken[f] = hashlib.sha1((GTEST / f).read_bytes()).hexdigest()[:12]
        for name, anchor, insert in (
            ("dzbt10_e4.c", "    int32_t r = status_sum_orig(list, kind, positive), add = 0;\n",
             "#ifdef DD2_G_TEST\n    if (gx_cardmods_power_locked(list, kind)) return 0;\n#endif\n"),
            ("bt17.c", "    if (!r && n == 5) GUARDED(\"LB5 as LB4 (gc1.c 916)\", r = (uint8_t)(*(int32_t *)(l + 0xC) >= 4 && gc1_lb5_as_4(fighter)));\n",
             "    if (!r && n == 5) GUARDED(\"LB5 as LB4 this turn (gx_cardmods 1991)\", r = (uint8_t)(*(int32_t *)(l + 0xC) >= 4 && gx_cardmods_lb54(fighter)));\n"),
        ):
            p = src / name
            data = p.read_bytes().decode("utf-8").replace("\r\n", "\n")
            data = _put(data, anchor, insert, V, name)
            p.write_bytes(data.replace("\n", "\r\n").encode("utf-8"))
    return taken
