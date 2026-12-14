/* ---- v10.6.95: "another of your units" and "your card from the soul" events (otherev.c; the contributor's v10.6.92) -
 * #included from vgdd2_engine.c after oncebattle.c (uses firecore_orig, disp_orig, e11_trig_filter, g_e5_layout_ok,
 * LIVE, OWNER, GUARDED, CHECK, elog).
 *
 * The game has no event for these card texts (2026-11-07 vgsim exe check, notes/vgsim_exe_verify_20261107.md):
 *   event 905  "another of your units' attack hits a vanguard" (BT14/056 Dolgal Liberator): the game's 307 (fired at
 *              0x1400d176c) is "your unit, this unit too" (dispatcher case 0x1402d52f0 -> 0x1402d7aa0), and Dolgal has
 *              "Liberator" in its own name.
 *   event 906  "another of your units is placed on RC from the soul" (BT15/078 Silver Thorn, Upright Lion): the game's
 *              395 (fired at 0x1403154a2) is the same "this unit too" case.
 *   event 907  "your <card> is put into the drop zone from your soul" (BT14/069 / 072 Myth Guards, on RC): the game's
 *              192 (fired at 0x140333d8d for every card whose previous zone was the soul, to its owner, the card as
 *              the event card) reaches only that card itself (case 0x1402d52d6 "this unit"); 193 is the same during
 *              your turn.
 * After the game's dispatch of the base event (event core 0x140313200, markers.c firecore_hook) the core runs again as
 * 905 / 906 / 907 with the same player, card and list (as bt12_e1.c's 591 after 119). Dispatcher:
 *   905 / 906  the game's case for 307 / 395 itself (trigger word set to the base for the call, as bt12_e1.c) AND the
 *              event card's live card (+0xD0) is not this card's: the comparison of the game's own "your OTHER card"
 *              handler 0x1402d7b10 (cmp [self+0xD0], [extra+0xD0]).
 *   907        the event card is the holder's player's + the trigger filters on the event card (0x1400b2510 on a
 *              one-card list, as event 900). Not the game's "your card" handler: its owner test 0x1402d8660 fails
 *              without a live card (+0xD0), and a card that just went to the drop zone has none.
 * 908-909 stay reserved (oppbind.c: never match). Without markers.c's event core hook nothing is fired.
 * v10.6.95 review (2026-11-13): 906 (after 395) and 910 (after 283) have no card row in this repo, so they are NOT
 * fired (OE_FIRE_906_910 0): each would cost one more event-core walk per soul call / per guardian called from the hand
 * in every fight. Their dispatch stays (self test). For "another of your units" + a base event the engine's trigger
 * marker 0x103 (v10.6.94: the event card is another card than this card) does the same without a second walk: prefer it
 * for new cards (e.g. 0x103018B = 395 + another). */

#define OE_EV_OTHER_HIT     905
#define OE_EV_OTHER_SOUL_RC 906
#define OE_EV_SOUL_DROP     907
#define OE_EV_HAND_GC       910     /* the contributor's v10.6.100: "your unit is placed on GC from your hand" (FC02/013) */
#define OE_FIRE_906_910     1       /* ours: BT15/078 (906), FC02/013 (910) and FC02 (906) rows use them */
#define OE_BASE_HIT         307     /* the game's "your unit's attack hits a vanguard" (this unit too) */
#define OE_BASE_SOUL_RC     395     /* the game's "your unit is placed on RC from the soul" (this unit too) */
#define OE_BASE_SOUL_DROP   192     /* the game's "this card is put into the drop zone from the soul" */
#define OE_BASE_HAND_GC     283     /* the game's "this unit is placed on GC from hand" (this unit only, case 0x1402d52d6) */

static int g_oe_logs;
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
static int32_t g_oe_soul_drop_turn[2] = {-1, -1};   /* v10.6.158 gc1.c condition 1075: the turn 907 last fired per player */
#endif

static uint16_t oe_refire_of(uint16_t ev)
{
    if (ev == OE_BASE_HIT) return OE_EV_OTHER_HIT;
    if (ev == OE_BASE_SOUL_DROP) return OE_EV_SOUL_DROP;
#if OE_FIRE_906_910
    if (ev == OE_BASE_SOUL_RC) return OE_EV_OTHER_SOUL_RC;
    if (ev == OE_BASE_HAND_GC) return OE_EV_HAND_GC;
#endif
    return 0;
}

