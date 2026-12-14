/* ---- v10.6.7 E3 (DZ-BT10): cost counts "two or more, up to N", this unit's plant gauges as a cost, the cards paid
 * for THIS activation's cost, [EB] cost reduction --------------------------------------------------------------
 * #included from vgdd2_engine.c right after display.c; every piece is called from an existing hook (no new hook site).
 *
 * Cost requests. FightTableAbility cost_setup 0x1400b0aa0 (vf33; hooked since v2 as costsetup_hook) fills one cost
 * part's request: cost_req_flags 0x1402dea80, cost_req_candidates 0x1402dcd80 (candidate list req+0x338 count / +0x340
 * cards, max 0x48, plus req+0x580 count / +0x584 one flag byte per candidate, req_set_candidates 0x140120660),
 * cost_req_amount 0x1402dd960 (req+8 amount, -1 = no maximum and then req+0x29C = 1; req+0xC minimum), ... The
 * payability test cost_part_payable 0x1402d8880 uses the minimum when the amount is -1 or req+0x285 is set ("one or
 * more, up to N": cost types 42/47/48 set it), else the amount. Type 47 is the game's own "two or more, up to N"
 * (min 2 + 0x285, DZ-SS08/T01), but it pays with pay kind 0x5B; type 48 ("one or more, up to N" retire, DZ-BT08/017)
 * pays with kind 7 = retire (sub_1402ddfb0), like type 19.
 *   cost place 63   "two or more, up to N": N = the entry's amount ((N << 16) | type, e.g. 0x50030 = retire up to
 *                   five); minimum 2 + req+0x285 (as type 47); amount -1 = two or more, no maximum.
 *   cost place 64   "any number of THIS unit's plant gauges": the candidates (zone 0x4F = Noblesserose tokens on
 *                   RC + all plant gauges, cost type 32 as Lavien Lord, Granfia D-BT09/013 #1) are cut down to the
 *                   plant gauges tied to the ability's card, and the count becomes "any number" (as place 61).
 *                   A gauge card is in the fighter's gauge list (fighter +0x9E8, sub_1401350d0) with card +0x5C bit
 *                   0x200 (sub_140118520), card +0x58 = gauge kind (1 Plant, 2 UnderCover, 3 AutoMOD, 4 Regress)
 *                   and the unit it is tied to in its link list (+0x3C count / +0x48 pointers), exactly what the
 *                   game's own "gauges of this unit" count sub_1401351f0 checks (action 228's +5000 per gauge).
 *   status 500      "the [EB] cost of this unit's original AUTO abilities is reduced by `amount`" (action 454): the
 *                   [EB] twin of the game's status 0x61 (action 195, Counter Blast), checked like cost_request_build
 *                   0x1402dbcd3 checks 0x61: the ability is an AUTO (FightTableAbility row kind, self+0x50 via vf5
 *                   0x1400afde0) and an original one of the card (0x140118e30(card, ability), the game's own test);
 *                   the part is [EB] (cost type 0x24). The amounts come from the LIVE card's status list through the
 *                   game's own sum 0x1401128a0(card + 0x68, kind, 0) (as cost_req_amount 0x1402dda38 reads 0x4D),
 *                   not from the record snapshot 0x61 uses: an AUTO's record is filled when it triggers (activation
 *                   state 0 skips record_fill for kind 2), so only the live list shows a CONT status that changed
 *                   between the trigger and the payment (Bombing Juggler's bind zone). Amount -= sum, never below 0 (a cost reduced to nothing still asks: CR 11.7.2
 *                   "declared paid", 11.9.5.2 "you can choose not to pay", the game's own path for a Counter Blast
 *                   reduced to 0 by 0x61, e.g. DZ-DD2/006 Azhaar + a Wirbel's [CB1] AUTO).
 *   action 454      status 500 on the targets (generic status case, like 430/445); also from a CONT (Juggler).
 *   v10.6.38        an [EB] part status 500 cut to 0 still counts as PAID (CR: a cost reduced to nothing is paid by
 *                   declaring it). The game only knows an Energy Blast was paid from the record FightActEnergyBlast
 *                   0x1400e7b40 writes (type 0x31, through 0x1400c7810 -> 0x1400c7480) into the ability store
 *                   game+0x6B0+0x2540 (cleared when an ability starts resolving, 0x14014c350); with [EB:0] no Energy
 *                   Blast act runs, so condition 308 ("no 0x31 record" = "you did not pay the [EB]", Calliopeia
 *                   DZ-BT07/013 #2, Berdeis DZ-BT05/102) also ran the "instead" step: Calliopeia with Kuresh's
 *                   [EB:3] reduction bound two Tidings and then one more (replay 2026-11-02). Now the cost
 *                   setup notes (ability, step, card, turn) when it cuts an [EB] part to 0, and when THAT step's
 *                   payment goes through (cost payment state 1 -> 2; declining never gets there) the engine appends
 *                   the same record the Energy Blast act would: type 0x31, n 0, source = the store's resolving card
 *                   (ctx+0x10, 0xB98 copy, as 0x1400c7480), flags 5 (by an ability, for a cost), +0xBD0 = [[ctx]+8].
 * Cards paid for this activation's cost. FightActAbilityCostPayment (update 0x14031eaf0, hooked since v9.3 as
 * costpay_hook) state 1 asks the think for every part at once and, when the result (kind 0x12) is in, copies one card
 * list per part into act+0x1A0 (+0x8 lists, +0x10 count; each list +0xC count, 0x14031e55e) and moves to state 2 (pay).
 * The game's own "for this cost" lists (hist+0x2570 per part = dynamic 100 / qualifier 0x28; hist+0xD80 queries =
 * condition 57, actions 114/224) are only appended to (no reset when an AUTO starts: they are cleared at a main-phase
 * ACT/order start, stride and fight setup), so a second payment in the same turn counts the first one too. Here the
 * engine keeps its own record of the LAST payment per card: {ability act+0x210, card = live card of act+0x218, cards
 * per part, turn}, taken on the 1 -> 2 transition of that act.
 *   condition 1019  the number of cards paid for this activation's cost (subject = part + 1, 0 = all parts) compared
 *                   with count (count_compare eCompare: 1 >=, 2 <=, 3 >, 4 <, 5 =, 6 !=; 0 = >=). Looks up the record
 *                   of the ability being resolved (the dispatcher's a2) and, failing that, of the ability's card. No
 *                   subject block needed: also works as cond_kind (all parts).
 *   number 139      cards paid for the last cost payment of the ability's card this turn (all parts)
 *   number 140      5000 x number 139 ("+5000 for each unit retired / gauge discarded for this cost")
 * Layout of every game structure used here is memcmp-checked at install (g_e3_layout_ok); on a mismatch the places,
 * the status reduction and the record are off (logged) and the conditions/numbers read 0. */

