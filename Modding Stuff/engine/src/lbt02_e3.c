/* ---- DZ-LBT02 worker E3 (for v10.6.67): costs. "Different card names" for any cost, and "reduce the next cost"
 * effects that only count for one card's (or a card name's) abilities ------------------------------------------
 * #included by vgdd2_engine.c after the other card modules. NO new hook site: everything runs from hooks that exist
 * (cost setup 0x1400b0aa0 = costsetup_hook, effect dispatcher 0x1402f5140 = eff_hook). Every game layout used is
 * memcmp-checked at install (g_lb3_ok); on a mismatch one log line, the cost place does nothing, the actions fall
 * through to the game's dispatcher (unknown action: nothing happens) and no cost is reduced.
 *
 * Numbers reserved for DZ-LBT02 E3: events 620-629, conditions 1180-1189, actions 560-569, statuses 532-537,
 * dynamic 180-184, history 280-284, filters 160-164, cost places 72-77, event high half 0x10B.
 * Used: actions 560/561, cost place 72. Everything else in the ranges is not dispatched here and stays the game's
 * default (unknown event: never matches, condition: false, action: the game's dispatcher, number: itself, cost
 * place: ignored). No status kind is used: the two "next cost" effects are DLL records (below).
 *
 * How the game pays a cost (RE 2026-11-07, VGDD2.exe 1.7.2):
 *   FightTableAbility vf33 cost_setup 0x1400b0aa0(self, player, ctx = record of the ability's card, step, index,
 *   req) builds one cost part's request: cost_req_flags 0x1402dea80 (+0x289 = "cards with different card names",
 *   set only for cost types 23 / 41 / 46), cost_req_candidates, cost_req_amount 0x1402dd960 (req+8; type 1 [CB]
 *   minus the player-card and card statuses 0x4D = the game's action 157 "reduce the next [CB] you pay"), and the
 *   pay-kind list 0x1402ddfb0 (req+0x2b4 count, req+0x2b8 {part, kind}: type 1 -> kind 1, types 3 / 42 -> kind 3
 *   discard). It is called for every payability check (ability vf30 0x1400ac100 -> cost_request_build 0x1402dbad0),
 *   for the requests the player / CPU choose from (FightActAbilityCostPayment state 0 / 1, 0x14031eaf0), and once
 *   more per cost entry when the cost is PAID: FightActAbilityExecuteCost update 0x140322dc0 runs execute_cost_part
 *   0x140322650 for every entry index of the step (act+0xd84), which rebuilds that entry's request through
 *   [vtable+0x108] (return address 0x1403226ea; ctx = act+0x1a8, step act+0xd80, index act+0xd84), then calls
 *   sub_140322a90(act, req), which REMOVES the 0x4D statuses when the request's pay list has kind 1 (that is how
 *   "the next [CB]" is used up), then pays the card list act+0xd48[index] (+0xd50 count, list +0xC count; an
 *   empty list = nothing to pay, e.g. a [CB] cut to 0 or an alternative option that was not chosen).
 *   cost_card_choosable_in 0x140166180 (the gate the human UI, the CPU and the counts use): with req+0x289 a
 *   candidate that shares a card name with a card already chosen for that part (cards_share_name 0x140115390) is
 *   refused (0x1401662cb).
 *
 *  cost place 72   "each with a different card name": sets req+0x289 after the game built the part, i.e. the game's
 *                  own rule of cost types 23 / 41 / 46 for any cost type (DZ-LBT02/004 Vraty #2: type 11, six
 *                  "SweetLinker" cards from the soul). The payability count does not know distinct names (as for
 *                  the game's own types): the ability needs a condition "N or more cards with different card names"
 *                  (kind 72 with the same filters), so it is never offered when it cannot be paid.
 *  action 560      "until end of turn, reduce the next [CB] cost you pay for the ability of a card that matches the
 *                  filter pair (replace = filter type, replace_value = value; replace 0 = any card) by `amount`"
 *                  (DZ-LBT02/033 Tuadine: replace 2 / 15 = "Earnescorrect"). Target = the player card (0x260001 =
 *                  you); a record {player, filter, amount, turn} per target is kept by the DLL (the game's action
 *                  157 status 0x4D has no card filter and any [CB] uses it up). Queues nothing.
 *  action 561      "until end of turn, reduce the next number of cards you discard from hand for the cost of the
 *                  TARGET unit's ability by `amount`" (DZ-LBT02/062 Luceil option 2: target 0x1c0000 = the unit
 *                  chosen by select 1). A record {card, card+0x60 instance, amount, turn} per target. Queues nothing.
 *   Both are applied in cost setup (after the game's own reductions): the FIRST cost entry of the step of that kind
 *   ([CB] = type 1; discard from hand = types 3 / 42 with selector zone high 0 or 4 - zone 0x19 is "the top of your
 *   deck") whose amount is above 0 gets amount - sum of the matching records (never below 0; minimum lowered to
 *   match). A part cut to 0 is paid by declaring it (CR 11.7.2), the game's own path for a [CB] cut to 0 by 0x4D /
 *   0x61. Only table abilities (vtable check) of the matching card: [CB] = the ability's card (ctx record) passes the
 *   filter pair (record_filter_pairs through recpair_hook, so names it is "also regarded as" count) and its master
 *   (record +4) is the record's player; discard = the ability's card IS the recorded unit (live card + instance).
 *   Used up exactly where the game uses up 0x4D: when execute_cost_part rebuilds such an entry to pay it
 *   (costsetup_hook passes _ReturnAddress(); 0x1403226ea + ctx - 0x1a8 = a FightActAbilityExecuteCost, vtable
 *   0x14080b860), so an ability that is not paid (declined, cancelled) keeps the reduction. An alternative-cost
 *   option (entry cond_kind 18) uses it up only if it was paid with cards (its list is empty when not chosen).
 *   The records hold for the turn they were made in (turn number game+0x33DC; CR 9.11.9 ends "until end of turn"
 *   after the end-of-turn AUTOs, which still see them) and are cleared at every fight setup (engine_fight_reset).
 *  Sagitta DZ-LBT01/001 (decided by the rules, for Luceil option 2): its granted "{CONT}: if it is the fourth battle
 *   of this turn or more, when this unit would attack, it cannot attack unless you discard a card from hand" is NOT a
 *   cost of that unit's ability. CR 11.7.1: costs are paid "when playing a card or activated ability or resolving an
 *   automatic ability" ([COST] text and "may ... to call" alternative call costs); CR 11.8.1: continuous abilities are
 *   not played. The discard is a requirement of the attack that the CONT's restriction adds, not something paid to
 *   play or resolve an ability, so action 561 does not reduce it. The game pays it outside the ability cost code
 *   (status 0xB7 of action 336, its own request builder 0x140130ef0 from the attack flow), so cost setup never sees
 *   it. Luceil's option 1 (nullify your vanguard's CONT in the fourth battle) is the card's answer to Sagitta. */