/* From markers.c firecore_hook, after the game's own dispatch of `ev`. */
static void otherev_event(uint16_t player, uint16_t ev, uint8_t *card, void *list)
{
    uint16_t to = oe_refire_of(ev);
    if (!to || !card || !firecore_orig) return;
    if (to != OE_EV_SOUL_DROP && to != OE_EV_HAND_GC && !g_e5_layout_ok) return;
    if (g_oe_logs++ < 40) elog("event %u after %u for player %u", to, ev, player);
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
    if (to == OE_EV_SOUL_DROP && game() && OWNER(card) <= 1) g_oe_soul_drop_turn[OWNER(card)] = TURN_NO(game());
#endif
    firecore_orig(player, to, card, list);
}

/* From disp_hook for events 905-907 (trig = &trigger.card: +0xC event word, +0x14 the trigger's filter pairs). */
static uint8_t otherev_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    uint8_t r = 0, one[0x20];
    uint16_t base = ev == OE_EV_OTHER_HIT ? OE_BASE_HIT : ev == OE_EV_OTHER_SOUL_RC ? OE_BASE_SOUL_RC : 0;
    if (!self || !trig || !extra) return 0;
    if (base && !g_e5_layout_ok) return 0;
    GUARDED("events 905-907 trigger", {
        if (base) {
            uint16_t word = *(uint16_t *)(trig + 0xC);
            *(uint16_t *)(trig + 0xC) = base;          /* the game's case reads the trigger's event word */
            __try { r = (uint8_t)(disp_orig(self, trig, base, extra, list) != 0); }
            __finally { *(uint16_t *)(trig + 0xC) = word; }
            if (r) r = (uint8_t)(LIVE(extra) && LIVE(extra) != LIVE(self));
        } else if (ev == OE_EV_SOUL_DROP || ev == OE_EV_HAND_GC) {   /* 910 as 907: any card of the holder's player, no live card */
            r = (uint8_t)(OWNER(extra) <= 1 && OWNER(extra) == OWNER(self));
            if (r) {
                memset(one, 0, sizeof one);
                *(int32_t *)(one + 0xC) = 1;
                *(uint8_t **)(one + 0x18) = extra;
                r = e11_trig_filter ? e11_trig_filter(one, trig + 0x14) : 0;
            }
        }
    })
    return r;
}

static void otherev_fight_reset(void) { g_oe_logs = 0; }

/* ---- self test -------------------------------------------------------------------------------------------- */
static int t_oe_core_n, t_oe_disp_n;
static uint16_t t_oe_core_player, t_oe_core_ev, t_oe_disp_ev, t_oe_disp_word;
static uint8_t *t_oe_core_card;
static uint8_t t_oe_disp_r, t_oe_filter_r;
static uint64_t t_oe_core(uint16_t player, uint16_t ev, uint8_t *card, void *list)
{
    (void)list;
    t_oe_core_n++; t_oe_core_player = player; t_oe_core_ev = ev; t_oe_core_card = card;
    return 0;
}
static uint8_t t_oe_disp(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    (void)self; (void)extra; (void)list;
    t_oe_disp_n++; t_oe_disp_ev = ev; t_oe_disp_word = *(uint16_t *)(trig + 0xC);
    return t_oe_disp_r;
}
static uint8_t t_oe_filter(void *list, uint8_t *filters)
{
    (void)filters;
    return (uint8_t)(t_oe_filter_r && list && *(int32_t *)((uint8_t *)list + 0xC) == 1);
}