#define E3_PLACE_TWO_OR_MORE  63
#define E3_PLACE_OWN_GAUGES   64
#define E3_ACT_EB_REDUCE      454
#define E3_K_EB_REDUCE        500
#define E3_COND_PAID          1019
#define E3_NUM_PAID           139
#define E3_NUM_PAID_X5000     140
#define E3_COST_EB            0x24
#define E3_GAUGE_FLAG         0x200
#define E3_GAUGE_PLANT        1

typedef uint8_t (*E3OriginalFn)(void *card, void *ability);
typedef int32_t (*E3StatusSumFn)(void *list, int32_t kind, uint8_t filtered);
static E3OriginalFn e3_is_original;          /* 0x140118e30 */
static E3StatusSumFn e3_status_sum;          /* 0x1401128a0: amounts of the active statuses of a kind in a card's list */
static int g_e3_layout_ok;
static int g_e3_logs;

typedef struct { void *ability, *card; int32_t step, parts, count[4], total, turn; uint32_t serial; } E3Paid;
static E3Paid g_e3_paid[4];
static uint32_t g_e3_serial;

/* v10.6.38: the last [EB] part status 500 cut to 0 (cost setup), and the ability store's record layout check */
typedef struct { void *ability, *card; int32_t step, turn; } E3EbZero;
static E3EbZero g_e3_eb_zero;

static void e3_fight_reset(void)               /* v10.6.39: a new fight starts (engine_fight_reset) */
{
    memset(g_e3_paid, 0, sizeof g_e3_paid);
    memset(&g_e3_eb_zero, 0, sizeof g_e3_eb_zero);
}
static int g_e3_ebrec_ok;
#define E3_STORE_LIST   0x2540        /* game+0x6B0 +: the ability store's record list (+0xC count, +0x10 capacity) */
#define E3_STORE_CTX    0xD80         /* game+0x6B0 +: the ability store (+0 resolving entry, +0x10 its source card) */
#define E3_HREC_EB      0x31          /* record type FightActEnergyBlast writes; condition 308 looks for it */
#define E3_HREC_SIZE    0xBD8

static int32_t e3_status_of_action(int16_t a) { return a == E3_ACT_EB_REDUCE ? E3_K_EB_REDUCE : -1; }
static int e3_status_action(int16_t a) { return a == E3_ACT_EB_REDUCE; }

static int e3_own_plant_gauge(uint8_t *g, uint8_t *unit)
{
    int i, n;
    if (!g || !unit || !(FC_FLAGS(g) & E3_GAUGE_FLAG) || *(int32_t *)(g + 0x58) != E3_GAUGE_PLANT || !FC_LINKS(g)) return 0;
    n = FC_LINKS_N(g);
    for (i = 0; i < n && i < 8; i++)
        if (FC_LINKS(g)[i] == unit) return 1;
    return 0;
}

/* After the game's cost_setup (called from costsetup_hook with the part's entry). */
static void e3_cost_setup(uint8_t *self, void *ctx, int32_t step, uint8_t *entry, uint8_t *out)
{
    int32_t place = *(int32_t *)(entry + 0x68), amount = *(int32_t *)(out + 8);
    int16_t type = *(int16_t *)(entry + 0x6C);
    uint8_t *rec = (uint8_t *)ctx;
    if (!g_e3_layout_ok) return;
    if (place == E3_PLACE_TWO_OR_MORE) {
        if (amount == -1) *(int32_t *)(out + 0xC) = 2;
        else if (amount > 0) {
            *(int32_t *)(out + 0xC) = amount < 2 ? amount : 2;
            out[0x285] = 1;
            out[0x29C] = 0;
        }
    } else if (place == E3_PLACE_OWN_GAUGES) {
        uint8_t *unit = rec ? (uint8_t *)LIVE(rec) : NULL;
        void **c = (void **)(out + 0x340);
        int i, k = 0, kf = 0, n = *(int32_t *)(out + 0x338), nf = *(int32_t *)(out + 0x580);
        if (n > 0x48) n = 0x48;
        if (nf > 0x48) nf = 0x48;
        for (i = 0; i < n; i++)
            if (e3_own_plant_gauge((uint8_t *)c[i], unit)) {
                if (i < nf) out[0x584 + kf++] = out[0x584 + i];
                c[k++] = c[i];
            }
        for (i = k; i < n; i++) c[i] = NULL;
        *(int32_t *)(out + 0x338) = k;
        if (nf > kf) *(int32_t *)(out + 0x580) = kf;
        *(int32_t *)(out + 8) = -1;          /* any number (CR: 0 or more), as place 61 */
        *(int32_t *)(out + 0xC) = 0;
        out[0x29C] = 1;
        if (g_e3_logs++ < 30) elog("cost place 64: %d of %d candidates are this unit's plant gauges", k, n);
    }
    if (type == E3_COST_EB && amount > 0 && rec && self && *(uint8_t **)self == g_table_ability_vtbl) {
        uint8_t *card = (uint8_t *)LIVE(rec);
        int red = card ? e3_status_sum(card + 0x68, E3_K_EB_REDUCE, 0) : 0, zero = 0;
        if (red > 0 && *(int32_t *)(self + 0x50) == 2 && e3_is_original(card, self)) {
            *(int32_t *)(out + 8) = amount > red ? amount - red : 0;
            zero = amount <= red;
            if (g_e3_logs++ < 30) elog("status 500: [EB] cost of card %u reduced %d -> %d", FC_ID(card), amount, *(int32_t *)(out + 8));
        }
        if (zero) {                                    /* v10.6.38: paid at 0 if this step's payment goes through */
            g_e3_eb_zero.ability = self; g_e3_eb_zero.card = card; g_e3_eb_zero.step = step; g_e3_eb_zero.turn = turn_no();
        } else if (g_e3_eb_zero.ability == self && g_e3_eb_zero.step == step) {
            memset(&g_e3_eb_zero, 0, sizeof g_e3_eb_zero);
        }
    }
}

