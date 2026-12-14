/* ---- DZ-LBT02 worker E5 (for v10.6.67): "a card with a clan icon", "if you put a card from the damage zone" into the
 * order zone, a printing of a hard-coded card ------------------------------------------------------------------------
 * #included by vgdd2_engine.c after bt12_e1.c (after prprint.c, whose map and factories it checks). Numbers of E5:
 * events 640-649, conditions 1200-1209, actions 580-589, statuses 544-549, dynamic 190-194, history 290-294, filters
 * 170-174, zone lows 0xFD-0xFE, select places 54-57, cost places 78-79. USED: filter 170, condition 1200 (+ one row
 * in prprint.c's g_pp_map). Everything else is reserved and keeps the game's default: filters 171-174 go to the
 * game's pair builder (query_filter_pair 0x1400b9060 adds nothing for types above 34) and record-pair test, conditions
 * 1201-1209 are false; no event / action / status / number / history / zone-low / place code exists here, so those
 * values reach the game unchanged (events never match, actions go to the game's effect dispatcher, ...).
 *
 *   filter 170  "a card with a clan icon" (DZ-LBT02/017 Prism on the Water, Myrtoa: "a grade 3 card with a clan icon
 *              from your ride deck", "a grade 3 (or greater) vanguard with a clan icon"): value 1 = the card's PRINTED
 *              clan (card master +0x2C, card_clan_of 0x140276a80(&card id), what zone low 0xF1 reads for the vanguard)
 *              is not 0; value 0 = it is 0 (no clan icon). The game's clan filter 16 cannot say this: it counts a
 *              clanless card as a member of every clan of its nation. Query pairs (selects, conditions, effect targets:
 *              the pair becomes criterion 170 with the pair's join word, evaluated on the live card's id +0x18) and
 *              record pairs (trigger / history filters: the record's card id +0). If the getter's code differs from
 *              what is checked at install, criterion 170 matches nothing (a clan-icon requirement is never met
 *              wrongly).
 *   condition 1200 "this ability put a card of yours from your damage zone into your order zone" (DZ-LBT02/039 Slip
 *              Happening! Siygul #1: "choose a Song card from your drop or face up damage zone cards, and put it in the
 *              order zone. If you put a card from the damage zone, put the top card of your deck in the damage zone"),
 *              the order-zone twin of the game's kinds 191 (into hand, store kind 0x2B) / 309 (into soul, 0x32) and
 *              the damage-zone twin of its kind 93 (into the order zone from hand, store kind 0xF). Action 84 makes a
 *              FightActPutOrderZone (0x1402feee0, vtable 0x1408044b0); its state 4 (0x1400ef020) refreshes the act's
 *              card records (0x14016b570(act+0x140, 0): +0x10 the zone now, +0x12 the zone the card came from) and
 *              writes, per card, a resolution-store record (0x1400c7740 -> 0x1400c7480: history_append to
 *              hist+0x2540, the list ability_store_clear 0x14014c350 empties when an ability starts resolving) of
 *              kind 0xF if the card came from hand (+0x12 == 9; read by kind 93) and of kind 0xA for every card. 1200
 *              = a kind-0xA record of this resolution holds a card record of the ability owner's card that came from
 *              the damage zone (+0x12 == 12, ePosition 12 = what the put-into-hand act tests for its 0x2B records,
 *              0x14032de38) and is now in an order zone (+0x10 == 17 / 24 / 25, the game's order-zone test
 *              0x140127720) and passes the condition's filter pairs, if any (record pairs, engine filters included).
 *              No subject block: usable as `cond_kind` too. Only FightActPutOrderZone writes store kind 0xA
 *              (the one 0xA caller of 0x1400c7740; no other writer passes 0xA).
 *   prprint.c  {17013, 6416, 47}: DZ-LBT02/013 Loving Pink, Francette is the official reprint of the hard-coded
 *              DZ-BT02/017 (id 6416, set number 47; the JP list's parallel_param says so). Its classes
 *              FightAbility_DZ_BT02_017_01/02/03 (factory 0x140088700, case id 6416: ability 0/1, 2 only with the
 *              flag) test no card id: their trigger / condition / select code only uses generic helpers (event 296 +
 *              source name part 108 / grade 3, the "different names" count 0x140089950), and no code or data in the exe
 *              holds 6416 other than the factory's switch, so the printing gets exactly the original's abilities.
 *
 * No hook of its own: filter 170 runs from the engine's pair builder / criterion / record-pair hooks (vgdd2_engine.c
 * pairbuild_hook, criteval_hook, recpair_hook), condition 1200 from cond_hook. The game code the values rely on is
 * memcmp-checked at install (g_l5_clan_ok, g_l5_store_ok; off + logged on a mismatch). Everything runs under GUARDED. */

