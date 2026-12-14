/* ---- DZ-BT12 worker E5 (for v10.6.114): "placed from drop this turn by the ability of ...", "the [Power] increase of
 * its [CONT] ability gets +N", "during your opponent's turn" -------------------------------------------------------
 * #included by vgdd2_engine.c after nameany.c (the last card module). Numbers of E5: events 740-749, conditions
 * 1340-1349, actions 680-689, statuses 585-589, dynamic 231-234, history 326-329, filters 206-209, select place 69,
 * cost place 95, zone low 0xEC, event high 0x116. USED: filter 206, condition 1340, action 680. Everything else is
 * reserved and keeps the game's default: filters 207-209 go to the game's pair builder (query_filter_pair 0x1400b9060
 * adds nothing for types above 34) / criterion evaluator, and as record pairs to the game's record_filter_pairs
 * 0x1400b1e20 (default case = false; 206 too: a query filter only); conditions 1341-1349 are false; actions 681-689 go
 * to the game's effect dispatcher (unknown = no act); no code fires or dispatches events 740-749 (the game's trigger
 * dispatcher: no match), reads event high 0x116 (disp_hook treats an unknown marker as a plain trigger), or touches
 * statuses 585-589, numbers 231-234, history 326-329, place 69, cost place 95 or zone low 0xEC (the game's zone-low
 * switch 0x1400b5f50 ignores codes above 0xA4).
 *
 * Cards: DZ-BT12/064 Call of Deep Lands (#1 filter 206, #0 action 680), DZ-BT12/077 Jewel Blaze Orb of Regeneration #1
 * (condition 1340). DZ-BT12/035 Knight of Sword Force, Caerdif needs no engine code: its granted AUTO "this unit loses
 * this ability" is the game's own action 308 (status 0xA6, see the note at the end).
 *
 *   filter 206  "your unit that was placed from your drop this turn by the ability of your card with the same card
 *              name as this card or (value V > 0) with name part V in its card name" (064 #1: "all of your units with
 *              Deeplands in their card names that were placed from drop by the ability of your card with the same card
 *              name as this card or with Reguregnus in its card name this turn"; spec: target 0x10001 = your units (VC
 *              + RC), pairs (206, 290) and (2, 292)). A query filter (selects, conditions, effect targets, CONT targets
 *              too). The pair builder (pairbuild_hook) turns the pair into criterion 206 with sub = the card id of the
 *              query's reference card: build_card_query 0x1400b9740 fills q+0x650 with the live card of the ability's
 *              own card record (0x14011b9c0) BEFORE it builds the filter pairs (0x1400b9060), so for a CONT that is
 *              the order-zone card itself. The criterion (criteval_hook, live candidate card) then needs:
 *              - the card is on VC / RC (live +0x20 = 1..6);
 *              - in its owner's turn list (game+0x6B0+0x10+0x28*player: +0xC count, +0x18 record pointers, only this
 *                turn's records, chronological) the LATEST placement record of this live card that brought it onto
 *                the field (types 39 EntryVanguard, 49 Entry, 50 EntryRearguard; a record whose previous position is
 *                1..7 = a move inside the field is skipped) shows previous position 11 = the drop. Writers: the ride
 *                act (ride_act_history 0x14033acc0: 39 at 0x14033ade3, 49 at 0x14033ae5a, after vanguard_placed_events:
 *                card on VC, +0x12 = 11 when ridden from the drop: 014's ride), the stride act (39 / 49), and every
 *                call / RC placement act (e.g. 0x14032fd20: records refreshed by 0x14016b570 first, then 50 at
 *                0x140330511 and 49 after it; the same act tests +0x12 for its own "from soul / hand / drop" types);
 *              - that record matches history_record_match 0x140150910 with flags 1 (source = a card of the unit's
 *                owner: source record +0xC owner, +0xD8 live) and the source block (q+0x20 count, +0x24 filter, +0x28
 *                value; ANDed pairs through record_filter_pairs on the source snapshot taken at that time): filter 1
 *                = the reference card's id (same card name: every printing), OR (second match) filter 2 = name part V.
 *                Neither given (no reference, V = 0) = any card of yours.
 *              The latest such record only: a unit placed by Call of Deep Lands, retired and called again by another
 *              card (or from hand) no longer counts; a card that left the field is not on VC / RC. The turn lists are
 *              the game's own (same in both games online, cleared every turn), no notes of our own.
 *   condition 1340 "it is your opponent's turn" (077 #1 "When your unit is retired from (RC) by your opponent's card
 *              effect during your opponent's turn"): turn player game+0x33D8 is not the owner of the ability's card
 *              (record +4), as condition 1011 (dzbt10's "it is your turn") with the other answer; false outside a
 *              fight. No subject block: usable as `cond_kind` too.
 *   action 680 "the [Power] increase of the targets' [CONT] abilities gets +`amount` until end of turn" (064 #0 "choose
 *              a Call of Deep Lands from your order zone, and the [Power] increase of its [CONT] ability gets +5000
 *              until end of turn"; target 0x1B0000 = the chosen card). Notes {live card, its instance live +0x60, turn,
 *              amount}; a second play adds up (+10000 ...). A CONT is applied every CONT update (cont_apply 0x140327460
 *              builds a fresh status for each target through FightTableAbility vf39 status_build 0x1400b0df0, compares
 *              it with the unit's statuses including the amount +0x20, 0x140112080, and replaces a different one);
 *              status_build takes the amount from per_x_amount 0x1402f6780(record of the ability's card, ability,
 *              effect) at 0x1400b0ef8 and stores it at +0x20 (power statuses are not recomputed later: status_value
 *              0x140112140). DZ-BT11 E4 already detours per_x_amount (x4_perx_hook); one marked line there passes its
 *              result through dzbt12_e5_perx, which adds the noted amounts when the ability is a FightTableAbility
 *              (vtable 0x140802630) of kind 1 = CONT (row copy at +0x48, kind +0x08: the kind getter 0x1400afde0), the
 *              effect's status kind is 1 = power (status_of_effect), the amount is a positive increase and the ability's
 *              card is a noted card with the same instance (it has not left that zone) this turn. So the order-zone
 *              card's own CONT gives +5000 more to each of its targets, only while it applies (opponent's vanguard
 *              grade 3+), until end of turn. Duration other than "until end of turn" is not read (064 uses 1).
 *
 * Hooks: NONE of its own. Shared: the query pair builder 0x1400b9060 (pairbuild_hook), criterion evaluator 0x14011cb70
 * (criteval_hook), conditions 0x1402e3410 (cond_hook), effect dispatcher 0x1402f5140 (eff_hook), per_x_amount
 * 0x1402f6780 (dzbt11_e4.c x4_perx_hook, one line). The game code the values rely on is memcmp-checked at install
 * (g_z5_hist_ok, g_z5_cont_ok; off + logged on a mismatch: filter 206 matches nothing, action 680 adds nothing).
 * Notes are per fight (dzbt12_e5_fight_reset from engine_fight_reset). Everything runs under GUARDED.
 *
 * 035 Caerdif (no code): the game's action 308 (Rezael DZ-BT01/010 #2 "and you lose this ability") is the generic
 * status case: status 0xA6 (action_status_table[308]) whose +0x48 = the resolving ability's handle (status_build
 * 0x1400b0f08: ability +8, the per-slot handle 0x1402f3330 / 0x1402f3550 check). FightAbilityBase vf2 0x1400abf00 (every
 * AUTO's "can it activate", after table_ability_can_trigger's grant check) refuses an ability whose card record holds an
 * active 0xA6 status with that handle (0x140119f30(record, 0xA6, ability +8), record +0x4D0 snapshot of status +0x48).
 * 308 on 0x210000 (this unit = the unit holding the granted ability) with duration 1 = "this unit loses this ability"
 * for that ability instance only (another Caerdif's grant has another handle). */

