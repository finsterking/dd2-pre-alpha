/* ---- DZ-BT10 worker E1 (merged into v10.6.7): trigger events 480-482 -----------------------------------------
 * #included by vgdd2_engine.c after display.c. No new hook site: the three events are fired from hooks that already
 * exist (history append 0x140150670, event core 0x140313200 in markers.c) and matched in the trigger dispatcher hook
 * (0x1402d5280). Everything is layout-checked at install (g_e1_layout_ok); on a mismatch the events are never fired
 * (their triggers never match) and one log line says so.
 *
 * The resolution store. Every act an ability's effect creates writes one history record of its own kind into the
 * store at hist+0x2540 (hist = game+0x6B0; the same list the effect context hist+0xD80 queries at +0x17C0, e.g. for
 * zone 0x1E "the revealed cards", 0x14014c770), through 0x1400c7810(act, kind, history flags) -> 0x1400c7480: record
 * (0xBD8) +0 kind, +8 copy of the effect source's record (live card at +0xD8), +0xBA0 the act's card records (count
 * +0xBAC, copies of 0xB98 at +0xBB8), +0xBC8 history flags (0x1400c8730: bit 0 = act flag 0x80 "by an ability"),
 * +0xBD0 the resolving ability (*(hist+0xD80) + 8). history_append merges a record into an older one with the same
 * source card / version / kind / flags / ability. Kinds used here (checked: these are the only writers):
 *     0  FightActAppendHand (actions 10 / 11, "put into hand"), state 3, after its cards reached the hand
 *     8  FightActRetreat (retire), after its per-card events (0x1403389e0, last call)
 *    28  FightActReveal, after its per-card events (0x14033a480; card records refreshed there, so a card revealed
 *        from the deck is at ePosition_Deck 8, or in ePosition_Look 21 with previous position 8 after a look)
 *
 *   event 480  "this card is revealed from your deck and put into your hand by the ability of your card" (Abloom in
 *              Paradise, Cead Mile Failte DZ-BT10/062 #1): for each card of a kind-0 record made by an ability whose
 *              card is now in the hand and which a kind-28 record of the same ability / source card shows revealed
 *              from the deck, fired to the card's owner with a fresh record of the card (in hand) as the event card
 *              and the record's source copy as the source (fire_event_source), so trigger filters test that card
 *              (filter 2 = name part 203 "Paradise"). Dispatcher: "this card" (subject_this_card 0x1402d7920, which
 *              also applies the trigger filters to the source) AND the source is the same player's card.
 *   event 481  "your vanguard is chosen by the ability of your card in your order zone" (Wrought Iron Soldier Dragon,
 *              Indomitable Axe Dragon DZ-BT10/021 #0, {AUTO}{Drop}): after the game's event 359 (fired by
 *              FightActAbilityActivate 0x14031a910 through fire_event_source for every card an ability chose, source =
 *              the effect source) for a card on VC (a D-Legion mate counts), the same event card and source list are
 *              passed to the event core again as 481, so every card of that player (drop included) can trigger.
 *              Dispatcher: the event card is this player's vanguard, the source is this player's card on
 *              ePosition_OrderZone 17 (the check case 359 makes, 0x1403195b0(source, 0x11)), and the trigger filters
 *              pass on the source (trigger_filter_apply 0x1400b2510; e.g. filter 1 = "Wrought Iron Workshop of Burning
 *              Flames" 12306). Test the chosen vanguard itself with a step condition on zone 0x2E0000 (the triggering
 *              card), e.g. kind 5 + filter 2 (name part) + filter 18 (grade >= 3).
 *   event 482  "this unit is retired from GC by an ability" in the shape of the game's 301 ("retired from RC by the
 *              ability of your vanguard"; Sploosh Cutter Dragon DZ-BT10/002 #2 has both as triggers, joined by OR): for
 *              each card of a kind-8 record made by an ability that was a guardian (the game's own GC test of the
 *              retire events, 0x140119ff0, on the same records), fired to its owner with a fresh record of the card and
 *              the source copy. Dispatcher: the game's case 301 itself (trigger event word set to 301 for the call, so
 *              the event high half / grade compare on the source is honoured exactly as for 301: source live, same
 *              player, on VC, grade; then "this card" with the trigger filters).
 *   483-489    reserved for E1, never match.
 * Trigger filters on 480 / 482 test the SOURCE (as for every event fired with one). The kind-28 check uses the whole
 * store (records merge), so a card revealed earlier by the same ability and source card counts as revealed; no card
 * puts a card into hand from the deck without revealing it in the same resolution, so this never matters today. */
