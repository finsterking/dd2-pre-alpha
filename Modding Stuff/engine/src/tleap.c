/* ---- v10.6.158: Time Leap (tleap.c, ours; G-TD06 / G-BT05 Gear Chronicle, vgsim test sets NOT installed: the user's rule
 * 2026-11-14 "built it for mod testing, do not put in main game unless I give you the ok") -----------------------------
 * #included from vgdd2_engine.c after geb01.c (uses game, ns_chosen_list, GUARDED, CHECK, elog, g_test_game).
 *
 * "time leap it. (Bind it, call a grade +1 card from your deck, and shuffle your deck. At the end of the turn, put the
 *  called unit on the bottom of your deck, and call the bound card)". The rows (Modding Stuff/tools/mod_pipeline/
 * time_leap.py) use exe pieces for everything but the call back:
 *   main row step S     select 0 = the unit, action 49 binds it, action 914 below
 *   main row step S+1   retail D-PR/676 #0 step 1: deck select 0x50089 (grade == 1 + the chosen card's), call, shuffle,
 *                       action 65 schedules the end-of-turn row
 *   end-of-turn row     action 41 on 0x6B (the called unit to the deck bottom); select on the bind zone with filter 905,
 *                       number mode 2 (card + circle), call
 *   action 914  remember the cards chosen in select 0 (the list geb01.c / gbt01.c read) as their owner's time-leaped cards
 *   filter 905  the candidate is one of its owner's remembered time-leaped cards; matching forgets nothing (a card called
 *               back is no longer in the bind zone the row selects from)
 * The list is per player, TL_MAX cards, cleared at fight reset; a full list drops the oldest. */

#define TL_ACTION_REMEMBER 914
#define TL_FILTER_LEAPED 905
#define TL_MAX 16

static void *g_tl_cards[2][TL_MAX];
static int g_tl_n[2], g_tl_logs;

static void tleap_fight_reset(void) { memset(g_tl_cards, 0, sizeof g_tl_cards); g_tl_n[0] = g_tl_n[1] = 0; g_tl_logs = 0; }

static void tleap_add(void *card)
{
    uint16_t p;
    int i;
    if (!card) return;
    p = FC_PLAYER(card);
    if (p > 1) return;
    for (i = 0; i < g_tl_n[p]; i++)
        if (g_tl_cards[p][i] == card) return;
    if (g_tl_n[p] == TL_MAX) {
        memmove(g_tl_cards[p], g_tl_cards[p] + 1, sizeof(void *) * (TL_MAX - 1));
        g_tl_n[p]--;
    }
    g_tl_cards[p][g_tl_n[p]++] = card;
    if (g_tl_logs++ < 30) elog("action 914: card %u of player %u time-leaped", FC_ID(card), p);
}

/* From eff_hook for action 914 (no act of its own) */
static void tleap_remember(void)
{
    GUARDED("action 914", {
        uint8_t *g = game(), *list = NULL, *recs = NULL;
        int i, n = 0;
        if (g) list = ns_chosen_list(g, 0);
        if (list) n = *(int32_t *)(list + 0xC), recs = *(uint8_t **)(list + 0x18);
        for (i = 0; recs && i < n && i < TL_MAX; i++)
            tleap_add(*(void **)(recs + (size_t)i * REC_SIZE + 0xD0));
    })
}

/* filter 905 from recpair_hook / pairbuild_hook / criteval_hook (card = the live card) */
static uint8_t tleap_filter(void *card)
{
    uint8_t r = 0;
    GUARDED("filter 905", {
        uint16_t p = card ? FC_PLAYER(card) : 2;
        int i;
        for (i = 0; p <= 1 && i < g_tl_n[p]; i++)
            if (g_tl_cards[p][i] == card) r = 1;
    })
    return r;
}

/* ---- self test -------------------------------------------------------------------------------------------- */
static void self_test_tleap(void)
{
    static uint8_t g[0x4000], hist_lists[0x100], list0[0x40], recs[REC_SIZE * 2], a[0x200], b[0x200], other[0x200];
    uint8_t *tg0 = g_test_game;
    int i;
    elog("self test: action 914 / filter 905 (tleap.c)");
    memset(g, 0, sizeof g); memset(hist_lists, 0, sizeof hist_lists); memset(list0, 0, sizeof list0); memset(recs, 0, sizeof recs);
    memset(a, 0, sizeof a); memset(b, 0, sizeof b); memset(other, 0, sizeof other);
    g_test_game = g;
    tleap_fight_reset();
    *(uint8_t ***)(g + 0x6B0 + 0xD80 + 0xBB0) = (uint8_t **)hist_lists;
    *(uint8_t **)hist_lists = list0;
    *(uint16_t *)(a + 0xC) = 0; *(uint16_t *)(b + 0xC) = 1; *(uint16_t *)(other + 0xC) = 0;
    *(int32_t *)(list0 + 0xC) = 1; *(uint8_t **)(list0 + 0x18) = recs; *(void **)(recs + 0xD0) = a;
    CHECK(!tleap_filter(a), "905: nothing remembered -> no match");
    tleap_remember();
    CHECK(tleap_filter(a) && !tleap_filter(other) && !tleap_filter(NULL), "914 -> 905: the chosen card only");
    *(void **)(recs + 0xD0) = b;
    tleap_remember();
    CHECK(tleap_filter(a) && tleap_filter(b) && g_tl_n[0] == 1 && g_tl_n[1] == 1, "914: per player lists");
    tleap_remember();
    CHECK(g_tl_n[1] == 1, "914: a card is remembered once");
    for (i = 0; i < TL_MAX; i++) tleap_add(other + i);
    CHECK(!tleap_filter(a) && tleap_filter(other + TL_MAX - 1), "914: a full list drops the oldest");
    tleap_fight_reset();
    CHECK(!tleap_filter(b) && g_tl_n[0] == 0, "fight reset forgets");
    g_test_game = tg0;
}