#define Z5_FILTER_PLACED_DROP   206
#define Z5_FILTER_LAST          209
#define Z5_COND_OPP_TURN        1340
#define Z5_COND_LAST            1349
#define Z5_ACT_CONT_POWER       680
#define Z5_ACT_LAST             689
#define Z5_POS_DROP             11
#define Z5_T_ENTRY_VANGUARD     39
#define Z5_T_ENTRY              49
#define Z5_T_ENTRY_REARGUARD    50
#define Z5_MAX_RECS             4096
#define Z5_MAX_CARDS            64
#define Z5_NOTES                16
#define Z5_KIND_CONT            1
#define Z5_STATUS_POWER         1
#define Z5_Q_REF(q)             (*(uint8_t **)((uint8_t *)(q) + 0x650))   /* build_card_query's reference live card */

typedef struct { void *card; uint32_t version; int32_t turn; int32_t amount; } Z5Note;
static Z5Note g_z5_notes[Z5_NOTES];
static int g_z5_any;                                   /* notes were written this fight (quick exit for per_x) */
static int g_z5_hist_ok, g_z5_cont_ok, g_z5_logs;

static void z5_log(const char *fmt, int a, int b, int c, int d)
{
    if (g_z5_logs++ < 60) elog(fmt, a, b, c, d);
}

static void dzbt12_e5_fight_reset(void)                /* engine_fight_reset: notes hold live card pointers */
{
    memset(g_z5_notes, 0, sizeof g_z5_notes);
    g_z5_any = 0;
}

/* ---- filter 206 ------------------------------------------------------------------------------------------------ */
static int z5_entry_type(uint16_t t) { return t == Z5_T_ENTRY_VANGUARD || t == Z5_T_ENTRY || t == Z5_T_ENTRY_REARGUARD; }
static int z5_field_pos(uint16_t p) { return p >= 1 && p <= 7; }

/* history_record_match with flags 1 (by your card) and at most one source pair */
static int z5_source_match(uint8_t *rec, uint16_t player, int16_t ftype, int32_t fvalue)
{
    uint8_t q[0x58];
    memset(q, 0, sizeof q);
    *(uint16_t *)q = player;
    *(uint16_t *)(q + 2) = HREC_TYPE(rec);
    *(uint32_t *)(q + 0x10) = 1;
    if (ftype) {
        *(uint32_t *)(q + 0x20) = 1;
        *(int32_t *)(q + 0x24) = ftype;
        *(int32_t *)(q + 0x28) = fvalue;
    }
    return rec_match(rec, q) ? 1 : 0;
}

static int z5_placed_from_drop(uint8_t *card, int32_t ref_id, int32_t part)
{
    uint8_t *g = game(), *list, **recs, *last = NULL, *lastc = NULL;
    uint16_t player, zone;
    int i, j, n, r;
    if (!g || !card) return 0;
    player = FC_PLAYER(card);
    zone = CARD_ZONE(card);
    if (player > 1 || zone < 1 || zone > 6) return 0;
    list = g + 0x6B0 + 0x10 + 0x28 * player;
    n = *(int32_t *)(list + 0xC);
    recs = *(uint8_t ***)(list + 0x18);
    if (!recs || n <= 0) return 0;
    if (n > Z5_MAX_RECS) n = Z5_MAX_RECS;
    for (i = 0; i < n; i++) {
        uint8_t *rec = recs[i], *c;
        int k;
        if (!rec || !z5_entry_type(HREC_TYPE(rec))) continue;
        k = HREC_COUNT(rec);
        c = HREC_CARDS(rec);
        for (j = 0; c && j < k && j < Z5_MAX_CARDS; j++, c += REC_SIZE)
            if (LIVE(c) == card && !z5_field_pos(PREV_POS(c))) { last = rec; lastc = c; break; }
    }
    if (!last || PREV_POS(lastc) != Z5_POS_DROP) return 0;
    if (ref_id <= 0 && part <= 0) r = z5_source_match(last, player, 0, 0);
    else r = (ref_id > 0 && z5_source_match(last, player, 1, ref_id)) || (part > 0 && z5_source_match(last, player, 2, part));
    z5_log("DZ-BT12 E5: filter 206: card %d (player %d) placed from the drop this turn, by the named source: %d (part %d)",
           (int)FC_ID(card), player, r, part);
    return r;
}