/* FightActAbilityCostPayment: the state that this update runs (the switch copies +0x114 when +0x11C is set). */
static int32_t e3_cost_state(uint8_t *act)
{
    return act[0x11C] ? *(int32_t *)(act + 0x114) : *(int32_t *)(act + 0x110);
}

/* v10.6.38: append the record FightActEnergyBlast would write (type 0x31) to the ability store, built the way
 * 0x1400c7810 -> 0x1400c7480 builds it (no energy cards in it: none were blasted). 1 = appended. */
static int e3_eb_zero_record(void)
{
    static uint8_t t[E3_HREC_SIZE];
    uint8_t *g = game(), *ctx, *list, *p;
    if (!g || !g_e3_ebrec_ok || !hist_append_orig) return 0;
    ctx = g + 0x6B0 + E3_STORE_CTX;
    list = g + 0x6B0 + E3_STORE_LIST;
    if (*(int32_t *)(list + 0xC) >= *(int32_t *)(list + 0x10)) return 0;   /* full: the game would drop it as well */
    memset(t, 0, sizeof t);
    *(uint16_t *)t = E3_HREC_EB;                       /* +2 count 0: no energy was blasted */
    memcpy(t + 8, ctx + 0x10, REC_SIZE);               /* the resolving ability's source card (0x140119c60 copy) */
    *(uint32_t *)(t + 0xBC8) = 5;                      /* by an ability + for a cost, as the Energy Blast act's record */
    p = *(uint8_t **)ctx;
    *(uint64_t *)(t + 0xBD0) = p ? *(uint64_t *)(p + 8) : 0;
    hist_append_orig(list, t);                         /* copies the record (affected list empty) */
    return 1;
}

static void e3_cost_paid(uint8_t *act, int32_t state_before)
{
    E3Paid *r = NULL;
    uint8_t **lists;
    void *card;
    int i, n;
    if (!g_e3_layout_ok || state_before != 1 || !act[0x11C] || *(int32_t *)(act + 0x114) != 2) return;
    card = LIVE(act + 0x218);
    n = *(int32_t *)(act + 0x1B0);
    lists = *(uint8_t ***)(act + 0x1A8);
    if (!card || n < 0) return;
    for (i = 0; i < 4 && !r; i++) if (g_e3_paid[i].card == card) r = &g_e3_paid[i];
    if (!r) {                                            /* the oldest slot */
        r = &g_e3_paid[0];
        for (i = 1; i < 4; i++) if (g_e3_paid[i].serial < r->serial) r = &g_e3_paid[i];
    }
    memset(r, 0, sizeof *r);
    r->ability = *(void **)(act + 0x210);
    r->card = card;
    r->step = *(int32_t *)(act + 0xDB0);
    r->parts = n;
    r->turn = turn_no();
    r->serial = ++g_e3_serial;
    for (i = 0; i < n && lists; i++) {
        int c = lists[i] ? *(int32_t *)(lists[i] + 0xC) : 0;
        if (c < 0) c = 0;
        if (i < 4) r->count[i] = c;
        r->total += c;
    }
    if (g_e3_logs++ < 30) elog("cost paid: card %u step %d, %d part(s), %d card(s)", FC_ID(card), r->step, n, r->total);
    if (g_e3_eb_zero.ability && g_e3_eb_zero.ability == r->ability && g_e3_eb_zero.card == card &&
        g_e3_eb_zero.step == r->step && g_e3_eb_zero.turn == r->turn) {          /* v10.6.38: [EB] paid at 0 */
        int ok = e3_eb_zero_record();
        memset(&g_e3_eb_zero, 0, sizeof g_e3_eb_zero);
        elog("v10.6.38: card %u step %d paid an [EB] cut to 0: Energy Blast record %s", FC_ID(card), r->step,
             ok ? "added to the ability store" : "NOT added");
    }
}

static E3Paid *e3_find(void *ability, void *card)
{
    E3Paid *best = NULL;
    int i, pass;
    uint8_t *g = game();
    if (!g || !g_e3_layout_ok) return NULL;
    for (pass = 0; pass < 2 && !best; pass++)
        for (i = 0; i < 4; i++) {
            E3Paid *r = &g_e3_paid[i];
            if (!r->serial || r->turn != TURN_NO(g)) continue;
            if (pass == 0 ? (ability && r->ability == ability) : (card && r->card == card))
                if (!best || r->serial > best->serial) best = r;
        }
    return best;
}

static int e3_compare(int v, int n, uint16_t cmp)
{
    switch (cmp) {
    case 2: return v <= n;
    case 3: return v > n;
    case 4: return v < n;
    case 5: return v == n;
    case 6: return v != n;
    default: return v >= n;
    }
}