#define LB3_ACT_CB_NEXT       560
#define LB3_ACT_DISCARD_NEXT  561
#define LB3_PLACE_DIFF_NAMES  72
#define LB3_COST_CB           1
#define LB3_COST_DISCARD      3
#define LB3_COST_DISCARD_UPTO 42
#define LB3_EXEC_RET          0x1403226ea   /* execute_cost_part: return address of its [vtable+0x108] cost_setup call */
#define LB3_EXEC_VTBL         0x14080b860   /* fight::FightActAbilityExecuteCost */
#define LB3_EXEC_CTX          0x1A8         /* ExecuteCost act + 0x1a8 = the card record passed as ctx */
#define LB3_EXEC_LISTS        0xD48         /* ExecuteCost act: card list per cost entry (+0xd50 count) */
#define LB3_MAX               8

typedef struct { int32_t turn; uint16_t player; int16_t ftype; int32_t fvalue, amount; uint32_t serial; } Lb3CbRec;
typedef struct { int32_t turn; void *card; uint32_t ver; int32_t amount; uint32_t serial; } Lb3DiscRec;
static Lb3CbRec g_lb3_cb[LB3_MAX];
static Lb3DiscRec g_lb3_disc[LB3_MAX];
static uint32_t g_lb3_serial;
static int g_lb3_ok, g_lb3_logs;

static void lb3_fight_reset(void)              /* engine_fight_reset: a new fight starts */
{
    memset(g_lb3_cb, 0, sizeof g_lb3_cb);
    memset(g_lb3_disc, 0, sizeof g_lb3_disc);
}