/* From pairbuild_hook: 1 = handled (the pair is filter 206). sub = the query's reference card id ("this card"). */
static int dzbt12_e5_pair(uint8_t *pair, void *query)
{
    int32_t ref = 0;
    if (!pair || *(int16_t *)pair != Z5_FILTER_PLACED_DROP) return 0;
    GUARDED("DZ-BT12 E5 filter 206 reference", {
        uint8_t *rc = query ? Z5_Q_REF(query) : NULL;
        ref = rc ? (int32_t)FC_ID(rc) : 0;
    })
    add_criterion(query, Z5_FILTER_PLACED_DROP, ref, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0);
    return 1;
}

/* From criteval_hook for criterion 206 (card = the live candidate; crit[1] = reference id, crit[2] = value);
   207-209 never get here (the game's evaluator). */
static uint8_t dzbt12_e5_crit(uint8_t *card, int32_t *crit)
{
    uint8_t r = 0;
    if (!crit || crit[0] != Z5_FILTER_PLACED_DROP || !g_z5_hist_ok || !card) return 0;
    GUARDED("DZ-BT12 E5 filter 206", r = (uint8_t)z5_placed_from_drop(card, crit[1], crit[2]));
    return r;
}

/* ---- condition 1340 -------------------------------------------------------------------------------------------- */
/* From cond_hook for kinds 1340-1349 (ctx = record of the ability's card). */
static uint8_t dzbt12_e5_condition(void *ctx, uint16_t kind)
{
    uint8_t r = 0;
    if (!ctx || kind != Z5_COND_OPP_TURN) return 0;
    GUARDED("DZ-BT12 E5 condition 1340", {
        uint8_t *g = game();
        uint16_t me = OWNER((uint8_t *)ctx);
        r = (uint8_t)(g && me <= 1 && TURN_PLAYER(g) <= 1 && TURN_PLAYER(g) != me);
    })
    return r;
}

/* ---- action 680 + the CONT power bonus --------------------------------------------------------------------------- */
static void z5_note_add(uint8_t *card, int32_t amount)
{
    uint8_t *g = game();
    int32_t turn;
    int i, free_i = -1;
    if (!g || !card) return;
    turn = TURN_NO(g);
    for (i = 0; i < Z5_NOTES; i++) {
        Z5Note *nt = &g_z5_notes[i];
        if (nt->card == card && nt->version == FC_VERSION(card) && nt->turn == turn) {
            nt->amount += amount;
            z5_log("DZ-BT12 E5: action 680: card %d's CONT power increases +%d this turn (turn %d)", (int)FC_ID(card),
                   nt->amount, turn, 0);
            return;
        }
        if (free_i < 0 && (!nt->card || nt->turn != turn)) free_i = i;
    }
    if (free_i < 0) { z5_log("DZ-BT12 E5: action 680: no room for card %d", (int)FC_ID(card), 0, 0, 0); return; }
    g_z5_notes[free_i].card = card;
    g_z5_notes[free_i].version = FC_VERSION(card);
    g_z5_notes[free_i].turn = turn;
    g_z5_notes[free_i].amount = amount;
    g_z5_any = 1;
    z5_log("DZ-BT12 E5: action 680: card %d's CONT power increases +%d this turn (turn %d)", (int)FC_ID(card), amount,
           turn, 0);
}

static int32_t z5_bonus(uint8_t *card)
{
    uint8_t *g = game();
    int32_t sum = 0;
    int i;
    if (!g || !card) return 0;
    for (i = 0; i < Z5_NOTES; i++)
        if (g_z5_notes[i].card == card && g_z5_notes[i].version == FC_VERSION(card) && g_z5_notes[i].turn == TURN_NO(g))
            sum += g_z5_notes[i].amount;
    return sum;
}

/* From eff_hook for actions 680-689: 1 = handled (no act queued), 0 = the game's dispatcher. */
static int dzbt12_e5_effect(int16_t action, uint16_t player, const uint8_t *eff, uint8_t *targets)
{
    int32_t amount;
    int i, n;
    void **d;
    (void)player;
    if (action != Z5_ACT_CONT_POWER) return 0;
    if (!eff || !targets) return 1;
    amount = *(const int32_t *)(eff + 0x6C);
    n = *(int32_t *)(targets + 0xC);
    d = *(void ***)(targets + 0x18);
    if (amount <= 0 || amount > 1000000 || !d) return 1;
    if (n > 16) n = 16;
    for (i = 0; i < n; i++)
        if (d[i]) z5_note_add((uint8_t *)d[i], amount);
    return 1;
}

/* From dzbt11_e4.c x4_perx_hook (per_x_amount 0x1402f6780: rec = record of the ability's card, ab = the ability,
   eff = the effect entry, r = the game's amount). */