#define E1_EV_REVEALED_TO_HAND 480
#define E1_EV_VG_CHOSEN_ORDER  481
#define E1_EV_RETIRED_GC       482
#define E1_EV_LAST             489      /* 483 inside this range is vintage Legion's (legion.c): disp_hook answers it first (v10.6.74) */
#define E1_BASE_CHOSEN_ORDER   359      /* this unit is chosen by the ability of a card in your order zone */
#define E1_BASE_RETIRED_BY_VG  301      /* this unit is retired from RC by the ability of your vanguard */
#define E1_STORE               0x2540   /* resolution store, relative to hist (game + 0x6B0) */
#define E1_KIND_TO_HAND        0
#define E1_KIND_RETIRE         8
#define E1_KIND_REVEAL         28
#define E1_POS_GC              7
#define E1_POS_DECK            8
#define E1_POS_HAND            9
#define E1_POS_ORDER_ZONE      17
#define HREC_FLAGS(r)          (*(uint32_t *)((r) + 0xBC8))
#define HREC_ABILITY(r)        (*(void **)((r) + 0xBD0))
#define HREC_SRC(r)            ((r) + 8)
#define E1_LIST_N(l)           (*(int32_t *)((uint8_t *)(l) + 0xC))
#define E1_LIST_REC(l, i)      (*(uint8_t **)((uint8_t *)(l) + 0x18) + (size_t)(i) * REC_SIZE)

typedef uint8_t (*TrigFilterFn)(void *list, uint8_t *filters);
static TrigFilterFn e1_trig_filter;        /* trigger_filter_apply 0x1400b2510(source list, trig + 0x14) */
static RecTestFn e1_rec_is_guardian;       /* 0x140119ff0(record): was on GC (record_in_zone(fighter, rec, 3)) */
static int g_e1_layout_ok, g_e1_logs;

static void e1_log_fire(uint16_t ev, uint8_t *card, uint8_t *src)
{
    if (g_e1_logs++ < 60)
        elog("DZ-BT10 E1: event %u for card %u (player %u, position %u), source %u", ev,
             LIVE(card) ? FC_ID(LIVE(card)) : 0, OWNER(card), POS(card), src && LIVE(src) ? FC_ID(LIVE(src)) : 0);
}

/* A kind-28 (reveal) record of the same ability and source card in the store shows `card` revealed from the deck. */
static int e1_revealed_from_deck(uint8_t *store, void *ability, void *src_live, void *card)
{
    int i, j, n = *(int32_t *)(store + 0xC), k;
    uint8_t **recs = *(uint8_t ***)(store + 0x18);
    if (!recs || n <= 0) return 0;
    if (n > 1024) n = 1024;
    for (i = n - 1; i >= 0; i--) {
        uint8_t *r = recs[i], *c;
        if (!r || HREC_TYPE(r) != E1_KIND_REVEAL || HREC_ABILITY(r) != ability || HREC_SRC_LIVE(r) != src_live) continue;
        k = HREC_COUNT(r);
        c = HREC_CARDS(r);
        for (j = 0; c && j < k && j < 256; j++, c += REC_SIZE)
            if (LIVE(c) == card && (POS(c) == E1_POS_DECK || (PREV_POS(c) == E1_POS_DECK && POS(c) > 14))) return 1;
    }
    return 0;
}

