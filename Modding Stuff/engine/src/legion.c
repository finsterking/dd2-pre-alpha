/* ---- v10.6.73: vintage Legion (legion.c, ours) -------------------------------------------------------------------
 * #included from vgdd2_engine.c after eb09.c (uses fire_event, vanguard_record, dl_mate_of, card_owner, GUARDED, CHECK, elog
 * and the self-test fakes t_fighter / t_vanguard / t_fire / t_owner0).
 *
 * TD14 Seeker of Hope (2026-11-05) is the first vintage product with Legion. The engine's D-Legion (DZ-BT09/008 Daikaiser:
 * action 441 attaches the chosen deck card as the mate, 442 records the Legion once per stay on VC, condition 1006 "this unit
 * is in Legion", 1007 "not yet", the mate's attach, the power rule leader + mate while the leader attacks (v10.6.11), stand
 * and rest together, the mate to soul when the leader leaves) IS the vintage Legion. Vintage cards need two things more:
 *  event 483  "when this unit [Legion]" (TD14/001 Seeker, Sacred Wingal #1 "search your deck for a grade 2 or greater
 *             Seeker, call it"): fired to the leader's player with the leader's record once the mate is marked and placed
 *             (dl_mate_placed, right after the game's vanguard-placed events for the mate). A trigger on 483 matches when
 *             its own card is the event card (subj_this_card), as event 477.
 *  cond 1093  "if your vanguard is [Legion]" (TD14/007 Provocation Seeker, Blumental; TD14/012 Seeker, Rune Eagle: rear-guard
 *             abilities, while 1006 reads the ability's own unit): the player's vanguard (vanguard_record) is a leader whose
 *             mate is attached.
 * The Legion ACT itself is data (sets/td14/_data/hand_encodings.py legion_act): conditions opponent's vanguard grade 3+, 1007,
 * four cards in the drop zone; cost 0x4000b on zone 0x60001 = four drop cards to the deck bottom ("return four cards from your
 * drop zone into your deck"; the mate search shuffles); the mate by id from the deck; effects 442, 441, shuffle. The card text
 * shows the D-Legion badge {i:50} for the Legion seal.
 */

#define LEGION_EV_LEGIONED 483
#define LEGION_COND_VC_LEGION 1093   /* 1093 until 2026-11-23: the author's v10.6.185 Bomb GC took it */
/* v10.6.95 (BT16, 2026-11-07, source only, not installed): "When your vanguard [Legion]" on rear-guards (BT16/037 Lawful
 * Trumpeter, 076 Mertgal, 041 Yojin, 028 Gildas ...) and "during the turn when your vanguard [Legion]" (BT16/024 Bloody Ogle,
 * 052 Frozen Ogle):
 *  event 908  fired right after 483 with the same player and leader record; a trigger matches for every card of that player
 *             (the ability's own header circle decides where it is active, as for the game's "your unit" events)
 *  cond 1066  the condition player performed Legion in the current turn (turn number noted by legion_fire) */
#define LEGION_EV_VG_LEGIONED 908
#define LEGION_COND_THIS_TURN 1066
static int g_legion_fires;
static int g_legion_asks;
static int32_t g_legion_turn[2] = {-1, -1};

/* Called by dl_mate_placed once the mate's status is marked and its placed events ran: rec = the leader's record. */
#ifdef SK_LINE_LEGION                   /* skins.c (ours); the tester add-on's engine has none */
#define LG_SAY_LEGION(p) sk_say((p), SK_LINE_LEGION)
#else
#define LG_SAY_LEGION(p) ((void)0)
#endif
static void legion_fire(uint8_t *leader, uint8_t *rec)
{
    GUARDED("event 483", {
        if (leader && rec && fire_event) {
            uint8_t *g = game();
            uint16_t p = card_owner(leader) & 1;
            fire_event(p, LEGION_EV_LEGIONED, rec);
            if (g) g_legion_turn[p] = TURN_NO(g);
            fire_event(p, LEGION_EV_VG_LEGIONED, rec);      /* v10.6.95 */
            LG_SAY_LEGION(p);                               /* v10.6.160: the fighter's "Legion!" (skins.c) */
            if (g_legion_fires++ < 20) elog("Legion: card %u performed Legion (events 483, 908)", FC_ID(leader));
        }
    })
}

