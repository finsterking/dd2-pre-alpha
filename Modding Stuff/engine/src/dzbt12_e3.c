/* ---- DZ-BT12 worker E3 (for v10.6.114): reveal / name filters -------------------------------------------------------
 * #included by vgdd2_engine.c after nameany.c (the last card module). Numbers of E3: events 720-729, conditions
 * 1320-1329, actions 660-669, statuses 575-579, dynamic 223-226, history 318-321, filters 198-201, select place 67,
 * cost places 92-93, zone low 0xEA, event high half 0x114. USED: filters 198 / 199 / 200, condition 1320. Everything
 * else is reserved and keeps the game's default: filter 201 goes to the game's pair builder (query_filter_pair
 * 0x1400b9060 adds no criterion for types above 34) and record-pair test (record_filter_pairs 0x1400b1e20: unknown type
 * = false), conditions 1321-1329 are false; no event / action / status / number / history / place / zone-low /
 * event-high code exists here, so those values reach the game unchanged (events never match, actions go to the game's
 * effect dispatcher, numbers stay themselves, places / zone lows are ignored).
 *
 *   filter 198  value = zone bits of the CARD'S OWNER (card_owner 0x140117590, what the game's zone low 0x4F uses):
 *              1 soul, 2 bind zone, 4 drop, 8 order zone, 0x10 damage zone, 0x20 hand. The card's name differs from the
 *              name of every OTHER card in those zones (Relentless Pursuit Mage, Razzly DZ-BT12/025 option 2: "a normal
 *              order without Regalis Piece with a different card name from all cards in your soul and bind zone",
 *              value 3). Names are compared by the game: cards_share_name 0x140115390(candidate, other, 1, 0, 0) =
 *              exactly the call of the game's zone low 0x4F "a card with a different card name from the cards in your
 *              soul" (D-BT08/063; query_flag_checks 0x14011dcec, q+0x629, nested query of query zone 9 = soul): the
 *              candidate's base + extra names, each tested on the other card with card_has_name mode 1 (a card without
 *              names, e.g. face down, blocks nothing). The game's own 0x4F covers the soul only and is a zone low (the
 *              select already uses zone low 0x58 "without Regalis Piece"), hence a filter pair. Value 0 = no zone =
 *              every card passes. Query pairs (criterion 198, evaluated on the live card) and record pairs (the
 *              record's live card +0xD0). Matches nothing if a layout check failed.
 *   filter 199  value 1: the card's owner (card_owner) is the QUERY's player (q+0: build_card_query 0x1400b9740 writes
 *              the player it is called with = the ability's owner [ctx+4] for conditions (0x1402f23ef) and effect
 *              targets; zone low 0xE / 0x13 ... replace it by the opponent); value 0: it is the other player. Query
 *              pairs only (on a record pair the game's default: no match). Made for zone 0x1e0000 = "the cards revealed
 *              by this resolution": target_collect 0x1400b2790 case 0x1e asks the resolution store (hist+0x2540) for
 *              kind-28 records with flags 0x10 only (history_record_match 0x140150910 then tests no player) in mode 2
 *              (not moved since), so it holds BOTH players' revealed cards once a resolution reveals the opponent's
 *              top card too; (199, 1) = your revealed card, (199, 0) = your opponent's.
 *   filter 200  value 1: the card's name differs from every card put into a soul from an order zone this turn
 *              (Blue Deathster, "Skyrenspecter" Avantgarda Masques DZ-BT12/009 #2: "choose a Strategy from your order
 *              zone with a different card name from cards put into soul from the order zone this turn"); value 0: it
 *              shares a name with one of them. The cards are the turn-history records of type 24
 *              (eFightTurnDataKind_SelfCardPutSoulFromOrderZone, names table 0x14079189c: entry 24): FightActPutSoul's
 *              put_soul_events 0x140335670 writes one for each card whose previous position (record +0x12) is an order
 *              zone (0x1401276e0: ePosition 17 / 24 / 25), right where it fires event 216 "put into soul from the order
 *              zone" (0x140335b7f -> history_write_rec 0x1400c52e0 type 0x18, player = the card's owner), so every way
 *              that makes a Strategy's "When this card is put into soul from the order zone" AUTO fire (costs and
 *              effects) leaves one. No game condition kind reads type 24. history_turn_append 0x14014f380 puts it in
 *              that player's turn list hist+0x10+0x28*p (cleared at turn change = "this turn"); both players' lists
 *              are read (the text says "cards", not "your cards"). Each record's card copy keeps the names the card
 *              had (record_fill_names 0x14011a960: count +0x330, <= 50 wchar_t * from +0x338, read the same way by the
 *              game's sub_140119dc0), each tested on the candidate with card_has_name 0x1401257e0(candidate, name, 1,
 *              0, 0) = the game's own name criterion (query_criterion_eval case 2 0x14011cd13) with the arguments
 *              query_add_same_name 0x1400bf8f0 passes for "same name as that record". Nothing put there this turn ->
 *              value 1 matches every card. Query pairs and record pairs (live card). Matches nothing if a layout check
 *              failed.
 *   cond 1320  "your revealed card's grade is greater than or equal to your opponent's revealed card" (Brawler, Big
 *              Bang Knuckle Dragon DZ-BT12/002 #1): the highest grade among the cards of the ability's owner (ctx +4)
 *              revealed by THIS resolution (resolution-store kind-28 records hist+0x2540, written by FightActReveal
 *              state 5 0x14033a5dd with every card of the act; emptied when an ability starts resolving) compared by
 *              count_compare (eCompare: 1 or greater, 2 or less, 3 greater, 4 less, 5 equal, 6 not equal; 0 = 1) with
 *              the highest grade among the OTHER player's cards revealed by this resolution. Grades are the records'
 *              grade snapshot +0x2C (what the game's zone low 0x47 "same grade as a revealed card" compares with
 *              card_grade, query_flag_checks 0x14011da54). False if either player revealed nothing (no card to compare
 *              with). No subject block: usable as `cond_kind` too. Reads the records whether or not the cards moved
 *              since (the comparison is about the revealed cards).
 *
 * DZ-BT12/002 #1 with these values (no engine code needed for the reveal itself): step 0 reveals your top card (action 8,
 * target 0x190001 n1, the game's own) AND your opponent's top card (action 8, target 0x19000E n1: zone low 0xE makes the
 * query player the opponent, 0x1400b7594; opplook.c and BT11/068's action 49 use the same target). FightActReveal
 * (effect case 8 -> 0x140300000, vtable 0x140716418) reveals any card list: state 1 marks each card revealed
 * (0x140119790), states 2 / 3 let both players confirm (think 0x12 for the act's player, then the opponent), state 5
 * fires event 229 to each card's owner and writes the per-card history type 0x43 for the card's owner plus one store
 * kind-28 record with all of its cards (card records keep their owner at +4). Step 1: "kind 5 on 0x1e0000 with name
 * part 291 Brawler AND (199, 1)" OR (count_compare high half 2, as Kapald D-BT02/100 step 1) "kind 1320 count_compare 1"
 * -> this unit Critical +1. Step 2: action 10 (into hand) on 0x1e0000 + (199, 1), action 41 (bottom of its owner's deck,
 * Gravidia Allanhil D-BT07/022 on 0x1e0000, Maredu D-BT07/077 on an opponent's unit) on 0x1e0000 + (199, 0).
 *
 * No hook of its own: the filters run from the engine's pair builder / criterion / record-pair hooks (vgdd2_engine.c
 * pairbuild_hook, criteval_hook, recpair_hook), the condition from cond_hook. The game code the values rely on is
 * memcmp-checked at install (g_d12e3_name_ok, g_d12e3_zone_ok, g_d12e3_hist_ok, g_d12e3_store_ok; a value whose check
 * failed is off: filters match nothing, the condition is false, one log line) and everything runs under GUARDED. No
 * per-fight notes (everything is read from the live game state), so nothing for engine_fight_reset. Online: the
 * values read only both games' shared fight state (zones, turn history, resolution store) and the game's own name
 * comparison, no randomness and nothing local. */