static uint8_t e3_condition(void *ctx, void *ability, uint8_t *subj, int count, uint16_t cmp)
{
    uint8_t r = 0;
    GUARDED("condition 1019", {
        E3Paid *p = e3_find(ability, ctx ? LIVE((uint8_t *)ctx) : NULL);
        int part = subj ? (int)*(uint32_t *)subj : 0, v = 0;
        if (p) v = part <= 0 ? p->total : (part <= 4 ? p->count[part - 1] : 0);
        r = (uint8_t)e3_compare(v, count, cmp);
        if (g_e3_logs++ < 30) elog("condition 1019: %d card(s) paid (part %d) vs %d (cmp %u) -> %u", v, part, count, cmp, r);
    })
    return r;
}

static int e3_number(void *ctx, int value)
{
    int n = 0;
    GUARDED("number 139/140", {
        E3Paid *p = e3_find(NULL, ctx ? LIVE((uint8_t *)ctx) : NULL);
        n = p ? p->total : 0;
    })
    return value == E3_NUM_PAID_X5000 ? 5000 * n : n;
}

static void install_dzbt10_e3(void)
{
    static const uint8_t sum_bytes[] = {0x4c, 0x8b, 0xdc, 0x45, 0x88, 0x43, 0x18, 0x89, 0x54, 0x24, 0x10, 0x53, 0x55, 0x56,
                                        0x57, 0x41};
    static const uint8_t sum4d_bytes[] = {0x49, 0x8d, 0x4e, 0x68, 0x45, 0x33, 0xc0, 0xba, 0x4d, 0x00, 0x00, 0x00, 0xe8, 0x57,
                                          0x4e, 0xe3};
    static const uint8_t cb61_bytes[] = {0xba, 0x61, 0x00, 0x00, 0x00, 0x48, 0x8b, 0xcd, 0xe8, 0x90, 0xe2, 0xe3, 0xff,
                                         0x84, 0xc0, 0x74, 0x4c, 0x49, 0x8b, 0x06, 0x49, 0x8b, 0xce, 0xff, 0x50, 0x28,
                                         0x83, 0xf8, 0x02};
    static const uint8_t kind_bytes[] = {0x48, 0x8d, 0x41, 0x48, 0x48, 0x85, 0xc0, 0x75, 0x01, 0xc3, 0x8b, 0x40, 0x08, 0xc3};
    static const uint8_t any_bytes[] = {0x83, 0xfb, 0xff, 0x75, 0x07, 0xc6, 0x86, 0x9c, 0x02, 0x00, 0x00, 0x01};
    static const uint8_t pay_bytes[] = {0x41, 0x8b, 0x79, 0x08, 0x41, 0x8b, 0x71, 0x0c};
    static const uint8_t upto_bytes[] = {0x80, 0xbb, 0x85, 0x02, 0x00, 0x00, 0x00};
    static const uint8_t gflag_bytes[] = {0x8b, 0x41, 0x5c, 0xc1, 0xe8, 0x09, 0x24, 0x01, 0xc3};
    static const uint8_t glink_bytes[] = {0x44, 0x8b, 0x4b, 0x3c, 0x41, 0x3b, 0xc1, 0x74, 0x43, 0x48, 0x63, 0xd0, 0x48, 0x8b,
                                          0x4b, 0x48};
    static const uint8_t gkind_bytes[] = {0x44, 0x39, 0x7b, 0x58};
    static const uint8_t cand_bytes[] = {0x49, 0x89, 0x8c, 0xd3, 0x40, 0x03, 0x00, 0x00, 0x41, 0xff, 0x83, 0x38, 0x03, 0x00, 0x00};
    static const uint8_t flag_bytes[] = {0x42, 0xc6, 0x84, 0x19, 0x84, 0x05, 0x00, 0x00, 0x01, 0x41, 0xff, 0x83, 0x80, 0x05, 0x00, 0x00};
    static const uint8_t lists_bytes[] = {0x4d, 0x8d, 0xbe, 0xa0, 0x01, 0x00, 0x00, 0x41, 0x8b, 0x4f, 0x10};
    static const uint8_t list_bytes[] = {0x49, 0x8b, 0x47, 0x08, 0x48, 0x8b, 0x1c, 0x06, 0x48, 0x63, 0x43, 0x0c};
    e3_is_original = (E3OriginalFn)RVA(0x140118e30);
    e3_status_sum = (E3StatusSumFn)RVA(0x1401128a0);
    g_e3_layout_ok = memcmp(RVA(0x1401128a0), sum_bytes, sizeof sum_bytes) == 0 &&
                     memcmp(RVA(0x1402dda38), sum4d_bytes, sizeof sum4d_bytes) == 0 &&
                     memcmp(RVA(0x1402dbcd3), cb61_bytes, sizeof cb61_bytes) == 0 &&
                     memcmp(RVA(0x1400afde0), kind_bytes, sizeof kind_bytes) == 0 &&
                     memcmp(RVA(0x1402ddb3a), any_bytes, sizeof any_bytes) == 0 &&
                     memcmp(RVA(0x1402d8897), pay_bytes, sizeof pay_bytes) == 0 &&
                     memcmp(RVA(0x1402d88ae), upto_bytes, sizeof upto_bytes) == 0 &&
                     memcmp(RVA(0x140118520), gflag_bytes, sizeof gflag_bytes) == 0 &&
                     memcmp(RVA(0x140135311), glink_bytes, sizeof glink_bytes) == 0 &&
                     memcmp(RVA(0x14013533c), gkind_bytes, sizeof gkind_bytes) == 0 &&
                     memcmp(RVA(0x140120699), cand_bytes, sizeof cand_bytes) == 0 &&
                     memcmp(RVA(0x1401206bb), flag_bytes, sizeof flag_bytes) == 0 &&
                     memcmp(RVA(0x14031e55e), lists_bytes, sizeof lists_bytes) == 0 &&
                     memcmp(RVA(0x14031e5c8), list_bytes, sizeof list_bytes) == 0;
    elog("v10.6.7 E3 (cost places 63/64, status 500, condition 1019, numbers 139/140): %s",
         g_e3_layout_ok ? "game layout checked" : "unexpected bytes in the game's cost code, DISABLED");
    {   /* v10.6.38: the Energy Blast record of an [EB] cut to 0 */
        static const uint8_t store_bytes[] = {0x48, 0x8d, 0x8d, 0x40, 0x25, 0x00, 0x00};        /* 0x1400c753c: the store */
        static const uint8_t ebact_bytes[] = {0xba, 0x31, 0x00, 0x00, 0x00};                    /* 0x1400e7be0: EB act, 0x31 */
        static const uint8_t c308_bytes[] = {0xba, 0x31, 0x00, 0x00, 0x00, 0x0f, 0xb7, 0x4e, 0x04}; /* 0x1402e496e: kind 308 */
        static const uint8_t src_bytes[] = {0x48, 0x8d, 0x41, 0x10, 0xc3};                      /* 0x1400b1c70: ctx+0x10 */
        static const uint8_t abil_bytes[] = {0x48, 0x8b, 0x58, 0x08};                           /* 0x1400c7895: [[ctx]+8] */
        static const uint8_t query_bytes[] = {0x8b, 0xb9, 0xcc, 0x17, 0x00, 0x00};              /* 0x14014c264: store count */
        static const uint8_t cap_bytes[] = {0x44, 0x3b, 0x45, 0x10, 0x0f, 0x84};                /* 0x140150706: capacity */
        g_e3_ebrec_ok = g_e3_layout_ok &&
                        memcmp(RVA(0x1400c753c), store_bytes, sizeof store_bytes) == 0 &&
                        memcmp(RVA(0x1400e7be0), ebact_bytes, sizeof ebact_bytes) == 0 &&
                        memcmp(RVA(0x1402e496e), c308_bytes, sizeof c308_bytes) == 0 &&
                        memcmp(RVA(0x1400b1c70), src_bytes, sizeof src_bytes) == 0 &&
                        memcmp(RVA(0x1400c7895), abil_bytes, sizeof abil_bytes) == 0 &&
                        memcmp(RVA(0x14014c264), query_bytes, sizeof query_bytes) == 0 &&
                        memcmp(RVA(0x140150706), cap_bytes, sizeof cap_bytes) == 0;
        elog("v10.6.38 E3 ([EB] cut to 0 counts as paid): %s", g_e3_ebrec_ok ? "game layout checked" : "unexpected bytes, OFF");
    }
}