/* the slot to (re)use: a free or stale one, else the oldest */
static int lb3_slot(int cb)
{
    int i, best = 0, turn = turn_no();
    uint32_t s = 0xFFFFFFFFu;
    for (i = 0; i < LB3_MAX; i++) {
        int32_t t = cb ? g_lb3_cb[i].turn : g_lb3_disc[i].turn;
        uint32_t ser = cb ? g_lb3_cb[i].serial : g_lb3_disc[i].serial;
        if (!ser || t != turn) return i;
        if (ser < s) { s = ser; best = i; }
    }
    return best;
}

/* Effect dispatcher: actions 560 / 561 (1 = handled, nothing queued; 0 = layout check failed, the game's dispatcher) */
static int lbt02_e3_effect(int16_t action, uint8_t *eff, uint8_t *targets)
{
    int i, n, added = 0;
    void **d;
    if (!g_lb3_ok || !eff || (action != LB3_ACT_CB_NEXT && action != LB3_ACT_DISCARD_NEXT)) return 0;
    n = targets ? *(int32_t *)(targets + 0xC) : 0;
    d = targets ? *(void ***)(targets + 0x18) : NULL;
    for (i = 0; d && i < n && i < 0x48; i++) {
        uint8_t *c = (uint8_t *)d[i];
        int32_t amount = *(int32_t *)(eff + 0x6C);
        if (!c || amount <= 0) continue;
        if (action == LB3_ACT_CB_NEXT) {
            Lb3CbRec *r = &g_lb3_cb[lb3_slot(1)];
            uint16_t p = FC_PLAYER(c);
            if (p > 1) { uint8_t *g = game(); p = g ? OWNER(EFFECT_SRC(g)) : 0; }   /* not a player's card: the master */
            r->turn = turn_no(); r->player = p; r->amount = amount; r->serial = ++g_lb3_serial;
            r->ftype = *(int16_t *)(eff + 0x74); r->fvalue = *(int32_t *)(eff + 0x78);
            if (g_lb3_logs++ < 40) elog("action 560: player %u, the next [CB] for a card with filter %d/%d is reduced by %d (turn %d)",
                                        p, r->ftype, r->fvalue, amount, r->turn);
        } else {
            Lb3DiscRec *r = &g_lb3_disc[lb3_slot(0)];
            r->turn = turn_no(); r->card = c; r->ver = FC_VERSION(c); r->amount = amount; r->serial = ++g_lb3_serial;
            if (g_lb3_logs++ < 40) elog("action 561: card %u, the next discard for its ability's cost is reduced by %d (turn %d)",
                                        FC_ID(c), amount, r->turn);
        }
        added++;
    }
    (void)added;
    return 1;
}

static int lb3_is_hand_discard(const uint8_t *e)
{
    int16_t type = *(const int16_t *)(e + 0x6C);
    uint16_t zone = (uint16_t)(*(const uint32_t *)(e + 0x40) >> 16);
    return (type == LB3_COST_DISCARD || type == LB3_COST_DISCARD_UPTO) && (zone == 0 || zone == 4);
}
static int lb3_is_cb(const uint8_t *e) { return *(const int16_t *)(e + 0x6C) == LB3_COST_CB; }

/* 1 = no EARLIER entry of this step is of the same kind (a cost entry of another alternative-cost option does not count) */
static int lb3_first_of_kind(uint8_t *self, int32_t step, int32_t index, int discard)
{
    uint8_t *me = CE(self, step, index);
    int i;
    for (i = 0; i < index && i < 3; i++) {
        uint8_t *e = CE(self, step, i);
        if (*(int32_t *)(e + 0x38) == 18 && *(int32_t *)(me + 0x38) == 18 && *(int32_t *)(e + 0x3C) != *(int32_t *)(me + 0x3C))
            continue;                                   /* another option of an alternative cost */
        if (*(int16_t *)(e + 0x6E) != 0 && (discard ? lb3_is_hand_discard(e) : lb3_is_cb(e))) return 0;
    }
    return 1;
}

static int lb3_cb_matches(const Lb3CbRec *r, uint8_t *ctx, int turn)
{
    if (!r->serial || r->turn != turn || r->player != OWNER(ctx)) return 0;
    return r->ftype == 0 || recpair_hook(ctx, r->ftype, r->fvalue) != 0;
}
static int lb3_disc_matches(const Lb3DiscRec *r, uint8_t *card, int turn)
{
    return r->serial && r->turn == turn && card && r->card == card && r->ver == FC_VERSION(card);
}

