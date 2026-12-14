/* ---- v10.6.95: "a card with the same name as EACH chosen card" (namesel.c; the contributor's v10.6.93) ------------
 * #included from vgdd2_engine.c after otherev.c (uses game, RVA, GUARDED, CHECK, elog, g_test_game).
 *
 * BT14/019 Deep Green Lord, Master Wisteria: "choose up to two of your <<Neo Nectar>> rear-guards, search your deck for up
 * to one card with the same name as each of those cards, call them". The game's zone low 0x1f (0x1400b60ac) is "the same
 * name as the LAST card chosen in select 0" (it takes the last record of that list, 0x1400b60fe, and adds
 * query_add_same_name_live 0x1400bf740 for its live card; an empty list matches nothing, q+0x5FC). Nothing names the
 * FIRST chosen card, so two chosen rear-guards could only find the second one's name.
 *   zone low 0xF6  the same name as the FIRST card chosen in select 0, when select 0 chose two or more cards; else it
 *                  matches nothing. Applied in zonehigh_hook after the game's zones, like 0xF2-0xF5 / 0xF9-0xFD. The list
 *                  is the game's: sub_14014cb40(hist+0xd80, 0) = [[game+0x6b0+0xd80+0xbb0] + 0], +0xC count, +0x18
 *                  records of 0xB98 bytes, live card at +0xD0. The selects of one step are asked together and their
 *                  queries are built before any of their chosen cards are written (select_chosen_events 0x14031b000
 *                  walks all of them after the answer), so in the step after the choice select 0 can take 0x1f (the
 *                  last chosen card's name) and select 1 0xF6 (the first one's).
 *   zone low 0xF7  (v10.6.95 review, 2026-11-13) the same name as ANY card chosen in select 0: one same-name criterion
 *                  per chosen card (query_add_same_name_live with the game's 0x1f arguments, join 2 = OR, so the chain
 *                  reads name A OR name B); nothing chosen -> matches nothing. Master Wisteria now uses ONE call select
 *                  of up to two on 0xF7: the 0x1f + 0xF6 pair were two CALL selects in one step, and the think rewrites
 *                  the ability's one circle list after every select (circle_list_set 0x14014c5f0, Rocclark
 *                  DZ-LBT02/011), so the first call lost its circle. Left out: "up to one of EACH name" (two cards of
 *                  one chosen name can be called when the two chosen rear-guards have different names). 0xF6 stays
 *                  (tested, no row uses it now). */

#define NS_ZONE_FIRST_CHOSEN 0xF6
#define NS_ZONE_EVERY_CHOSEN 0xF7
#define NS_MAX_CHOSEN 8          /* cards of select 0 looked at by 0xF7 (Wisteria chooses two) */
#define NS_REC_SIZE 0xB98

typedef void (*NsSameNameFn)(void *q, void *card, int a, int b);
static NsSameNameFn ns_same_name;
static int g_ns_logs;

static void install_namesel(void) { ns_same_name = (NsSameNameFn)RVA(0x1400bf740); }

static void namesel_fight_reset(void) { g_ns_logs = 0; }

/* sub_14014cb40(hist + 0xD80, idx): the list of select idx's chosen cards */
static uint8_t *ns_chosen_list(uint8_t *g, int idx)
{
    uint8_t **lists = *(uint8_t ***)(g + 0x6B0 + 0xD80 + 0xBB0);
    return lists ? lists[idx] : NULL;
}

/* zone low 0xF6 from zonehigh_hook: q = the card query being built */
static void namesel_zone_low(uint8_t *q)
{
    uint8_t *g = game(), *list = NULL, *recs = NULL;
    void *card = NULL;
    int n = 0;
    if (g) list = ns_chosen_list(g, 0);
    if (list) { n = *(int32_t *)(list + 0xC); recs = *(uint8_t **)(list + 0x18); }
    if (n >= 2 && recs) card = *(void **)(recs + 0xD0);                 /* the first record's live card */
    if (g_ns_logs++ < 30) elog("zone low 0xF6: select 0 chose %d, first live card %p", n, card);
    if (!card || !ns_same_name) { q[0x5FC] = 1; return; }               /* match nothing, as the game's empty 0x1f */
    ns_same_name(q, card, 1, 2);                                         /* the arguments of the game's 0x1f */
}