/* ---- self test ------------------------------------------------------------------------------------------- */
static int t_e3_orig_calls, t_e3_orig_result = 1;
static int32_t t_e3_amount, t_e3_min;
static uint8_t t_e3_flag285;
static uint64_t t_e3_cost_orig(uint8_t *s, uint16_t p, void *c, int32_t st, int32_t i, uint8_t *out)
{
    (void)s; (void)p; (void)c; (void)st; (void)i;
    *(int32_t *)(out + 8) = t_e3_amount; *(int32_t *)(out + 0xC) = t_e3_min; out[0x285] = t_e3_flag285; out[0x29C] = t_e3_amount == -1;
    return 11;
}
static uint8_t t_e3_original(void *card, void *ab) { (void)card; (void)ab; t_e3_orig_calls++; return (uint8_t)t_e3_orig_result; }
static void *t_e3_sum_list;
static int32_t t_e3_sum(void *list, int32_t kind, uint8_t filtered)   /* the game's 0x1401128a0 on the same layout */
{
    int i, n = *(int32_t *)((uint8_t *)list + 0xC), s = 0;
    uint8_t *e = *(uint8_t **)((uint8_t *)list + 0x18);
    t_e3_sum_list = list;
    for (i = 0; !filtered && e && i < n; i++, e += STATUS_SIZE)
        if (e[0x38] && *(int32_t *)(e + 0x1C) == kind) s += *(int32_t *)(e + 0x20);
    return s;
}
static int t_e3_pay_calls;
static uint64_t t_e3_pay_orig(uint8_t *act) { (void)act; t_e3_pay_calls++; return 7; }
static int t_e3_ha_calls;
static uint8_t *t_e3_ha_list;
static uint16_t t_e3_ha_type, t_e3_ha_n;
static uint32_t t_e3_ha_flags, t_e3_ha_src;
static uint64_t t_e3_ha_abil;
static void *t_e3_hist_append(uint8_t *list, uint8_t *rec)   /* stands in for history_append 0x140150670 */
{
    t_e3_ha_calls++; t_e3_ha_list = list;
    t_e3_ha_type = *(uint16_t *)rec; t_e3_ha_n = *(uint16_t *)(rec + 2);
    t_e3_ha_flags = *(uint32_t *)(rec + 0xBC8); t_e3_ha_abil = *(uint64_t *)(rec + 0xBD0); t_e3_ha_src = *(uint32_t *)(rec + 8);
    (*(int32_t *)(list + 0xC))++;
    return NULL;
}
static void *t_e3_eff_orig(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *tg, void *ad)
{ (void)x; (void)a; (void)b; (void)c; (void)row; (void)eff; (void)tg; (void)ad; return (void *)1; }
static void *t_e3_status_apply(void *x, uint16_t a, void *tg, void *rec) { (void)x; (void)a; (void)tg; (void)rec; return (void *)2; }