static int32_t dzbt12_e5_perx(void *rec, void *ab, void *eff, int32_t r)
{
    int32_t add = 0;
    if (!g_z5_any || !g_z5_cont_ok || !rec || !ab || !eff || r <= 0) return r;
    GUARDED("DZ-BT12 E5 CONT power", {
        uint8_t *a = (uint8_t *)ab, *live = (uint8_t *)LIVE((uint8_t *)rec);
        if (live && *(void **)a == (void *)RVA(0x140802630) && *(int32_t *)(a + 0x48 + 8) == Z5_KIND_CONT &&
            status_of_effect((uint8_t *)eff) == Z5_STATUS_POWER)
            add = z5_bonus(live);
    })
    if (add > 0 && add < 10000000) return r + add;
    return r;
}

/* ---- install (layout checks only) ------------------------------------------------------------------------------ */
static int z5_rel_to(uintptr_t site, uint8_t op, uintptr_t target)     /* call (E8) / jmp (E9) rel32 at site -> target */
{
    uint8_t *p = RVA(site);
    return p[0] == op && p + 5 + *(int32_t *)(p + 1) == RVA(target);
}

static void install_dzbt12_e5(void)
{
    /* ride_act_history: r8d = 0x31 (49 Entry) for the new vanguard, then history_write_card */
    static const uint8_t ride_49[] = {0x41, 0xb8, 0x31, 0x00, 0x00, 0x00, 0x89, 0x74, 0x24, 0x20, 0x4c, 0x8b, 0xcb, 0x0f,
                                      0xb7, 0xd0, 0x48, 0x8b, 0xcf};                     /* 0x14033ae47 */
    static const uint8_t ride_39[] = {0x41, 0xb8, 0x27, 0x00, 0x00, 0x00};               /* 0x14033add0 (39) */
    /* call act 0x14032fd20: r8d = 0x32 (50) / 0x31 (49), r9 = source, record [rsp+0x20], history_write_rec */
    static const uint8_t call_50[] = {0x41, 0xb8, 0x32, 0x00, 0x00, 0x00, 0x89, 0x6c, 0x24, 0x30, 0x4c, 0x8b, 0xcb};
    static const uint8_t call_49[] = {0x41, 0xb8, 0x31, 0x00, 0x00, 0x00, 0x89, 0x6c, 0x24, 0x30, 0x4c, 0x8b, 0xcb};
    /* turn list of `player` = hist + 0x10 + 0x28 * player (0x14014f380) */
    static const uint8_t list_of[] = {0x48, 0x0f, 0xbf, 0xc2, 0x48, 0x8b, 0xd6, 0x48, 0x8d, 0x0c, 0x85, 0x02, 0x00, 0x00,
                                      0x00, 0x48, 0x03, 0xc8, 0x49, 0x8d, 0x0c, 0xc8};   /* 0x14014f3ca */
    /* history_record_match: type word, flag 1 = source live + source owner == query player, source block at q+0x20 */
    static const uint8_t m_type[] = {0x0f, 0xb7, 0x42, 0x02, 0x66, 0x39, 0x01};          /* 0x140150937 */
    static const uint8_t m_flag1[] = {0x4c, 0x39, 0xb3, 0xd8, 0x00, 0x00, 0x00, 0x74, 0x09, 0x0f, 0xb7, 0x06, 0x66, 0x39,
                                      0x43, 0x0c};                                       /* 0x1401509c1 */
    static const uint8_t m_srcblk[] = {0x48, 0x8d, 0x56, 0x20, 0x48, 0x8d, 0x4b, 0x08};  /* 0x140150b97 */
    /* build_card_query: reference card (0x14011b9c0: q+0x650 = record +0xD0) before the filter pairs (0x1400b9060) */
    static const uint8_t ref_fill[] = {0x44, 0x0f, 0xb7, 0x4a, 0x10, 0x48, 0x8b, 0x82, 0xd0, 0x00, 0x00, 0x00, 0x44, 0x8b,
                                       0x42, 0x0c, 0x48, 0x89, 0x81, 0x50, 0x06, 0x00, 0x00};   /* 0x14011b9c0 */
    /* status_build: per_x_amount(record r13, ability rdi, effect rbp) -> status +0x20 */
    static const uint8_t perx_call[] = {0x4c, 0x8b, 0xc5, 0x48, 0x8b, 0xd7, 0x49, 0x8b, 0xcd, 0x8b, 0xd8};  /* 0x1400b0eed */
    static const uint8_t perx_store[] = {0x89, 0x46, 0x20};                              /* 0x1400b0efd */
    /* FightTableAbility vf5 (kind): lea rax,[rcx+0x48]; ...; mov eax,[rax+8] */
    static const uint8_t kind_get[] = {0x48, 0x8d, 0x41, 0x48, 0x48, 0x85, 0xc0, 0x75, 0x01, 0xc3, 0x8b, 0x40, 0x08, 0xc3};
    /* cont_apply: call [rax+0x138] = vf39 status_build per CONT effect */
    static const uint8_t cont_vf39[] = {0xff, 0x90, 0x38, 0x01, 0x00, 0x00};             /* 0x1403277b9 */

    g_z5_hist_ok = rec_match == (RecMatchFn)RVA(0x140150910) &&
        memcmp(RVA(0x14033ae47), ride_49, sizeof ride_49) == 0 && z5_rel_to(0x14033ae5a, 0xE8, 0x1400f4f30) &&
        memcmp(RVA(0x14033add0), ride_39, sizeof ride_39) == 0 && z5_rel_to(0x14033ade3, 0xE8, 0x1400f4f30) &&
        memcmp(RVA(0x1403304f4), call_50, sizeof call_50) == 0 && z5_rel_to(0x140330511, 0xE8, 0x1400c52e0) &&
        memcmp(RVA(0x140330587), call_49, sizeof call_49) == 0 && z5_rel_to(0x14032fe50, 0xE8, 0x14016b570) &&
        memcmp(RVA(0x14014f3ca), list_of, sizeof list_of) == 0 &&
        memcmp(RVA(0x140150937), m_type, sizeof m_type) == 0 && memcmp(RVA(0x1401509c1), m_flag1, sizeof m_flag1) == 0 &&
        memcmp(RVA(0x140150b97), m_srcblk, sizeof m_srcblk) == 0 && z5_rel_to(0x140150b9f, 0xE8, 0x1400b25b0) &&
        memcmp(RVA(0x14011b9c0), ref_fill, sizeof ref_fill) == 0 && z5_rel_to(0x1400b9781, 0xE8, 0x14011b9c0) &&
        z5_rel_to(0x1400b97dd, 0xE8, 0x1400b9060);
    g_z5_cont_ok = x4_perx_orig != NULL &&
        memcmp(RVA(0x1400b0eed), perx_call, sizeof perx_call) == 0 && z5_rel_to(0x1400b0ef8, 0xE8, 0x1402f6780) &&
        memcmp(RVA(0x1400b0efd), perx_store, sizeof perx_store) == 0 &&
        memcmp(RVA(0x1400afde0), kind_get, sizeof kind_get) == 0 &&
        memcmp(RVA(0x1403277b9), cont_vf39, sizeof cont_vf39) == 0;
    elog("DZ-BT12 E5: filter 206 (placed from drop by a named card) %s, condition 1340 (opponent's turn) on, action 680 "
         "(CONT power +N) %s",
         g_z5_hist_ok ? "on" : "OFF (history writers / record match / query reference differ: matches nothing)",
         g_z5_cont_ok ? "on" : "OFF (per_x_amount not hooked or status_build / CONT code differs: adds nothing)");
}