/* Condition 1093: the ability's player has a vanguard in Legion (a D-Legion leader with its mate attached). */
static uint8_t legion_vc_condition(void *ctx)
{
    uint8_t r = 0;
    GUARDED("condition 1013", {
        uint8_t *rec = ctx ? vanguard_record(OWNER((uint8_t *)ctx) & 1) : NULL;
        uint8_t *vg = rec ? (uint8_t *)LIVE(rec) : NULL;
        r = (uint8_t)(vg && dl_mate_of(vg) != NULL);
    })
    return r;
}

/* v10.6.95 event 908 from disp_hook: the event card (the leader) is the holder's player's */
static uint8_t legion_vg_dispatch(uint8_t *self, uint8_t *extra)
{
    uint8_t r = 0;
    GUARDED("event 908 trigger", { r = (uint8_t)(self && extra && OWNER(self) <= 1 && OWNER(self) == OWNER(extra)); })
    /* v10.6.133 (user 2026-11-10: Brawler, Yojin did not go off): which cards the game asks, to tell "never asked" from
       "asked, matched, nothing chosen" in the next log */
    if (g_legion_asks++ < 60)
        elog("Legion: event 908 asked for card %u (zone %d, player %d): %s", self ? *(uint32_t *)self : 0,
             self && LIVE(self) ? (int)CARD_ZONE(LIVE(self)) : -1, self ? (int)OWNER(self) : -1, r ? "matches" : "no");
    return r;
}

/* v10.6.95 condition 1066: the context player performed Legion this turn */
static uint8_t legion_turn_condition(void *ctx)
{
    uint8_t r = 0;
    GUARDED("condition 1066", {
        uint8_t *g = game();
        uint16_t player = ctx ? OWNER((uint8_t *)ctx) : 2;
        r = (uint8_t)(g && player <= 1 && g_legion_turn[player] == TURN_NO(g));
    })
    return r;
}

static void legion_fight_reset(void) { g_legion_turn[0] = g_legion_turn[1] = -1; }

static void install_legion(void)
{
    elog("v10.6.73 vintage Legion: event 483 (this unit performed Legion) and condition 1093 (your vanguard is in Legion) on");
    elog("v10.6.95 vintage Legion: event 908 (your vanguard performed Legion) and condition 1066 (Legion this turn) on");
}

/* ---- self test -------------------------------------------------------------------------------------------- */

/* Own fakes (the main file's t_* fakes are defined after this include). */
static uint8_t *lg_t_vc_rec;
static int lg_t_fires, lg_t_last_player, lg_t_last_ev;
static uint8_t *lg_t_last_card;
static void *lg_t_fighter(void *slot) { return slot; }
static uint8_t *lg_t_vanguard(void *f) { (void)f; return lg_t_vc_rec; }
static void lg_t_fire(uint16_t p, uint16_t ev, uint8_t *card) { lg_t_fires++; lg_t_last_player = p; lg_t_last_ev = ev; lg_t_last_card = card; }
static uint16_t lg_t_owner0(void *card) { (void)card; return 0; }

#ifdef SK_LINE_LEGION
static int lg_t_said_side = -1, lg_t_said_index = -1;
static int32_t lg_t_say(int16_t side, int index, uint8_t alt) { lg_t_said_side = side; lg_t_said_index = index; (void)alt; return 0; }
static int lg_t_chara(void *fighter) { (void)fighter; return 49; }
#endif