#define L5_FILTER_CLAN_ICON     170
#define L5_FILTER_LAST          174
#define L5_COND_DAMAGE_TO_ORDER 1200
#define L5_COND_LAST            1209
#define L5_STORE                0x2540   /* resolution store list, relative to hist (game + 0x6B0) */
#define L5_STORE_PUT_ORDER      0xA      /* FightActPutOrderZone's store kind for every card it put */
#define L5_POS_DAMAGE           12
#define L5_MAX_CARDS            64

static int g_l5_clan_ok, g_l5_store_ok, g_l5_logs;

static int l5_order_pos(uint16_t pos) { return pos == 17 || pos == 24 || pos == 25; }

/* ---- filter 170 ------------------------------------------------------------------------------------------------ */
static uint8_t l5_clan_match(uint8_t *idp, int32_t value)
{
    uint8_t r = 0;
    if (!g_l5_clan_ok || !idp) return 0;
    GUARDED("DZ-LBT02 E5 filter 170", r = (uint8_t)((clan_of(idp) != 0) == (value != 0)));
    return r;
}

/* From pairbuild_hook: 1 = handled (the pair is filter 170). */
static int lbt02_e5_pair(uint8_t *pair, void *query)
{
    if (!pair || *(int16_t *)pair != L5_FILTER_CLAN_ICON) return 0;
    add_criterion(query, L5_FILTER_CLAN_ICON, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0);
    return 1;
}

/* From criteval_hook for criterion 170 (card = the live card, +0x18 its id). */
static uint8_t lbt02_e5_crit(uint8_t *card, int32_t *crit)
{
    return l5_clan_match(card ? card + 0x18 : NULL, crit ? crit[2] : 0);
}

/* From recpair_hook for filter 170 (rec = a card record, +0 its id). */
static uint8_t lbt02_e5_rec_filter(uint8_t *rec, int32_t value)
{
    return l5_clan_match(rec, value);
}

/* ---- condition 1200 -------------------------------------------------------------------------------------------- */
static int l5_pairs_pass(uint8_t *card, uint8_t *sel)
{
    uint32_t i, nf = sel ? *(uint32_t *)(sel + 4) : 0;
    if (nf > 3) nf = 3;
    for (i = 0; i < nf; i++)
        if (!recpair_hook(card, *(int16_t *)(sel + 8 + i * 8), *(int32_t *)(sel + 0xC + i * 8))) return 0;
    return 1;
}

static uint8_t l5_damage_to_order(void *ctx, uint8_t *sel)
{
    uint8_t *g = game(), *store, **recs;
    uint16_t me = OWNER((uint8_t *)ctx);
    int i, j, n;
    if (!g) return 0;
    store = g + 0x6B0 + L5_STORE;
    n = *(int32_t *)(store + 0xC);
    recs = *(uint8_t ***)(store + 0x18);
    if (!recs || n <= 0) return 0;
    if (n > 1024) n = 1024;
    for (i = 0; i < n; i++) {
        uint8_t *r = recs[i], *c;
        int k;
        if (!r || HREC_TYPE(r) != L5_STORE_PUT_ORDER) continue;
        k = HREC_COUNT(r);
        c = HREC_CARDS(r);
        for (j = 0; c && j < k && j < L5_MAX_CARDS; j++, c += REC_SIZE)
            if (OWNER(c) == me && PREV_POS(c) == L5_POS_DAMAGE && l5_order_pos(POS(c)) && l5_pairs_pass(c, sel)) {
                if (g_l5_logs++ < 40)
                    elog("DZ-LBT02 E5: condition 1200: card %u (player %u) went from the damage zone to the order zone",
                         LIVE(c) ? FC_ID(LIVE(c)) : 0, OWNER(c));
                return 1;
            }
    }
    return 0;
}