/* ---- self test ------------------------------------------------------------------------------------------------- */
static int32_t t_z5_crit[3], t_z5_join, t_z5_pair_orig_calls, t_z5_crit_orig_calls, t_z5_perx_base;
static void t_z5_add_crit(void *q, int32_t kind, int32_t sub, int32_t value, int32_t join, uint8_t flag)
{
    (void)q; (void)flag; t_z5_crit[0] = kind; t_z5_crit[1] = sub; t_z5_crit[2] = value; t_z5_join = join;
}
static void t_z5_pair_orig(uint8_t *pair, void *query) { (void)pair; (void)query; t_z5_pair_orig_calls++; }
static uint8_t t_z5_crit_orig(void *q, uint8_t *card, int32_t *crit) { (void)q; (void)card; (void)crit; t_z5_crit_orig_calls++; return 2; }
/* record pairs on the source snapshot: 1 = same card (id), 2 = name part (18214 / 18215 have 290 Reguregnus + 292) */
static uint8_t t_z5_rec_orig(uint8_t *rec, int16_t type, int32_t value)
{
    uint32_t id = *(uint32_t *)rec & 0x7FFFFFFFu;
    if (type == 1) return (uint8_t)(id == (uint32_t)value);
    if (type == 2) return (uint8_t)((id == 18214 || id == 18215) && (value == 290 || value == 292));
    return 0;
}
static int32_t t_z5_perx(void *a, void *b, void *c, void *d, void *e, void *f)
{
    (void)a; (void)b; (void)c; (void)d; (void)e; (void)f; return t_z5_perx_base;
}