#define D12E3_FILTER_NAME_ZONES  198
#define D12E3_FILTER_OWNER       199
#define D12E3_FILTER_OZ_SOUL     200
#define D12E3_FILTER_LAST        201
#define D12E3_COND_REVEAL_GRADE  1320
#define D12E3_COND_LAST          1329
#define D12E3_STORE              0x2540                 /* resolution store list, relative to hist (game + 0x6B0) */
#define D12E3_TURN_LIST(p)       (0x10 + 0x28 * (p))     /* turn history list of player p, relative to hist */
#define D12E3_KIND_REVEAL        28                     /* FightActReveal's store kind */
#define D12E3_HIST_OZ_SOUL       24                     /* eFightTurnDataKind_SelfCardPutSoulFromOrderZone */
#define D12E3_REC_GRADE          0x2C                   /* card record: grade snapshot */
#define D12E3_REC_NAMES_N        0x330                  /* card record: how many names in the snapshot (<= 50) */
#define D12E3_REC_NAMES          0x338                  /* card record: name snapshot, one wchar_t * each */
#define D12E3_ZONE_LIST(f, pos)  ((uint8_t *)(f) + 0x470 + (size_t)(pos) * 0x28)   /* +0xC count, +0x18 FightCard ** */
#define D12E3_MAX_RECS           1024
#define D12E3_MAX_CARDS          64
#define D12E3_MAX_NAMES          50
#define D12E3_MAX_ZONE           256

typedef uint8_t (*D12e3ShareFn)(void *a, void *b, int32_t mode, uint8_t original, uint8_t with84);
typedef uint8_t (*D12e3HasNameFn)(void *card, const wchar_t *name, int32_t mode, uint8_t original, uint8_t with84);
static D12e3ShareFn d12e3_share;          /* cards_share_name 0x140115390 */
static D12e3HasNameFn d12e3_has_name;     /* card_has_name 0x1401257e0 */
static int g_d12e3_name_ok, g_d12e3_zone_ok, g_d12e3_hist_ok, g_d12e3_store_ok, g_d12e3_logs;

/* filter 198: value bit -> ePosition (fighter zone list index) */
static const struct { int32_t bit; uint16_t pos; } g_d12e3_zones[] = {
    {0x01, 10 /* soul */}, {0x02, 14 /* bind */}, {0x04, 11 /* drop */}, {0x08, 17 /* order zone */},
    {0x10, 12 /* damage */}, {0x20, 9 /* hand */}};

/* ---- filter 198: 1 = the card shares a name with another card in its owner's zones `bits`, 0 = it does not, -1 = it
   cannot be told (no game / fighter) ---- */
static int d12e3_name_in_zones(uint8_t *card, int32_t bits)
{
    uint8_t *g = game(), *f;
    uint16_t owner;
    size_t z;
    if (!g || !card) return -1;
    owner = card_owner(card);
    if (owner > 1) return -1;
    f = (uint8_t *)fighter_of(g + (owner + 0x1C) * 0x38);
    if (!f) return -1;
    for (z = 0; z < sizeof g_d12e3_zones / sizeof g_d12e3_zones[0]; z++) {
        uint8_t *list, **data;
        int i, n;
        if (!(bits & g_d12e3_zones[z].bit)) continue;
        list = D12E3_ZONE_LIST(f, g_d12e3_zones[z].pos);
        n = *(int32_t *)(list + 0xC);
        data = *(uint8_t ***)(list + 0x18);
        if (!data || n <= 0) continue;
        if (n > D12E3_MAX_ZONE) n = D12E3_MAX_ZONE;
        for (i = 0; i < n; i++)
            if (data[i] && data[i] != card && d12e3_share(card, data[i], 1, 0, 0)) return 1;
    }
    return 0;
}

/* ---- filter 200: 1 = the card shares a name with a card put into soul from an order zone this turn, 0 = it does not,
   -1 = it cannot be told ---- */
static int d12e3_oz_soul_shares(uint8_t *card)
{
    uint8_t *g = game();
    int p;
    if (!g || !card) return -1;
    for (p = 0; p < 2; p++) {
        uint8_t *list = g + 0x6B0 + D12E3_TURN_LIST(p), **recs;
        int i, n = *(int32_t *)(list + 0xC);
        recs = *(uint8_t ***)(list + 0x18);
        if (!recs || n <= 0) continue;
        if (n > D12E3_MAX_RECS) n = D12E3_MAX_RECS;
        for (i = 0; i < n; i++) {
            uint8_t *r = recs[i], *c;
            int j, k;
            if (!r || HREC_TYPE(r) != D12E3_HIST_OZ_SOUL) continue;
            k = HREC_COUNT(r);
            c = HREC_CARDS(r);
            for (j = 0; c && j < k && j < D12E3_MAX_CARDS; j++, c += REC_SIZE) {
                int x, nn = *(int32_t *)(c + D12E3_REC_NAMES_N);
                const wchar_t **names = (const wchar_t **)(c + D12E3_REC_NAMES);
                if (nn > D12E3_MAX_NAMES) nn = D12E3_MAX_NAMES;
                for (x = 0; x < nn; x++)
                    if (names[x] && names[x][0] && d12e3_has_name(card, names[x], 1, 0, 0)) return 1;
            }
        }
    }
    return 0;
}

