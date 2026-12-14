/* ---- v10.6.152: G-BT01 (gbt01.c, ours; mod vintage_g_bt01, a vgsim test set NOT installed when this was written) ---
 * #included from vgdd2_engine.c after namesel.c (uses game, fire_event, rec_init, ns_chosen_list, card_power, GUARDED,
 * CHECK, elog, g_test_game).
 *
 *   filter 903  the candidate's current power is less than or equal to the current power of the FIRST card chosen in
 *               select 0 (the list namesel.c reads: sub_14014cb40(hist+0xd80, 0), records of 0xB98, live card at +0xD0);
 *               nothing chosen -> matches nothing. G-BT01/036 Muscle Shriek #1, G-BT01/080 Mu-sashi #0: "choose one of
 *               your rear-guards, ... choose one of your opponent's rear-guards with power less than or equal to that
 *               unit's power, and retire it" (step 0 chooses + remembers, step 1 selects on 0x3000e with filter 903).
 *   event 911   "when your opponent's rear-guard is put into his or her deck due to an effect from one of your other
 *               cards" (G-BT01/099 Summit Crest Gear Wolf): from hist_append_hook, a record of type 18
 *               (eFightTurnDataKind_SelfRearguardPutDeckBottom) appended to a player's turn list (h+0x10 / h+0x38) whose
 *               source belongs to the other player fires 911 to that other player, once per card of the record, the
 *               card being the event card. Dispatcher: the holder is that player's card and not the source card.
 *               shortcut: deck-bottom records only (type 18); "put on top" / shuffled in are not seen. Every G-BT01
 *               deck-put is to the bottom; add the other record types when a card puts rear-guards on top. */

#define GBT_FILTER_POWER_LE_CHOSEN 903
#define GBT_EV_OPP_RG_TO_DECK 911
#define GBT_HIST_RG_DECK_BOTTOM 18

static void *g_gbt_src_live;                 /* the source card of the record being fired (dispatcher: "other" cards) */
static int g_gbt_logs;

static void gbt01_fight_reset(void) { g_gbt_logs = 0; g_gbt_src_live = NULL; }

/* filter 903 from recpair_hook / pairbuild_hook / criteval_hook (card = the live card) */
static uint8_t gbt01_filter(void *card, int32_t type, int32_t value)
{
    uint8_t r = 0;
    (void)value;
    GUARDED("filter 903", {
        uint8_t *g = game(), *list = NULL, *recs = NULL;
        void *chosen = NULL;
        if (card && g && type == GBT_FILTER_POWER_LE_CHOSEN) list = ns_chosen_list(g, 0);
        if (list && *(int32_t *)(list + 0xC) >= 1) recs = *(uint8_t **)(list + 0x18);
        if (recs) chosen = *(void **)(recs + 0xD0);
        if (chosen && card_power) r = (uint8_t)(card_power(card) <= card_power(chosen));
    })
    return r;
}

/* From hist_append_hook (after the game appended `rec` to `list`). */
static void gbt01_history(uint8_t *list, uint8_t *rec)
{
    uint8_t *g = game(), *h, *c;
    int p, i, n;
    uint16_t so;
    if (!g || !list || !rec || HREC_TYPE(rec) != GBT_HIST_RG_DECK_BOTTOM) return;
    h = g + 0x6B0;
    p = list == h + 0x10 ? 0 : list == h + 0x38 ? 1 : -1;
    so = HREC_SRC_OWNER(rec);
/* v10.6.158 G-era piece (2026-11-14; installed from v10.6.199): event 913 "your rear-guard is put into your deck due to an effect
                      from one of your cards" (G-BT03/016 Yasuie): the same record, its source YOURS, to you; holder: your card */
    if (p >= 0 && so == p && HREC_SRC_LIVE(rec)) {
        int k, m = HREC_COUNT(rec);
        uint8_t *cc = HREC_CARDS(rec);
        for (k = 0; cc && k < m && k < 16; k++, cc += REC_SIZE) {
            uint8_t fresh2[0xBA0];
            void *live2 = LIVE(cc);
            if (!live2 || OWNER(cc) != p) continue;
            rec_init(fresh2, live2);
            if (g_gbt_logs++ < 30) elog("event 913: card %u of player %u to the deck bottom by its own player's card", FC_ID(live2), p);
            fire_event((uint16_t)p, 913, fresh2);
        }
        return;
    }
    if (p < 0 || so > 1 || so == p || !HREC_SRC_LIVE(rec)) return;   /* the other player's card put it there */
    n = HREC_COUNT(rec);
    c = HREC_CARDS(rec);
    for (i = 0; c && i < n && i < 16; i++, c += REC_SIZE) {
        uint8_t fresh[0xBA0];
        void *live = LIVE(c);
        if (!live || OWNER(c) != p) continue;
        rec_init(fresh, live);
        if (g_gbt_logs++ < 30) elog("event 911: card %u of player %u to the deck bottom by player %u's card", FC_ID(live), p, so);
        g_gbt_src_live = HREC_SRC_LIVE(rec);
        fire_event(so, GBT_EV_OPP_RG_TO_DECK, fresh);
        g_gbt_src_live = NULL;
    }
}

/* From disp_hook for event 911 */
static uint8_t gbt01_dispatch(uint8_t *self, uint8_t *extra)
{
    uint8_t r = 0;
    GUARDED("event 911 trigger", {
        r = (uint8_t)(self && extra && OWNER(self) <= 1 && OWNER(extra) <= 1 && OWNER(self) != OWNER(extra) &&
                      (!g_gbt_src_live || LIVE(self) != g_gbt_src_live));
    })
    return r;
}