static void self_test_otherev(void)
{
    static uint8_t self[REC_SIZE], extra[REC_SIZE], trig[0x40], live_a[0x100], live_b[0x100], list[0x20];
    FireCoreFn fc0 = firecore_orig;
    DispFn dp0 = disp_orig;
    E11TrigFilterFn tf0 = e11_trig_filter;
    int e5ok0 = g_e5_layout_ok;
    elog("self test: events 905-907 (otherev.c)");
    firecore_orig = t_oe_core; disp_orig = t_oe_disp; e11_trig_filter = t_oe_filter; g_e5_layout_ok = 1;
    memset(self, 0, sizeof self); memset(extra, 0, sizeof extra); memset(trig, 0, sizeof trig);

    /* fired after the base events only, with the same player and card */
    t_oe_core_n = 0;
    otherev_event(1, 307, extra, list);
    CHECK(t_oe_core_n == 1 && t_oe_core_ev == 905 && t_oe_core_player == 1 && t_oe_core_card == extra,
          "905 is fired after 307 with the same player and card");
    otherev_event(0, 192, extra, list);
    CHECK(t_oe_core_n == 2 && t_oe_core_ev == 907, "907 is fired after 192");
    otherev_event(0, 395, extra, list);
#if OE_FIRE_906_910
    CHECK(t_oe_core_n == 3 && t_oe_core_ev == 906, "906 is fired after 395");
    t_oe_core_n = 2;
#else
    CHECK(t_oe_core_n == 2, "906 is not fired after 395 (no row uses it, OE_FIRE_906_910 0)");
#endif
    otherev_event(0, 193, extra, list);
    otherev_event(0, 306, extra, list);
    otherev_event(0, 905, extra, list);
    CHECK(t_oe_core_n == 2, "905-907: nothing after other events (193, 306, 905)");
    g_e5_layout_ok = 0;
    otherev_event(0, 307, extra, list);
    otherev_event(0, 192, extra, list);
    CHECK(t_oe_core_n == 3 && t_oe_core_ev == 907, "905 / 906 need the E5 layout check, 907 does not");
    g_e5_layout_ok = 1;

    /* 905 / 906: the game's case of the base event, then not this card */
    LIVE(self) = live_a; LIVE(extra) = live_b; OWNER(self) = 0; OWNER(extra) = 0;
    *(uint16_t *)(trig + 0xC) = 905; t_oe_disp_r = 1;
    CHECK(otherev_dispatch(self, trig, 905, extra, NULL) == 1 && t_oe_disp_ev == 307 && t_oe_disp_word == 307 &&
          *(uint16_t *)(trig + 0xC) == 905, "905: case 307 with the trigger word 307, restored after");
    CHECK(disp_hook(self, trig, 905, extra, NULL) == 1, "905: also through the dispatcher hook");
    *(uint16_t *)(trig + 0xC) = 906;
    CHECK(otherev_dispatch(self, trig, 906, extra, NULL) == 1 && t_oe_disp_ev == 395 && t_oe_disp_word == 395,
          "906: case 395");
    LIVE(extra) = live_a;
    CHECK(otherev_dispatch(self, trig, 905, extra, NULL) == 0 && otherev_dispatch(self, trig, 906, extra, NULL) == 0,
          "905 / 906: the event card is this card -> no");
    LIVE(extra) = NULL;
    CHECK(otherev_dispatch(self, trig, 905, extra, NULL) == 0, "905: no live card -> no");
    LIVE(extra) = live_b; t_oe_disp_r = 0;
    CHECK(otherev_dispatch(self, trig, 905, extra, NULL) == 0, "905: the game's case 307 itself must match");
    t_oe_disp_r = 1;

    /* 907: your card + the trigger filters on the event card, no live card needed */
    LIVE(extra) = NULL; t_oe_filter_r = 1; t_oe_disp_n = 0;
    CHECK(otherev_dispatch(self, trig, 907, extra, NULL) == 1 && t_oe_disp_n == 0,
          "907: your card from the soul (no live card), filters pass -> matches, not through a game case");
    OWNER(extra) = 1;
    CHECK(otherev_dispatch(self, trig, 907, extra, NULL) == 0, "907: the opponent's card -> no");
    OWNER(extra) = 0; t_oe_filter_r = 0;
    CHECK(otherev_dispatch(self, trig, 907, extra, NULL) == 0, "907: the trigger filters reject the event card -> no");
    t_oe_filter_r = 1;
    CHECK(disp_hook(self, trig, 901, extra, NULL) == 0 && disp_hook(self, trig, 904, extra, NULL) == 0,
          "901 / 904: reserved, never match (908 / 909 too: oppbind.c)");

    /* 910: refired after 283 like 907 is after 192; the same dispatch (your card + trigger filters) */
    t_oe_core_n = 0;
    otherev_event(0, 283, extra, list);
#if OE_FIRE_906_910
    CHECK(t_oe_core_n == 1 && t_oe_core_ev == 910 && t_oe_core_card == extra, "910 is fired after 283 with the same card");
    g_e5_layout_ok = 0;
    otherev_event(0, 283, extra, list);
    CHECK(t_oe_core_n == 2 && t_oe_core_ev == 910, "910 does not need the E5 layout check");
    g_e5_layout_ok = 1;
#else
    CHECK(t_oe_core_n == 0, "910 is not fired after 283 (no row uses it, OE_FIRE_906_910 0)");
#endif
    OWNER(self) = 0; OWNER(extra) = 0; LIVE(extra) = NULL; t_oe_filter_r = 1; t_oe_disp_n = 0;
    CHECK(otherev_dispatch(self, trig, 910, extra, NULL) == 1 && t_oe_disp_n == 0, "910: your card placed on GC (no live card needed), filters pass -> matches");
    CHECK(disp_hook(self, trig, 910, extra, NULL) == 1, "910: also through the dispatcher hook");
    OWNER(extra) = 1;
    CHECK(otherev_dispatch(self, trig, 910, extra, NULL) == 0, "910: the opponent's card -> no");
    OWNER(extra) = 0;

    firecore_orig = fc0; disp_orig = dp0; e11_trig_filter = tf0; g_e5_layout_ok = e5ok0;
}