/* zone low 0xF7 from zonehigh_hook: the same name as any card chosen in select 0 */
static void namesel_zone_low_every(uint8_t *q)
{
    uint8_t *g = game(), *list = NULL, *recs = NULL;
    int n = 0, i, added = 0;
    if (g) list = ns_chosen_list(g, 0);
    if (list) { n = *(int32_t *)(list + 0xC); recs = *(uint8_t **)(list + 0x18); }
    if (n > NS_MAX_CHOSEN) n = NS_MAX_CHOSEN;
    for (i = 0; recs && ns_same_name && i < n; i++) {
        void *card = *(void **)(recs + (size_t)i * NS_REC_SIZE + 0xD0);
        if (card) { ns_same_name(q, card, 1, 2); added++; }
    }
    if (g_ns_logs++ < 30) elog("zone low 0xF7: select 0 chose %d, %d name(s) added", n, added);
    if (!added) q[0x5FC] = 1;                                            /* match nothing, as the game's empty 0x1f */
}

/* ---- self test -------------------------------------------------------------------------------------------- */
static void *t_ns_card;
static int t_ns_a, t_ns_b, t_ns_n;
static void *t_ns_cards[4];
static void t_ns_same(void *q, void *card, int a, int b)
{
    (void)q; t_ns_card = card; t_ns_a = a; t_ns_b = b;
    if (t_ns_n < 4) t_ns_cards[t_ns_n] = card;
    t_ns_n++;
}

static void self_test_namesel(void)
{
    static uint8_t g[0x4000], list[0x40], recs[2 * NS_REC_SIZE], q[0x700], live_a[0x10], live_b[0x10];
    static uint8_t *lists[4];
    uint8_t *tg0 = g_test_game;
    NsSameNameFn s0 = ns_same_name;
    elog("self test: zone low 0xF6 (namesel.c)");
    memset(g, 0, sizeof g); memset(list, 0, sizeof list); memset(recs, 0, sizeof recs); memset(q, 0, sizeof q);
    g_test_game = g; ns_same_name = t_ns_same; t_ns_n = 0;
    *(uint8_t ***)(g + 0x6B0 + 0xD80 + 0xBB0) = lists;
    lists[0] = list;
    *(uint8_t **)(list + 0x18) = recs;
    *(void **)(recs + 0xD0) = live_a;
    *(void **)(recs + NS_REC_SIZE + 0xD0) = live_b;
    *(int32_t *)(list + 0xC) = 2;
    namesel_zone_low(q);
    CHECK(t_ns_n == 1 && t_ns_card == live_a && t_ns_a == 1 && t_ns_b == 2 && q[0x5FC] == 0,
          "0xF6: two chosen -> the same name as the FIRST one (the game's 0x1f takes the last)");
    *(int32_t *)(list + 0xC) = 1;
    namesel_zone_low(q);
    CHECK(t_ns_n == 1 && q[0x5FC] == 1, "0xF6: one chosen -> matches nothing (0x1f already covers it)");
    q[0x5FC] = 0; lists[0] = NULL;
    namesel_zone_low(q);
    CHECK(t_ns_n == 1 && q[0x5FC] == 1, "0xF6: no list -> matches nothing");
    q[0x5FC] = 0; lists[0] = list; *(int32_t *)(list + 0xC) = 2; *(void **)(recs + 0xD0) = NULL;
    namesel_zone_low(q);
    CHECK(t_ns_n == 1 && q[0x5FC] == 1, "0xF6: the first card has no live card -> matches nothing");
    /* 0xF7: every chosen card's name */
    *(void **)(recs + 0xD0) = live_a; *(int32_t *)(list + 0xC) = 2; q[0x5FC] = 0; t_ns_n = 0;
    namesel_zone_low_every(q);
    CHECK(t_ns_n == 2 && t_ns_cards[0] == live_a && t_ns_cards[1] == live_b && t_ns_a == 1 && t_ns_b == 2 && q[0x5FC] == 0,
          "0xF7: two chosen -> both names, with the game's 0x1f arguments (OR)");
    *(int32_t *)(list + 0xC) = 1; t_ns_n = 0;
    namesel_zone_low_every(q);
    CHECK(t_ns_n == 1 && t_ns_cards[0] == live_a && q[0x5FC] == 0, "0xF7: one chosen -> its name (like 0x1f)");
    *(int32_t *)(list + 0xC) = 2; *(void **)(recs + 0xD0) = NULL; t_ns_n = 0;
    namesel_zone_low_every(q);
    CHECK(t_ns_n == 1 && t_ns_cards[0] == live_b && q[0x5FC] == 0, "0xF7: a record without a live card is skipped");
    *(int32_t *)(list + 0xC) = 0; t_ns_n = 0;
    namesel_zone_low_every(q);
    CHECK(t_ns_n == 0 && q[0x5FC] == 1, "0xF7: nothing chosen -> matches nothing");
    q[0x5FC] = 0; lists[0] = NULL; t_ns_n = 0;
    namesel_zone_low_every(q);
    CHECK(t_ns_n == 0 && q[0x5FC] == 1, "0xF7: no list -> matches nothing");
    g_test_game = tg0; ns_same_name = s0;
}