/* From cond_hook for kinds 1200-1209 (ctx = record of the ability's card). */
static uint8_t lbt02_e5_condition(void *ctx, uint16_t kind, uint8_t *sel)
{
    uint8_t r = 0;
    if (!ctx || kind != L5_COND_DAMAGE_TO_ORDER || !g_l5_store_ok) return 0;
    GUARDED("DZ-LBT02 E5 condition 1200", r = l5_damage_to_order(ctx, sel));
    return r;
}

/* ---- install (layout checks only) ------------------------------------------------------------------------------ */
static void install_lbt02_e5(void)
{
    /* card_clan_of 0x140276a80: ... call card_data_info; mov rbx,[rsp+0x30]; mov rcx,[rax+0x10]; mov eax,[rcx+0x2c] */
    static const uint8_t clan_bytes[] = {0x48, 0x8b, 0x48, 0x10, 0x8b, 0x41, 0x2c};                       /* 0x140276ac1 */
    /* FightActPutOrderZone state 4: cmp word [rdi+0x12],9; jne; mov edx,0xF; ...; call 0x1400c7740; mov edx,0xA; ...;
       call 0x1400c7740 (store kinds 0xF from hand / 0xA every card, r8 = the act's card record) */
    static const uint8_t put_bytes[] = {0x66, 0x83, 0x7f, 0x12, 0x09, 0x75, 0x13, 0xba, 0x0f, 0x00, 0x00, 0x00, 0x44,
                                        0x8b, 0xce, 0x4c, 0x8b, 0xc7, 0x49, 0x8b, 0xcc, 0xe8, 0x97, 0x82, 0xfd, 0xff,
                                        0xba, 0x0a, 0x00, 0x00, 0x00, 0x44, 0x8b, 0xce, 0x4c, 0x8b, 0xc7, 0x49, 0x8b,
                                        0xcc, 0xe8, 0x84, 0x82, 0xfd, 0xff};                              /* 0x1400ef48f */
    /* state 4 start: lea rcx,[r12+0x140]; xor edx,edx; call 0x14016b570 (the act's records refreshed) */
    static const uint8_t refresh_bytes[] = {0x49, 0x8d, 0x8c, 0x24, 0x40, 0x01, 0x00, 0x00, 0x33, 0xd2, 0xe8, 0xc4,
                                            0xc4, 0x07, 0x00};                                           /* 0x1400ef09d */
    static const uint8_t store_bytes[] = {0x48, 0x8d, 0x8d, 0x40, 0x25, 0x00, 0x00};   /* 0x1400c753c lea rcx,[rbp+0x2540] */
    static const uint8_t kind93_bytes[] = {0xba, 0x0f, 0x00, 0x00, 0x00, 0x0f, 0xb7, 0x4e, 0x04, 0xe8};  /* 0x1402e4548 */
    static const uint8_t count_bytes[] = {0x8b, 0xb9, 0xcc, 0x17, 0x00, 0x00};         /* 0x14014c264 store count +0xC */
    static const uint8_t recs_bytes[] = {0x48, 0x8b, 0x86, 0xd8, 0x17, 0x00, 0x00};    /* 0x14014c276 records +0x18 */
    g_l5_clan_ok = clan_of == (ClanFn)RVA(0x140276a80) && memcmp(RVA(0x140276ac1), clan_bytes, sizeof clan_bytes) == 0;
    g_l5_store_ok = memcmp(RVA(0x1400ef48f), put_bytes, sizeof put_bytes) == 0 &&
                    memcmp(RVA(0x1400ef09d), refresh_bytes, sizeof refresh_bytes) == 0 &&
                    memcmp(RVA(0x1400c753c), store_bytes, sizeof store_bytes) == 0 &&
                    memcmp(RVA(0x1402e4548), kind93_bytes, sizeof kind93_bytes) == 0 &&
                    memcmp(RVA(0x14014c264), count_bytes, sizeof count_bytes) == 0 &&
                    memcmp(RVA(0x14014c276), recs_bytes, sizeof recs_bytes) == 0;
    elog("DZ-LBT02 E5: filter 170 (clan icon) %s, condition 1200 (damage zone -> order zone) %s",
         g_l5_clan_ok ? "on" : "OFF (card_clan_of differs: matches nothing)",
         g_l5_store_ok ? "on" : "OFF (FightActPutOrderZone store records differ: false)");
}

