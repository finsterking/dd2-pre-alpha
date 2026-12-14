/* ---- v10.6.158: G-EB01 (geb01.c, ours; mod vintage_g_eb01, a vgsim test set NOT installed when this was written) ---
 * #included from vgdd2_engine.c after gbt01.c (uses game, ns_chosen_list, eff_orig, GUARDED, CHECK, elog, g_test_game).
 *
 *   action 913  the targets get [Power] -N, N = the ORIGINAL power (0x1401163a0: the card's printed power, 0 for a card
 *               flagged +0x5C bit 10) of the FIRST card chosen in select 0 (the list gbt01.c's filter 903 reads). G-EB01/004
 *               Dark Superhuman, Omega #1: "choose one of your rear-guards, put it into your soul, choose all of the units
 *               in your opponent's front row, and reduce those units' [Power] by the original [Power] of the card put into
 *               your soul with this effect until end of turn". The chosen card is known when the effect is dispatched (the
 *               soul act may not have run yet), so the effect is handed to the game as its own action 1 (status Power,
 *               the row's target / duration) with amount -N, from a copy of the effect entry kept in a static ring (an
 *               act may read its entry after the dispatcher returns). Nothing chosen -> nothing queued.
 * G-EB01/025 Dimensional Robo, Dailion (id 31265) is an LB4 enabler: its id is in bt17.c g_bt17_lb_ids (v10.6.158). */

#define GEB_ACT_MINUS_CHOSEN_ORIG 913
#define GEB_EFF_SIZE 0x8C
#define GEB_RING 16

typedef int32_t (*OrigPowerFn)(void *card);
static OrigPowerFn card_orig_power;
static uint8_t g_geb_effs[GEB_RING][GEB_EFF_SIZE];
static int g_geb_next, g_geb_logs;

static void *geb01_chosen0(void)
{
    uint8_t *g = game(), *list = NULL, *recs = NULL;
    if (g) list = ns_chosen_list(g, 0);
    if (list && *(int32_t *)(list + 0xC) >= 1) recs = *(uint8_t **)(list + 0x18);
    return recs ? *(void **)(recs + 0xD0) : NULL;
}

/* From eff_hook for action 913 */
static void *geb01_effect(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl)
{
    void *act = NULL;
    GUARDED("action 913", {
        void *chosen = geb01_chosen0();
        if (!card_orig_power) card_orig_power = (OrigPowerFn)RVA(0x1401163a0);
        if (chosen && card_orig_power && eff_orig) {
            uint8_t *copy = g_geb_effs[g_geb_next++ % GEB_RING];
            int32_t n = card_orig_power(chosen);
            memcpy(copy, eff, GEB_EFF_SIZE);
            *(int16_t *)(copy + 0x68) = 1;
            *(int32_t *)(copy + 0x6C) = -n;
            if (g_geb_logs++ < 30) elog("action 913: -%d (original power of card %u, chosen in select 0)", n, FC_ID(chosen));
            act = eff_orig(x, a, b, c, row, copy, targets, addl);
        }
    })
    return act;
}

/* ---- self test -------------------------------------------------------------------------------------------- */
static int16_t t_geb_action;
static int32_t t_geb_amount;
static int t_geb_calls;
static void *t_geb_eff(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl)
{
    (void)x; (void)a; (void)b; (void)c; (void)row; (void)targets; (void)addl;
    t_geb_calls++; t_geb_action = *(int16_t *)(eff + 0x68); t_geb_amount = *(int32_t *)(eff + 0x6C);
    return (void *)0x55;
}
static int32_t t_geb_orig(void *card) { return *(int32_t *)((uint8_t *)card + 0x100); }

static void self_test_geb01(void)
{
    static uint8_t g[0x4000], hist_lists[0x100], list0[0x40], chosen_rec[REC_SIZE], chosen[0x200], eff[GEB_EFF_SIZE];
    EffFn e0 = eff_orig; OrigPowerFn o0 = card_orig_power;
    uint8_t *tg0 = g_test_game;
    elog("self test: action 913 (geb01.c)");
    memset(g, 0, sizeof g); memset(hist_lists, 0, sizeof hist_lists); memset(list0, 0, sizeof list0); memset(eff, 0, sizeof eff);
    g_test_game = g; eff_orig = t_geb_eff; card_orig_power = t_geb_orig;
    *(uint8_t ***)(g + 0x6B0 + 0xD80 + 0xBB0) = (uint8_t **)hist_lists;
    *(uint8_t **)hist_lists = list0;
    *(int32_t *)(list0 + 0xC) = 1; *(uint8_t **)(list0 + 0x18) = chosen_rec; *(void **)(chosen_rec + 0xD0) = chosen;
    *(int32_t *)(chosen + 0x100) = 11000;
    *(int16_t *)(eff + 0x68) = GEB_ACT_MINUS_CHOSEN_ORIG; *(int32_t *)(eff + 0x6C) = 0; *(int32_t *)(eff + 0x74) = 1;
    t_geb_calls = 0;
    CHECK(geb01_effect(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)0x55 && t_geb_calls == 1 && t_geb_action == 1 &&
          t_geb_amount == -11000, "913: dispatched as action 1 with -(original power of the chosen card)");
    CHECK(*(int16_t *)(eff + 0x68) == GEB_ACT_MINUS_CHOSEN_ORIG && *(int32_t *)(eff + 0x6C) == 0, "913: the row's own entry is unchanged");
    *(int32_t *)(list0 + 0xC) = 0; t_geb_calls = 0;
    CHECK(geb01_effect(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == NULL && t_geb_calls == 0, "913: nothing chosen -> nothing queued");
    g_test_game = tg0; eff_orig = e0; card_orig_power = o0;
}