/* After the game's cost setup of one entry (called from costsetup_hook with its return address). */
static void lbt02_e3_cost_setup(uint8_t *self, void *ctxv, int32_t step, int32_t index, uint8_t *entry, uint8_t *out, void *ret)
{
    uint8_t *ctx = (uint8_t *)ctxv, *card, *act = NULL;
    int discard, i, red = 0, turn, paying;
    int32_t amount;
    if (!g_lb3_ok || !self || !entry || !out) return;
    if (*(int32_t *)(entry + 0x68) == LB3_PLACE_DIFF_NAMES) out[0x289] = 1;   /* the game's "different card names" rule */
    if (!ctx || *(uint8_t **)self != g_table_ability_vtbl || step < 0 || step >= *(int32_t *)(self + 0x124) ||
        index < 0 || index >= 3) return;
    discard = lb3_is_hand_discard(entry);
    if (!discard && !lb3_is_cb(entry)) return;
    if (!lb3_first_of_kind(self, step, index, discard)) return;
    turn = turn_no();
    card = (uint8_t *)LIVE(ctx);
    for (i = 0; i < LB3_MAX; i++)
        red += discard ? (lb3_disc_matches(&g_lb3_disc[i], card, turn) ? g_lb3_disc[i].amount : 0)
                       : (lb3_cb_matches(&g_lb3_cb[i], ctx, turn) ? g_lb3_cb[i].amount : 0);
    if (red <= 0) return;
    amount = *(int32_t *)(out + 8);
    if (amount > 0) {
        *(int32_t *)(out + 8) = amount > red ? amount - red : 0;
        if (*(int32_t *)(out + 0xC) > *(int32_t *)(out + 8)) *(int32_t *)(out + 0xC) = *(int32_t *)(out + 8);
        if (g_lb3_logs++ < 40) elog("%s of card %u (step %d, entry %d) reduced %d -> %d", discard ? "action 561: discard" : "action 560: [CB]",
                                    card ? FC_ID(card) : 0, step, index, amount, *(int32_t *)(out + 8));
    }
    /* paid now: execute_cost_part rebuilds this entry right before it pays it -> used up, as the game's 0x4D */
    paying = ret && ret == (void *)RVA(LB3_EXEC_RET);
    if (paying) {
        act = ctx - LB3_EXEC_CTX;
        if (*(uint8_t **)act != RVA(LB3_EXEC_VTBL)) paying = 0;
    }
    if (paying && *(int32_t *)(entry + 0x38) == 18) {   /* an alternative-cost option: only if it was chosen (cards paid) */
        uint8_t **lists = *(uint8_t ***)(act + LB3_EXEC_LISTS);
        int n = *(int32_t *)(act + LB3_EXEC_LISTS + 8);
        if (!lists || index >= n || !lists[index] || *(int32_t *)(lists[index] + 0xC) <= 0) paying = 0;
    }
    if (!paying) return;
    for (i = 0; i < LB3_MAX; i++) {
        if (discard && lb3_disc_matches(&g_lb3_disc[i], card, turn)) memset(&g_lb3_disc[i], 0, sizeof g_lb3_disc[i]);
        if (!discard && lb3_cb_matches(&g_lb3_cb[i], ctx, turn)) memset(&g_lb3_cb[i], 0, sizeof g_lb3_cb[i]);
    }
    if (g_lb3_logs++ < 40) elog("%s of card %u paid: the reduction is used up", discard ? "action 561: discard" : "action 560: [CB]",
                                card ? FC_ID(card) : 0);
}