/* From hist_append_hook (after the game appended `rec` to `list`). */
static void dzbt10_e1_history(uint8_t *list, uint8_t *rec)
{
    uint8_t *g = game(), *c;
    uint16_t kind;
    int i, n;
    if (!g_e1_layout_ok || !g || !list || !rec || list != g + 0x6B0 + E1_STORE) return;
    kind = HREC_TYPE(rec);
    if (kind != E1_KIND_TO_HAND && kind != E1_KIND_RETIRE) return;
    if (!(HREC_FLAGS(rec) & 1) || !HREC_SRC_LIVE(rec)) return;          /* by a card's ability */
    n = HREC_COUNT(rec);
    c = HREC_CARDS(rec);
    for (i = 0; c && i < n && i < 64; i++, c += REC_SIZE) {
        uint8_t fresh[0xBA0];
        void *live = LIVE(c);
        if (!live) continue;
        if (kind == E1_KIND_TO_HAND) {
            rec_init(fresh, live);
            if (POS(fresh) != E1_POS_HAND) continue;
            if (!e1_revealed_from_deck(list, HREC_ABILITY(rec), HREC_SRC_LIVE(rec), live)) continue;
            e1_log_fire(E1_EV_REVEALED_TO_HAND, fresh, HREC_SRC(rec));
            fire_event_src(OWNER(fresh), E1_EV_REVEALED_TO_HAND, fresh, HREC_SRC(rec));
        } else {
            if (!e1_rec_is_guardian(c)) continue;
            rec_init(fresh, live);
            e1_log_fire(E1_EV_RETIRED_GC, fresh, HREC_SRC(rec));
            fire_event_src(OWNER(fresh), E1_EV_RETIRED_GC, fresh, HREC_SRC(rec));
        }
    }
}

/* From the event core hook (markers.c), after the game's own dispatch of `ev`. */
static void dzbt10_e1_event(uint16_t player, uint16_t ev, uint8_t *card, void *list)
{
    if (ev != E1_BASE_CHOSEN_ORDER || !g_e1_layout_ok || !card || !list || !firecore_orig) return;
    if (OWNER(card) != player || !rec_on_vc(card)) return;
    if (E1_LIST_N(list) > 0) e1_log_fire(E1_EV_VG_CHOSEN_ORDER, card, E1_LIST_REC(list, 0));
    firecore_orig(player, E1_EV_VG_CHOSEN_ORDER, card, list);
}

/* From disp_hook for events 480-489 (trig = &trigger.card: +0xC event, +0xE high half, +0x10 grade, +0x14 filters). */
static uint8_t dzbt10_e1_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    uint8_t r = 0;
    if (!g_e1_layout_ok || !self || !trig) return 0;
    GUARDED("DZ-BT10 E1 trigger", {
        uint8_t *src = list && E1_LIST_N(list) > 0 ? E1_LIST_REC(list, 0) : NULL;
        if (ev == E1_EV_REVEALED_TO_HAND) {
            r = (uint8_t)(src && OWNER(src) == OWNER(self) && subj_this_card(self, trig, extra, list));
        } else if (ev == E1_EV_VG_CHOSEN_ORDER) {
            r = (uint8_t)(src && extra && OWNER(extra) == OWNER(self) && rec_on_vc(extra) && LIVE(src) &&
                          OWNER(src) == OWNER(self) && POS(src) == E1_POS_ORDER_ZONE && e1_trig_filter(list, trig + 0x14));
        } else if (ev == E1_EV_RETIRED_GC) {
            uint16_t word = *(uint16_t *)(trig + 0xC);
            *(uint16_t *)(trig + 0xC) = E1_BASE_RETIRED_BY_VG;     /* the grade switch reads the trigger's event */
            __try { r = disp_orig(self, trig, E1_BASE_RETIRED_BY_VG, extra, list); }
            __finally { *(uint16_t *)(trig + 0xC) = word; }
        }
    })
    return r;
}

/* The game code the events above mirror: the writers and their kinds, the record layout, the GC test of the retire
 * events, event 359's fire, the store the effect context queries. */
static int e1_call_to(uintptr_t site, uintptr_t target)
{
    uint8_t *p = RVA(site);
    return p[0] == 0xE8 && p + 5 + *(int32_t *)(p + 1) == RVA(target);
}