static void self_test_dzbt12_e5(void)
{
    static uint8_t g[0x4000], unit[0x100], vg[0x100], codl[0x100], codl2[0x100], other[0x100], q[0x700];
    static uint8_t hrec[6][0xBD8], crec[6][REC_SIZE];
    static uint8_t *hptrs[6];
    static uint8_t ctx[0x40], eff[0x8C], eff1[0x8C], tl[0x20], ab[0x48 + 0x1BE8], ab2[0x48 + 0x1BE8], crr[REC_SIZE];
    static void *tdata[2];
    AddCritFn ac0 = add_criterion; PairBuildFn pb0 = pairbuild_orig; CritEvalFn ce0 = criteval_orig;
    RecPairFn rp0 = recpair_orig; X4PerXFn px0 = x4_perx_orig;
    int hok = g_z5_hist_ok, cok = g_z5_cont_ok, logs = g_z5_logs;
    uint8_t *list = g + 0x6B0 + 0x10, *list1 = g + 0x6B0 + 0x10 + 0x28, pair[8];
    int32_t crit[3];
    int i;

    elog("self test: DZ-BT12 E5 (filter 206, condition 1340, action 680)");
    CHECK(g_z5_hist_ok, "DZ-BT12 E5: ride / call acts write types 39 / 49 / 50, turn list hist+0x10+0x28*p, "
                        "history_record_match flag 1 + source block, query reference q+0x650 before the pairs (filter 206 on)");
    CHECK(g_z5_cont_ok, "DZ-BT12 E5: per_x_amount hooked (DZ-BT11 E4), status_build stores its amount at +0x20, "
                        "FightTableAbility kind getter, cont_apply calls vf39 (action 680 on)");
    CHECK(rec_match == (RecMatchFn)RVA(0x140150910), "DZ-BT12 E5: rec_match = history_record_match 0x140150910 (real code below)");

    /* ---- filter 206: pair builder ---- */
    add_criterion = t_z5_add_crit; pairbuild_orig = t_z5_pair_orig; criteval_orig = t_z5_crit_orig;
    recpair_orig = t_z5_rec_orig;
    memset(codl, 0, sizeof codl); *(uint32_t *)(codl + 0x18) = 18264u | 0x80000000u;
    memset(q, 0, sizeof q); *(uint8_t **)(q + 0x650) = codl;
    memset(pair, 0, sizeof pair);
    *(int16_t *)pair = Z5_FILTER_PLACED_DROP; *(int16_t *)(pair + 2) = 0; *(int32_t *)(pair + 4) = 290;
    memset(t_z5_crit, 0xFF, sizeof t_z5_crit); t_z5_pair_orig_calls = 0;
    pairbuild_hook(pair, q);
    CHECK(t_z5_crit[0] == 206 && t_z5_crit[1] == 18264 && t_z5_crit[2] == 290 && t_z5_join == 0 && t_z5_pair_orig_calls == 0,
          "filter 206: criterion 206, sub = the query's reference card id (q+0x650: this card, 18264), value 290 (pair builder hook)");
    *(int16_t *)(pair + 2) = 2;
    pairbuild_hook(pair, NULL);
    CHECK(t_z5_crit[0] == 206 && t_z5_crit[1] == 0 && t_z5_join == 2, "filter 206: join word kept; no query reference -> sub 0");
    *(int16_t *)pair = 207; t_z5_crit[0] = -1;
    pairbuild_hook(pair, q);
    *(int16_t *)pair = 209;
    pairbuild_hook(pair, q);
    CHECK(t_z5_crit[0] == -1 && t_z5_pair_orig_calls == 2, "filters 207 / 209 (reserved, unused): the game's pair builder");

    /* ---- filter 206: criterion on a fake turn list ---- */
    g_test_game = g; g_z5_hist_ok = 1;
    memset(g, 0, sizeof g); memset(hrec, 0, sizeof hrec); memset(crec, 0, sizeof crec);
    memset(unit, 0, sizeof unit); memset(vg, 0, sizeof vg); memset(other, 0, sizeof other);
    *(uint32_t *)(unit + 0x18) = 18214; FC_PLAYER(unit) = 0; CARD_ZONE(unit) = 3;      /* a Deeplands unit on RC */
    *(uint32_t *)(vg + 0x18) = 18215; FC_PLAYER(vg) = 0; CARD_ZONE(vg) = 1;            /* ridden from the drop */
    for (i = 0; i < 6; i++) {
        HREC_COUNT(hrec[i]) = 1; HREC_CARDS(hrec[i]) = crec[i]; hptrs[i] = hrec[i];
        OWNER(hrec[i] + 8) = 0;                                                         /* source owner (rec +0xC) */
        LIVE(hrec[i] + 8) = codl;                                                       /* source live (rec +0xD8) */
        *(uint32_t *)(hrec[i] + 8) = 18264;                                             /* source snapshot id */
        OWNER(crec[i]) = 0;
    }
    /* call from the drop by Call of Deep Lands: 50 + 49 */
    HREC_TYPE(hrec[0]) = Z5_T_ENTRY_REARGUARD; LIVE(crec[0]) = unit; POS(crec[0]) = 3; PREV_POS(crec[0]) = Z5_POS_DROP;
    HREC_TYPE(hrec[1]) = Z5_T_ENTRY; LIVE(crec[1]) = unit; POS(crec[1]) = 3; PREV_POS(crec[1]) = Z5_POS_DROP;
    /* 014's ride from the drop: 39 + 49, source = a Reguregnus vanguard (18214 snapshot) */
    HREC_TYPE(hrec[2]) = Z5_T_ENTRY_VANGUARD; LIVE(crec[2]) = vg; POS(crec[2]) = 1; PREV_POS(crec[2]) = Z5_POS_DROP;
    LIVE(hrec[2] + 8) = other; *(uint32_t *)(hrec[2] + 8) = 18214;
    HREC_TYPE(hrec[3]) = Z5_T_ENTRY; LIVE(crec[3]) = vg; POS(crec[3]) = 1; PREV_POS(crec[3]) = Z5_POS_DROP;
    LIVE(hrec[3] + 8) = other; *(uint32_t *)(hrec[3] + 8) = 18214;
    *(int32_t *)(list + 0xC) = 4; *(uint8_t ***)(list + 0x18) = hptrs;
    crit[0] = 206; crit[1] = 18264; crit[2] = 290;
    CHECK(criteval_hook(NULL, unit, crit) == 1,
          "206: your RC unit called from the drop (50 + 49, previous position 11) by your Call of Deep Lands (same name as "
          "this card), through criteval_hook + the real history_record_match");
    CHECK(criteval_hook(NULL, vg, crit) == 1,
          "206: your vanguard ridden from the drop (39 + 49) by your card with Reguregnus (name part 290): VC counts too");
    crit[2] = 0;
    CHECK(criteval_hook(NULL, unit, crit) == 1 && criteval_hook(NULL, vg, crit) == 0,
          "206 value 0: only 'same name as this card' (the Reguregnus ride no longer counts)");
    crit[1] = 0; crit[2] = 290;
    CHECK(criteval_hook(NULL, unit, crit) == 0 && criteval_hook(NULL, vg, crit) == 1,
          "206 without a reference card: only the name part (Call of Deep Lands has no Reguregnus)");
    crit[1] = 0; crit[2] = 0;
    CHECK(criteval_hook(NULL, unit, crit) == 1 && criteval_hook(NULL, vg, crit) == 1,
          "206 with neither: placed from the drop by any card of yours");
    crit[1] = 18264; crit[2] = 290;
    *(uint32_t *)(hrec[0] + 8) = 18100; *(uint32_t *)(hrec[1] + 8) = 18100;             /* another card's ability */
    CHECK(criteval_hook(NULL, unit, crit) == 0, "206: placed from the drop by another card -> no");
    *(uint32_t *)(hrec[0] + 8) = 18264; *(uint32_t *)(hrec[1] + 8) = 18264;
    OWNER(hrec[1] + 8) = 1;
    CHECK(criteval_hook(NULL, unit, crit) == 0, "206: the source is your opponent's card (flag 1) -> no");
    OWNER(hrec[1] + 8) = 0; LIVE(hrec[1] + 8) = NULL;
    CHECK(criteval_hook(NULL, unit, crit) == 0, "206: no source card (not by an ability) -> no");
    LIVE(hrec[1] + 8) = codl;
    PREV_POS(crec[1]) = 9;
    CHECK(criteval_hook(NULL, unit, crit) == 0, "206: the latest entry record says from hand (9) -> no");
    PREV_POS(crec[1]) = 4;                                                              /* a later RC -> RC move */
    CHECK(criteval_hook(NULL, unit, crit) == 1, "206: a record of a move inside the field is skipped (the drop entry counts)");
    PREV_POS(crec[1]) = Z5_POS_DROP;
    /* called again later from hand: the latest entry wins */
    HREC_TYPE(hrec[4]) = Z5_T_ENTRY; LIVE(crec[4]) = unit; POS(crec[4]) = 5; PREV_POS(crec[4]) = 9;
    *(int32_t *)(list + 0xC) = 5;
    CHECK(criteval_hook(NULL, unit, crit) == 0, "206: placed again later (from hand): only the latest entry counts -> no");
    *(int32_t *)(list + 0xC) = 4;
    CARD_ZONE(unit) = 11;
    CHECK(criteval_hook(NULL, unit, crit) == 0, "206: the card left the field (in the drop now) -> no");
    CARD_ZONE(unit) = 3; HREC_TYPE(hrec[0]) = 6; HREC_TYPE(hrec[1]) = 51;               /* other record types only */
    CHECK(criteval_hook(NULL, unit, crit) == 0, "206: only types 39 / 49 / 50 are placement records");
    HREC_TYPE(hrec[0]) = Z5_T_ENTRY_REARGUARD; HREC_TYPE(hrec[1]) = Z5_T_ENTRY;
    FC_PLAYER(unit) = 1;
    CHECK(criteval_hook(NULL, unit, crit) == 0, "206: player 1's unit reads player 1's turn list (empty)");
    *(int32_t *)(list1 + 0xC) = 4; *(uint8_t ***)(list1 + 0x18) = hptrs;
    for (i = 0; i < 4; i++) { OWNER(hrec[i] + 8) = 1; OWNER(crec[i]) = 1; }
    CHECK(criteval_hook(NULL, unit, crit) == 1, "206: ... and matches there with player 1's own source");
    for (i = 0; i < 4; i++) { OWNER(hrec[i] + 8) = 0; OWNER(crec[i]) = 0; }
    FC_PLAYER(unit) = 0; *(int32_t *)(list1 + 0xC) = 0; *(uint8_t ***)(list1 + 0x18) = NULL;
    crit[0] = 207; t_z5_crit_orig_calls = 0;
    CHECK(criteval_hook(NULL, unit, crit) == 2 && t_z5_crit_orig_calls == 1, "criterion 207 (reserved, unused): the game's evaluator");
    crit[0] = 206;
    CHECK(recpair_hook(crec[0], 206, 290) == 0, "filter 206 as a record pair: the game's record_filter_pairs (stub: no)");
    g_z5_hist_ok = 0;
    CHECK(criteval_hook(NULL, unit, crit) == 0, "206: off (layout check failed) -> matches nothing");
    g_z5_hist_ok = 1;
    *(int32_t *)(list + 0xC) = 0; *(uint8_t ***)(list + 0x18) = NULL;
    CHECK(criteval_hook(NULL, unit, crit) == 0, "206: no records this turn -> no");

    /* ---- condition 1340 ---- */
    memset(ctx, 0, sizeof ctx);
    OWNER(ctx) = 0; TURN_PLAYER(g) = 1;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1340, NULL, NULL, 0, 0) == 1, "1340: your opponent's turn (through cond_hook)");
    TURN_PLAYER(g) = 0;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1340, NULL, NULL, 0, 0) == 0, "1340: not on your own turn");
    OWNER(ctx) = 1;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1340, NULL, NULL, 0, 0) == 1, "1340: player 1's card on player 0's turn");
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1341, NULL, NULL, 0, 0) == 0 && cond_hook(ctx, NULL, NULL, NULL, 1349, NULL, NULL, 0, 0) == 0,
          "conditions 1341 / 1349 (reserved, unused) are false");
    g_test_game = NULL;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1340, NULL, NULL, 0, 0) == 0, "1340: outside a fight -> no");
    g_test_game = g;

    /* ---- action 680 + the CONT power through per_x_amount ---- */
    dzbt12_e5_fight_reset();
    g_z5_cont_ok = 1; x4_perx_orig = t_z5_perx; t_z5_perx_base = 5000;
    TURN_NO(g) = 3; TURN_PLAYER(g) = 0;
    memset(codl, 0, sizeof codl); *(uint32_t *)(codl + 0x18) = 18264; FC_VERSION(codl) = 5; CARD_ZONE(codl) = 17;
    memset(codl2, 0, sizeof codl2); *(uint32_t *)(codl2 + 0x18) = 18264; FC_VERSION(codl2) = 9;
    memset(eff, 0, sizeof eff); *(int16_t *)(eff + 0x68) = Z5_ACT_CONT_POWER; *(int32_t *)(eff + 0x6C) = 5000;
    *(int32_t *)(eff + 0x7C) = 1;
    memset(tl, 0, sizeof tl); tdata[0] = codl; *(int32_t *)(tl + 0xC) = 1; *(void ***)(tl + 0x18) = tdata;
    memset(ab, 0, sizeof ab); *(void **)ab = (void *)RVA(0x140802630); *(int32_t *)(ab + 0x50) = Z5_KIND_CONT;
    memset(eff1, 0, sizeof eff1); *(int16_t *)(eff1 + 0x68) = 1;                        /* action 1 = power */
    memset(crr, 0, sizeof crr); LIVE(crr) = codl;
    CHECK(x4_perx_hook(crr, ab, eff1, NULL, NULL, NULL) == 5000, "680: no note yet -> the CONT's own amount");
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, tl, NULL) == NULL && g_z5_any,
          "680: through eff_hook (no act queued): the chosen order-zone card is noted");
    CHECK(x4_perx_hook(crr, ab, eff1, NULL, NULL, NULL) == 10000,
          "680: its CONT's power increase is +5000 more (per_x_amount through DZ-BT11 E4's hook): 10000");
    dzbt12_e5_effect(Z5_ACT_CONT_POWER, 0, eff, tl);
    CHECK(x4_perx_hook(crr, ab, eff1, NULL, NULL, NULL) == 15000, "680 twice (another copy played): +10000 more, 15000");
    *(int32_t *)(ab + 0x50) = 2;
    CHECK(x4_perx_hook(crr, ab, eff1, NULL, NULL, NULL) == 5000, "680: an AUTO (kind 2) of that card -> unchanged");
    *(int32_t *)(ab + 0x50) = Z5_KIND_CONT;
    memcpy(ab2, ab, sizeof ab2); *(void **)ab2 = (void *)RVA(0x1406b5fe0);              /* FightAbilityBase, not a table row */
    CHECK(x4_perx_hook(crr, ab2, eff1, NULL, NULL, NULL) == 5000, "680: not a FightTableAbility -> unchanged");
    *(int16_t *)(eff1 + 0x68) = 3;
    CHECK(x4_perx_hook(crr, ab, eff1, NULL, NULL, NULL) == 5000, "680: a [Critical] increase (status 2) -> unchanged");
    *(int16_t *)(eff1 + 0x68) = 1;
    t_z5_perx_base = -5000;
    CHECK(x4_perx_hook(crr, ab, eff1, NULL, NULL, NULL) == -5000, "680: a power decrease is no increase -> unchanged");
    t_z5_perx_base = 5000;
    LIVE(crr) = codl2;
    CHECK(x4_perx_hook(crr, ab, eff1, NULL, NULL, NULL) == 5000, "680: another Call of Deep Lands (not chosen) -> unchanged");
    LIVE(crr) = codl; FC_VERSION(codl) = 6;
    CHECK(x4_perx_hook(crr, ab, eff1, NULL, NULL, NULL) == 5000, "680: the chosen card left that zone (new instance) -> unchanged");
    FC_VERSION(codl) = 5; TURN_NO(g) = 4;
    CHECK(x4_perx_hook(crr, ab, eff1, NULL, NULL, NULL) == 5000, "680: until end of turn (next turn -> unchanged)");
    TURN_NO(g) = 3;
    g_z5_cont_ok = 0;
    CHECK(x4_perx_hook(crr, ab, eff1, NULL, NULL, NULL) == 5000, "680: off (layout check failed) -> unchanged");
    g_z5_cont_ok = 1;
    CHECK(x4_perx_hook(NULL, NULL, NULL, NULL, NULL, NULL) == 5000, "680: no record / ability -> the game's amount");
    CHECK(dzbt12_e5_effect(681, 0, eff, tl) == 0 && dzbt12_e5_effect(689, 0, eff, tl) == 0,
          "actions 681 / 689 (reserved, unused): the game's effect dispatcher");
    *(int32_t *)(eff + 0x6C) = 0;
    dzbt12_e5_effect(Z5_ACT_CONT_POWER, 0, eff, tl);
    CHECK(x4_perx_hook(crr, ab, eff1, NULL, NULL, NULL) == 15000, "680 with amount 0: nothing noted");
    engine_fight_reset();
    CHECK(!g_z5_any && x4_perx_hook(crr, ab, eff1, NULL, NULL, NULL) == 5000, "680: notes cleared at fight setup (engine_fight_reset)");

    /* ---- 035: action 308 = status 0xA6 = what FightAbilityBase vf2 tests (no engine code) ---- */
    {
        static const uint8_t vf2_a6[] = {0x4c, 0x8b, 0x47, 0x08, 0xba, 0xa6, 0x00, 0x00, 0x00, 0x48, 0x8b, 0xcb, 0xe8};   /* 0x1400abf8b */
        static const uint8_t sb_handle[] = {0x48, 0x8b, 0x47, 0x08, 0x48, 0x89, 0x46, 0x48};                         /* 0x1400b0f08 */
        eff1[0x68] = 0x34; eff1[0x69] = 0x01;                                           /* action 308 */
        CHECK(status_of_effect(eff1) == 0xA6 && memcmp(RVA(0x1400abf8b), vf2_a6, sizeof vf2_a6) == 0 &&
              memcmp(RVA(0x1400b0f08), sb_handle, sizeof sb_handle) == 0,
              "035: action 308 -> status 0xA6 with +0x48 = the resolving ability's handle; FightAbilityBase vf2 refuses that "
              "ability on a card holding it (Caerdif's granted AUTO 'loses this ability')");
    }

    g_test_game = NULL;
    add_criterion = ac0; pairbuild_orig = pb0; criteval_orig = ce0; recpair_orig = rp0; x4_perx_orig = px0;
    g_z5_hist_ok = hok; g_z5_cont_ok = cok; g_z5_logs = logs;
    dzbt12_e5_fight_reset();
}