static void self_test_dzbt10_e3(void)
{
    static uint8_t g[0x4000], self[0x1000], out[0x600], rec[REC_SIZE], unit[0x100], other[0x100], g1[0x100], g2[0x100],
        g3[0x100], g4[0x100], act[0xE00], l0[0x20], l1[0x20], eff[0x90];
    static void *links1[1], *links2[2], *links3[1], *lists[2];
    static uint8_t st[2 * STATUS_SIZE];
    CostSetupFn cs0 = costsetup_orig; E3OriginalFn io0 = e3_is_original; ActFn cp0 = costpay_orig;
    EffFn e0 = eff_orig; StatusApplyFn sa0 = status_apply; E3StatusSumFn ss0 = e3_status_sum;
    uint8_t *e = self + 0x220;                         /* step 0, cost 0 */
    int ok0 = g_e3_layout_ok;
    CHECK(g_e3_layout_ok && e3_is_original == (E3OriginalFn)RVA(0x140118e30) && e3_status_sum == (E3StatusSumFn)RVA(0x1401128a0),
          "v10.6.7 E3: the game's cost request / gauge / payment layout matches (status sum, 0x61 check, +0x285, lists)");
    costsetup_orig = t_e3_cost_orig; e3_is_original = t_e3_original; costpay_orig = t_e3_pay_orig; e3_status_sum = t_e3_sum;
    eff_orig = t_e3_eff_orig; status_apply = t_e3_status_apply;
    g_test_game = g; TURN_NO(g) = 3;
    memset(self, 0, sizeof self);
    *(uint8_t **)self = g_table_ability_vtbl;
    *(int32_t *)(self + 0x124) = 1; *(int32_t *)(self + 0x128 + 0xF4) = 1;
    memset(rec, 0, sizeof rec); LIVE(rec) = unit;

    /* place 63: two or more, up to N */
    *(int32_t *)(e + 0x68) = 63; *(int16_t *)(e + 0x6C) = 0x30; t_e3_amount = 5; t_e3_min = 1; t_e3_flag285 = 1;
    CHECK(costsetup_hook(self, 0, rec, 0, 0, out) == 11 && *(int32_t *)(out + 8) == 5 && *(int32_t *)(out + 0xC) == 2 &&
          out[0x285] == 1 && out[0x29C] == 0, "cost place 63 on type 48 amount 5: two or more, up to five (+0x285)");
    *(int16_t *)(e + 0x6C) = 0x13; t_e3_amount = 5; t_e3_min = 1; t_e3_flag285 = 0;
    costsetup_hook(self, 0, rec, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 5 && *(int32_t *)(out + 0xC) == 2 && out[0x285] == 1, "cost place 63 sets +0x285 itself");
    t_e3_amount = -1;
    costsetup_hook(self, 0, rec, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == -1 && *(int32_t *)(out + 0xC) == 2 && out[0x29C] == 1, "cost place 63, no maximum: two or more");
    t_e3_amount = 1; t_e3_flag285 = 0;
    costsetup_hook(self, 0, rec, 0, 0, out);
    CHECK(*(int32_t *)(out + 0xC) == 1, "cost place 63 with amount 1: minimum never above the maximum");

    /* place 64: this unit's plant gauges, any number */
    memset(g1, 0, sizeof g1); memset(g2, 0, sizeof g2); memset(g3, 0, sizeof g3); memset(g4, 0, sizeof g4);
    links1[0] = unit; links2[0] = other; links2[1] = unit; links3[0] = other;
    FC_FLAGS(g1) = 0x200; *(int32_t *)(g1 + 0x58) = 1; FC_LINKS_N(g1) = 1; FC_LINKS(g1) = (uint8_t **)links1;  /* ours */
    FC_FLAGS(g2) = 0x200; *(int32_t *)(g2 + 0x58) = 1; FC_LINKS_N(g2) = 2; FC_LINKS(g2) = (uint8_t **)links2;  /* ours too */
    FC_FLAGS(g3) = 0x200; *(int32_t *)(g3 + 0x58) = 1; FC_LINKS_N(g3) = 1; FC_LINKS(g3) = (uint8_t **)links3;  /* another unit's */
    FC_FLAGS(g4) = 0x200; *(int32_t *)(g4 + 0x58) = 2; FC_LINKS_N(g4) = 1; FC_LINKS(g4) = (uint8_t **)links1;  /* undercover */
    memset(out, 0, sizeof out);
    *(int32_t *)(e + 0x68) = 64; *(int16_t *)(e + 0x6C) = 0x20; t_e3_amount = 5; t_e3_min = 1; t_e3_flag285 = 1;
    {
        void **c = (void **)(out + 0x340);
        uint8_t *orig_out = out;
        c[0] = unit; c[1] = g3; c[2] = g1; c[3] = g4; c[4] = g2;     /* unit = a Noblesserose on RC, not a gauge */
        *(int32_t *)(out + 0x338) = 5; *(int32_t *)(out + 0x580) = 5; memset(out + 0x584, 1, 5);
        costsetup_hook(self, 0, rec, 0, 0, orig_out);
        CHECK(*(int32_t *)(out + 0x338) == 2 && c[0] == g1 && c[1] == g2 && c[2] == NULL && *(int32_t *)(out + 0x580) == 2 &&
              out[0x584] == 1 && out[0x585] == 1, "cost place 64: only this unit's plant gauges stay candidates");
        CHECK(*(int32_t *)(out + 8) == -1 && *(int32_t *)(out + 0xC) == 0 && out[0x29C] == 1, "cost place 64: any number (0 or more)");
        LIVE(rec) = NULL; c[0] = g1; *(int32_t *)(out + 0x338) = 1; *(int32_t *)(out + 0x580) = 1;
        costsetup_hook(self, 0, rec, 0, 0, orig_out);
        CHECK(*(int32_t *)(out + 0x338) == 0, "cost place 64 with no live card: no candidates");
        LIVE(rec) = unit;
    }

    /* status 500: [EB] reduction of this card's original AUTO abilities */
    memset(out, 0, sizeof out);
    *(int32_t *)(e + 0x68) = 0; *(int16_t *)(e + 0x6C) = 0x24; t_e3_amount = 2; t_e3_min = 0; t_e3_flag285 = 0;
    *(int32_t *)(self + 0x50) = 2;                                   /* row kind: AUTO */
    memset(st, 0, sizeof st);
    FC_STATUS_N(unit) = 2; FC_STATUS(unit) = st;                     /* live card +0x68 list: +0xC count, +0x18 entries */
    *(int32_t *)(st + 0x1C) = 0x61; *(int32_t *)(st + 0x20) = 1; st[0x38] = 1;          /* the game's CB reduction: not ours */
    *(int32_t *)(st + STATUS_SIZE + 0x1C) = E3_K_EB_REDUCE; *(int32_t *)(st + STATUS_SIZE + 0x20) = 2; st[STATUS_SIZE + 0x38] = 0;
    t_e3_orig_calls = 0; t_e3_sum_list = NULL;
    costsetup_hook(self, 0, rec, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2 && t_e3_orig_calls == 0 && t_e3_sum_list == unit + 0x68,
          "status 500 inactive: [EB2] stays (the live card's list is asked)");
    st[STATUS_SIZE + 0x38] = 1;
    costsetup_hook(self, 0, rec, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 0 && t_e3_orig_calls == 1, "status 500 amount 2 on the live card: [EB2] -> 0 (original AUTO)");
    t_e3_amount = 3;
    costsetup_hook(self, 0, rec, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 1, "status 500 amount 2: [EB3] -> [EB1]");
    t_e3_orig_result = 0; t_e3_amount = 2;
    costsetup_hook(self, 0, rec, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "status 500: not an original ability -> no reduction");
    t_e3_orig_result = 1; *(int32_t *)(self + 0x50) = 3;
    costsetup_hook(self, 0, rec, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "status 500: an ACT is not reduced");
    *(int32_t *)(self + 0x50) = 2; *(int16_t *)(e + 0x6C) = 1;
    costsetup_hook(self, 0, rec, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "status 500 does not touch a Counter Blast part");
    *(int16_t *)(e + 0x6C) = 0x24; *(uint8_t **)self = (uint8_t *)t_e3_original;
    costsetup_hook(self, 0, rec, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "status 500: only table abilities (vtable check)");
    *(uint8_t **)self = g_table_ability_vtbl;
    g_e3_layout_ok = 0;
    costsetup_hook(self, 0, rec, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "E3 off when the layout check failed");
    g_e3_layout_ok = ok0;
    memset(eff, 0, sizeof eff);
    *(int16_t *)(eff + 0x68) = 454;
    CHECK(status_of_effect(eff) == E3_K_EB_REDUCE && eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)2,
          "action 454 -> status 500 through the generic status case");
    *(int16_t *)(eff + 0x68) = 455;
    CHECK(status_of_effect(eff) == -1, "status of action 455 = none");

    /* cards paid for this activation's cost: cost payment state 1 -> 2 */
    memset(g_e3_paid, 0, sizeof g_e3_paid);
    memset(act, 0, sizeof act);
    LIVE(act + 0x218) = unit; *(void **)(act + 0x210) = self; *(int32_t *)(act + 0xDB0) = 0;
    lists[0] = l0; lists[1] = l1; *(int32_t *)(l0 + 0xC) = 3; *(int32_t *)(l1 + 0xC) = 1;
    *(uint8_t ***)(act + 0x1A8) = (uint8_t **)lists; *(int32_t *)(act + 0x1B0) = 2;
    *(int32_t *)(act + 0x110) = 1;
    e3_cost_paid(act, e3_cost_state(act));
    CHECK(e3_find(self, unit) == NULL, "no record while state 1 is still asking");
    act[0x11C] = 1; *(int32_t *)(act + 0x114) = 2;
    e3_cost_paid(act, 1);
    {
        uint8_t subj[8] = {0};
        CHECK(e3_find(self, unit) != NULL && e3_number(rec, 139) == 4 && e3_number(rec, 140) == 20000,
              "state 1 -> 2: 3 + 1 cards paid; number 139 = 4, 140 = 20000");
        CHECK(e3_condition(rec, self, NULL, 4, 1) == 1 && e3_condition(rec, self, NULL, 5, 1) == 0 &&
              e3_condition(rec, self, NULL, 4, 5) == 1 && e3_condition(rec, self, NULL, 3, 2) == 0,
              "condition 1019: all parts (>= 4 yes, >= 5 no, = 4 yes, <= 3 no)");
        *(uint32_t *)subj = 1;
        CHECK(e3_condition(rec, self, subj, 3, 1) == 1 && e3_condition(rec, self, subj, 4, 1) == 0, "condition 1019: part 0 only");
        *(uint32_t *)subj = 2;
        CHECK(e3_condition(rec, self, subj, 1, 5) == 1, "condition 1019: part 1 only");
        CHECK(cond_hook(rec, self, NULL, NULL, 1019, NULL, NULL, 2, 1) == 1, "condition 1019 through the condition hook (cond_kind)");
        CHECK(resolve_hook(rec, 140, NULL, NULL) == 20000 && resolve_hook(rec, 139, NULL, NULL) == 4, "numbers 139/140 through the number hook");
        /* a second activation of the same ability this turn: counts only its own cost */
        *(int32_t *)(l0 + 0xC) = 2; *(int32_t *)(act + 0x1B0) = 1;
        e3_cost_paid(act, 1);
        CHECK(e3_number(rec, 139) == 2 && e3_condition(rec, self, NULL, 3, 1) == 0, "a second payment replaces the first (no carry-over)");
        CHECK(e3_condition(rec, (void *)0x1234, NULL, 2, 1) == 1, "condition 1019: another ability object -> the card's record");
        LIVE(rec) = other;
        CHECK(e3_number(rec, 139) == 0 && e3_condition(rec, NULL, NULL, 1, 1) == 0, "another card: nothing paid");
        LIVE(rec) = unit;
        TURN_NO(g) = 4;
        CHECK(e3_number(rec, 139) == 0 && e3_condition(rec, self, NULL, 1, 1) == 0, "next turn: the record is stale");
        TURN_NO(g) = 3;
    }
    /* through the cost payment hook: the state before the game's update is used */
    {
        memset(g_e3_paid, 0, sizeof g_e3_paid);
        act[0x11C] = 0; *(int32_t *)(act + 0x110) = 1; *(int32_t *)(act + 0x114) = 0;
        t_e3_pay_calls = 0;
        CHECK(costpay_hook(act) == 7 && t_e3_pay_calls == 1 && e3_find(self, unit) == NULL,
              "cost payment hook: state 1 without a transition -> no record");
    }
    /* v10.6.38: an [EB] cut to 0 by status 500 is still paid: the Energy Blast record goes into the ability store */
    {
        HistAppendFn ha0 = hist_append_orig;
        int ebok0 = g_e3_ebrec_ok;
        uint8_t *store = g + 0x6B0 + E3_STORE_LIST, *ctx = g + 0x6B0 + E3_STORE_CTX;
        static uint8_t entry[0x10];
        CHECK(g_e3_ebrec_ok, "v10.6.38: the game's Energy Blast record / ability store / condition 308 layout matches");
        g_e3_ebrec_ok = 1; hist_append_orig = t_e3_hist_append;
        memset(&g_e3_eb_zero, 0, sizeof g_e3_eb_zero);
        *(int32_t *)(store + 0xC) = 0; *(int32_t *)(store + 0x10) = 256;
        *(uint32_t *)(ctx + 0x10) = 8212; *(uint8_t **)ctx = entry; *(uint64_t *)(entry + 8) = 0x90008;
        *(int32_t *)(e + 0x68) = 0; *(int16_t *)(e + 0x6C) = 0x24; *(int32_t *)(self + 0x50) = 2; t_e3_orig_result = 1;
        *(int32_t *)(st + STATUS_SIZE + 0x20) = 3; st[STATUS_SIZE + 0x38] = 1;   /* Kuresh: [EB] -3 */
        LIVE(act + 0x218) = unit; *(void **)(act + 0x210) = self; *(int32_t *)(act + 0xDB0) = 0;
        t_e3_amount = 3; t_e3_ha_calls = 0;
        costsetup_hook(self, 0, rec, 0, 0, out);
        CHECK(*(int32_t *)(out + 8) == 0 && g_e3_eb_zero.ability == self && g_e3_eb_zero.card == unit && g_e3_eb_zero.step == 0,
              "v10.6.38: [EB3] cut to 0 by status 500 3 is noted (ability, step 0, card)");
        act[0x11C] = 0; *(int32_t *)(act + 0x110) = 1; *(int32_t *)(act + 0x114) = 0;
        e3_cost_paid(act, e3_cost_state(act));
        CHECK(t_e3_ha_calls == 0 && g_e3_eb_zero.ability == self, "v10.6.38: no record while the payment is still asked (or declined)");
        act[0x11C] = 1; *(int32_t *)(act + 0x114) = 2;
        e3_cost_paid(act, 1);
        CHECK(t_e3_ha_calls == 1 && t_e3_ha_list == store && t_e3_ha_type == 0x31 && t_e3_ha_n == 0 && t_e3_ha_flags == 5 &&
              t_e3_ha_abil == 0x90008 && t_e3_ha_src == 8212 && g_e3_eb_zero.ability == NULL,
              "v10.6.38: the payment of that step adds the Energy Blast record (0x31, n 0, flags 5, the store's source and entry)");
        e3_cost_paid(act, 1);
        CHECK(t_e3_ha_calls == 1, "v10.6.38: one record per noted payment");
        t_e3_amount = 4;                                                       /* [EB4] - 3 = [EB1]: a real Energy Blast */
        costsetup_hook(self, 0, rec, 0, 0, out);
        e3_cost_paid(act, 1);
        CHECK(*(int32_t *)(out + 8) == 1 && t_e3_ha_calls == 1 && g_e3_eb_zero.ability == NULL,
              "v10.6.38: [EB4] -> [EB1] is a real Energy Blast: no extra record");
        t_e3_amount = 3;
        costsetup_hook(self, 0, rec, 0, 0, out);
        *(int32_t *)(act + 0xDB0) = 1;
        e3_cost_paid(act, 1);
        CHECK(t_e3_ha_calls == 1, "v10.6.38: a payment of another step does not use the note");
        *(int32_t *)(act + 0xDB0) = 0;
        t_e3_amount = 2; st[STATUS_SIZE + 0x38] = 0;                           /* the reduction is gone: the note too */
        costsetup_hook(self, 0, rec, 0, 0, out);
        CHECK(*(int32_t *)(out + 8) == 2 && g_e3_eb_zero.ability == NULL, "v10.6.38: no reduction -> the note is cleared");
        st[STATUS_SIZE + 0x38] = 1; t_e3_amount = 3;
        costsetup_hook(self, 0, rec, 0, 0, out);
        *(int32_t *)(store + 0xC) = 256;
        e3_cost_paid(act, 1);
        CHECK(t_e3_ha_calls == 1 && g_e3_eb_zero.ability == NULL, "v10.6.38: a full store (256) gets no record, as in the game");
        *(int32_t *)(store + 0xC) = 0; g_e3_ebrec_ok = 0;
        costsetup_hook(self, 0, rec, 0, 0, out);
        e3_cost_paid(act, 1);
        CHECK(t_e3_ha_calls == 1, "v10.6.38: off when the layout check failed");
        hist_append_orig = ha0; g_e3_ebrec_ok = ebok0;
        memset(&g_e3_eb_zero, 0, sizeof g_e3_eb_zero);
        *(int32_t *)(st + STATUS_SIZE + 0x20) = 2; memset(ctx, 0, 0x20); memset(store, 0, 0x20);
    }
    /* the [EB] reduction needs the live card (the status sits on it) */
    *(int32_t *)(e + 0x68) = 0; *(int16_t *)(e + 0x6C) = 0x24; t_e3_amount = 2;
    LIVE(rec) = NULL;
    costsetup_hook(self, 0, rec, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "status 500: no live card -> no reduction");
    LIVE(rec) = unit;
    g_test_game = NULL;
    CHECK(e3_number(rec, 139) == 0, "number 139 outside a fight: 0");
    costsetup_orig = cs0; e3_is_original = io0; costpay_orig = cp0; eff_orig = e0; status_apply = sa0; e3_status_sum = ss0;
    memset(g_e3_paid, 0, sizeof g_e3_paid); g_e3_serial = 0; g_e3_logs = 0;
}