static void install_dzbt10_e1(void)
{
    static const uint8_t hand_bytes[] = {0x33, 0xd2, 0x44, 0x8b, 0xc0, 0x48, 0x8b, 0xcb, 0x8b, 0xe8};   /* 0x14032de00 */
    static const uint8_t retire_bytes[] = {0xba, 0x08, 0x00, 0x00, 0x00, 0x45, 0x8b, 0xc7, 0x49, 0x8b, 0xce}; /* 0x140339061 */
    static const uint8_t reveal_bytes[] = {0xba, 0x1c, 0x00, 0x00, 0x00, 0x45, 0x8b, 0xc7, 0x48, 0x8b, 0xcf}; /* 0x14033a5dd */
    static const uint8_t layout_bytes[] = {0x8b, 0x84, 0x24, 0x38, 0x0c, 0x00, 0x00, 0x89, 0x84, 0x24, 0xe8, 0x0b, 0x00,
                                           0x00, 0x48, 0x8b, 0x84, 0x24, 0x30, 0x0c, 0x00, 0x00, 0x48, 0x89, 0x84, 0x24,
                                           0xf0, 0x0b, 0x00, 0x00};                                      /* 0x1400c74e5 */
    static const uint8_t store_bytes[] = {0x48, 0x8d, 0x8d, 0x40, 0x25, 0x00, 0x00};                    /* 0x1400c753c */
    static const uint8_t ctx_bytes[] = {0x8b, 0x83, 0xcc, 0x17, 0x00, 0x00};                            /* 0x14014c79d */
    static const uint8_t chosen_bytes[] = {0x0f, 0xb7, 0x4b, 0x04, 0xba, 0x67, 0x01, 0x00, 0x00, 0x4d, 0x8b, 0xcf,
                                           0x4c, 0x8b, 0xc3};                                           /* 0x14031aa2e */
    static const uint8_t guardian_bytes[] = {0x40, 0x53, 0x48, 0x83, 0xec, 0x20, 0x83, 0xb9, 0x24, 0x03, 0x00, 0x00,
                                             0x01, 0x48, 0x8b, 0xd9};                                   /* 0x140119ff0 */
    static const uint8_t order_bytes[] = {0x66, 0x39, 0x51, 0x10, 0x0f, 0x94, 0xc0, 0xc3};             /* 0x1403195b0 */
    e1_trig_filter = (TrigFilterFn)RVA(0x1400b2510);
    e1_rec_is_guardian = (RecTestFn)RVA(0x140119ff0);
    g_e1_layout_ok = memcmp(RVA(0x14032de00), hand_bytes, sizeof hand_bytes) == 0 && e1_call_to(0x14032de0a, 0x1400c7810) &&
                     memcmp(RVA(0x140339061), retire_bytes, sizeof retire_bytes) == 0 && e1_call_to(0x14033906c, 0x1400c7810) &&
                     memcmp(RVA(0x14033a5dd), reveal_bytes, sizeof reveal_bytes) == 0 && e1_call_to(0x14033a5e8, 0x1400c7810) &&
                     e1_call_to(0x1400c78bd, 0x1400c7480) &&
                     memcmp(RVA(0x1400c74e5), layout_bytes, sizeof layout_bytes) == 0 &&
                     memcmp(RVA(0x1400c753c), store_bytes, sizeof store_bytes) == 0 && e1_call_to(0x1400c7548, 0x140150670) &&
                     memcmp(RVA(0x14014c79d), ctx_bytes, sizeof ctx_bytes) == 0 &&
                     memcmp(RVA(0x14031aa2e), chosen_bytes, sizeof chosen_bytes) == 0 && e1_call_to(0x14031aa3d, 0x140312ed0) &&
                     memcmp(RVA(0x140119ff0), guardian_bytes, sizeof guardian_bytes) == 0 &&
                     e1_call_to(0x140339010, 0x140119ff0) && memcmp(RVA(0x1403195b0), order_bytes, sizeof order_bytes) == 0;
    if (!g_e1_layout_ok) elog("DZ-BT10 E1 events 480-482: unexpected bytes in the game's history / chosen-card code, disabled");
}