/* ---- self test -------------------------------------------------------------------------------------------- */
static int t_gbt_fires;
static uint16_t t_gbt_player, t_gbt_ev;
static void t_gbt_fire(uint16_t player, uint16_t ev, uint8_t *card) { (void)card; t_gbt_fires++; t_gbt_player = player; t_gbt_ev = ev; }
static int32_t t_gbt_power(void *card) { return *(int32_t *)((uint8_t *)card + 0x100); }
static void *t_gbt_rec_init(uint8_t *out, void *live) { memset(out, 0, 0xBA0); *(void **)(out + 0xD0) = live; *(uint16_t *)(out + 4) = *(uint16_t *)((uint8_t *)live + 0xC); return out; }

static void self_test_gbt01(void)
{
    static uint8_t g[0x4000], hist_lists[0x100], list0[0x40], rec[0xC00], cards[REC_SIZE * 2], live_a[0x200], live_b[0x200], chosen[0x200];
    static uint8_t chosen_rec[REC_SIZE];
    FireFn f0 = fire_event; PowerFn p0 = card_power; RecInitFn r0 = rec_init;
    uint8_t *tg0 = g_test_game;
    elog("self test: filter 903 / event 911 (gbt01.c)");
    memset(g, 0, sizeof g); memset(hist_lists, 0, sizeof hist_lists); memset(list0, 0, sizeof list0);
    g_test_game = g; card_power = t_gbt_power; fire_event = t_gbt_fire; rec_init = t_gbt_rec_init;
    /* filter 903: select 0 chose `chosen` (power 9000) */
    *(uint8_t ***)(g + 0x6B0 + 0xD80 + 0xBB0) = (uint8_t **)hist_lists;
    *(uint8_t **)hist_lists = list0;
    *(int32_t *)(list0 + 0xC) = 1; *(uint8_t **)(list0 + 0x18) = chosen_rec; *(void **)(chosen_rec + 0xD0) = chosen;
    *(int32_t *)(chosen + 0x100) = 9000;
    *(int32_t *)(live_a + 0x100) = 9000; *(int32_t *)(live_b + 0x100) = 11000;
    CHECK(gbt01_filter(live_a, 903, 0) == 1 && gbt01_filter(live_b, 903, 0) == 0, "903: power 9000 <= 9000 passes, 11000 does not");
    *(int32_t *)(list0 + 0xC) = 0;
    CHECK(gbt01_filter(live_a, 903, 0) == 0, "903: nothing chosen -> nothing matches");
    CHECK(gbt01_filter(live_a, 999, 0) == 0, "903: other filter type -> 0");
    /* event 911: player 0's rear-guard to the deck bottom, source = player 1's card */
    memset(rec, 0, sizeof rec); memset(cards, 0, sizeof cards);
    HREC_TYPE(rec) = GBT_HIST_RG_DECK_BOTTOM; HREC_COUNT(rec) = 1; HREC_CARDS(rec) = cards;
    *(uint16_t *)(rec + 0xC) = 1; HREC_SRC_LIVE(rec) = live_b;
    *(uint16_t *)(cards + 4) = 0; *(void **)(cards + 0xD0) = live_a; *(uint16_t *)(live_a + 0xC) = 0;
    t_gbt_fires = 0;
    gbt01_history(g + 0x6B0 + 0x10, rec);
    CHECK(t_gbt_fires == 1 && t_gbt_player == 1 && t_gbt_ev == 911, "911: fired once to the source's player");
    t_gbt_fires = 0;
    *(uint16_t *)(rec + 0xC) = 0;
    gbt01_history(g + 0x6B0 + 0x10, rec);
    CHECK(t_gbt_fires == 1 && t_gbt_ev == 913 && t_gbt_player == 0, "913: the owner's own card put it there -> 913 to the owner, no 911");
    t_gbt_fires = 0;
    *(uint16_t *)(rec + 0xC) = 1; HREC_TYPE(rec) = 20;
    gbt01_history(g + 0x6B0 + 0x10, rec);
    CHECK(t_gbt_fires == 0, "911: other record types are ignored");
    HREC_TYPE(rec) = GBT_HIST_RG_DECK_BOTTOM;
    gbt01_history(g + 0x6B0 + 0x2540, rec);
    CHECK(t_gbt_fires == 0, "911: only the turn lists");
    {   /* dispatcher: holder = player 1's other card */
        uint8_t self_rec[REC_SIZE], ev_rec[REC_SIZE];
        memset(self_rec, 0, sizeof self_rec); memset(ev_rec, 0, sizeof ev_rec);
        *(uint16_t *)(self_rec + 4) = 1; *(void **)(self_rec + 0xD0) = live_b; *(uint16_t *)(ev_rec + 4) = 0;
        g_gbt_src_live = live_a;
        CHECK(gbt01_dispatch(self_rec, ev_rec) == 1, "911 trigger: an opponent's card, holder not the source");
        g_gbt_src_live = live_b;
        CHECK(gbt01_dispatch(self_rec, ev_rec) == 0, "911 trigger: not on the source card itself ('your OTHER cards')");
        *(uint16_t *)(ev_rec + 4) = 1;
        g_gbt_src_live = NULL;
        CHECK(gbt01_dispatch(self_rec, ev_rec) == 0, "911 trigger: not for the holder's own card");
    }
    g_test_game = tg0; card_power = p0; fire_event = f0; rec_init = r0; g_gbt_src_live = NULL;
}