static void self_test_legion(void)
{
#ifdef SK_LINE_LEGION
    SkSayFn say0 = sk_say_fn;
    SkCharaFn chara0 = sk_chara_of;
#endif
    static uint8_t g[0x4000], leader[0x100], mate[0x100], st[STATUS_SIZE], ctx[REC_SIZE], vcrec[REC_SIZE], rec[REC_SIZE];
    static uint8_t *links[1];
    FighterFn fo0 = fighter_of;
    VcFn vo0 = vanguard_of;
    FireFn fe0 = fire_event;
    OwnerFn ow0 = card_owner;
    elog("Legion self test");
    memset(g, 0, sizeof g); memset(leader, 0, sizeof leader); memset(mate, 0, sizeof mate); memset(st, 0, sizeof st);
    memset(ctx, 0, sizeof ctx); memset(vcrec, 0, sizeof vcrec);
    g_test_game = g; fighter_of = lg_t_fighter; vanguard_of = lg_t_vanguard; lg_t_vc_rec = vcrec; fire_event = lg_t_fire;
    card_owner = lg_t_owner0;
#ifdef SK_LINE_LEGION
    sk_say_fn = lg_t_say; sk_chara_of = lg_t_chara;
    sk_lines[49][0] = 1u << (SK_LINE_LEGION - SK_LINE_FIRST);      /* the speaker (built-in fan 49) has the Legion line */
#endif
    CHECK(legion_vc_condition(NULL) == 0, "1093: no context -> false");
    OWNER(ctx) = 0; LIVE(vcrec) = leader;
    CHECK(legion_vc_condition(ctx) == 0, "1093: a vanguard without a mate -> false");
    *(void **)st = mate; *(int32_t *)(st + 0x1C) = 141; *(int32_t *)(st + 0x14) = DL_END;
    FC_STATUS_N(leader) = 1; FC_STATUS(leader) = st;
    FC_FLAGS(mate) = ATTACHED_FLAG; links[0] = leader; FC_LINKS_N(mate) = 1; FC_LINKS(mate) = links;
    CHECK(legion_vc_condition(ctx) == 1, "1093: the vanguard is a Legion leader with its mate attached");
    FC_FLAGS(mate) = 0;
    CHECK(legion_vc_condition(ctx) == 0, "1093: mate no longer attached -> false");
    lg_t_fires = 0; lg_t_last_ev = 0; lg_t_last_card = NULL;
    legion_fight_reset(); TURN_NO(g) = 3; OWNER(ctx) = 0;
    CHECK(legion_turn_condition(ctx) == 0, "1066: no Legion yet this turn -> false");
    legion_fire(leader, rec);
    CHECK(lg_t_fires == 2 && lg_t_last_ev == LEGION_EV_VG_LEGIONED && lg_t_last_card == rec && lg_t_last_player == 0,
          "483 then 908: fired to the leader's player with the leader's record (v10.6.95)");
#ifdef SK_LINE_LEGION
    CHECK(fan_char(49) ? lg_t_said_side == 0 && lg_t_said_index == SK_LINE_LEGION - 1 : lg_t_said_side == -1,
          "v10.6.160: the leader's player says the Legion line (file 136); a game character never (core build: no fan 49)");
    lg_t_said_side = -1; sk_lines[49][0] = 0;
    legion_fire(leader, rec);
    CHECK(lg_t_said_side == -1, "v10.6.160: a speaker without the Legion line never reaches fight_say");
    lg_t_fires -= 2;
#endif
    CHECK(legion_turn_condition(ctx) == 1, "1066: Legion this turn -> true");
    TURN_NO(g) = 4;
    CHECK(legion_turn_condition(ctx) == 0, "1066: a Legion of an earlier turn -> false");
    OWNER(rec) = 0; OWNER(vcrec) = 0;
    CHECK(legion_vg_dispatch(vcrec, rec) == 1, "908: a card of the leader's player matches");
    OWNER(vcrec) = 1;
    CHECK(legion_vg_dispatch(vcrec, rec) == 0, "908: the opponent's card does not match");
    legion_fire(NULL, rec);
    legion_fire(leader, NULL);
    CHECK(lg_t_fires == 2, "483: no leader or no record -> no event");
    legion_fight_reset();
    fighter_of = fo0; vanguard_of = vo0; fire_event = fe0; card_owner = ow0; lg_t_vc_rec = NULL; g_test_game = NULL;
#ifdef SK_LINE_LEGION
    sk_say_fn = say0; sk_chara_of = chara0;
#endif
}