/* ---- self test ------------------------------------------------------------------------------------------------ */
static int t_e1_fires, t_e1_core, t_e1_disp_word, t_e1_disp_ev, t_e1_filter_ok = 1;
static uint16_t t_e1_ev, t_e1_player, t_e1_card_pos;
static void *t_e1_card_live;
static uint8_t *t_e1_card, *t_e1_src;
static void *t_e1_list;
static void t_e1_fire_src(uint16_t p, uint16_t ev, uint8_t *card, uint8_t *src)
{
    t_e1_fires++; t_e1_player = p; t_e1_ev = ev; t_e1_card = card; t_e1_src = src;
    t_e1_card_live = LIVE(card); t_e1_card_pos = POS(card);          /* `card` is the caller's stack record */
}
static uint64_t t_e1_core_fn(uint16_t p, uint16_t ev, uint8_t *card, void *list)
{
    t_e1_core++; t_e1_player = p; t_e1_ev = ev; t_e1_card = card; t_e1_list = list; return 0;
}
/* fake live card: +0x0C player, +0x18 id, +0x20 zone (= record POS here) */
static void *t_e1_rec_init(uint8_t *dst, void *live)
{
    memset(dst, 0, REC_SIZE);
    if (live) {
        LIVE(dst) = live;
        OWNER(dst) = *(uint16_t *)((uint8_t *)live + 0xC);
        POS(dst) = *(uint16_t *)((uint8_t *)live + 0x20);
    }
    return dst;
}
static uint8_t t_e1_guardian(uint8_t *rec) { return rec[0x100] == 1; }
static uint8_t t_e1_subj(uint8_t *self, uint8_t *trig, uint8_t *extra, void *list)
{
    (void)trig; (void)list; return extra && LIVE(extra) == LIVE(self);
}
static uint8_t t_e1_filter(void *list, uint8_t *filters) { (void)list; (void)filters; return (uint8_t)t_e1_filter_ok; }
static uint8_t t_e1_disp(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    (void)self; (void)extra; (void)list; t_e1_disp_ev = ev; t_e1_disp_word = *(uint16_t *)(trig + 0xC); return 7;
}
static void *t_e1_hist_append(uint8_t *list, uint8_t *rec) { (void)list; (void)rec; return NULL; }