/* ---- self test ------------------------------------------------------------------------------------------------- */
static int32_t t_l5_crit[3], t_l5_join, t_l5_pair_orig_calls;
static int32_t t_l5_clan_value;
static int32_t t_l5_clan(uint8_t *idp) { return (*(uint32_t *)idp & 0x7FFFFFFFu) == 17017 ? 21 : t_l5_clan_value; }
static void t_l5_add_crit(void *q, int32_t kind, int32_t sub, int32_t value, int32_t join, uint8_t flag)
{
    (void)q; (void)sub; (void)flag; t_l5_crit[0] = kind; t_l5_crit[2] = value; t_l5_join = join;
}
static void t_l5_pair_orig(uint8_t *pair, void *query) { (void)pair; (void)query; t_l5_pair_orig_calls++; }
static uint8_t t_l5_crit_orig(void *q, uint8_t *card, int32_t *crit) { (void)q; (void)card; (void)crit; return 2; }
static uint8_t t_l5_rec_orig(uint8_t *rec, int16_t type, int32_t value) { (void)rec; (void)type; (void)value; return 3; }
static void *t_l5_factory(uint32_t id, uint32_t ability, uint8_t flag)
{
    (void)flag; return (void *)(uintptr_t)(0x10000u + id * 4u + ability);
}
static void *t_l5_create(void *x, void *card, uint32_t ability, uint8_t flag)
{
    (void)x; (void)card; (void)ability; (void)flag; return (void *)7;
}