/* qplayer = the query's player (0xFFFF on a record pair: no query) */
static uint8_t d12e3_filter(int32_t type, uint8_t *card, uint16_t qplayer, int32_t value)
{
    int s;
    if (!card) return 0;
    if (type == D12E3_FILTER_NAME_ZONES) {
        if (!g_d12e3_name_ok || !g_d12e3_zone_ok) return 0;
        s = d12e3_name_in_zones(card, value);
        return (uint8_t)(s == 0);
    }
    if (type == D12E3_FILTER_OWNER) {
        uint16_t o;
        if (qplayer > 1) return 0;
        o = card_owner(card);
        if (o > 1) return 0;
        return (uint8_t)((o == qplayer) == (value != 0));
    }
    if (type == D12E3_FILTER_OZ_SOUL) {
        if (!g_d12e3_name_ok || !g_d12e3_hist_ok) return 0;
        s = d12e3_oz_soul_shares(card);
        if (s < 0) return 0;
        return (uint8_t)((s == 0) == (value != 0));
    }
    return 0;
}

/* From pairbuild_hook: 1 = handled (the pair is filter 198 / 199 / 200). */
static int dzbt12_e3_pair(uint8_t *pair, void *query)
{
    int16_t t = pair ? *(int16_t *)pair : 0;
    if (t < D12E3_FILTER_NAME_ZONES || t > D12E3_FILTER_OZ_SOUL) return 0;
    add_criterion(query, t, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0);
    return 1;
}

/* From criteval_hook for criteria 198-200 (query +0 = its player; card = the live card). */
static uint8_t dzbt12_e3_crit(void *query, uint8_t *card, int32_t *crit)
{
    uint8_t r = 0;
    if (!card || !crit) return 0;
    GUARDED("DZ-BT12 E3 filter (query)",
            r = d12e3_filter(crit[0], card, query ? *(uint16_t *)query : (uint16_t)0xFFFF, crit[2]));
    return r;
}

/* From recpair_hook for filters 198 / 200 (rec = a card record: +0xD0 live card). */
static uint8_t dzbt12_e3_rec_filter(uint8_t *rec, int16_t type, int32_t value)
{
    uint8_t r = 0;
    if (!rec || (type != D12E3_FILTER_NAME_ZONES && type != D12E3_FILTER_OZ_SOUL)) return 0;
    GUARDED("DZ-BT12 E3 filter (record)", r = d12e3_filter(type, (uint8_t *)LIVE(rec), (uint16_t)0xFFFF, value));
    return r;
}

/* ---- condition 1320 -------------------------------------------------------------------------------------------- */
static int d12e3_compare(int32_t a, int32_t b, uint16_t mode)
{
    switch (mode) {
    case 0: case 1: return a >= b;
    case 2: return a <= b;
    case 3: return a > b;
    case 4: return a < b;
    case 5: return a == b;
    case 6: return a != b;
    }
    return 0;
}

static uint8_t d12e3_reveal_grades(void *ctx, uint16_t cmp)
{
    uint8_t *g = game(), *store, **recs;
    uint16_t me = OWNER((uint8_t *)ctx);
    int i, n, mine = 0, theirs = 0, r;
    int32_t gm = 0, go = 0;
    if (!g || me > 1) return 0;
    store = g + 0x6B0 + D12E3_STORE;
    n = *(int32_t *)(store + 0xC);
    recs = *(uint8_t ***)(store + 0x18);
    if (!recs || n <= 0) return 0;
    if (n > D12E3_MAX_RECS) n = D12E3_MAX_RECS;
    for (i = 0; i < n; i++) {
        uint8_t *rec = recs[i], *c;
        int j, k;
        if (!rec || HREC_TYPE(rec) != D12E3_KIND_REVEAL) continue;
        k = HREC_COUNT(rec);
        c = HREC_CARDS(rec);
        for (j = 0; c && j < k && j < D12E3_MAX_CARDS; j++, c += REC_SIZE) {
            int32_t gr = *(int32_t *)(c + D12E3_REC_GRADE);
            uint16_t o = OWNER(c);
            if (o == me) { if (!mine || gr > gm) gm = gr; mine = 1; }
            else if (o <= 1) { if (!theirs || gr > go) go = gr; theirs = 1; }
        }
    }
    r = mine && theirs && d12e3_compare(gm, go, cmp);
    if (g_d12e3_logs < 60) {
        g_d12e3_logs++;
        elog("DZ-BT12 E3: condition 1320 (player %u, compare %u): your revealed grade %d%s, the opponent's %d%s -> %d",
             me, cmp, gm, mine ? "" : " (none)", go, theirs ? "" : " (none)", r);
    }
    return (uint8_t)r;
}

/* From cond_hook for kinds 1320-1329 (ctx = record of the ability's card; cmp = count_compare low half). */
static uint8_t dzbt12_e3_condition(void *ctx, uint16_t kind, uint16_t cmp)
{
    uint8_t r = 0;
    if (!ctx || kind != D12E3_COND_REVEAL_GRADE || !g_d12e3_store_ok) return 0;
    GUARDED("DZ-BT12 E3 condition 1320", r = d12e3_reveal_grades(ctx, cmp));
    return r;
}

