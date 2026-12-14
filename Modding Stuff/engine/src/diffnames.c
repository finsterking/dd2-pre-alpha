/* ---- v10.6.93: "for each DIFFERENT rear-guard with X" (diffnames.c, ours) -----------------------------------------
 * #included from vgdd2_engine.c after otherev.c (uses cq_init, cq_collect, game_allocator, CardList, FC_ID,
 * decl_same_name (declare.c), GUARDED, CHECK, elog).
 *
 * BT15/033 Star-vader, Ruin Magician, BT15/070 Planet Collapse Star-vader, Erbium and BT15/072 Engraving Star-vader,
 * Praseodymium count "each different rear-guard you have with Я in its card name". The game's condition kind 7 counts
 * the cards a selector finds; no condition counts their different NAMES (vgsim exe check 2026-11-07), so those rows
 * counted every Я rear-guard (two copies of one name counted twice).
 *   condition 1064  the number of different card names among the cards the condition's selector finds <cmp> count
 *                   (eCompare as the game's 0x1402c8220: 0 always, 1 >=, 2 <=, 3 >, 4 <, 5 ==, 6 !=). The selector is
 *                   made into a card query by the game's own build_card_query 0x1400b9740 with the dispatcher's
 *                   arguments (player = context +4, context, a2), as condition kind 43 does (0x1402e37dd); the cards come
 *                   from query_collect 0x14011b590 and the query is freed with 0x140003200, as the game does after each
 *                   query. Names compare as registered names (card_name_of 0x140277030 through decl_same_name): an SP
 *                   printing has the same name as its card. */

#define DN_COND 1064
#define DFN_MAX 0xB8

typedef void (*DnBuildQueryFn)(uint16_t player, void *ctx, void *a2, uint8_t *sel, void *query);
typedef void (*DnQueryFreeFn)(void *query);
static DnBuildQueryFn dn_build_query;
static DnQueryFreeFn dn_query_free;
static int g_dn_logs;

static void install_diffnames(void)
{
    dn_build_query = (DnBuildQueryFn)RVA(0x1400b9740);
    dn_query_free = (DnQueryFreeFn)RVA(0x140003200);
}

static void diffnames_fight_reset(void) { g_dn_logs = 0; }

static int dn_compare(int n, int count, uint16_t cmp)
{
    switch (cmp & 0xFFFF) {
    case 0: return 1;
    case 1: return n >= count;
    case 2: return n <= count;
    case 3: return n > count;
    case 4: return n < count;
    case 5: return n == count;
    case 6: return n != count;
    default: return 0;
    }
}

/* the number of different names among `cards` (FightCards) */
static int dn_count_names(void **cards, int n)
{
    uint32_t seen[DFN_MAX];
    int i, k, m = 0;
    for (i = 0; i < n && i < DFN_MAX; i++) {
        uint32_t id;
        if (!cards[i]) continue;
        id = FC_ID(cards[i]);
        for (k = 0; k < m; k++)
            if (decl_same_name(seen[k], id)) break;
        if (k == m) seen[m++] = id;
    }
    return m;
}

/* condition 1064 from cond_hook */
static uint8_t diffnames_condition(void *ctx, void *a2, uint8_t *sel, int count, uint16_t cmp)
{
    static uint8_t q[0x700];
    static void *buf[DFN_MAX];
    uint8_t r = 0;
    GUARDED("condition 1064", {
        uint16_t player = ctx ? *(uint16_t *)((uint8_t *)ctx + 4) : 2;
        if (ctx && sel && player <= 1 && dn_build_query && cq_collect) {
            CardList list;
            int names;
            cq_init(q);
            dn_build_query(player, ctx, a2, sel, q);
            memset(&list, 0, sizeof list);
            list.alloc = game_allocator();
            list.cap = DFN_MAX;
            list.data = buf;
            cq_collect(q, &list);
            names = dn_count_names(list.data, list.count);
            if (dn_query_free) dn_query_free(q);
            r = (uint8_t)dn_compare(names, count, cmp);
            if (g_dn_logs++ < 30)
                elog("condition 1064: player %u, %d cards, %d different names, compare %u count %d -> %u",
                     player, list.count, names, cmp, count, r);
        }
    })
    return r;
}