static void self_test_dzbt10_e1(void)
{
    static uint8_t g[0x4000], hand_rec[0xBD8], reveal_rec[0xBD8], retire_rec[0xBD8], cards_h[2 * REC_SIZE],
        cards_v[2 * REC_SIZE], cards_r[2 * REC_SIZE], live_a[0x100], live_b[0x100], live_src[0x100], self[REC_SIZE],
        trig[0x40], vg[REC_SIZE], src_list_recs[REC_SIZE], src_list[0x20], ability_a[8], ability_b[8];
    static uint8_t *store_ptrs[4];
    FireSrcFn fs0 = fire_event_src; RecInitFn ri0 = rec_init; RecTestFn gd0 = e1_rec_is_guardian; SubjFn sj0 = subj_this_card;
    TrigFilterFn tf0 = e1_trig_filter; DispFn d0 = disp_orig; FireCoreFn fc0 = firecore_orig; HistAppendFn ha0 = hist_append_orig;
    int ok0 = g_e1_layout_ok;
    uint8_t *store = g + 0x6B0 + E1_STORE;
    CHECK(g_e1_layout_ok && e1_trig_filter == (TrigFilterFn)RVA(0x1400b2510),
          "E1: the exe's history writers (kinds 0 / 8 / 28), record layout, store and chosen-card event code match");
    fire_event_src = t_e1_fire_src; rec_init = t_e1_rec_init; e1_rec_is_guardian = t_e1_guardian; subj_this_card = t_e1_subj;
    e1_trig_filter = t_e1_filter; disp_orig = t_e1_disp; firecore_orig = t_e1_core_fn; hist_append_orig = t_e1_hist_append;
    g_test_game = g; g_e1_layout_ok = 1;
    /* live cards: a = Cead Mile Failte (player 0, now in hand), b = another card (player 0), src = Nannaclir */
    *(uint16_t *)(live_a + 0xC) = 0; *(uint32_t *)(live_a + 0x18) = 10562; *(uint16_t *)(live_a + 0x20) = E1_POS_HAND;
    *(uint16_t *)(live_b + 0xC) = 0; *(uint32_t *)(live_b + 0x18) = 10537; *(uint16_t *)(live_b + 0x20) = E1_POS_HAND;
    *(uint16_t *)(live_src + 0xC) = 0; *(uint32_t *)(live_src + 0x18) = 10513;
    /* store: one reveal record (a revealed from the Look zone after a look: position 21, previous 8) */
    memset(reveal_rec, 0, sizeof reveal_rec);
    HREC_TYPE(reveal_rec) = E1_KIND_REVEAL; HREC_ABILITY(reveal_rec) = ability_a; LIVE(HREC_SRC(reveal_rec)) = live_src;
    HREC_COUNT(reveal_rec) = 1; HREC_CARDS(reveal_rec) = cards_v;
    LIVE(cards_v) = live_a; POS(cards_v) = 21; PREV_POS(cards_v) = E1_POS_DECK;
    store_ptrs[0] = reveal_rec;
    *(int32_t *)(store + 0xC) = 1; *(uint8_t ***)(store + 0x18) = store_ptrs;
    /* the AppendHand record: a and b put into hand by the ability (flags bit 0) */
    memset(hand_rec, 0, sizeof hand_rec);
    HREC_TYPE(hand_rec) = E1_KIND_TO_HAND; HREC_FLAGS(hand_rec) = 1; HREC_ABILITY(hand_rec) = ability_a;
    OWNER(HREC_SRC(hand_rec)) = 0; LIVE(HREC_SRC(hand_rec)) = live_src;
    HREC_COUNT(hand_rec) = 2; HREC_CARDS(hand_rec) = cards_h;
    LIVE(cards_h) = live_a; LIVE(cards_h + REC_SIZE) = live_b;

    t_e1_fires = 0;
    dzbt10_e1_history(store, hand_rec);
    CHECK(t_e1_fires == 1 && t_e1_ev == 480 && t_e1_player == 0 && t_e1_card_live == live_a && t_e1_card_pos == E1_POS_HAND &&
          t_e1_src == HREC_SRC(hand_rec), "480: the revealed card put into hand (fresh record, source = the ability's card), not the other");
    t_e1_fires = 0;
    hist_append_hook(store, hand_rec);
    CHECK(t_e1_fires == 1 && t_e1_ev == 480, "480 through the history append hook");
    t_e1_fires = 0;
    dzbt10_e1_history(g + 0x6B0 + 0x10, hand_rec);
    CHECK(t_e1_fires == 0, "480: not for a record in another history list");
    POS(cards_v) = E1_POS_DECK; PREV_POS(cards_v) = 0; t_e1_fires = 0;
    dzbt10_e1_history(store, hand_rec);
    CHECK(t_e1_fires == 1, "480: revealed straight from the deck (position 8) counts");
    POS(cards_v) = E1_POS_HAND; PREV_POS(cards_v) = E1_POS_DECK; t_e1_fires = 0;
    dzbt10_e1_history(store, hand_rec);
    CHECK(t_e1_fires == 0, "480: revealed from hand (it came from the deck earlier) does not count");
    POS(cards_v) = 21; PREV_POS(cards_v) = E1_POS_DECK;
    HREC_ABILITY(reveal_rec) = ability_b; t_e1_fires = 0;
    dzbt10_e1_history(store, hand_rec);
    CHECK(t_e1_fires == 0, "480: revealed by another ability does not count");
    HREC_ABILITY(reveal_rec) = ability_a; LIVE(HREC_SRC(reveal_rec)) = live_b; t_e1_fires = 0;
    dzbt10_e1_history(store, hand_rec);
    CHECK(t_e1_fires == 0, "480: revealed by another card's ability does not count");
    LIVE(HREC_SRC(reveal_rec)) = live_src;
    HREC_FLAGS(hand_rec) = 0; t_e1_fires = 0;
    dzbt10_e1_history(store, hand_rec);
    CHECK(t_e1_fires == 0, "480: not when put into hand other than by an ability");
    HREC_FLAGS(hand_rec) = 1;
    *(uint16_t *)(live_a + 0x20) = 11; t_e1_fires = 0;
    dzbt10_e1_history(store, hand_rec);
    CHECK(t_e1_fires == 0, "480: not when the card is no longer in hand");
    *(uint16_t *)(live_a + 0x20) = E1_POS_HAND;
    g_e1_layout_ok = 0; t_e1_fires = 0;
    dzbt10_e1_history(store, hand_rec);
    CHECK(t_e1_fires == 0, "480: off when the layout check failed");
    g_e1_layout_ok = 1;

    /* 482: the retire record (by an ability): card a was a guardian, b a rear-guard */
    memset(retire_rec, 0, sizeof retire_rec);
    HREC_TYPE(retire_rec) = E1_KIND_RETIRE; HREC_FLAGS(retire_rec) = 1; LIVE(HREC_SRC(retire_rec)) = live_src;
    HREC_COUNT(retire_rec) = 2; HREC_CARDS(retire_rec) = cards_r;
    LIVE(cards_r) = live_a; cards_r[0x100] = 1; LIVE(cards_r + REC_SIZE) = live_b; cards_r[REC_SIZE + 0x100] = 0;
    *(uint16_t *)(live_a + 0x20) = 11; t_e1_fires = 0;
    dzbt10_e1_history(store, retire_rec);
    CHECK(t_e1_fires == 1 && t_e1_ev == 482 && t_e1_card_live == live_a && t_e1_card_pos == 11 && t_e1_src == HREC_SRC(retire_rec),
          "482: the guardian retired by an ability (fresh record in drop), not the rear-guard");
    HREC_FLAGS(retire_rec) = 0; t_e1_fires = 0;
    dzbt10_e1_history(store, retire_rec);
    CHECK(t_e1_fires == 0, "482: not for a retire other than by an ability (end of battle)");
    HREC_FLAGS(retire_rec) = 1; HREC_TYPE(retire_rec) = 9; t_e1_fires = 0;
    dzbt10_e1_history(store, retire_rec);
    CHECK(t_e1_fires == 0, "482/480: other record kinds are ignored");

    /* 481: after event 359 for a vanguard */
    memset(vg, 0, sizeof vg); OWNER(vg) = 1; POS(vg) = 1; LIVE(vg) = live_b;
    memset(src_list_recs, 0, sizeof src_list_recs); OWNER(src_list_recs) = 1; POS(src_list_recs) = E1_POS_ORDER_ZONE;
    LIVE(src_list_recs) = live_src;
    memset(src_list, 0, sizeof src_list); E1_LIST_N(src_list) = 1; *(uint8_t **)(src_list + 0x18) = src_list_recs;
    t_e1_core = 0;
    dzbt10_e1_event(1, 359, vg, src_list);
    CHECK(t_e1_core == 1 && t_e1_ev == 481 && t_e1_player == 1 && t_e1_card == vg && t_e1_list == src_list,
          "481 after 359 for the chosen vanguard, same event card and source list");
    POS(vg) = 3; t_e1_core = 0;
    dzbt10_e1_event(1, 359, vg, src_list);
    CHECK(t_e1_core == 0, "481: not for a chosen rear-guard");
    POS(vg) = 1; REC_FLAGS(vg) = ATTACHED_FLAG; t_e1_core = 0;
    dzbt10_e1_event(1, 359, vg, src_list);
    CHECK(t_e1_core == 0, "481: not for an attached (non D-Legion) unit on VC");
    REC_FLAGS(vg) = 0; t_e1_core = 0;
    dzbt10_e1_event(1, 31, vg, src_list);
    dzbt10_e1_event(1, 481, vg, src_list);
    CHECK(t_e1_core == 0, "481: only after 359 (no recursion on its own fire)");
    /* dispatcher: 481 */
    memset(self, 0, sizeof self); OWNER(self) = 1; POS(self) = 11; LIVE(self) = live_a;
    memset(trig, 0, sizeof trig);
    CHECK(dzbt10_e1_dispatch(self, trig, 481, vg, src_list) == 1 && disp_hook(self, trig, 481, vg, src_list) == 1,
          "481: your vanguard chosen by your order-zone card's ability (also through the dispatcher hook)");
    t_e1_filter_ok = 0;
    CHECK(dzbt10_e1_dispatch(self, trig, 481, vg, src_list) == 0, "481: the trigger filters on the source must pass");
    t_e1_filter_ok = 1; POS(src_list_recs) = 3;
    CHECK(dzbt10_e1_dispatch(self, trig, 481, vg, src_list) == 0, "481: the source must be in the order zone");
    POS(src_list_recs) = E1_POS_ORDER_ZONE; OWNER(src_list_recs) = 0;
    CHECK(dzbt10_e1_dispatch(self, trig, 481, vg, src_list) == 0, "481: not by your opponent's card");
    OWNER(src_list_recs) = 1; OWNER(vg) = 0;
    CHECK(dzbt10_e1_dispatch(self, trig, 481, vg, src_list) == 0, "481: not your opponent's vanguard");
    OWNER(vg) = 1; POS(vg) = 4;
    CHECK(dzbt10_e1_dispatch(self, trig, 481, vg, src_list) == 0, "481: the event card must be a vanguard");
    POS(vg) = 1;
    CHECK(dzbt10_e1_dispatch(self, trig, 481, vg, NULL) == 0, "481: no source -> no");
    /* dispatcher: 480 = this card + your card */
    OWNER(src_list_recs) = 1; LIVE(vg) = live_a;
    CHECK(dzbt10_e1_dispatch(self, trig, 480, vg, src_list) == 1, "480: this card, by your card's ability");
    LIVE(vg) = live_b;
    CHECK(dzbt10_e1_dispatch(self, trig, 480, vg, src_list) == 0, "480: another card");
    LIVE(vg) = live_a; OWNER(src_list_recs) = 0;
    CHECK(dzbt10_e1_dispatch(self, trig, 480, vg, src_list) == 0, "480: not by your opponent's card");
    OWNER(src_list_recs) = 1;
    /* dispatcher: 482 = the game's case 301, with the trigger's event word 301 for the call */
    *(uint16_t *)(trig + 0xC) = 482; *(uint16_t *)(trig + 0xE) = 1; t_e1_disp_ev = 0;
    CHECK(dzbt10_e1_dispatch(self, trig, 482, vg, src_list) == 7 && t_e1_disp_ev == 301 && t_e1_disp_word == 301 &&
          *(uint16_t *)(trig + 0xC) == 482 && *(uint16_t *)(trig + 0xE) == 1,
          "482: the game's case 301 (trigger event word 301 during the call, restored, grade half kept)");
    CHECK(disp_hook(self, trig, 482, vg, src_list) == 7, "482 through the dispatcher hook (before the 0x1xx markers)");
    CHECK(dzbt10_e1_dispatch(self, trig, 483, vg, src_list) == 0 && disp_hook(self, trig, 489, vg, src_list) == 0,
          "483-489 (reserved) never match");
    g_e1_layout_ok = 0;
    CHECK(dzbt10_e1_dispatch(self, trig, 481, vg, src_list) == 0, "481: off when the layout check failed");

    g_test_game = NULL; g_e1_layout_ok = ok0;
    fire_event_src = fs0; rec_init = ri0; e1_rec_is_guardian = gd0; subj_this_card = sj0; e1_trig_filter = tf0;
    disp_orig = d0; firecore_orig = fc0; hist_append_orig = ha0;
}