/* ---- install (layout checks only) ------------------------------------------------------------------------------ */
static void install_dzbt12_e3(void)
{
    /* zone low 0x4F (q+0x629): mov byte [rsp+0x20],0; xor r9d,r9d; mov r8d,esi (1); mov rdx,[rax+rcx*8]; mov rcx,r14;
       call cards_share_name (candidate, soul card, 1, 0, 0) */
    static const uint8_t share_call[] = {0xc6, 0x44, 0x24, 0x20, 0x00, 0x45, 0x33, 0xc9, 0x44, 0x8b, 0xc6, 0x48, 0x8b,
                                         0x14, 0xc8, 0x49, 0x8b, 0xce, 0xe8, 0x8d, 0x76, 0xff, 0xff};       /* 0x14011dcec */
    /* cards_share_name: modes 1/2 OR the names' results, 3/4 AND them (lea eax,[r14-3]; ... cmovbe) */
    static const uint8_t share_mode[] = {0x32, 0xd2, 0x41, 0x8d, 0x46, 0xfd, 0x0f, 0xb6, 0xfa, 0xba, 0x01, 0x00, 0x00,
                                         0x00, 0x3b, 0xc2, 0x0f, 0x46, 0xfa, 0x41};                          /* 0x1401154c6 */
    /* query_criterion_eval case 2: movzx r9d,[r8+0x8c]; lea rdx,[r8+0xc]; mov r8d,[r8+4]; mov rcx,r10;
       mov byte [rsp+0x20],0; call card_has_name_thunk (card, wchar_t *name, mode, original, 0) */
    static const uint8_t has_call[] = {0x45, 0x0f, 0xb6, 0x88, 0x8c, 0x00, 0x00, 0x00, 0x49, 0x8d, 0x50, 0x0c, 0x45,
                                       0x8b, 0x40, 0x04, 0x49, 0x8b, 0xca, 0xc6, 0x44, 0x24, 0x20, 0x00, 0xe8, 0x50,
                                       0x86, 0xff, 0xff};                                                      /* 0x14011cd13 */
    /* card_has_name_thunk: movzx eax,byte [rsp+0x28]; mov [rsp+0x28],al; jmp card_has_name 0x1401257e0 */
    static const uint8_t has_thunk[] = {0x0f, 0xb6, 0x44, 0x24, 0x28, 0x88, 0x44, 0x24, 0x28, 0xe9, 0x52, 0x04, 0x01,
                                        0x00};                                                                 /* 0x140115380 */
    /* fighter zone lists: movsx rax,ax; lea rax,[rax+rax*4]; lea rax,[rax+0x8e]; lea rax,[rbx+rax*8] */
    static const uint8_t zone_bytes[] = {0x48, 0x0f, 0xbf, 0xc0, 0x48, 0x8d, 0x04, 0x80, 0x48, 0x8d, 0x80, 0x8e, 0x00,
                                         0x00, 0x00, 0x48, 0x8d, 0x04, 0xc3};                                  /* 0x140133fae */
    /* sub_140119dc0 (a record's names): cmp [rdi+0x330],r8d; jle; lea r11,[rdi+0x338] */
    static const uint8_t names_bytes[] = {0x44, 0x39, 0x87, 0x30, 0x03, 0x00, 0x00, 0x7e, 0x43, 0x4c, 0x8d, 0x9f, 0x38,
                                          0x03, 0x00, 0x00};                                                   /* 0x140119e16 */
    /* put_soul_events: movzx ecx,word [rbx+0x12]; call 0x1401276e0 (order zone?); test al,al; je; movzx ecx,[rbx+4] */
    static const uint8_t oz_test[] = {0x0f, 0xb7, 0x4b, 0x12, 0xe8, 0x58, 0x1b, 0xdf, 0xff, 0x84, 0xc0, 0x0f, 0x84, 0xc2,
                                      0x00, 0x00, 0x00, 0x0f, 0xb7, 0x4b};                                     /* 0x140335b7f */
    /* ... mov dword [rsp+0x38],1; mov r8d,0x18 (history type 24); mov [rsp+0x30],ebp; mov r9,rsi; mov [rsp+0x28],rax;
       movzx edx,r14w (the card's owner) */
    static const uint8_t oz_write[] = {0xc7, 0x44, 0x24, 0x38, 0x01, 0x00, 0x00, 0x00, 0x41, 0xb8, 0x18, 0x00, 0x00,
                                       0x00, 0x89, 0x6c, 0x24, 0x30, 0x4c, 0x8b, 0xce, 0x48, 0x89, 0x44, 0x24, 0x28,
                                       0x41, 0x0f, 0xb7, 0xd6};                                                /* 0x140335c27 */
    /* 0x1401276e0: ePosition 17 / 24 / 25 are order zones */
    static const uint8_t oz_pos[] = {0x0f, 0xbf, 0xd1, 0x83, 0xea, 0x11, 0x74, 0x0d, 0x83, 0xea, 0x07, 0x74, 0x08, 0x83,
                                     0xfa, 0x01, 0x74, 0x03, 0x32, 0xc0, 0xc3, 0xb0, 0x01, 0xc3};             /* 0x1401276e0 */
    /* history_turn_append: list = hist + (p * 5 + 2) * 8 */
    static const uint8_t turn_bytes[] = {0x48, 0x0f, 0xbf, 0xc2, 0x48, 0x8b, 0xd6, 0x48, 0x8d, 0x0c, 0x85, 0x02, 0x00,
                                         0x00, 0x00, 0x48, 0x03, 0xc8, 0x49, 0x8d, 0x0c, 0xc8};                /* 0x14014f3ca */
    /* FightActReveal state 5: mov edx,0x1c; mov r8d,r15d; mov rcx,rdi; call 0x1400c7810 (store kind 28, all cards) */
    static const uint8_t reveal_bytes[] = {0xba, 0x1c, 0x00, 0x00, 0x00, 0x45, 0x8b, 0xc7, 0x48, 0x8b, 0xcf, 0xe8, 0x23,
                                           0xd2, 0xd8, 0xff};                                                  /* 0x14033a5dd */
    static const uint8_t store_bytes[] = {0x48, 0x8d, 0x8d, 0x40, 0x25, 0x00, 0x00};   /* 0x1400c753c lea rcx,[rbp+0x2540] */
    /* zone low 0x47: mov ebx,[rsi+0x2c] (record grade); mov rcx,r14; call card_grade; cmp eax,ebx */
    static const uint8_t grade_bytes[] = {0x8b, 0x5e, 0x2c, 0x49, 0x8b, 0xce, 0xe8, 0xd1, 0x93, 0xff, 0xff, 0x3b, 0xc3};
                                                                                                               /* 0x14011da54 */
    d12e3_share = (D12e3ShareFn)RVA(0x140115390);
    d12e3_has_name = (D12e3HasNameFn)RVA(0x1401257e0);
    g_d12e3_name_ok = memcmp(RVA(0x14011dcec), share_call, sizeof share_call) == 0 &&
                      memcmp(RVA(0x1401154c6), share_mode, sizeof share_mode) == 0 &&
                      memcmp(RVA(0x14011cd13), has_call, sizeof has_call) == 0 &&
                      memcmp(RVA(0x140115380), has_thunk, sizeof has_thunk) == 0;
    g_d12e3_zone_ok = memcmp(RVA(0x140133fae), zone_bytes, sizeof zone_bytes) == 0 &&
                      fighter_of == (FighterFn)RVA(0x1400549b0) && card_owner == (OwnerFn)RVA(0x140117590);
    g_d12e3_hist_ok = memcmp(RVA(0x140119e16), names_bytes, sizeof names_bytes) == 0 &&
                      memcmp(RVA(0x140335b7f), oz_test, sizeof oz_test) == 0 &&
                      memcmp(RVA(0x140335c27), oz_write, sizeof oz_write) == 0 &&
                      memcmp(RVA(0x1401276e0), oz_pos, sizeof oz_pos) == 0 &&
                      memcmp(RVA(0x14014f3ca), turn_bytes, sizeof turn_bytes) == 0;
    g_d12e3_store_ok = memcmp(RVA(0x14033a5dd), reveal_bytes, sizeof reveal_bytes) == 0 &&
                       memcmp(RVA(0x1400c753c), store_bytes, sizeof store_bytes) == 0 &&
                       memcmp(RVA(0x14011da54), grade_bytes, sizeof grade_bytes) == 0;
    elog("DZ-BT12 E3: filter 198 (name differs from your zones) %s, filter 199 (owner) on, filter 200 (name differs "
         "from cards put into soul from an order zone this turn) %s, condition 1320 (revealed grades) %s",
         g_d12e3_name_ok && g_d12e3_zone_ok ? "on" : "OFF (name compare / zone lists differ: matches nothing)",
         g_d12e3_name_ok && g_d12e3_hist_ok ? "on" : "OFF (name compare / type-24 history differs: matches nothing)",
         g_d12e3_store_ok ? "on" : "OFF (reveal store records differ: false)");
}