/* ---- self test -------------------------------------------------------------------------------------------- */
static uint32_t t_dn_ids[8];
static int t_dn_n;
static uint8_t t_dn_cards[8][0x40];
static uint16_t t_dn_player;
static void t_dn_build(uint16_t player, void *ctx, void *a2, uint8_t *sel, void *query)
{
    (void)ctx; (void)a2; (void)sel; (void)query;
    t_dn_player = player;
}
static void t_dn_collect(void *query, CardList *out)
{
    int i;
    (void)query;
    for (i = 0; i < t_dn_n; i++) {
        *(uint32_t *)(t_dn_cards[i] + 0x18) = t_dn_ids[i];
        out->data[i] = t_dn_cards[i];
    }
    out->count = t_dn_n;
}
static int t_dn_freed;
static void t_dn_free(void *query) { (void)query; t_dn_freed++; }
static const wchar_t *t_dn_name(uint32_t *id)
{
    switch (*id) {
    case 101: case 102: return L"Star-vader, \x042f A";       /* 102 = an SP printing of 101: the same name */
    case 103: return L"Star-vader, \x042f B";
    case 104: return L"Star-vader, \x042f C";
    default: return NULL;
    }
}
static void *t_dn_alloc(void) { return NULL; }
static void *t_dn_init(void *q) { return q; }

static void self_test_diffnames(void)
{
    static uint8_t ctx[0x40], sel[0x40];
    DnBuildQueryFn b0 = dn_build_query;
    DnQueryFreeFn f0 = dn_query_free;
    CollectFn c0 = cq_collect;
    CardNameFn n0 = card_name_of;
    AllocFn a0 = game_allocator;
    CQInit i0 = cq_init;
    elog("self test: condition 1064 (diffnames.c)");
    dn_build_query = t_dn_build; dn_query_free = t_dn_free; cq_collect = t_dn_collect; card_name_of = t_dn_name;
    game_allocator = t_dn_alloc; cq_init = t_dn_init;
    memset(ctx, 0, sizeof ctx); memset(sel, 0, sizeof sel);
    *(uint16_t *)(ctx + 4) = 1;
    t_dn_ids[0] = 101; t_dn_ids[1] = 102; t_dn_ids[2] = 103; t_dn_n = 3; t_dn_freed = 0;
    CHECK(diffnames_condition(ctx, NULL, sel, 2, 1) == 1 && t_dn_player == 1 && t_dn_freed == 1,
          "1064: two copies of one name + another name = 2 different names (>= 2), the context's player, query freed");
    CHECK(diffnames_condition(ctx, NULL, sel, 3, 1) == 0, "1064: not three different names");
    CHECK(cond_hook(ctx, NULL, NULL, NULL, DN_COND, sel, NULL, 2, 5) == 1, "1064: == 2 through the condition hook");
    t_dn_ids[3] = 104; t_dn_n = 4;
    CHECK(diffnames_condition(ctx, NULL, sel, 3, 1) == 1 && diffnames_condition(ctx, NULL, sel, 4, 1) == 0,
          "1064: a third name -> 3, not 4");
    t_dn_n = 0;
    CHECK(diffnames_condition(ctx, NULL, sel, 1, 1) == 0 && diffnames_condition(ctx, NULL, sel, 0, 2) == 1,
          "1064: no cards -> 0 names");
    CHECK(diffnames_condition(ctx, NULL, NULL, 0, 0) == 0, "1064: no selector -> false");
    *(uint16_t *)(ctx + 4) = 2;
    CHECK(diffnames_condition(ctx, NULL, sel, 0, 0) == 0, "1064: no player -> false");
    dn_build_query = b0; dn_query_free = f0; cq_collect = c0; card_name_of = n0; game_allocator = a0; cq_init = i0;
}