static void self_test_lbt02_e5(void)
{
    static uint8_t g[0x4000], live[0x100], card[0x100], rec[REC_SIZE], ctx[0x40], sel[0x30];
    static uint8_t srec[2][0xBD8], scards[2 * REC_SIZE];
    static uint8_t *sptrs[2];
    ClanFn cl0 = clan_of; AddCritFn ac0 = add_criterion; PairBuildFn pb0 = pairbuild_orig; CritEvalFn ce0 = criteval_orig;
    RecPairFn rp0 = recpair_orig;
    int cok = g_l5_clan_ok, sok = g_l5_store_ok, logs = g_l5_logs;
    uint8_t *store = g + 0x6B0 + L5_STORE, pair[8];
    int32_t crit[3];

    CHECK(g_l5_clan_ok, "DZ-LBT02 E5: card_clan_of 0x140276a80 reads card master +0x2C (filter 170 on)");
    CHECK(g_l5_store_ok, "DZ-LBT02 E5: FightActPutOrderZone state 4 refreshes its records and writes store kinds 0xF "
                         "(from hand) / 0xA (every card) to hist+0x2540; kind 93 = store kind 0xF (condition 1200 on)");

    /* ---- prprint row: DZ-LBT02/013 -> DZ-BT02/017 (6416, set 47) ---- */
    {
        const PrintingMap *m = pp_find(17013);
        PpCreateFn o = pp_orig;
        PpFactoryFn f47 = g_pp_factory[47];
        int pl = g_pp_logged;
        CHECK(m && m->src_id == 6416 && m->src_set == 47,
              "DZ-LBT02 E5: printing 17013 (DZ-LBT02/013 Loving Pink, Francette) maps to DZ-BT02/017 id 6416, set 47");
        CHECK(g_pp_factory[47] == (PpFactoryFn)RVA(0x140088700),
              "DZ-LBT02 E5: set 47 (DZ-BT02) factory read off the switch = 0x140088700 (case 6416 = FightAbility_DZ_BT02_017_0n)");
        memset(card, 0, sizeof card);
        *(uint32_t *)(card + 0x18) = 17013u | 0x80000000u;
        g_pp_factory[47] = t_l5_factory; pp_orig = t_l5_create;
        CHECK(pp_hook(NULL, card, 1, 1) == (void *)(uintptr_t)(0x10000u + 6416u * 4u + 1u) &&
              pp_hook(NULL, card, 2, 1) == (void *)(uintptr_t)(0x10000u + 6416u * 4u + 2u),
              "DZ-LBT02 E5: 17013's abilities 1 / 2 are built by set 47's factory for card 6416");
        g_pp_factory[47] = f47; pp_orig = o; g_pp_logged = pl;
    }

    /* ---- filter 170 ---- */
    clan_of = t_l5_clan; add_criterion = t_l5_add_crit; pairbuild_orig = t_l5_pair_orig; criteval_orig = t_l5_crit_orig;
    recpair_orig = t_l5_rec_orig; g_l5_clan_ok = 1;
    memset(pair, 0, sizeof pair);
    *(int16_t *)pair = L5_FILTER_CLAN_ICON; *(int16_t *)(pair + 2) = 1; *(int32_t *)(pair + 4) = 1;
    t_l5_crit[0] = -1; t_l5_pair_orig_calls = 0;
    pairbuild_hook(pair, NULL);
    CHECK(t_l5_crit[0] == L5_FILTER_CLAN_ICON && t_l5_crit[2] == 1 && t_l5_join == 1 && t_l5_pair_orig_calls == 0,
          "filter 170: the pair becomes criterion 170 (value, join word kept), through the pair builder hook");
    *(int16_t *)pair = 171; t_l5_crit[0] = -1;
    pairbuild_hook(pair, NULL);
    CHECK(t_l5_crit[0] == -1 && t_l5_pair_orig_calls == 1, "filter 171 (reserved, unused): the game's pair builder");
    *(int16_t *)pair = 174;
    pairbuild_hook(pair, NULL);
    CHECK(t_l5_crit[0] == -1 && t_l5_pair_orig_calls == 2, "filter 174 (reserved, unused): the game's pair builder");
    memset(live, 0, sizeof live);
    *(uint32_t *)(live + 0x18) = 17017u | 0x80000000u;               /* Myrtoa, printed clan 21 (Bermuda Triangle) */
    crit[0] = L5_FILTER_CLAN_ICON; crit[1] = 0; crit[2] = 1;
    CHECK(criteval_hook(NULL, live, crit) == 1, "filter 170 value 1: a card with a printed clan (master +0x2C 21) matches");
    crit[2] = 0;
    CHECK(criteval_hook(NULL, live, crit) == 0, "filter 170 value 0: ... and is not 'without a clan icon'");
    *(uint32_t *)(live + 0x18) = 17013; t_l5_clan_value = 0;          /* clanless (DZ era) */
    CHECK(criteval_hook(NULL, live, crit) == 1, "filter 170 value 0: a clanless card (clan 0) has no clan icon");
    crit[2] = 1;
    CHECK(criteval_hook(NULL, live, crit) == 0, "filter 170 value 1: a clanless card does not match (filter 16 would count it)");
    CHECK(criteval_hook(NULL, NULL, crit) == 0, "filter 170: no card -> no");
    crit[0] = 171;
    CHECK(criteval_hook(NULL, live, crit) == 2, "criterion 171 (reserved, unused): the game's evaluator");
    memset(rec, 0, sizeof rec);
    *(uint32_t *)rec = 17017;
    CHECK(recpair_hook(rec, L5_FILTER_CLAN_ICON, 1) == 1 && recpair_hook(rec, L5_FILTER_CLAN_ICON, 0) == 0,
          "filter 170 on a card record (trigger / history filters): record id 17017 has a clan icon");
    *(uint32_t *)rec = 7018;
    CHECK(recpair_hook(rec, L5_FILTER_CLAN_ICON, 1) == 0 && recpair_hook(rec, L5_FILTER_CLAN_ICON, 0) == 1,
          "filter 170 on a record: a clanless card");
    CHECK(recpair_hook(rec, 172, 1) == 3, "record filter 172 (reserved, unused): the game's record-pair test");
    g_l5_clan_ok = 0; crit[0] = L5_FILTER_CLAN_ICON; crit[2] = 1;
    *(uint32_t *)(live + 0x18) = 17017;
    CHECK(criteval_hook(NULL, live, crit) == 0 && recpair_hook(rec, L5_FILTER_CLAN_ICON, 0) == 0,
          "filter 170 with the getter check failed: matches nothing (either value)");
    g_l5_clan_ok = 1;

    /* ---- condition 1200 on a fake resolution store ---- */
    g_test_game = g; g_l5_store_ok = 1;
    memset(srec, 0, sizeof srec); memset(scards, 0, sizeof scards);
    HREC_TYPE(srec[0]) = 0xF; HREC_COUNT(srec[0]) = 1; HREC_CARDS(srec[0]) = scards + REC_SIZE;     /* from hand */
    OWNER(scards + REC_SIZE) = 0; POS(scards + REC_SIZE) = 17; PREV_POS(scards + REC_SIZE) = 9;
    HREC_TYPE(srec[1]) = L5_STORE_PUT_ORDER; HREC_COUNT(srec[1]) = 1; HREC_CARDS(srec[1]) = scards;
    OWNER(scards) = 0; POS(scards) = 17; PREV_POS(scards) = L5_POS_DAMAGE; LIVE(scards) = live;
    sptrs[0] = srec[0]; sptrs[1] = srec[1];
    *(int32_t *)(store + 0xC) = 2; *(uint8_t ***)(store + 0x18) = sptrs;
    memset(ctx, 0, sizeof ctx); OWNER(ctx) = 0; memset(sel, 0, sizeof sel);
    CHECK(cond_hook(ctx, NULL, NULL, NULL, L5_COND_DAMAGE_TO_ORDER, sel, NULL, 0, 0) == 1,
          "1200: this ability put your card from the damage zone (12) into the order zone (17), through cond_hook");
    POS(scards) = 24;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1200, sel, NULL, 0, 0) == 1, "1200: order zone position 24 counts too");
    POS(scards) = 11;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1200, sel, NULL, 0, 0) == 0, "1200: a card record not in an order zone -> no");
    POS(scards) = 17; PREV_POS(scards) = 11;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1200, sel, NULL, 0, 0) == 0, "1200: from the drop (11) -> no");
    PREV_POS(scards) = L5_POS_DAMAGE; OWNER(ctx) = 1;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1200, sel, NULL, 0, 0) == 0, "1200: your opponent's card -> no");
    OWNER(ctx) = 0; HREC_TYPE(srec[1]) = 0xF;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1200, sel, NULL, 0, 0) == 0,
          "1200: only the put-into-order-zone records (store kind 0xA) count");
    HREC_TYPE(srec[1]) = L5_STORE_PUT_ORDER;
    *(uint32_t *)(sel + 4) = 1; *(int32_t *)(sel + 8) = L5_FILTER_CLAN_ICON; *(int32_t *)(sel + 0xC) = 1;
    *(uint32_t *)scards = 7018;                                         /* clanless card in the record */
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1200, sel, NULL, 0, 0) == 0, "1200: the filter pairs must pass (on the record)");
    *(uint32_t *)scards = 17017;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1200, sel, NULL, 0, 0) == 1, "1200: ... and do");
    *(uint32_t *)(sel + 4) = 0;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1201, sel, NULL, 0, 0) == 0 && cond_hook(ctx, NULL, NULL, NULL, 1209, sel, NULL, 0, 0) == 0,
          "conditions 1201 / 1209 (reserved, unused) are false");
    *(int32_t *)(store + 0xC) = 1;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1200, sel, NULL, 0, 0) == 0, "1200: no kind-0xA record in this resolution -> no");
    *(int32_t *)(store + 0xC) = 2; g_l5_store_ok = 0;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1200, sel, NULL, 0, 0) == 0, "1200: off when the layout check failed");
    *(int32_t *)(store + 0xC) = 0; *(uint8_t ***)(store + 0x18) = NULL;
    g_test_game = NULL;

    clan_of = cl0; add_criterion = ac0; pairbuild_orig = pb0; criteval_orig = ce0; recpair_orig = rp0;
    g_l5_clan_ok = cok; g_l5_store_ok = sok; g_l5_logs = logs;
}