/* ---- self test ------------------------------------------------------------------------------------------------- */
/* fake names: two cards share a name when their ids agree modulo 1000 (18225 and 19225 = a reprint) */
static int32_t t_d12e3_share_calls, t_d12e3_has_calls, t_d12e3_bad_args, t_d12e3_crit[3], t_d12e3_join;
static int32_t t_d12e3_pair_orig_calls;
static uint8_t *t_d12e3_fighters[2];
static uint8_t t_d12e3_share(void *a, void *b, int32_t mode, uint8_t original, uint8_t with84)
{
    t_d12e3_share_calls++;
    if (mode != 1 || original || with84) t_d12e3_bad_args++;
    return (uint8_t)(a && b && FC_ID(a) % 1000 == FC_ID(b) % 1000);
}
static uint8_t t_d12e3_has(void *card, const wchar_t *name, int32_t mode, uint8_t original, uint8_t with84)
{
    wchar_t mine[16];
    t_d12e3_has_calls++;
    if (mode != 1 || original || with84) t_d12e3_bad_args++;
    if (!card || !name) return 0;
    swprintf(mine, 16, L"n%u", FC_ID(card) % 1000);
    return (uint8_t)(wcscmp(mine, name) == 0);
}
static uint16_t t_d12e3_owner(void *card) { return FC_PLAYER(card); }
static void *t_d12e3_fighter(void *slot)
{
    ptrdiff_t i = ((uint8_t *)slot - g_test_game) / 0x38 - 0x1C;
    return (i == 0 || i == 1) ? t_d12e3_fighters[i] : NULL;
}
static void t_d12e3_add_crit(void *q, int32_t kind, int32_t sub, int32_t value, int32_t join, uint8_t flag)
{
    (void)q; (void)sub; (void)flag; t_d12e3_crit[0] = kind; t_d12e3_crit[2] = value; t_d12e3_join = join;
}
static void t_d12e3_pair_orig(uint8_t *pair, void *query) { (void)pair; (void)query; t_d12e3_pair_orig_calls++; }
static uint8_t t_d12e3_crit_orig(void *q, uint8_t *card, int32_t *crit) { (void)q; (void)card; (void)crit; return 2; }
static uint8_t t_d12e3_rec_orig(uint8_t *rec, int16_t type, int32_t value) { (void)rec; (void)type; (void)value; return 3; }
static uint8_t t_d12e3_cond_orig(void *ctx, void *a2, void *a3, void *a4, uint16_t kind, uint8_t *sel, uint8_t *subj, int count, uint16_t cmp)
{ (void)ctx; (void)a2; (void)a3; (void)a4; (void)kind; (void)sel; (void)subj; (void)count; (void)cmp; return 4; }