static void install_lbt02_e3(void)
{
    static const uint8_t exec_bytes[] = {0x4d, 0x8d, 0x87, 0xa8, 0x01, 0x00, 0x00, 0x41, 0x0f, 0xb7, 0x97, 0x94, 0x01, 0x00,
                                         0x00, 0x48, 0x89, 0x44, 0x24, 0x28, 0x41, 0x8b, 0x87, 0x84, 0x0d, 0x00, 0x00, 0x4c,
                                         0x8b, 0x11, 0x89, 0x44, 0x24, 0x20, 0x41, 0xff, 0x92, 0x08, 0x01, 0x00, 0x00};   /* 0x1403226c1 */
    static const uint8_t list_bytes[] = {0x49, 0x63, 0x8f, 0x84, 0x0d, 0x00, 0x00, 0x49, 0x8b, 0x87, 0x48, 0x0d, 0x00, 0x00,
                                         0x4c, 0x8b, 0x2c, 0xc8, 0x41, 0x39, 0x7d, 0x0c};                         /* 0x1403226f7 */
    static const uint8_t used_bytes[] = {0xe8, 0x99, 0x03, 0x00, 0x00};       /* 0x1403226f2: call sub_140322a90 (uses up 0x4D) */
    static const uint8_t vtbl_bytes[] = {0x48, 0x8d, 0x05, 0xdd, 0x93, 0x4e, 0x00, 0x49, 0x89, 0x06};   /* 0x14032247c: ctor sets vtable 0x14080b860 */
    static const uint8_t cnt_bytes[] = {0x89, 0x5e, 0x10, 0x89, 0x6e, 0x14, 0x4c, 0x89, 0x36};   /* 0x1401409d5: list container +0x10 count */
    static const uint8_t data_bytes[] = {0x48, 0x89, 0x46, 0x08};             /* 0x1401409f7: list container +8 lists */
    static const uint8_t diff_bytes[] = {0x41, 0x38, 0xb7, 0x89, 0x02, 0x00, 0x00, 0x74, 0x45};   /* 0x1401662cb: +0x289 test */
    static const uint8_t flag_bytes[] = {0x41, 0xc6, 0x81, 0x89, 0x02, 0x00, 0x00, 0x01};          /* 0x1402debcf: types 23/41/46 */
    static const uint8_t ctx_bytes[] = {0x4d, 0x8b, 0xb6, 0xd0, 0x00, 0x00, 0x00};                 /* 0x1402dd9d2: ctx +0xd0 live card */
    static const uint8_t cb_bytes[] = {0x49, 0x8d, 0x4e, 0x68, 0x45, 0x33, 0xc0, 0xba, 0x4d, 0x00, 0x00, 0x00};   /* 0x1402dda38: type 1 - 0x4D */
    g_lb3_ok = memcmp(RVA(0x1403226c1), exec_bytes, sizeof exec_bytes) == 0 &&
               memcmp(RVA(0x1403226f7), list_bytes, sizeof list_bytes) == 0 &&
               memcmp(RVA(0x1403226f2), used_bytes, sizeof used_bytes) == 0 &&
               memcmp(RVA(0x14032247c), vtbl_bytes, sizeof vtbl_bytes) == 0 &&
               memcmp(RVA(0x1401662cb), diff_bytes, sizeof diff_bytes) == 0 &&
               memcmp(RVA(0x1402debcf), flag_bytes, sizeof flag_bytes) == 0 &&
               memcmp(RVA(0x1402dd9d2), ctx_bytes, sizeof ctx_bytes) == 0 &&
               memcmp(RVA(0x1402dda38), cb_bytes, sizeof cb_bytes) == 0 &&
               memcmp(RVA(0x1401409d5), cnt_bytes, sizeof cnt_bytes) == 0 &&
               memcmp(RVA(0x1401409f7), data_bytes, sizeof data_bytes) == 0;
    elog("DZ-LBT02 E3 (cost place 72, actions 560/561): %s", g_lb3_ok ? "game layout checked" : "unexpected bytes in the game's cost code, DISABLED");
}

/* ---- self test ------------------------------------------------------------------------------------------- */
static int32_t t_lb3_amount, t_lb3_min, t_lb3_part_has = 1;
static uint64_t t_lb3_cost_orig(uint8_t *s, uint16_t p, void *c, int32_t st, int32_t i, uint8_t *out)
{
    (void)s; (void)p; (void)c; (void)st; (void)i;
    *(int32_t *)(out + 8) = t_lb3_amount; *(int32_t *)(out + 0xC) = t_lb3_min; out[0x289] = 0;
    return 13;
}
static void *t_lb3_eff_orig(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *tg, void *ad)
{ (void)x; (void)a; (void)b; (void)c; (void)row; (void)eff; (void)tg; (void)ad; return (void *)1; }
static uint8_t t_lb3_recpair(uint8_t *rec, int16_t type, int32_t value)   /* name part 15 = t_lb3_part_has */
{
    (void)rec;
    return (uint8_t)(type == 2 && value == 15 ? t_lb3_part_has : 0);
}

