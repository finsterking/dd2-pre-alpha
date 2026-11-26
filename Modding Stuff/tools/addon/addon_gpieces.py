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

GTEST = Path(__file__).resolve().parents[2] / "output" / "engines" / "engine_g_test"
# files copied from the G test engine for the Tristen profile: each is the mainline / author file + its DD2_G_TEST blocks
# (checked 2026-11-20 by stripping the blocks and comparing with mainline: otherev.c / tleap.c / gunits.c add a few unguarded
# lines of their own pieces; the author's bt12_e1.c / dzbt11_e4.c / eb09.c equal ours)
G_FILES = ("otherev.c", "tleap.c", "gunits.c", "eb09.c", "bt12_e1.c", "dzbt11_e4.c")
# 1.8.25 (user 2026-11-25 "add it": the testers' PR06 G promos need the C2 pieces): the testers' engine takes every G piece and
# file Tristen's takes, EXCEPT the G test gunits.c (testers keep the G GUARD button) and DD2_GFIX (no gfix rows in their sets)
TESTER_ALL_G = True
TESTER_SKIP_FILES = {"gunits.c"}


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
CONDS = {"tester": (1071, 1075), "tristen": (1071, 1072, 1074, 1075, 1077, 1078, 1079, 1080, 1081, 1082, 1083, 1084,
                                                1085, 1086, 1087, 1088, 1089, 1090, 1091, 1092)}   # vt59: gfix round 2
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
    ("trigger filters 907 / 911 / 912 / 915", ("tristen",), "907 CB02/002, TCB01, BT08, BT09/072; 915 CB04/006 011 012 023",
     [("    if (type == 905) return tleap_filter(rec ? LIVE(rec) : NULL);   /* +{V}: tleap.c */\n",
       "    if (type == 907) return gc1_pos_filter(rec ? LIVE(rec) : NULL, value);   /* +{V}: gc1.c position mask */\n"
       "    if (type == 911) return gc1_face_down_filter(rec ? LIVE(rec) : NULL);   /* +{V}: gc1.c face down */\n"
       "    if (type == 912) return gc1_rest_filter(rec ? LIVE(rec) : NULL, value);   /* +{V}: gc1.c {REST} (1) / {STAND} (0) */\n"
       "    if (type == 915) return tleap_placed_filter(rec, value);   /* +{V}: tleap.c placed by the resolving Time Leap */\n")]),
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
       "    if (action == 952) { GUARDED(\"Pichan (952)\", gc1_pichan_note()); return NULL; }   /* +{V}: gc1.c G-BT08/104: column loses Resist */\n"
       "    if (action == 951 || action == 953) return NULL;   /* +{V}: gc1.c 951 = Chronofang CONT status 591; 953 armed above */\n"
       "    if (action == 950) return gc1_power_per_retire_effect(x, a, b, c, row, eff, targets, addl);   /* +{V}: gc1.c power per retired card */\n"
       "    if (action == 947) return gc1_power_per_soul_effect(x, a, b, c, row, eff, targets, addl);   /* +{V}: gc1.c power per soul (1083) */\n"
       "    if (action == 944) return gc1_plus_orig_effect(x, a, b, c, row, eff, targets, addl);   /* +{V}: gc1.c + the chosen card's original power */\n"
       "    if (action == 946) return gc1_to_gzone_effect(x, a, b, c, row, eff, targets, addl);   /* +{V}: gc1.c into the G zone face up */\n"
       "    if (action == 207) return gc1_unstride_207_effect(x, a, b, c, row, eff, targets, addl);   /* +{V}: gc1.c a G guardian's return off the VC -> G zone face up */\n"
       "    if (action == 919) { gc1_engorge_effect(targets); return NULL; }   /* +{V}: gc1.c Engorge count + event 915 */\n"
       "    if (action == 949) { gc1_successful_effect(eff, targets); return NULL; }   /* +{V}: gc1.c becomes successful / charging */\n")]),
    ("CONT statuses 945 (590) / 918", ("tristen",), "945 LD02/001; 918 in a CONT BT05/030 ..",
     [("    if (a == 594) return 550;   /* COLLAB MK: 594 -> 550 */\n",
       "    if (a == 945) return 590;   /* +{V}: gc1.c all of that player's trigger effects nullified (G-LD02/001) */\n"
       "    if (a == 951) return 591;   /* +{V}: gc1.c Chronofang, Stride-cost discards grade +3 and bound face up (G-BT07/010) */\n"
       "    if (a == 918) {             /* +{V}: gc1.c per card in a zone, in a CONT -> the stat action's status kind */\n"
       "        int32_t st = *(int32_t *)(eff + 0x6C) & 0xFF;\n"
       "        return (st >= 1 && st <= 3) ? ((int32_t *)RVA(0x140802920))[st] : -1;\n"
       "    }\n")]),
    ("events 915 / 916 / 917 / 944-953", ("tristen",),
     "915 TCB01, FC03; 916 BT06/079; 917 BT06/058; 944 BT07, BT09; 945 BT07/048 051; 946 / 947 TCB02; 948 / 949 BT09; "
     "950 BT08/089; 951 / 952 / 953 BT07 (914 / 918 / 919 / 941 fall to the default match)",
     [("    if (ev == 913) return (uint8_t)(self && extra && OWNER(self) <= 1 && OWNER(self) == OWNER(extra));   /* +{V}: your RG to your deck by your card (gbt01.c) */\n",
       "    if (ev == 915) return subj_this_card(self, trig, extra, list);   /* +{V}: gc1.c this unit becomes engorged */\n"
       "    if (ev == 944 || ev == 945 || ev == 950) return gc1_dmg_drop_dispatch(self, trig, ev, extra);   /* +{V}: gc1.c damage / deck -> drop */\n"
       "    if (ev == 951 || ev == 952 || ev == 953) return 1;   /* +{V}: gc1.c blazing / any card bound / opponent's RG to drop (player-wide) */\n"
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
       "    if (action == 963) { void *rh = NULL; GUARDED(\"heart place (963)\", rh = gu_art_place(x, a, b, c, row, eff, targets, addl)); return rh; }   /* +{V}: gunits.c Artiom */\n"
       "    if (action == 964) { void *rh = NULL; GUARDED(\"heart drop (964)\", rh = gu_art_drop(x, a, b, c, row, eff, targets, addl)); return rh; }\n"
       "    if (action == 965) { void *rh = NULL; GUARDED(\"heart bottom (965)\", rh = gu_art_bottom(x, a, b, c, row, eff, targets, addl)); return rh; }   /* +{V}: gunits.c Balih */\n"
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
       "    if (action == 957) { GUARDED(\"face down (957)\", gc1_face_down_effect(targets)); return NULL; }   /* +{V}: gc1.c gfix: turn the targets face down */\n"
       "    if (action == 960) { GUARDED(\"Gear Groovy (960)\", gc1_copy_auto_effect(targets)); return NULL; }   /* +{V}: gc1.c gfix: the chosen cards' AUTO for the next grants */\n"
       "    if (action == 955 || action == 956 || action == 961) return NULL;   /* +{V}: gc1.c gfix: CONT statuses 592 / 593 / 594 (status_of_effect) */\n"),
      ("    if (a == 594) return 550;   /* COLLAB MK: 594 -> 550 */\n",
       "    if (a == 955) return 592;   /* +{V}: gc1.c gfix: Stride-cost discards grade +2 */\n"
       "    if (a == 956) return 593;   /* +{V}: gc1.c gfix: Stride-cost discards grade +3, not bound */\n"
       "    if (a == 961) return 594;   /* +{V}: gc1.c gfix-engine-3: not put into your deck by your cards matching the pair (G-CB04/040; effect_put_deck detour, DD2_GFIX) */\n")]),
    ("gfix events 954 / 955 / 958 / 959 / 960 / 961", ("tristen",), "954 BT09/046; 955 SD01/001; 958 / 959 BT08/056 057 014; 960 BT09/079; 961 BT08/061",
     [("    if (ev == 913) return (uint8_t)(self && extra && OWNER(self) <= 1 && OWNER(self) == OWNER(extra));   /* +{V}: your RG to your deck by your card (gbt01.c) */\n",
       "    if (ev == 954 || ev == 955 || ev == 961) return subj_this_card(self, trig, extra, list);   /* +{V}: gc1.c gfix: this card into damage / G zone from VC / rests by your ability */\n"
       "    if (ev == 958 || ev == 959 || ev == 962) return gc1_soul_dispatch(self, trig, extra);   /* +{V}: gc1.c gfix: your card into your soul (any / Revelation); 962 your card chosen by the opponent's effect */\n"
       "    if (ev == 960) return gc1_opp_gc_dispatch(self);   /* +{V}: gc1.c gfix: opponent's GC during this unit's battle */\n")]),
    ("gfix select filters 916 / 917", ("tristen",), "916 CB03/001; 917 BT09/083",
     [("    if (*(int16_t *)pair == 905) { add_criterion(query, 905, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* +{V}: tleap.c */\n",
       "    if (*(int16_t *)pair == 916 || *(int16_t *)pair == 917) { add_criterion(query, *(int16_t *)pair, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* +{V}: gc1.c gfix */\n"),
      ("    if (crit && crit[0] == 905) return tleap_filter(card);   /* +{V}: tleap.c */\n",
       "    if (crit && crit[0] == 916) return gc1_no_keyword_filter(card, crit[2]);   /* +{V}: gc1.c gfix: no row with keyword N */\n"
       "    if (crit && crit[0] == 917) return gc1_trig_column_filter(card);   /* +{V}: gc1.c gfix: same column as the event card */\n")]),
]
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
    return t, used


def apply_files(src: Path, V, profile):
    """gc1.c (+ the G test copies for the Tristen profile) into the add-on source; returns {file: sha1} of what was taken"""
    taken = {}
    gc1 = gc1_source(profile)
    import shutil
    shutil.copyfile(GTEST.parents[3] / "mods" / "shared" / "native" / "donor_bt10_111" / "geb01.c", src / "geb01.c")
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
    return taken