static void self_test_dzbt12_e3(void)
{
    static uint8_t g[0x4000], fighter[2][0x1000], cards[12][0x100], ctx[0x40], q[0x40], rec[REC_SIZE];
    static uint8_t hrec[4][0xBD8], hcards[4][2 * REC_SIZE], srec[3][0xBD8], scards[3][2 * REC_SIZE];
    static uint8_t *zl[2][6][4], *tl[2][4], *sl[4];
    static const wchar_t *nm7 = L"n7", *nm9 = L"n9", *nm11 = L"n11", *nm8 = L"n8";
    D12e3ShareFn sh0 = d12e3_share; D12e3HasNameFn hn0 = d12e3_has_name; OwnerFn ow0 = card_owner;
    FighterFn fo0 = fighter_of; AddCritFn ac0 = add_criterion; PairBuildFn pb0 = pairbuild_orig;
    CritEvalFn ce0 = criteval_orig; RecPairFn rp0 = recpair_orig; CondFn c0 = cond_orig;
    uint8_t *tg0 = g_test_game;
    int nok = g_d12e3_name_ok, zok = g_d12e3_zone_ok, hok = g_d12e3_hist_ok, sok = g_d12e3_store_ok, logs = g_d12e3_logs;
    uint8_t pair[8], *h = g + 0x6B0, sel[0x30];
    int32_t crit[3];
    int i, z;

    CHECK(g_d12e3_name_ok, "DZ-BT12 E3: zone low 0x4F calls cards_share_name(candidate, card, 1, 0, 0); the game's name "
                           "criterion calls card_has_name(card, name, mode, original, 0) (filters 198 / 200 on)");
    CHECK(g_d12e3_zone_ok, "DZ-BT12 E3: fighter zone lists at +0x470 + 0x28 x ePosition, card_owner 0x140117590 (filter 198 on)");
    CHECK(g_d12e3_hist_ok, "DZ-BT12 E3: FightActPutSoul writes history type 24 for cards from an order zone (17/24/25) to "
                           "the owner's turn list hist+0x10+0x28*p; record names at +0x330/+0x338 (filter 200 on)");
    CHECK(g_d12e3_store_ok, "DZ-BT12 E3: FightActReveal writes store kind 28 to hist+0x2540; record grade +0x2C "
                            "(condition 1320 on)");

    memset(g, 0, sizeof g); memset(fighter, 0, sizeof fighter); memset(cards, 0, sizeof cards);
    memset(zl, 0, sizeof zl); memset(hrec, 0, sizeof hrec); memset(hcards, 0, sizeof hcards);
    memset(srec, 0, sizeof srec); memset(scards, 0, sizeof scards);
    g_test_game = g;
    d12e3_share = t_d12e3_share; d12e3_has_name = t_d12e3_has; card_owner = t_d12e3_owner; fighter_of = t_d12e3_fighter;
    add_criterion = t_d12e3_add_crit; pairbuild_orig = t_d12e3_pair_orig; criteval_orig = t_d12e3_crit_orig;
    recpair_orig = t_d12e3_rec_orig; cond_orig = t_d12e3_cond_orig;
    g_d12e3_name_ok = g_d12e3_zone_ok = g_d12e3_hist_ok = g_d12e3_store_ok = 1;
    t_d12e3_fighters[0] = fighter[0]; t_d12e3_fighters[1] = fighter[1];
    for (i = 0; i < 2; i++)
        for (z = 0; z < 6; z++) {
            uint8_t *l = D12E3_ZONE_LIST(fighter[i], g_d12e3_zones[z].pos);
            *(int32_t *)(l + 0xC) = 0; *(uint8_t ***)(l + 0x18) = zl[i][z];
        }
#define T_D12E3_CARD(n, id, player) do { *(uint32_t *)(cards[n] + 0x18) = (id); FC_PLAYER(cards[n]) = (player); } while (0)
#define T_D12E3_ZONE(p, z, n) (*(int32_t *)(D12E3_ZONE_LIST(fighter[p], g_d12e3_zones[z].pos) + 0xC) = (n))

    /* ---- the pair builder ---- */
    memset(pair, 0, sizeof pair);
    for (i = D12E3_FILTER_NAME_ZONES; i <= D12E3_FILTER_OZ_SOUL; i++) {
        *(int16_t *)pair = (int16_t)i; *(int16_t *)(pair + 2) = 2; *(int32_t *)(pair + 4) = 3;
        t_d12e3_crit[0] = -1; t_d12e3_pair_orig_calls = 0;
        pairbuild_hook(pair, NULL);
        CHECK(t_d12e3_crit[0] == i && t_d12e3_crit[2] == 3 && t_d12e3_join == 2 && t_d12e3_pair_orig_calls == 0,
              i == 198 ? "filter 198: the pair becomes criterion 198 (value, join word kept), through the pair builder hook" :
              i == 199 ? "filter 199: the pair becomes criterion 199 (value, join word kept)" :
                         "filter 200: the pair becomes criterion 200 (value, join word kept)");
    }
    *(int16_t *)pair = D12E3_FILTER_LAST; t_d12e3_crit[0] = -1;
    pairbuild_hook(pair, NULL);
    CHECK(t_d12e3_crit[0] == -1 && t_d12e3_pair_orig_calls == 1, "filter 201 (reserved, unused): the game's pair builder");

    /* ---- filter 198: name differs from every other card in the owner's soul / bind zone (bits) ---- */
    T_D12E3_CARD(0, 18001, 0);                    /* player 0's soul: name 1 */
    T_D12E3_CARD(1, 18014, 0);                    /* player 0's bind zone: name 14 */
    T_D12E3_CARD(2, 18050, 0);                    /* candidate in player 0's deck: name 50 */
    T_D12E3_CARD(3, 19001, 0);                    /* candidate: name 1 (a reprint of the soul card) */
    T_D12E3_CARD(4, 20014, 0);                    /* candidate: name 14 */
    T_D12E3_CARD(5, 18050, 1);                    /* player 1's soul: name 50 */
    T_D12E3_CARD(6, 21001, 1);                    /* player 1's candidate: name 1 */
    T_D12E3_CARD(7, 22050, 0);                    /* player 0's drop: name 50 */
    zl[0][0][0] = cards[0]; T_D12E3_ZONE(0, 0, 1);
    zl[0][1][0] = cards[1]; T_D12E3_ZONE(0, 1, 1);
    zl[1][0][0] = cards[5]; T_D12E3_ZONE(1, 0, 1);
    zl[0][2][0] = cards[7]; T_D12E3_ZONE(0, 2, 1);
    crit[0] = D12E3_FILTER_NAME_ZONES; crit[1] = 0; crit[2] = 3;
    t_d12e3_bad_args = 0; t_d12e3_share_calls = 0;
    CHECK(criteval_hook(NULL, cards[2], crit) == 1 && t_d12e3_share_calls == 2,
          "198 value 3: a name not in your soul or bind zone matches (each of the two cards compared)");
    CHECK(criteval_hook(NULL, cards[3], crit) == 0, "198 value 3: the same name as a card in your soul -> no");
    CHECK(criteval_hook(NULL, cards[4], crit) == 0, "198 value 3: the same name as a card in your bind zone -> no");
    crit[2] = 2;
    CHECK(criteval_hook(NULL, cards[3], crit) == 1 && criteval_hook(NULL, cards[4], crit) == 0,
          "198 value 2 (bind zone only): the soul's name passes, the bind zone's does not");
    crit[2] = 1;
    CHECK(criteval_hook(NULL, cards[4], crit) == 1 && criteval_hook(NULL, cards[3], crit) == 0,
          "198 value 1 (soul only): the bind zone's name passes, the soul's does not");
    CHECK(criteval_hook(NULL, cards[0], crit) == 1, "198: the card itself (in the soul) is not compared with itself");
    crit[2] = 0;
    CHECK(criteval_hook(NULL, cards[3], crit) == 1, "198 value 0: no zone -> every card");
    crit[2] = 3;
    CHECK(criteval_hook(NULL, cards[2], crit) == 1, "198: only the card OWNER's zones (player 1's soul has name 50) count");
    CHECK(criteval_hook(NULL, cards[6], crit) == 1, "198: player 1's card with name 1 is judged by player 1's zones -> passes");
    crit[2] = 4;
    CHECK(criteval_hook(NULL, cards[2], crit) == 0, "198 value 4 (drop): the same name as a card in your drop -> no");
    crit[2] = 0x3F;
    CHECK(criteval_hook(NULL, cards[2], crit) == 0 && criteval_hook(NULL, cards[6], crit) == 1,
          "198 value 0x3F (all six zones)");
    CHECK(t_d12e3_bad_args == 0, "198: cards_share_name gets (candidate, card, 1, 0, 0) as zone low 0x4F passes it");
    crit[2] = 3;
    memset(rec, 0, sizeof rec); LIVE(rec) = cards[3];
    CHECK(recpair_hook(rec, D12E3_FILTER_NAME_ZONES, 3) == 0 && recpair_hook(rec, D12E3_FILTER_NAME_ZONES, 2) == 1,
          "198 on a card record (trigger / history filters): judged on its live card");
    LIVE(rec) = NULL;
    CHECK(recpair_hook(rec, D12E3_FILTER_NAME_ZONES, 2) == 0, "198 on a record without a live card -> no");
    g_d12e3_zone_ok = 0;
    CHECK(criteval_hook(NULL, cards[2], crit) == 0, "198 with the zone layout check failed: matches nothing");
    g_d12e3_zone_ok = 1; g_d12e3_name_ok = 0;
    CHECK(criteval_hook(NULL, cards[2], crit) == 0, "198 with the name compare check failed: matches nothing");
    g_d12e3_name_ok = 1;
    t_d12e3_fighters[0] = NULL;
    CHECK(criteval_hook(NULL, cards[2], crit) == 0, "198: no fighter -> matches nothing");
    t_d12e3_fighters[0] = fighter[0];
    CHECK(criteval_hook(NULL, NULL, crit) == 0, "198: no card -> no");

    /* ---- filter 199: owner vs the query's player ---- */
    memset(q, 0, sizeof q);
    crit[0] = D12E3_FILTER_OWNER; crit[2] = 1;
    *(uint16_t *)q = 0;
    CHECK(criteval_hook(q, cards[2], crit) == 1 && criteval_hook(q, cards[5], crit) == 0,
          "199 value 1: the query player's (0) card matches, the opponent's does not");
    crit[2] = 0;
    CHECK(criteval_hook(q, cards[2], crit) == 0 && criteval_hook(q, cards[5], crit) == 1,
          "199 value 0: the other player's card matches");
    *(uint16_t *)q = 1;
    CHECK(criteval_hook(q, cards[2], crit) == 1 && criteval_hook(q, cards[5], crit) == 0,
          "199 value 0 with query player 1 (e.g. after zone low 0xE): player 0's card matches");
    crit[2] = 1;
    CHECK(criteval_hook(q, cards[5], crit) == 1, "199 value 1 with query player 1: player 1's card matches");
    CHECK(criteval_hook(NULL, cards[5], crit) == 0, "199 without a query -> no");
    *(uint16_t *)q = 7;
    CHECK(criteval_hook(q, cards[5], crit) == 0, "199 with a query player outside 0/1 -> no");
    LIVE(rec) = cards[2];
    CHECK(recpair_hook(rec, D12E3_FILTER_OWNER, 1) == 3, "199 on a record pair: the game's record-pair test (query pairs only)");
    CHECK(recpair_hook(rec, D12E3_FILTER_LAST, 1) == 3, "record filter 201 (reserved, unused): the game's record-pair test");
    crit[0] = D12E3_FILTER_LAST;
    CHECK(criteval_hook(q, cards[5], crit) == 2, "criterion 201 (reserved, unused): the game's evaluator");

    /* ---- filter 200: name differs from cards put into soul from an order zone this turn ---- */
    for (i = 0; i < 2; i++) { *(int32_t *)(h + D12E3_TURN_LIST(i) + 0xC) = 0; *(uint8_t ***)(h + D12E3_TURN_LIST(i) + 0x18) = tl[i]; }
    HREC_TYPE(hrec[0]) = 70; HREC_COUNT(hrec[0]) = 1; HREC_CARDS(hrec[0]) = hcards[0];          /* PutSoul only */
    *(int32_t *)(hcards[0] + D12E3_REC_NAMES_N) = 1; *(const wchar_t **)(hcards[0] + D12E3_REC_NAMES) = nm8;
    HREC_TYPE(hrec[1]) = D12E3_HIST_OZ_SOUL; HREC_COUNT(hrec[1]) = 1; HREC_CARDS(hrec[1]) = hcards[1];
    *(int32_t *)(hcards[1] + D12E3_REC_NAMES_N) = 1; *(const wchar_t **)(hcards[1] + D12E3_REC_NAMES) = nm7;
    HREC_TYPE(hrec[2]) = D12E3_HIST_OZ_SOUL; HREC_COUNT(hrec[2]) = 1; HREC_CARDS(hrec[2]) = hcards[2];   /* player 1 */
    *(int32_t *)(hcards[2] + D12E3_REC_NAMES_N) = 2;
    ((const wchar_t **)(hcards[2] + D12E3_REC_NAMES))[0] = nm9; ((const wchar_t **)(hcards[2] + D12E3_REC_NAMES))[1] = nm11;
    T_D12E3_CARD(8, 17007, 0); T_D12E3_CARD(9, 17011, 0); T_D12E3_CARD(10, 17005, 0); T_D12E3_CARD(11, 17008, 0);
    crit[0] = D12E3_FILTER_OZ_SOUL; crit[2] = 1;
    CHECK(criteval_hook(q, cards[8], crit) == 1 && criteval_hook(q, cards[9], crit) == 1,
          "200 value 1: nothing put into soul from an order zone this turn -> every card matches");
    tl[0][0] = hrec[0]; *(int32_t *)(h + D12E3_TURN_LIST(0) + 0xC) = 1;
    CHECK(criteval_hook(q, cards[11], crit) == 1, "200: a PutSoul record (type 70) alone does not count");
    tl[0][1] = hrec[1]; *(int32_t *)(h + D12E3_TURN_LIST(0) + 0xC) = 2;
    t_d12e3_bad_args = 0;
    CHECK(criteval_hook(q, cards[8], crit) == 0, "200 value 1: the same name as a card put into soul from the order zone -> no");
    CHECK(criteval_hook(q, cards[10], crit) == 1, "200 value 1: another name -> matches");
    crit[2] = 0;
    CHECK(criteval_hook(q, cards[8], crit) == 1 && criteval_hook(q, cards[10], crit) == 0,
          "200 value 0: only cards sharing such a name match");
    crit[2] = 1;
    tl[1][0] = hrec[2]; *(int32_t *)(h + D12E3_TURN_LIST(1) + 0xC) = 1;
    CHECK(criteval_hook(q, cards[9], crit) == 0, "200: player 1's turn list counts too (second name of a two-name card)");
    CHECK(t_d12e3_bad_args == 0, "200: card_has_name gets (candidate, name, 1, 0, 0) as the game's name criterion");
    *(int32_t *)(hcards[2] + D12E3_REC_NAMES_N) = 1;
    CHECK(criteval_hook(q, cards[9], crit) == 1, "200: only the record's own name snapshot (count +0x330) is read");
    *(int32_t *)(hcards[2] + D12E3_REC_NAMES_N) = 2;
    LIVE(rec) = cards[8];
    CHECK(recpair_hook(rec, D12E3_FILTER_OZ_SOUL, 1) == 0 && recpair_hook(rec, D12E3_FILTER_OZ_SOUL, 0) == 1,
          "200 on a card record: judged on its live card");
    g_d12e3_hist_ok = 0;
    CHECK(criteval_hook(q, cards[10], crit) == 0, "200 with the history layout check failed: matches nothing");
    g_d12e3_hist_ok = 1;
    for (i = 0; i < 2; i++) *(int32_t *)(h + D12E3_TURN_LIST(i) + 0xC) = 0;

    /* ---- condition 1320: revealed grades ---- */
    *(int32_t *)(h + D12E3_STORE + 0xC) = 0; *(uint8_t ***)(h + D12E3_STORE + 0x18) = sl;
    HREC_TYPE(srec[0]) = D12E3_KIND_REVEAL; HREC_COUNT(srec[0]) = 1; HREC_CARDS(srec[0]) = scards[0];   /* yours */
    OWNER(scards[0]) = 0; *(int32_t *)(scards[0] + D12E3_REC_GRADE) = 2;
    HREC_TYPE(srec[1]) = D12E3_KIND_REVEAL; HREC_COUNT(srec[1]) = 1; HREC_CARDS(srec[1]) = scards[1];   /* opponent's */
    OWNER(scards[1]) = 1; *(int32_t *)(scards[1] + D12E3_REC_GRADE) = 3;
    HREC_TYPE(srec[2]) = 29; HREC_COUNT(srec[2]) = 1; HREC_CARDS(srec[2]) = scards[2];                 /* not a reveal */
    OWNER(scards[2]) = 1; *(int32_t *)(scards[2] + D12E3_REC_GRADE) = 0;
    memset(ctx, 0, sizeof ctx); OWNER(ctx) = 0; memset(sel, 0, sizeof sel);
    sl[0] = srec[2]; sl[1] = srec[0];
    *(int32_t *)(h + D12E3_STORE + 0xC) = 2;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, D12E3_COND_REVEAL_GRADE, sel, NULL, 0, 1) == 0,
          "1320: your opponent revealed nothing (a store kind 29 record is not a reveal) -> false");
    sl[2] = srec[1]; *(int32_t *)(h + D12E3_STORE + 0xC) = 3;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1320, sel, NULL, 0, 1) == 0, "1320: your grade 2 >= the opponent's 3 -> false");
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1320, sel, NULL, 0, 0) == 0, "1320 count_compare 0 = 'or greater' -> false");
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1320, sel, NULL, 0, 2) == 1 && cond_hook(ctx, NULL, NULL, NULL, 1320, sel, NULL, 0, 4) == 1,
          "1320 count_compare 2 (or less) / 4 (less): grade 2 vs 3 -> true");
    *(int32_t *)(scards[0] + D12E3_REC_GRADE) = 3;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1320, sel, NULL, 0, 1) == 1 && cond_hook(ctx, NULL, NULL, NULL, 1320, sel, NULL, 0, 5) == 1 &&
          cond_hook(ctx, NULL, NULL, NULL, 1320, sel, NULL, 0, 3) == 0 && cond_hook(ctx, NULL, NULL, NULL, 1320, sel, NULL, 0, 6) == 0,
          "1320: grade 3 vs 3 -> or greater / equal true, greater / not equal false");
    *(int32_t *)(scards[0] + D12E3_REC_GRADE) = 4;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1320, sel, NULL, 0, 1) == 1 && cond_hook(ctx, NULL, NULL, NULL, 1320, sel, NULL, 0, 3) == 1,
          "1320: grade 4 vs 3 -> or greater / greater true");
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1320, sel, NULL, 0, 9) == 0, "1320: an unknown compare -> false");
    OWNER(ctx) = 1;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1320, sel, NULL, 0, 1) == 0 && cond_hook(ctx, NULL, NULL, NULL, 1320, sel, NULL, 0, 4) == 1,
          "1320 for player 1: its own grade 3 vs player 0's 4");
    OWNER(ctx) = 0;
    *(int32_t *)(scards[0] + D12E3_REC_GRADE) = 1;
    HREC_COUNT(srec[0]) = 2; OWNER(scards[0] + REC_SIZE) = 0; *(int32_t *)(scards[0] + REC_SIZE + D12E3_REC_GRADE) = 3;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1320, sel, NULL, 0, 1) == 1, "1320: two cards of yours (1 and 3): the highest counts");
    HREC_COUNT(srec[0]) = 1;
    sl[1] = srec[2]; *(int32_t *)(h + D12E3_STORE + 0xC) = 3;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1320, sel, NULL, 0, 2) == 0, "1320: you revealed nothing -> false (any compare)");
    sl[1] = srec[0];
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1321, sel, NULL, 0, 1) == 0 && cond_hook(ctx, NULL, NULL, NULL, 1329, sel, NULL, 0, 1) == 0,
          "conditions 1321 / 1329 (reserved, unused) are false");
    g_d12e3_store_ok = 0;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1320, sel, NULL, 0, 2) == 0, "1320: off when the layout check failed");
    g_d12e3_store_ok = 1;
    *(int32_t *)(h + D12E3_STORE + 0xC) = 0;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1320, sel, NULL, 0, 2) == 0, "1320: an empty resolution store -> false");
    *(uint8_t ***)(h + D12E3_STORE + 0x18) = NULL;
#undef T_D12E3_CARD
#undef T_D12E3_ZONE

    g_test_game = tg0;
    d12e3_share = sh0; d12e3_has_name = hn0; card_owner = ow0; fighter_of = fo0; add_criterion = ac0;
    pairbuild_orig = pb0; criteval_orig = ce0; recpair_orig = rp0; cond_orig = c0;
    g_d12e3_name_ok = nok; g_d12e3_zone_ok = zok; g_d12e3_hist_ok = hok; g_d12e3_store_ok = sok; g_d12e3_logs = logs;
}