/* lbt02_e3_cost_setup right after a (stub) game cost setup of that entry: out = the game's request */
static void t_lb3_direct(uint8_t *self, uint8_t *ctx, int32_t index, uint8_t *e, uint8_t *out, void *ret)
{
    *(int32_t *)(out + 8) = t_lb3_amount; *(int32_t *)(out + 0xC) = t_lb3_min; out[0x289] = 0;
    lbt02_e3_cost_setup(self, ctx, 0, index, e, out, ret);
}

static void self_test_lbt02_e3(void)
{
    static uint8_t g[0x4000], self[0x1000], out[0x600], act[0xE00], unit[0x100], other[0x100], pcard[0x100], eff[0x90],
        tl[0x20], l0[0x20], l1[0x20];
    static void *tdata[2], *lists[3];
    CostSetupFn cs0 = costsetup_orig; RecPairFn rp0 = recpair_orig; EffFn ef0 = eff_orig;
    uint8_t *ctx = act + LB3_EXEC_CTX, *e0 = CE(self, 0, 0), *e1 = CE(self, 0, 1);
    void *exec = (void *)RVA(LB3_EXEC_RET);
    int ok0 = g_lb3_ok;
    CHECK(g_lb3_ok, "DZ-LBT02 E3: the game's cost payment layout matches (execute_cost_part call site, lists, ExecuteCost "
                    "vtable, +0x289 rule, [CB] 0x4D reduction)");
    costsetup_orig = t_lb3_cost_orig; recpair_orig = t_lb3_recpair; eff_orig = t_lb3_eff_orig;
    g_lb3_ok = 1;
    g_test_game = g; TURN_NO(g) = 5;
    memset(self, 0, sizeof self); memset(act, 0, sizeof act); memset(unit, 0, sizeof unit); memset(other, 0, sizeof other);
    memset(pcard, 0, sizeof pcard);
    *(uint8_t **)self = g_table_ability_vtbl;
    *(int32_t *)(self + 0x124) = 1; CE_COUNT(self, 0) = 2;
    *(uint8_t **)act = RVA(LB3_EXEC_VTBL);
    LIVE(ctx) = unit; OWNER(ctx) = 0;
    FC_PLAYER(unit) = 0; FC_VERSION(unit) = 7; *(uint32_t *)(unit + 0x18) = 17062;
    FC_PLAYER(other) = 0; FC_VERSION(other) = 3;
    FC_PLAYER(pcard) = 0;
    lb3_fight_reset();

    /* cost place 72: the game's "different card names" rule (+0x289) for a type 11 cost */
    *(int32_t *)(e0 + 0x68) = 72; *(uint32_t *)(e0 + 0x6C) = 0x6000b; *(uint32_t *)(e0 + 0x40) = 0x80001;
    t_lb3_amount = 6; t_lb3_min = 0;
    CHECK(costsetup_hook(self, 0, ctx, 0, 0, out) == 13 && out[0x289] == 1 && *(int32_t *)(out + 8) == 6,
          "cost place 72: +0x289 set (six cards, each a different card name), amount unchanged");
    *(int32_t *)(e0 + 0x68) = 0;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(out[0x289] == 0, "cost place 0: +0x289 stays the game's");
    *(int32_t *)(e0 + 0x68) = 73;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(out[0x289] == 0, "cost place 73 (reserved): nothing");
    *(int32_t *)(e0 + 0x68) = 0;

    /* action 560: the next [CB] for an "Earnescorrect" card's ability */
    memset(eff, 0, sizeof eff);
    *(int16_t *)(eff + 0x68) = 560; *(int32_t *)(eff + 0x6C) = 1; *(int16_t *)(eff + 0x74) = 2; *(int32_t *)(eff + 0x78) = 15;
    tdata[0] = pcard; *(int32_t *)(tl + 0xC) = 1; *(void ***)(tl + 0x18) = tdata;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, tl, NULL) == NULL && g_lb3_cb[0].serial && g_lb3_cb[0].player == 0 &&
          g_lb3_cb[0].amount == 1 && g_lb3_cb[0].ftype == 2 && g_lb3_cb[0].fvalue == 15 && g_lb3_cb[0].turn == 5,
          "action 560 through the effect hook: record {you, name part 15, -1, this turn}, nothing queued");
    *(uint32_t *)(e0 + 0x6C) = 0x10001; *(uint32_t *)(e0 + 0x40) = 0;            /* [CB1] */
    t_lb3_amount = 1; t_lb3_min = 0; t_lb3_part_has = 1;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 0 && g_lb3_cb[0].serial, "[CB1] of an Earnescorrect card -> [CB0]; not used up by a payability check");
    t_lb3_amount = 2;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 1, "[CB2] -> [CB1]");
    t_lb3_part_has = 0;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "a card without \"Earnescorrect\": [CB2] stays");
    t_lb3_direct(self, ctx, 0, e0, out, exec);
    CHECK(g_lb3_cb[0].serial != 0, "paying another card's [CB] does not use it up");
    t_lb3_part_has = 1; OWNER(ctx) = 1;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "the opponent's [CB] is not reduced");
    OWNER(ctx) = 0;
    *(uint32_t *)(e0 + 0x6C) = 0x10002;                                         /* [SB1] */
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "a Soul Blast part is not reduced");
    *(uint32_t *)(e0 + 0x6C) = 0x10001;
    *(uint8_t **)self = (uint8_t *)t_lb3_recpair;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "only table abilities (vtable check)");
    *(uint8_t **)self = g_table_ability_vtbl;
    TURN_NO(g) = 6;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "next turn: the reduction is gone");
    TURN_NO(g) = 5;
    /* second entry: only the first [CB] entry of the step is reduced */
    CE_COUNT(self, 0) = 2;
    *(uint32_t *)(e1 + 0x6C) = 0x10001;
    t_lb3_amount = 1;
    t_lb3_direct(self, ctx, 1, e1, out, NULL);
    CHECK(*(int32_t *)(out + 8) == 1, "a second [CB] entry of the same step is not reduced");
    *(uint32_t *)(e1 + 0x6C) = 0;
    /* paid: execute_cost_part's rebuild uses it up, after reducing that request */
    t_lb3_amount = 1;
    t_lb3_direct(self, ctx, 0, e0, out, exec);
    CHECK(*(int32_t *)(out + 8) == 0 && g_lb3_cb[0].serial == 0, "paid (execute_cost_part rebuild): [CB1] -> 0, then used up");
    t_lb3_direct(self, ctx, 0, e0, out, NULL);
    CHECK(*(int32_t *)(out + 8) == 1, "after it was used: [CB1] again");
    /* two reductions add up and are used up together; a wrong object behind ctx never uses them up */
    eff_hook(NULL, 0, 0, NULL, NULL, eff, tl, NULL);
    eff_hook(NULL, 0, 0, NULL, NULL, eff, tl, NULL);
    t_lb3_amount = 2;
    t_lb3_direct(self, ctx, 0, e0, out, NULL);
    CHECK(*(int32_t *)(out + 8) == 0, "two Tuadine reductions: [CB2] -> 0");
    *(uint8_t **)act = NULL;
    t_lb3_direct(self, ctx, 0, e0, out, exec);
    CHECK(g_lb3_cb[0].serial && g_lb3_cb[1].serial, "the return address alone is not enough (ExecuteCost vtable checked)");
    *(uint8_t **)act = RVA(LB3_EXEC_VTBL);
    t_lb3_direct(self, ctx, 0, e0, out, exec);
    CHECK(!g_lb3_cb[0].serial && !g_lb3_cb[1].serial, "both used up by one payment");
    /* alternative cost [marker, CB1 (option 0), EB3 (option 1)]: the CB option uses it up only if chosen */
    eff_hook(NULL, 0, 0, NULL, NULL, eff, tl, NULL);
    *(int32_t *)(e1 + 0x38) = 18; *(int32_t *)(e1 + 0x3C) = 0; *(uint32_t *)(e1 + 0x6C) = 0x10001;
    *(uint32_t *)(e0 + 0x6C) = 0x10012;
    lists[0] = l0; lists[1] = l1; lists[2] = NULL; *(int32_t *)(l0 + 0xC) = 0; *(int32_t *)(l1 + 0xC) = 0;
    *(uint8_t ***)(act + LB3_EXEC_LISTS) = (uint8_t **)lists; *(int32_t *)(act + LB3_EXEC_LISTS + 8) = 3;
    t_lb3_amount = 1;
    t_lb3_direct(self, ctx, 1, e1, out, exec);
    CHECK(*(int32_t *)(out + 8) == 0 && g_lb3_cb[0].serial, "alternative CB option not chosen (no cards paid): not used up");
    t_lb3_amount = 2; *(int32_t *)(l1 + 0xC) = 1;
    t_lb3_direct(self, ctx, 1, e1, out, exec);
    CHECK(*(int32_t *)(out + 8) == 1 && !g_lb3_cb[0].serial, "alternative CB2 option chosen and paid: [CB1], used up");
    memset(e1, 0, 0x74); *(uint32_t *)(e0 + 0x6C) = 0x10001;
    /* filter type 0: any card */
    *(int16_t *)(eff + 0x74) = 0; *(int32_t *)(eff + 0x78) = 0; t_lb3_part_has = 0;
    eff_hook(NULL, 0, 0, NULL, NULL, eff, tl, NULL);
    t_lb3_amount = 1;
    t_lb3_direct(self, ctx, 0, e0, out, NULL);
    CHECK(*(int32_t *)(out + 8) == 0, "action 560 with replace 0: any card's [CB]");
    lb3_fight_reset();
    t_lb3_direct(self, ctx, 0, e0, out, NULL);
    CHECK(*(int32_t *)(out + 8) == 1, "fight reset clears the records");
    t_lb3_part_has = 1;

    /* action 561: the chosen unit's next discard-from-hand cost */
    *(int16_t *)(eff + 0x68) = 561; *(int32_t *)(eff + 0x6C) = 1;
    tdata[0] = unit;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, tl, NULL) == NULL && g_lb3_disc[0].card == unit && g_lb3_disc[0].ver == 7 &&
          g_lb3_disc[0].amount == 1, "action 561 through the effect hook: record {that unit, instance 7, -1}, nothing queued");
    *(uint32_t *)(e0 + 0x6C) = 0x10003; *(uint32_t *)(e0 + 0x40) = 0x40001;      /* discard a card from hand */
    t_lb3_amount = 1;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 0 && g_lb3_disc[0].serial, "that unit's ability: discard 1 -> 0 (not used up by a check)");
    t_lb3_amount = 2; t_lb3_min = 2;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 1 && *(int32_t *)(out + 0xC) == 1, "discard 2 -> 1 (minimum lowered too)");
    t_lb3_min = 0;
    *(uint32_t *)(e0 + 0x40) = 0x190001;                                        /* discard the top cards of your deck */
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "a discard from the deck top (zone 0x19) is not reduced");
    *(uint32_t *)(e0 + 0x40) = 0;                                               /* zone 0 = hand */
    *(uint32_t *)(e0 + 0x6C) = 0x2002a;                                         /* type 42 */
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 1, "type 42 discard from hand (zone 0) is reduced");
    *(uint32_t *)(e0 + 0x6C) = 0x10001;
    t_lb3_amount = 1;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 1, "action 561 does not reduce a [CB]");
    *(uint32_t *)(e0 + 0x6C) = 0x20003;
    t_lb3_amount = 2;
    LIVE(ctx) = other;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "another unit's ability: not reduced");
    LIVE(ctx) = unit; FC_VERSION(unit) = 8;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "the unit left and came back (new instance): not reduced");
    FC_VERSION(unit) = 7;
    t_lb3_direct(self, ctx, 0, e0, out, exec);
    CHECK(*(int32_t *)(out + 8) == 1 && !g_lb3_disc[0].serial, "paid (execute_cost_part rebuild): discard 2 -> 1, used up");
    t_lb3_direct(self, ctx, 0, e0, out, NULL);
    CHECK(*(int32_t *)(out + 8) == 2, "after it was used: discard 2 again");

    /* layout check failed: everything stays the game's */
    lb3_fight_reset();
    g_lb3_ok = 0;
    *(int16_t *)(eff + 0x68) = 560; t_lb3_part_has = 1;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, tl, NULL) == (void *)1 && !g_lb3_cb[0].serial,
          "layout check failed: action 560 goes to the game's dispatcher, no record");
    *(int16_t *)(eff + 0x68) = 562; g_lb3_ok = 1;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, tl, NULL) == (void *)1 && !g_lb3_cb[0].serial && !g_lb3_disc[0].serial,
          "action 562 (reserved): the game's dispatcher");
    g_lb3_ok = 0;
    *(int32_t *)(e0 + 0x68) = 72;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(out[0x289] == 0, "layout check failed: cost place 72 does nothing");
    *(int32_t *)(e0 + 0x68) = 0;
    g_lb3_ok = ok0;
    lb3_fight_reset();
    costsetup_orig = cs0; recpair_orig = rp0; eff_orig = ef0;
    g_test_game = NULL;
}
