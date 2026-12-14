/* ---- DZ-BT12 worker E4 (for v10.6.114): costs. "Remove one card fewer" and "[CB] of the ORIGINAL [ACT]" for the next
 * payment of one unit's ability, cards paid for a cost counted with the game's own cost weight ("retire it as two
 * rear-guards"), and "you cannot bind cards with this card's name from the drop until end of turn" -------------------
 * #included by vgdd2_engine.c after nameany.c. Numbers of E4: events 730-739, conditions 1330-1339, actions 670-679,
 * statuses 580-584, dynamic 227-230, history 322-325, filters 202-205, select place 68, cost place 94, zone low 0xEB,
 * event high half 0x115.
 * USED: actions 670 / 671 / 672, condition 1330, dynamic number 227. Everything else in the ranges is not dispatched
 * here and keeps the game's default (conditions 1331-1339 are false, actions 673-679 reach the game's effect
 * dispatcher = nothing happens, numbers 228-230 go to the game's resolve_number, no event / status / history / filter /
 * place / zone code exists). No status kind is used: every effect here is a DLL record (like DZ-LBT02 E3's 560/561).
 * Cards: DZ-BT12/017 Dragontree Wretch, Eleme Daat #1 (670), 063 Brisk Mustelid (671), 011 Draganger, Ogma #1 (1330,
 * 227; with 037 Dragwizard, Fuamnach's status 105), 016 Fredure of Spring Joy #1 / #2 (672; frees approxfix.c turn
 * slot 5).
 *
 * How a cost is paid (RE 2026-11-07 in lbt02_e3.c, rechecked 2026-11-14): FightTableAbility vf33 cost_setup 0x1400b0aa0
 * builds one cost part's request (req+8 amount, +0xC minimum, +0x338 / +0x340 candidates, +0x580 / +0x584 one flag
 * byte per candidate, +0x293 = 1 always (cost_req_flags 0x1402dea98), +0x2b4 count / +0x2b8 {part, pay kind} written
 * last by cost_pay_kinds 0x1402ddfb0). It runs for every payability check, for the requests the player / CPU choose
 * from, and once more per entry when execute_cost_part 0x140322650 pays it (return address 0x1403226ea, ctx =
 * FightActAbilityExecuteCost (vtable 0x14080b860) + 0x1a8, card lists act+0xd48). costsetup_hook calls
 * dzbt12_e4_cost_setup after the game (and after DZ-LBT02 E3) with _ReturnAddress().
 *
 *  action 670  "until end of turn, the next number of cards you remove for the cost of the TARGET unit's ability is
 *              reduced by `amount`" (017 #1: target 0x1b0000 = the chosen vanguard with "Masques"). Record {card,
 *              instance card+0x60, amount, turn} per target. Applied to the FIRST entry of cost type 0x21 (33, remove:
 *              "[Remove a card with X in its different card name from your hand, soul, or drop]" of the Masques ACTs,
 *              zone 0x54005d) of a step of that unit's table ability: amount - sum (never below 0, minimum lowered to
 *              match). A remove cut to 0 is paid by declaring it (CR 11.7.2), the game's own path for any part at 0
 *              (cost_req_amount 0x1402ddb35 sets EVERY part of an order to 0 under player status 0x76; payability
 *              cost_part_payable 0x1402d8880 = available >= amount).
 *  action 671  "until end of turn, the next [CB] cost of the TARGET unit's ORIGINAL [ACT] ability is reduced by
 *              `amount`" (063: target 0x1b0000 = the chosen "Skyruler" vanguard). The game's action 157 (status 0x4D,
 *              Galactic Base D-PR/1235) reduces the next [CB] of ANY ability (an AUTO paid first uses it up). Applied to
 *              the first [CB] entry (type 1) of a step of a table ability of that unit whose kind is ACT (vf5
 *              0x1400afde0 = ability+0x50 == 3, as cost_request_build tests its "original ACT" statuses 0x5B / 0x7A) and
 *              which is ORIGINAL (ability_is_original 0x140118e30(card, ability): not granted), exactly the test the
 *              game uses for "original" cost statuses.
 *   Both: only table abilities (vtable check); alternative-cost options are skipped like DZ-LBT02 E3 does; used up
 *   when execute_cost_part rebuilds that entry to pay it (ExecuteCost vtable checked; an alternative option only if it
 *   was paid with cards), so a declined or cancelled payment keeps it; records hold for the turn they were made in
 *   (game+0x33DC) and are cleared at every fight setup.
 *
 *  action 672  "you cannot bind cards with the same card name as this card from drop until end of turn" (016 #1 / #2,
 *              target 1): record {the effect's player, the resolving ability's card (EFFECT_SRC live card), turn}. The
 *              names are compared with the game's cards_share_name 0x140115390(card, that card, 1, 0, 0) (what the
 *              "different card names" rule +0x289 uses, so "regarded as" names count). Checked by EVERY bind from a
 *              drop zone (card +0x20 == 11) by that player:
 *     costs    cost setup: a request whose pay kinds hold a bind kind (9 = types 9 / 30, 10 = type 13, 23 = type 35:
 *              the pay table 0x14080b540 maps exactly those kinds to 0x14031f9a0 / 0x14031fb50 / 0x140321460, the
 *              three cost payers that build a FightActBind) loses every such candidate (as cost place 64 trims): the
 *              cost cannot be paid with it (Fredure's own [bind this card] from the drop then cannot be paid at all,
 *              so its #1 / #2 cannot be used again that turn), and payability counts it out.
 *     effects  NEW HOOK (function-start detour, 15 bytes; nobody hooks it): FightActBind vf38 update 0x1400e44e0 (vtable
 *              0x1406e3198 slot 38, only that class). Its state 0 drops every card the game's own "can be moved by
 *              this source" check 0x140114c70 refuses (status 149 / 219 / 229) and goes to state 4 (the move,
 *              0x1400e3a40) or, with no card left, 5 (end). Before the game's state 0 runs (switching to state 0, or
 *              state 0 with frame counter 0), a non-cost bind act (act +0x198 bit 0x100 clear) of that player loses
 *              the records of such cards in a drop the same way (the game's compaction: memmove of 0xB98 records,
 *              +0x14C count - 1). So "choose a card from your drop and bind it" with a Fredure leaves it in the drop
 *              (CR 1.3.3: an action that cannot be done is not done). Cost bind acts are left alone (their candidates
 *              were trimmed). Other workers' code on the bind act (DZ-BT11 E1's state 3 detour 0x1400e34e0, grantbind.c,
 *              oppbind.c) never sees the dropped cards (they were not bound).
 *
 *  condition 1330 / dynamic number 227  the cards paid for THIS activation's cost counted with the GAME'S OWN COST
 *              WEIGHT. The game already lets a card count as N cards for a cost: the chosen-list add 0x14016ad60 stores
 *              per chosen card the weight from 0x140317280(ctx, req, chosen, card) (only when the ctx record has a live
 *              card; cost_card_choosable 0x1401660b0 and cost_available_count use it too): for a request with pay kind
 *              7 (retire: cost types 7, 19, 29, 48 per cost_pay_kinds' jump table) it is status_sum(0x25) if the card
 *              has status 0x25, else, when the ability's card is a unit on its VC (0x14011a380: record +0x324 == 1),
 *              status_sum(0x69) of a status 0x69 whose filter pair matches the ability's card (status 105 = action
 *              211, Cliodhna D-PR/406 "regarded as retiring two units"; Fuamnach 037: amount 2, filter name part 286
 *              "Ogma"); kinds 3 / 4 / 5 read statuses 0x53 / 0x7F / 0x83. Type 48 = 0x30 (Ogma) pays with kind 7 too
 *              (0x1402de252; the 037 encoder's note said type 7 only), so the CPU's choice (0x140143a98, think record)
 *              and the payability search (0x140166e70, store source) count Fuamnach as two toward the five. The HUMAN
 *              cost UI passes an EMPTY record (cost_ui_card_click 0x140162939 / user_ctrl_commit 0x14015c7ee:
 *              card_ref_init(.., NULL)), so for a human every card weighs 1 toward the five: up to five cards, which
 *              is still legal (Fuamnach retired "as one" with four others; the text says "may"). The counts
 *              afterwards count cards everywhere: the game's number 100 (the "for this cost" list hist+0x2570) and
 *              engine condition 1019 (dzbt10_e3.c). Here, on the cost payment's
 *              state 1 -> 2 transition (costpay_hook; the chosen cards are still on their circles with their statuses),
 *              each paid card gets the game's weight: a request is rebuilt on a scratch buffer (player, +0x293 = 1,
 *              the entry's pay kinds by the game's cost_pay_kinds) and 0x140317280 is called for the card (weight < 1
 *              counts 1). A part's weighted count is capped at the entry's maximum (amount field, if a plain number
 *              1-98) but never below the cards paid: = the largest legal count for the cards chosen (the player may
 *              count Fuamnach as one or two; more is always better for Ogma), e.g. 4 others + Fuamnach (6 of 5) = 5,
 *              Fuamnach + 1 other = 3 (Ogma draws).
 *   condition 1330  that weighted count of part `subject` - 1 (0 / no subject block = all parts) compared with `count`
 *              (count_compare eCompare: 1 >=, 2 <=, 3 >, 4 <, 5 =, 6 !=; 0 = >=), the record of the ability being
 *              resolved (the dispatcher's a2) or else of its card, this turn (011 step 2: "if three or more units were
 *              retired for this cost").
 *   number 227      that weighted count of part 0 (costs[0]) for the ability's card (011 step 1: "your opponent chooses
 *              the same number of their rear-guards as the number of your units retired for this cost", select number
 *              0xE30001). NOTE: modtool's "dynamic number" check stops below 215 (the lead raises it).
 *   number 100 and condition 1019 are NOT changed (every other card keeps the game's / DZ-BT10's card count).
 *
 * Every game layout used is memcmp-checked at install (g_zb4_cost_ok, g_zb4_paid_ok, g_zb4_bind_ok); on a mismatch one
 * log line, the part stays off (actions 670-672 fall through to the game's dispatcher = nothing, condition 1330 /
 * number 227 count plain cards from the act's lists, the bind detour is not installed). Everything runs under GUARDED. */

#define ZB4_ACT_REMOVE_NEXT   670
#define ZB4_ACT_ACTCB_NEXT    671
#define ZB4_ACT_NO_BIND_NAME  672
#define ZB4_ACT_LAST          679
#define ZB4_COND_WEIGHTED     1330
#define ZB4_COND_LAST         1339
#define ZB4_NUM_WEIGHTED      227
#define ZB4_COST_CB           1
#define ZB4_COST_REMOVE       0x21
#define ZB4_KIND_ACT          3
#define ZB4_POS_DROP          11
#define ZB4_ACT_COST          0x100          /* act +0x198: bit 8 = for a cost */
#define ZB4_EXEC_RET          0x1403226ea    /* execute_cost_part: return address of its [vtable+0x108] cost_setup call */
#define ZB4_EXEC_VTBL         0x14080b860    /* fight::FightActAbilityExecuteCost */
#define ZB4_EXEC_CTX          0x1A8
#define ZB4_EXEC_LISTS        0xD48
#define ZB4_MAX               8
#define ZB4_REQ_SIZE          0x1000

typedef uint8_t (*Zb4OriginalFn)(void *card, void *ability);
typedef uint8_t (*Zb4ShareNameFn)(void *a, void *b, int32_t mode, uint8_t original, uint8_t with84);
typedef void (*Zb4PayKindsFn)(void *ctx, void *ability, int32_t index, void *entry, void *req);
typedef int32_t (*Zb4WeightFn)(void *ctx, void *req, void *chosen, void *card);
static Zb4OriginalFn zb4_is_original;        /* 0x140118e30 */
static Zb4ShareNameFn zb4_share_name;        /* 0x140115390 */
static Zb4PayKindsFn zb4_pay_kinds;          /* 0x1402ddfb0 */
static Zb4WeightFn zb4_weight;               /* 0x140317280 */
static ActFn g_zb4_bind_orig;                /* FightActBind vf38 0x1400e44e0 (trampoline) */
static int g_zb4_cost_ok, g_zb4_paid_ok, g_zb4_bind_ok, g_zb4_trim_ok, g_zb4_logs;

typedef struct { int32_t turn; void *card; uint32_t ver; int32_t amount; uint32_t serial; } Zb4CardRec;
typedef struct { int32_t turn; uint16_t player; void *card; uint32_t serial; } Zb4NoBind;
typedef struct { void *ability, *card; int32_t step, parts, raw[4], weighted[4], total, turn; uint32_t serial; } Zb4Paid;
static Zb4CardRec g_zb4_remove[ZB4_MAX], g_zb4_actcb[ZB4_MAX];
static Zb4NoBind g_zb4_nobind[ZB4_MAX];
static Zb4Paid g_zb4_paid[4];
static uint32_t g_zb4_serial;

static void zb4_fight_reset(void)              /* engine_fight_reset: a new fight starts */
{
    memset(g_zb4_remove, 0, sizeof g_zb4_remove);
    memset(g_zb4_actcb, 0, sizeof g_zb4_actcb);
    memset(g_zb4_nobind, 0, sizeof g_zb4_nobind);
    memset(g_zb4_paid, 0, sizeof g_zb4_paid);
}

static int zb4_compare(int v, int n, uint16_t cmp)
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

/* the slot to (re)use in a card-record table: a free or stale one, else the oldest */
static Zb4CardRec *zb4_card_slot(Zb4CardRec *t)
{
    int i, best = 0, turn = turn_no();
    uint32_t s = 0xFFFFFFFFu;
    for (i = 0; i < ZB4_MAX; i++) {
        if (!t[i].serial || t[i].turn != turn) return &t[i];
        if (t[i].serial < s) { s = t[i].serial; best = i; }
    }
    return &t[best];
}

static int zb4_card_matches(const Zb4CardRec *r, uint8_t *card, int turn)
{
    return r->serial && r->turn == turn && card && r->card == card && r->ver == FC_VERSION(card);
}

/* ---- action 672: the bind restriction --------------------------------------------------------------------------- */
static int zb4_nobind_active(uint16_t player)
{
    int i, turn = turn_no();
    for (i = 0; i < ZB4_MAX; i++)
        if (g_zb4_nobind[i].serial && g_zb4_nobind[i].turn == turn && (player > 1 || g_zb4_nobind[i].player == player))
            return 1;
    return 0;
}

/* 1 = `player` cannot bind this card from a drop now */
static int zb4_bind_blocked(uint16_t player, uint8_t *card)
{
    int i, turn = turn_no();
    if (!card || player > 1 || CARD_ZONE(card) != ZB4_POS_DROP) return 0;
    for (i = 0; i < ZB4_MAX; i++) {
        Zb4NoBind *r = &g_zb4_nobind[i];
        if (!r->serial || r->turn != turn || r->player != player || !r->card) continue;
        if (r->card == card || zb4_share_name(card, r->card, 1, 0, 0)) return 1;
    }
    return 0;
}

/* Cost setup: a bind cost (pay kind 9 / 10 / 23) loses the candidates its player cannot bind from a drop. */
static void zb4_trim_bind(uint8_t *out)
{
    uint16_t player = *(uint16_t *)out;
    void **c = (void **)(out + 0x340);
    int i, k = 0, kf = 0, n, nf, bind = 0, kinds = *(int32_t *)(out + 0x2b4);
    if (!g_zb4_trim_ok || !zb4_nobind_active(player)) return;
    for (i = 0; i < kinds && i < 10; i++) {
        int32_t kind = *(int32_t *)(out + 0x2bc + i * 8);
        if (kind == 9 || kind == 10 || kind == 23) bind = 1;
    }
    if (!bind) return;
    n = *(int32_t *)(out + 0x338); nf = *(int32_t *)(out + 0x580);
    if (n > 0x48) n = 0x48;
    if (nf > 0x48) nf = 0x48;
    for (i = 0; i < n; i++) {
        if (c[i] && zb4_bind_blocked(player, (uint8_t *)c[i])) continue;
        if (i < nf) out[0x584 + kf++] = out[0x584 + i];
        c[k++] = c[i];
    }
    if (k == n) return;
    for (i = k; i < n; i++) c[i] = NULL;
    *(int32_t *)(out + 0x338) = k;
    if (nf > kf) *(int32_t *)(out + 0x580) = kf;
    if (g_zb4_logs++ < 40) elog("action 672: player %u cannot bind %d of %d cost candidate(s) from the drop", player, n - k, n);
}

/* FightActBind update: before the game's state 0, drop the records of cards its player cannot bind from a drop.
   Returns the number of cards dropped. */
static int zb4_bind_prune(uint8_t *act)
{
    int32_t st, ctr;
    int i, n, removed = 0;
    uint16_t player;
    uint8_t *recs;
    if (!act || !g_zb4_bind_ok || !zb4_nobind_active(2)) return 0;
    if (act[0x11C]) { st = *(int32_t *)(act + 0x114); ctr = 0; }
    else { st = *(int32_t *)(act + 0x110); ctr = *(int32_t *)(act + 0x120) + 1; }
    if (st != 0 || ctr != 0 || (ACT_FLAGS(act) & ZB4_ACT_COST)) return 0;
    player = ACT_PLAYER(act);
    n = ACT_COUNT(act);
    recs = ACT_CARDS(act);
    if (player > 1 || !recs || n <= 0) return 0;
    for (i = 0; i < n;) {
        uint8_t *r = recs + (size_t)i * REC_SIZE, *c = (uint8_t *)LIVE(r);
        if (c && zb4_bind_blocked(player, c)) {
            if (g_zb4_logs++ < 40) elog("action 672: card %u stays in the drop (player %u cannot bind that name this turn)", FC_ID(c), player);
            if (i < n - 1) memmove(r, r + REC_SIZE, (size_t)(n - 1 - i) * REC_SIZE);
            n--;
            removed++;
            continue;
        }
        i++;
    }
    ACT_COUNT(act) = n;
    return removed;
}

static uint64_t zb4_bind_update_hook(uint8_t *act)
{
    GUARDED("DZ-BT12 E4 bind restriction", zb4_bind_prune(act));
    return g_zb4_bind_orig(act);
}

/* ---- actions 670 / 671 / 672 (effect dispatcher; 1 = handled, nothing queued; 0 = the game's dispatcher) ---------- */
static int dzbt12_e4_effect(int16_t action, uint16_t player, uint8_t *eff, uint8_t *targets)
{
    int i, n;
    void **d;
    if (!eff || action < ZB4_ACT_REMOVE_NEXT || action > ZB4_ACT_LAST) return 0;
    if (action == ZB4_ACT_NO_BIND_NAME) {
        uint8_t *g = game(), *src = g ? EFFECT_SRC(g) : NULL;
        void *card = src ? LIVE(src) : NULL;
        Zb4NoBind *r = &g_zb4_nobind[0];
        int turn = turn_no();
        uint32_t s = 0xFFFFFFFFu;
        if (!g_zb4_bind_ok || !g_zb4_trim_ok) return 0;
        if (player > 1 || !card) return 1;
        for (i = 0; i < ZB4_MAX; i++) {                 /* the same restriction already noted: keep it */
            Zb4NoBind *q = &g_zb4_nobind[i];
            if (q->serial && q->turn == turn && q->player == player && q->card == card) return 1;
        }
        for (i = 0; i < ZB4_MAX; i++) {
            Zb4NoBind *q = &g_zb4_nobind[i];
            if (!q->serial || q->turn != turn) { r = q; break; }
            if (q->serial < s) { s = q->serial; r = q; }
        }
        r->turn = turn; r->player = player; r->card = card; r->serial = ++g_zb4_serial;
        if (g_zb4_logs++ < 40) elog("action 672: player %u cannot bind cards named like card %u from the drop (turn %d)",
                                    player, FC_ID(card), turn);
        return 1;
    }
    if (action != ZB4_ACT_REMOVE_NEXT && action != ZB4_ACT_ACTCB_NEXT) return 0;   /* 673-679: the game's dispatcher */
    if (!g_zb4_cost_ok) return 0;
    n = targets ? *(int32_t *)(targets + 0xC) : 0;
    d = targets ? *(void ***)(targets + 0x18) : NULL;
    for (i = 0; d && i < n && i < 0x48; i++) {
        uint8_t *c = (uint8_t *)d[i];
        int32_t amount = *(int32_t *)(eff + 0x6C);
        Zb4CardRec *r;
        if (!c || amount <= 0) continue;
        r = zb4_card_slot(action == ZB4_ACT_REMOVE_NEXT ? g_zb4_remove : g_zb4_actcb);
        r->turn = turn_no(); r->card = c; r->ver = FC_VERSION(c); r->amount = amount; r->serial = ++g_zb4_serial;
        if (g_zb4_logs++ < 40) elog("action %d: card %u, the next %s is reduced by %d (turn %d)", action, FC_ID(c),
                                    action == ZB4_ACT_REMOVE_NEXT ? "remove for its ability's cost" : "[CB] of its original [ACT]",
                                    amount, r->turn);
    }
    return 1;
}

/* 1 = no EARLIER entry of this step has this cost type (an entry of another alternative-cost option does not count) */
static int zb4_first_of_type(uint8_t *self, int32_t step, int32_t index, int16_t type)
{
    uint8_t *me = CE(self, step, index);
    int i;
    for (i = 0; i < index && i < 3; i++) {
        uint8_t *e = CE(self, step, i);
        if (*(int32_t *)(e + 0x38) == 18 && *(int32_t *)(me + 0x38) == 18 && *(int32_t *)(e + 0x3C) != *(int32_t *)(me + 0x3C))
            continue;
        if (*(int16_t *)(e + 0x6E) != 0 && *(int16_t *)(e + 0x6C) == type) return 0;
    }
    return 1;
}

/* After the game's cost setup of one entry (costsetup_hook, with its return address). */
static void dzbt12_e4_cost_setup(uint8_t *self, void *ctxv, int32_t step, int32_t index, uint8_t *entry, uint8_t *out, void *ret)
{
    uint8_t *ctx = (uint8_t *)ctxv, *card, *act = NULL;
    Zb4CardRec *t;
    int16_t type;
    int i, red = 0, turn, paying;
    int32_t amount;
    if (!self || !entry || !out) return;
    zb4_trim_bind(out);
    if (!g_zb4_cost_ok || !ctx || *(uint8_t **)self != g_table_ability_vtbl || step < 0 ||
        step >= *(int32_t *)(self + 0x124) || index < 0 || index >= 3) return;
    type = *(int16_t *)(entry + 0x6C);
    if (type == ZB4_COST_REMOVE) t = g_zb4_remove;
    else if (type == ZB4_COST_CB) t = g_zb4_actcb;
    else return;
    card = (uint8_t *)LIVE(ctx);
    turn = turn_no();
    for (i = 0; i < ZB4_MAX; i++) red += zb4_card_matches(&t[i], card, turn) ? t[i].amount : 0;
    if (red <= 0) return;
    if (t == g_zb4_actcb && (*(int32_t *)(self + 0x50) != ZB4_KIND_ACT || !zb4_is_original(card, self))) return;
    if (!zb4_first_of_type(self, step, index, type)) return;
    amount = *(int32_t *)(out + 8);
    if (amount > 0) {
        *(int32_t *)(out + 8) = amount > red ? amount - red : 0;
        if (*(int32_t *)(out + 0xC) > *(int32_t *)(out + 8)) *(int32_t *)(out + 0xC) = *(int32_t *)(out + 8);
        if (g_zb4_logs++ < 40) elog("%s of card %u (step %d, entry %d) reduced %d -> %d", t == g_zb4_remove ? "action 670: remove" :
                                    "action 671: [CB] of an original [ACT]", FC_ID(card), step, index, amount, *(int32_t *)(out + 8));
    }
    paying = ret && ret == (void *)RVA(ZB4_EXEC_RET);
    if (paying) {
        act = ctx - ZB4_EXEC_CTX;
        if (*(uint8_t **)act != RVA(ZB4_EXEC_VTBL)) paying = 0;
    }
    if (paying && *(int32_t *)(entry + 0x38) == 18) {   /* an alternative-cost option: only if it was chosen (cards paid) */
        uint8_t **lists = *(uint8_t ***)(act + ZB4_EXEC_LISTS);
        int ln = *(int32_t *)(act + ZB4_EXEC_LISTS + 8);
        if (!lists || index >= ln || !lists[index] || *(int32_t *)(lists[index] + 0xC) <= 0) paying = 0;
    }
    if (!paying) return;
    for (i = 0; i < ZB4_MAX; i++)
        if (zb4_card_matches(&t[i], card, turn)) memset(&t[i], 0, sizeof t[i]);
    if (g_zb4_logs++ < 40) elog("%s of card %u paid: the reduction is used up", t == g_zb4_remove ? "action 670: remove" :
                                "action 671: [CB]", FC_ID(card));
}

/* ---- condition 1330 / number 227: cards paid for this cost, with the game's cost weight ------------------------- */
static int32_t zb4_card_weight(uint8_t *ctx, uint8_t *req, uint8_t *card)
{
    int32_t w = 1;
    if (g_zb4_paid_ok && req && card) w = zb4_weight(ctx, req, NULL, card);
    return w < 1 ? 1 : w;
}

/* FightActAbilityCostPayment update (costpay_hook): on the 1 -> 2 transition the act holds one card list per part. */
static void dzbt12_e4_cost_paid(uint8_t *act, int32_t state_before)
{
    static uint8_t req[ZB4_REQ_SIZE];
    Zb4Paid *r = NULL;
    uint8_t **lists, *ab, *ctx;
    void *card;
    int32_t step;
    int i, j, n;
    if (state_before != 1 || !act || !act[0x11C] || *(int32_t *)(act + 0x114) != 2) return;
    ctx = act + 0x218;
    card = LIVE(ctx);
    ab = *(uint8_t **)(act + 0x210);
    step = *(int32_t *)(act + 0xDB0);
    n = *(int32_t *)(act + 0x1B0);
    lists = *(uint8_t ***)(act + 0x1A8);
    if (!card || n < 0) return;
    for (i = 0; i < 4 && !r; i++) if (g_zb4_paid[i].card == card) r = &g_zb4_paid[i];
    if (!r) {
        r = &g_zb4_paid[0];
        for (i = 1; i < 4; i++) if (g_zb4_paid[i].serial < r->serial) r = &g_zb4_paid[i];
    }
    memset(r, 0, sizeof *r);
    r->ability = ab; r->card = card; r->step = step; r->parts = n; r->turn = turn_no(); r->serial = ++g_zb4_serial;
    for (i = 0; i < n && i < 4 && lists; i++) {
        uint8_t *li = lists[i], *entry = NULL;
        void **cards = li ? *(void ***)(li + 0x18) : NULL;
        int c = li ? *(int32_t *)(li + 0xC) : 0, w = 0, k = 0, have_req = 0;
        if (c < 0) c = 0;
        if (ab && *(uint8_t **)ab == g_table_ability_vtbl && step >= 0 && step < *(int32_t *)(ab + 0x124) && i < CE_COUNT(ab, step))
            entry = CE(ab, step, i);
        if (g_zb4_paid_ok && entry) {               /* the part's request as the game builds it, for its weight function */
            memset(req, 0, sizeof req);
            *(uint16_t *)req = OWNER(ctx);
            req[0x293] = 1;
            zb4_pay_kinds(ctx, ab, i, entry, req);
            have_req = 1;
        }
        for (j = 0; j < c && j < 0x48; j++) {
            uint8_t *pc = cards ? (uint8_t *)cards[j] : NULL;
            k++;
            w += have_req ? zb4_card_weight(ctx, req, pc) : 1;
        }
        if (entry && w > k) {                       /* capped at the part's maximum, never below the cards paid */
            int16_t max = *(int16_t *)(entry + 0x6E);
            if (max > 0 && max < 99 && w > (max > k ? max : k)) w = max > k ? max : k;
        }
        r->raw[i] = k;
        r->weighted[i] = w;
        r->total += w;
    }
    if (g_zb4_logs++ < 40) elog("DZ-BT12 E4 cost paid: card %u step %d, part 0 %d card(s) = %d counted, %d counted in all",
                                FC_ID(card), step, r->raw[0], r->weighted[0], r->total);
}

static Zb4Paid *zb4_find(void *ability, void *card)
{
    Zb4Paid *best = NULL;
    int i, pass, turn = turn_no();
    for (pass = 0; pass < 2 && !best; pass++)
        for (i = 0; i < 4; i++) {
            Zb4Paid *r = &g_zb4_paid[i];
            if (!r->serial || r->turn != turn) continue;
            if (pass == 0 ? (ability && r->ability == ability) : (card && r->card == card))
                if (!best || r->serial > best->serial) best = r;
        }
    return best;
}

static uint8_t dzbt12_e4_condition(void *ctx, void *ability, uint16_t kind, uint8_t *subj, int count, uint16_t cmp)
{
    uint8_t r = 0;
    if (kind != ZB4_COND_WEIGHTED) return 0;           /* 1331-1339: false */
    GUARDED("condition 1330", {
        Zb4Paid *p = zb4_find(ability, ctx ? LIVE((uint8_t *)ctx) : NULL);
        int part = subj ? (int)*(uint32_t *)subj : 0, v = 0;
        if (p) v = part <= 0 ? p->total : (part <= 4 ? p->weighted[part - 1] : 0);
        r = (uint8_t)zb4_compare(v, count, cmp);
        if (g_zb4_logs++ < 40) elog("condition 1330: %d counted (subject %d) vs %d (cmp %u) -> %u", v, part, count, cmp, r);
    })
    return r;
}

static int dzbt12_e4_number(void *ctx, int value)
{
    int n = 0;
    if (value != ZB4_NUM_WEIGHTED) return 0;
    GUARDED("number 227", {
        Zb4Paid *p = zb4_find(NULL, ctx ? LIVE((uint8_t *)ctx) : NULL);
        n = p ? p->weighted[0] : 0;
    })
    return n;
}

static void install_dzbt12_e4(void)
{
    /* FightActBind update: entry bytes, its vtable slot, the state switch and state 0's card loop */
    static const uint8_t bind_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x6c, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18};
    static const uint8_t sw_bytes[] = {0x38, 0x99, 0x1c, 0x01, 0x00, 0x00};         /* 0x1400e44fd cmp [rcx+0x11c], bl */
    static const uint8_t st_bytes[] = {0x8b, 0x81, 0x10, 0x01, 0x00, 0x00};         /* 0x1400e4505 [rcx+0x110] */
    static const uint8_t nx_bytes[] = {0x8b, 0x81, 0x14, 0x01, 0x00, 0x00};         /* 0x1400e4511 [rcx+0x114] */
    static const uint8_t ct_bytes[] = {0x8b, 0x91, 0x20, 0x01, 0x00, 0x00};         /* 0x1400e452d [rcx+0x120] */
    static const uint8_t c0_bytes[] = {0x85, 0xd2};                                 /* 0x1400e455f case 0: test edx, edx */
    static const uint8_t n_bytes[] = {0x8b, 0x8f, 0x4c, 0x01, 0x00, 0x00};          /* 0x1400e4596 [rdi+0x14c] */
    static const uint8_t l_bytes[] = {0x48, 0x8b, 0x87, 0x58, 0x01, 0x00, 0x00, 0x48, 0x8b, 0x8c, 0x28, 0xd0, 0x00, 0x00, 0x00};   /* 0x1400e45b0 */
    /* cost setup / payment (as lbt02_e3.c checks them) */
    static const uint8_t exec_bytes[] = {0x4d, 0x8d, 0x87, 0xa8, 0x01, 0x00, 0x00, 0x41, 0x0f, 0xb7, 0x97, 0x94, 0x01, 0x00,
                                         0x00, 0x48, 0x89, 0x44, 0x24, 0x28, 0x41, 0x8b, 0x87, 0x84, 0x0d, 0x00, 0x00, 0x4c,
                                         0x8b, 0x11, 0x89, 0x44, 0x24, 0x20, 0x41, 0xff, 0x92, 0x08, 0x01, 0x00, 0x00};   /* 0x1403226c1 */
    static const uint8_t list_bytes[] = {0x49, 0x63, 0x8f, 0x84, 0x0d, 0x00, 0x00, 0x49, 0x8b, 0x87, 0x48, 0x0d, 0x00, 0x00};   /* 0x1403226f7 */
    static const uint8_t vtbl_bytes[] = {0x48, 0x8d, 0x05, 0xdd, 0x93, 0x4e, 0x00, 0x49, 0x89, 0x06};   /* 0x14032247c */
    static const uint8_t kind_bytes[] = {0x48, 0x8d, 0x41, 0x48, 0x48, 0x85, 0xc0, 0x75, 0x01, 0xc3, 0x8b, 0x40, 0x08, 0xc3};   /* 0x1400afde0 vf5 */
    static const uint8_t orig_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x6c, 0x24, 0x18, 0x48, 0x89, 0x74, 0x24, 0x20, 0x57};   /* 0x140118e30 */
    static const uint8_t c7a_bytes[] = {0x83, 0xf8, 0x03, 0x75};                    /* 0x1402dbde7 cmp eax, 3 (status 0x7A: original ACT) */
    static const uint8_t flag_bytes[] = {0x41, 0xc6, 0x81, 0x93, 0x02, 0x00, 0x00, 0x01};   /* 0x1402dea98 req+0x293 = 1 */
    /* cost payment lists (dzbt10_e3.c's check) and the weight / pay-kind functions */
    static const uint8_t lists_bytes[] = {0x4d, 0x8d, 0xbe, 0xa0, 0x01, 0x00, 0x00, 0x41, 0x8b, 0x4f, 0x10};   /* 0x14031e55e */
    static const uint8_t list1_bytes[] = {0x49, 0x8b, 0x47, 0x08, 0x48, 0x8b, 0x1c, 0x06, 0x48, 0x63, 0x43, 0x0c};   /* 0x14031e5c8 */
    static const uint8_t w_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x6c, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18, 0x57};   /* 0x140317280 */
    static const uint8_t w69_bytes[] = {0x4c, 0x8b, 0x86, 0xd0, 0x00, 0x00, 0x00, 0x49, 0x8d, 0x4f, 0x68, 0x41, 0xb1, 0x01, 0xba, 0x69,
                                        0x00, 0x00, 0x00, 0xe8};                    /* 0x140317478 status 0x69 vs ctx's card */
    static const uint8_t pk_bytes[] = {0x4d, 0x85, 0xc9, 0x0f, 0x84, 0x7f, 0x03, 0x00, 0x00, 0x57, 0x48, 0x83, 0xec, 0x20, 0x41, 0x0f,
                                       0xbf, 0x41, 0x6c, 0x41, 0x8b, 0xf8, 0xff, 0xc8};   /* 0x1402ddfb0 */
    static const uint8_t pk7_bytes[] = {0xc7, 0x44, 0x24, 0x4c, 0x07, 0x00, 0x00, 0x00};   /* 0x1402de262 kind 7 */
    static const uint8_t pkw_bytes[] = {0x48, 0x8b, 0xc8, 0x89, 0x7c, 0x24, 0x48, 0x48, 0x8b, 0x44, 0x24, 0x48, 0x48, 0x89, 0x84, 0xcb,
                                        0xb8, 0x02, 0x00, 0x00};                    /* 0x1402de2d8 req+0x2b8[n] = {part, kind} */
    /* bind costs: the pay table's kinds 9 / 10 / 23 = the payers that build a FightActBind; candidates (dzbt10_e3.c's check) */
    static const uint8_t cand_bytes[] = {0x49, 0x89, 0x8c, 0xd3, 0x40, 0x03, 0x00, 0x00, 0x41, 0xff, 0x83, 0x38, 0x03, 0x00, 0x00};   /* 0x140120699 */
    static const uint8_t cflag_bytes[] = {0x42, 0xc6, 0x84, 0x19, 0x84, 0x05, 0x00, 0x00, 0x01, 0x41, 0xff, 0x83, 0x80, 0x05, 0x00, 0x00};   /* 0x1401206bb */
    static const uint8_t share_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x18, 0x48, 0x89, 0x7c, 0x24, 0x20, 0x48};   /* 0x140115390 */
    static const struct { int32_t kind; uint64_t fn, vload; } payers[] = {
        {9, 0x14031f9a0, 0x14031fadb}, {10, 0x14031fb50, 0x14031fc8b}, {23, 0x140321460, 0x140321599}};
    int ok, i;
    zb4_is_original = (Zb4OriginalFn)RVA(0x140118e30);
    zb4_share_name = (Zb4ShareNameFn)RVA(0x140115390);
    zb4_pay_kinds = (Zb4PayKindsFn)RVA(0x1402ddfb0);
    zb4_weight = (Zb4WeightFn)RVA(0x140317280);

    g_zb4_cost_ok = memcmp(RVA(0x1403226c1), exec_bytes, sizeof exec_bytes) == 0 &&
                    memcmp(RVA(0x1403226f7), list_bytes, sizeof list_bytes) == 0 &&
                    memcmp(RVA(0x14032247c), vtbl_bytes, sizeof vtbl_bytes) == 0 &&
                    memcmp(RVA(0x1400afde0), kind_bytes, sizeof kind_bytes) == 0 &&
                    memcmp(RVA(0x140118e30), orig_bytes, sizeof orig_bytes) == 0 &&
                    memcmp(RVA(0x1402dbde7), c7a_bytes, sizeof c7a_bytes) == 0 &&
                    g_table_ability_vtbl != NULL;
    elog("DZ-BT12 E4 (actions 670/671: next remove / original [ACT] [CB] reduced): %s",
         g_zb4_cost_ok ? "game layout checked" : "unexpected bytes in the game's cost code, DISABLED");

    g_zb4_paid_ok = memcmp(RVA(0x14031e55e), lists_bytes, sizeof lists_bytes) == 0 &&
                    memcmp(RVA(0x14031e5c8), list1_bytes, sizeof list1_bytes) == 0 &&
                    memcmp(RVA(0x140317280), w_bytes, sizeof w_bytes) == 0 &&
                    memcmp(RVA(0x140317478), w69_bytes, sizeof w69_bytes) == 0 &&
                    memcmp(RVA(0x1402ddfb0), pk_bytes, sizeof pk_bytes) == 0 &&
                    memcmp(RVA(0x1402de262), pk7_bytes, sizeof pk7_bytes) == 0 &&
                    memcmp(RVA(0x1402de2d8), pkw_bytes, sizeof pkw_bytes) == 0 &&
                    memcmp(RVA(0x1402dea98), flag_bytes, sizeof flag_bytes) == 0 &&
                    *(uint32_t *)RVA(0x1402de33c + 47 * 4) == 0x2de252u;            /* type 48 -> kind 7 */
    elog("DZ-BT12 E4 (condition 1330 / number 227: cost weights of paid cards): %s",
         g_zb4_paid_ok ? "game layout checked" : "unexpected bytes in the game's cost weight code, plain card counts");

    ok = memcmp(RVA(0x140120699), cand_bytes, sizeof cand_bytes) == 0 &&
         memcmp(RVA(0x1401206bb), cflag_bytes, sizeof cflag_bytes) == 0 &&
         memcmp(RVA(0x140115390), share_bytes, sizeof share_bytes) == 0 &&
         memcmp(RVA(0x1402de2d8), pkw_bytes, sizeof pkw_bytes) == 0;
    for (i = 0; ok && i < 3; i++) {
        uint8_t *slot = RVA(0x14080b540) + (size_t)(payers[i].kind - 1) * 16, *v = RVA(payers[i].vload);
        ok = *(int32_t *)slot == payers[i].kind && *(uint64_t *)(slot + 8) == (uint64_t)(uintptr_t)RVA(payers[i].fn) &&
             v[0] == 0x48 && v[1] == 0x8d && v[2] == 0x05 && v + 7 + *(int32_t *)(v + 3) == RVA(0x1406e3198);
    }
    g_zb4_trim_ok = ok;
    ok = ok && memcmp(RVA(0x1400e44fd), sw_bytes, sizeof sw_bytes) == 0 && memcmp(RVA(0x1400e4505), st_bytes, sizeof st_bytes) == 0 &&
         memcmp(RVA(0x1400e4511), nx_bytes, sizeof nx_bytes) == 0 && memcmp(RVA(0x1400e452d), ct_bytes, sizeof ct_bytes) == 0 &&
         memcmp(RVA(0x1400e455f), c0_bytes, sizeof c0_bytes) == 0 && memcmp(RVA(0x1400e4596), n_bytes, sizeof n_bytes) == 0 &&
         memcmp(RVA(0x1400e45b0), l_bytes, sizeof l_bytes) == 0 &&
         *(uint64_t *)(RVA(0x1406e3198) + 38 * 8) == (uint64_t)(uintptr_t)RVA(0x1400e44e0);
    if (ok) g_zb4_bind_orig = (ActFn)hook("bind act update (DZ-BT12 E4)", RVA(0x1400e44e0), bind_bytes, sizeof bind_bytes,
                                          (void *)zb4_bind_update_hook);
    g_zb4_bind_ok = g_zb4_bind_orig != NULL;
    elog("DZ-BT12 E4 (action 672: no bind of a name from the drop): %s", g_zb4_bind_ok ? "bind act hooked, cost candidates checked" :
         "unexpected bytes in the bind act / bind costs, DISABLED (action 672 does nothing)");
}

/* ---- self test ------------------------------------------------------------------------------------------------- */
static int32_t t_zb4_amount, t_zb4_min;
static int t_zb4_orig_calls, t_zb4_bind_calls;
static uint64_t t_zb4_cost_orig(uint8_t *s, uint16_t p, void *c, int32_t st, int32_t i, uint8_t *out)
{
    (void)s; (void)c; (void)st; (void)i;
    *(uint16_t *)out = p;
    *(int32_t *)(out + 8) = t_zb4_amount; *(int32_t *)(out + 0xC) = t_zb4_min;
    return 21;
}
static void *t_zb4_eff_orig(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *tg, void *ad)
{ (void)x; (void)a; (void)b; (void)c; (void)row; (void)eff; (void)tg; (void)ad; t_zb4_orig_calls++; return (void *)1; }
static uint8_t t_zb4_original(void *card, void *ability) { (void)card; return *(uint64_t *)((uint8_t *)ability + 0x18) == 0; }
static uint8_t t_zb4_share(void *a, void *b, int32_t mode, uint8_t original, uint8_t with84)
{
    (void)mode; (void)original; (void)with84;
    uint32_t x = FC_ID(a) == 90216 ? 18216 : FC_ID(a), y = FC_ID(b) == 90216 ? 18216 : FC_ID(b);   /* 90216 = a "regarded as" twin */
    return x == y;
}
static void t_zb4_pay_kinds(void *ctx, void *ability, int32_t index, void *entry, void *req)
{
    int16_t type = *(int16_t *)((uint8_t *)entry + 0x6C);
    uint8_t *q = (uint8_t *)req;
    int32_t n = *(int32_t *)(q + 0x2b4);
    (void)ctx; (void)ability;
    *(int32_t *)(q + 0x2b8 + n * 8) = index;
    *(int32_t *)(q + 0x2bc + n * 8) = type == 0x30 || type == 7 ? 7 : type == 2 ? 3 : 99;
    *(int32_t *)(q + 0x2b4) = n + 1;
}
static int32_t t_zb4_weight(void *ctx, void *req, void *chosen, void *card)   /* card +0x30 = weight of its status 0x69 */
{
    uint8_t *q = (uint8_t *)req;
    int i;
    (void)ctx; (void)chosen;
    for (i = 0; i < *(int32_t *)(q + 0x2b4); i++)
        if (*(int32_t *)(q + 0x2bc + i * 8) == 7 && *(int32_t *)((uint8_t *)card + 0x30)) return *(int32_t *)((uint8_t *)card + 0x30);
    return 1;
}
static uint64_t t_zb4_bind_act_orig(uint8_t *act) { (void)act; t_zb4_bind_calls++; return 33; }
static int32_t t_zb4_grade(void *card) { (void)card; return 1; }
static uint64_t t_zb4_pay_orig(uint8_t *act) { act[0x11C] = 1; *(int32_t *)(act + 0x114) = 2; return 9; }

static void self_test_dzbt12_e4(void)
{
    static uint8_t g[0x4000], self[0x1000], out[0x600], xact[0xE00], pact[0xE00], bact[0x200], eff[0x90], tl[0x20],
        l0[0x20], l1[0x20], vg[0x100], other[0x100], fredure[0x100], fred2[0x100], twin[0x100], u1[0x100], u2[0x100],
        u3[0x100], fu[0x100], recs[4 * REC_SIZE];
    static void *tdata[4], *xlists[3], *plists[2], *c0[6], *c1[2];
    CostSetupFn cs0 = costsetup_orig; EffFn ef0 = eff_orig; ActFn cp0 = costpay_orig, bo0 = g_zb4_bind_orig;
    Zb4OriginalFn io0 = zb4_is_original; Zb4ShareNameFn sn0 = zb4_share_name; Zb4PayKindsFn pk0 = zb4_pay_kinds;
    Zb4WeightFn w0 = zb4_weight;
    int cok = g_zb4_cost_ok, pok = g_zb4_paid_ok, bok = g_zb4_bind_ok, tok = g_zb4_trim_ok;
    uint8_t *ctx = xact + ZB4_EXEC_CTX, *e0 = CE(self, 0, 0), *e1 = CE(self, 0, 1), *src;
    void *exec = (void *)RVA(ZB4_EXEC_RET);
    uint8_t subj[8] = {0};

    elog("self test: DZ-BT12 E4 (actions 670-672, condition 1330, number 227)");
    CHECK(g_zb4_cost_ok, "DZ-BT12 E4: cost payment layout matches (execute_cost_part call, ExecuteCost vtable, ability kind vf5, "
                         "ability_is_original, original-ACT test)");
    CHECK(g_zb4_paid_ok, "DZ-BT12 E4: cost weight layout matches (payment lists, weight function 0x140317280 + status 0x69, "
                         "cost_pay_kinds type 48 -> kind 7)");
    CHECK(g_zb4_trim_ok && g_zb4_bind_ok && g_zb4_bind_orig && RVA(0x1400e44e0)[0] == 0xFF,
          "DZ-BT12 E4: bind payers 9/10/23 build FightActBind; its update 0x1400e44e0 hooked (state switch + state 0 loop match)");

    costsetup_orig = t_zb4_cost_orig; eff_orig = t_zb4_eff_orig; costpay_orig = t_zb4_pay_orig;
    zb4_is_original = t_zb4_original; zb4_share_name = t_zb4_share; zb4_pay_kinds = t_zb4_pay_kinds; zb4_weight = t_zb4_weight;
    g_zb4_cost_ok = g_zb4_paid_ok = g_zb4_bind_ok = g_zb4_trim_ok = 1;
    g_test_game = g; TURN_NO(g) = 7;
    memset(self, 0, sizeof self); memset(xact, 0, sizeof xact); memset(vg, 0, sizeof vg); memset(other, 0, sizeof other);
    *(uint8_t **)self = g_table_ability_vtbl;
    *(int32_t *)(self + 0x124) = 1; CE_COUNT(self, 0) = 2;
    *(int32_t *)(self + 0x50) = 3;                                   /* an ACT */
    *(uint8_t **)xact = RVA(ZB4_EXEC_VTBL);
    LIVE(ctx) = vg; OWNER(ctx) = 0;
    FC_PLAYER(vg) = 0; FC_VERSION(vg) = 4; *(uint32_t *)(vg + 0x18) = 5206;       /* Orfist Masques on VC */
    FC_PLAYER(other) = 0; FC_VERSION(other) = 2; *(uint32_t *)(other + 0x18) = 4603;
    zb4_fight_reset();
    tdata[0] = vg; *(int32_t *)(tl + 0xC) = 1; *(void ***)(tl + 0x18) = tdata;

    /* action 670: the next remove for that unit's ability's cost */
    memset(eff, 0, sizeof eff);
    *(int16_t *)(eff + 0x68) = 670; *(int32_t *)(eff + 0x6C) = 1;
    t_zb4_orig_calls = 0;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, tl, NULL) == NULL && t_zb4_orig_calls == 0 && g_zb4_remove[0].card == vg &&
          g_zb4_remove[0].ver == 4 && g_zb4_remove[0].amount == 1 && g_zb4_remove[0].turn == 7,
          "action 670 through the effect hook: record {that vanguard, instance 4, -1, this turn}, nothing queued");
    *(uint32_t *)(e0 + 0x6C) = 0x10021; *(uint32_t *)(e0 + 0x40) = 0x54005d;     /* [Remove a card ...] */
    t_zb4_amount = 1; t_zb4_min = 0;
    CHECK(costsetup_hook(self, 0, ctx, 0, 0, out) == 21 && *(int32_t *)(out + 8) == 0 && g_zb4_remove[0].serial,
          "Masques ACT [Remove a card] -> remove 0 (not used up by a payability check)");
    t_zb4_amount = 2; t_zb4_min = 2;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 1 && *(int32_t *)(out + 0xC) == 1, "remove 2 -> 1 (minimum lowered too)");
    t_zb4_min = 0;
    *(int32_t *)(self + 0x50) = 2;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 1, "action 670: an AUTO of that unit is reduced too (any ability)");
    *(int32_t *)(self + 0x50) = 3;
    *(uint32_t *)(e0 + 0x6C) = 0x20001;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "action 670 does not reduce a [CB]");
    *(uint32_t *)(e0 + 0x6C) = 0x20003;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "action 670 does not reduce a discard");
    *(uint32_t *)(e0 + 0x6C) = 0x20021;
    LIVE(ctx) = other;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "another unit's remove cost: not reduced");
    LIVE(ctx) = vg; FC_VERSION(vg) = 5;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "the vanguard left and came back (new instance): not reduced");
    FC_VERSION(vg) = 4;
    *(uint32_t *)(e1 + 0x6C) = 0x10021;
    t_zb4_amount = 1;
    *(int32_t *)(out + 8) = 1;
    dzbt12_e4_cost_setup(self, ctx, 0, 1, e1, out, NULL);
    CHECK(*(int32_t *)(out + 8) == 1, "a second remove entry of the same step is not reduced");
    *(uint32_t *)(e1 + 0x6C) = 0;
    *(uint8_t **)self = (uint8_t *)t_zb4_original;
    t_zb4_amount = 2;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "only table abilities (vtable check)");
    *(uint8_t **)self = g_table_ability_vtbl;
    TURN_NO(g) = 8;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "next turn: the reduction is gone");
    TURN_NO(g) = 7;
    t_zb4_amount = 1;
    *(int32_t *)(out + 8) = 1; *(int32_t *)(out + 0xC) = 0;
    dzbt12_e4_cost_setup(self, ctx, 0, 0, e0, out, exec);
    CHECK(*(int32_t *)(out + 8) == 0 && !g_zb4_remove[0].serial, "paid (execute_cost_part rebuild): remove 1 -> 0, used up");
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 1, "after it was used: remove 1 again");
    eff_hook(NULL, 0, 0, NULL, NULL, eff, tl, NULL);
    *(uint8_t **)xact = NULL;
    *(int32_t *)(out + 8) = 1;
    dzbt12_e4_cost_setup(self, ctx, 0, 0, e0, out, exec);
    CHECK(g_zb4_remove[0].serial != 0, "the return address alone does not use it up (ExecuteCost vtable checked)");
    *(uint8_t **)xact = RVA(ZB4_EXEC_VTBL);
    /* alternative cost [marker, remove (option 0), discard (option 1)]: used up only if the remove option was paid */
    *(int32_t *)(e1 + 0x38) = 18; *(int32_t *)(e1 + 0x3C) = 0; *(uint32_t *)(e1 + 0x6C) = 0x10021;
    *(uint32_t *)(e0 + 0x6C) = 0x10012;
    xlists[0] = l0; xlists[1] = l1; xlists[2] = NULL; *(int32_t *)(l0 + 0xC) = 0; *(int32_t *)(l1 + 0xC) = 0;
    *(uint8_t ***)(xact + ZB4_EXEC_LISTS) = (uint8_t **)xlists; *(int32_t *)(xact + ZB4_EXEC_LISTS + 8) = 3;
    *(int32_t *)(out + 8) = 1;
    dzbt12_e4_cost_setup(self, ctx, 0, 1, e1, out, exec);
    CHECK(*(int32_t *)(out + 8) == 0 && g_zb4_remove[0].serial, "alternative remove option not chosen (no cards paid): not used up");
    *(int32_t *)(l1 + 0xC) = 1; *(int32_t *)(out + 8) = 1;
    dzbt12_e4_cost_setup(self, ctx, 0, 1, e1, out, exec);
    CHECK(!g_zb4_remove[0].serial, "alternative remove option chosen and paid: used up");
    memset(e1, 0, CE_SIZE); *(uint32_t *)(e0 + 0x6C) = 0x10021;

    /* action 671: the next [CB] of that unit's ORIGINAL [ACT] */
    zb4_fight_reset();
    *(int16_t *)(eff + 0x68) = 671; *(int32_t *)(eff + 0x6C) = 1;
    t_zb4_orig_calls = 0;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, tl, NULL) == NULL && t_zb4_orig_calls == 0 && g_zb4_actcb[0].card == vg &&
          g_zb4_actcb[0].amount == 1 && !g_zb4_remove[0].serial, "action 671 through the effect hook: record {that vanguard, -1}");
    *(uint32_t *)(e0 + 0x6C) = 0x10001; *(uint32_t *)(e0 + 0x40) = 0;            /* [CB1] */
    *(uint64_t *)(self + 0x18) = 0;                                              /* printed (not granted) */
    t_zb4_amount = 1;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 0 && g_zb4_actcb[0].serial, "its original [ACT]: [CB1] -> [CB0] (not used up by a check)");
    *(int32_t *)(self + 0x50) = 2;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 1, "an [AUTO] of that unit: [CB1] stays (Belgr's end-of-battle stand keeps it)");
    *(int32_t *)(self + 0x50) = 3; *(uint64_t *)(self + 0x18) = 1;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 1, "a granted [ACT] (not original): [CB1] stays");
    *(uint64_t *)(self + 0x18) = 0;
    *(uint32_t *)(e0 + 0x6C) = 0x10021;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 1, "action 671 does not reduce a remove");
    *(uint32_t *)(e0 + 0x6C) = 0x20001; t_zb4_amount = 2;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 1, "[CB2] -> [CB1]");
    LIVE(ctx) = other;
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "another unit's original [ACT]: not reduced");
    LIVE(ctx) = vg;
    *(int32_t *)(out + 8) = 2;
    dzbt12_e4_cost_setup(self, ctx, 0, 0, e0, out, exec);
    CHECK(*(int32_t *)(out + 8) == 1 && !g_zb4_actcb[0].serial, "paid (execute_cost_part rebuild): [CB2] -> [CB1], used up");
    costsetup_hook(self, 0, ctx, 0, 0, out);
    CHECK(*(int32_t *)(out + 8) == 2, "after it was used: [CB2] again");

    /* layout check failed: the actions go to the game's dispatcher, nothing reduced */
    zb4_fight_reset();
    g_zb4_cost_ok = 0; t_zb4_orig_calls = 0;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, tl, NULL) == (void *)1 && t_zb4_orig_calls == 1 && !g_zb4_actcb[0].serial,
          "layout check failed: action 671 goes to the game's dispatcher, no record");
    g_zb4_cost_ok = 1;
    *(int16_t *)(eff + 0x68) = 673; t_zb4_orig_calls = 0;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, tl, NULL) == (void *)1 && t_zb4_orig_calls == 1, "action 673 (reserved): the game's dispatcher");
    *(int16_t *)(eff + 0x68) = 679; t_zb4_orig_calls = 0;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, tl, NULL) == (void *)1 && t_zb4_orig_calls == 1, "action 679 (reserved): the game's dispatcher");

    /* action 672: no bind of Fredure's name from the drop this turn */
    memset(fredure, 0, sizeof fredure); memset(fred2, 0, sizeof fred2); memset(twin, 0, sizeof twin);
    *(uint32_t *)(fredure + 0x18) = 18216; CARD_ZONE(fredure) = 14;               /* the used one, now in the bind zone */
    *(uint32_t *)(fred2 + 0x18) = 18216; CARD_ZONE(fred2) = ZB4_POS_DROP;         /* a second Fredure in the drop */
    *(uint32_t *)(twin + 0x18) = 90216; CARD_ZONE(twin) = ZB4_POS_DROP;
    CARD_ZONE(other) = ZB4_POS_DROP;
    src = EFFECT_SRC(g); LIVE(src) = fredure;
    *(int16_t *)(eff + 0x68) = 672; *(int32_t *)(eff + 0x6C) = 0; t_zb4_orig_calls = 0;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, tl, NULL) == NULL && t_zb4_orig_calls == 0 && g_zb4_nobind[0].card == fredure &&
          g_zb4_nobind[0].player == 0 && g_zb4_nobind[0].turn == 7, "action 672 through the effect hook: record {player 0, Fredure, turn 7}");
    eff_hook(NULL, 0, 0, NULL, NULL, eff, tl, NULL);
    CHECK(g_zb4_nobind[1].serial == 0, "the same restriction twice: one record");
    CHECK(zb4_bind_blocked(0, fred2) && zb4_bind_blocked(0, twin) && !zb4_bind_blocked(0, other) && !zb4_bind_blocked(1, fred2),
          "player 0 cannot bind a Fredure (or a card regarded as one) from the drop; another name or player 1 can");
    CARD_ZONE(fred2) = 2;
    CHECK(!zb4_bind_blocked(0, fred2), "a Fredure on a circle is not 'from drop'");
    CARD_ZONE(fred2) = ZB4_POS_DROP;
    /* cost candidates: [bind this card] (pay kind 9) */
    memset(out, 0, sizeof out);
    *(uint32_t *)(e0 + 0x6C) = 0x10009; *(uint32_t *)(e0 + 0x40) = 0x230000; t_zb4_amount = 1;
    costsetup_hook(self, 0, ctx, 0, 0, out);                                     /* the stub game builds no pay kinds */
    *(int32_t *)(out + 0x2b4) = 1; *(int32_t *)(out + 0x2b8) = 0; *(int32_t *)(out + 0x2bc) = 9;
    *(void **)(out + 0x340) = fred2; *(void **)(out + 0x348) = other; *(void **)(out + 0x350) = twin;
    *(int32_t *)(out + 0x338) = 3; *(int32_t *)(out + 0x580) = 3; out[0x584] = 1; out[0x585] = 2; out[0x586] = 3;
    dzbt12_e4_cost_setup(self, ctx, 0, 0, e0, out, NULL);
    CHECK(*(int32_t *)(out + 0x338) == 1 && *(void **)(out + 0x340) == other && *(int32_t *)(out + 0x580) == 1 && out[0x584] == 2,
          "bind cost (kind 9): the Fredure and its twin are no candidates, the other card stays (flag byte kept)");
    *(void **)(out + 0x340) = fred2; *(int32_t *)(out + 0x338) = 1; *(int32_t *)(out + 0x580) = 1;
    *(int32_t *)(out + 0x2bc) = 23;
    dzbt12_e4_cost_setup(self, ctx, 0, 0, e0, out, NULL);
    CHECK(*(int32_t *)(out + 0x338) == 0, "bind cost (kind 23): Fredure's own [bind this card] has no candidate (cannot be paid)");
    *(void **)(out + 0x340) = fred2; *(int32_t *)(out + 0x338) = 1;
    *(int32_t *)(out + 0x2bc) = 7;
    dzbt12_e4_cost_setup(self, ctx, 0, 0, e0, out, NULL);
    CHECK(*(int32_t *)(out + 0x338) == 1, "a retire cost (kind 7) keeps the Fredure");
    *(int32_t *)(out + 0x2bc) = 10; *(uint16_t *)out = 1;
    dzbt12_e4_cost_setup(self, ctx, 0, 0, e0, out, NULL);
    CHECK(*(int32_t *)(out + 0x338) == 1, "player 1's bind cost keeps it");
    *(uint16_t *)out = 0;
    /* the bind act: records of cards in a drop */
    memset(bact, 0, sizeof bact); memset(recs, 0, sizeof recs);
    LIVE(recs) = other; LIVE(recs + REC_SIZE) = fred2; LIVE(recs + 2 * REC_SIZE) = twin; LIVE(recs + 3 * REC_SIZE) = vg;
    *(uint32_t *)(recs + 3 * REC_SIZE) = 5206;
    ACT_CARDS(bact) = recs; ACT_COUNT(bact) = 4; ACT_PLAYER(bact) = 0; ACT_FLAGS(bact) = 0x280;
    bact[0x11C] = 1; *(int32_t *)(bact + 0x114) = 0;
    g_zb4_bind_orig = t_zb4_bind_act_orig; t_zb4_bind_calls = 0;
    CHECK(((ActFn)RVA(0x1400e44e0))(bact) == 33 && t_zb4_bind_calls == 1 && ACT_COUNT(bact) == 2 && LIVE(recs) == other &&
          LIVE(recs + REC_SIZE) == vg && *(uint32_t *)(recs + REC_SIZE) == 5206,
          "bind act update (through the detour): the two Fredure-named drop cards are dropped, the rest kept in order");
    ACT_COUNT(bact) = 2; LIVE(recs + REC_SIZE) = fred2; bact[0x11C] = 0; *(int32_t *)(bact + 0x110) = 4;
    zb4_bind_prune(bact);
    CHECK(ACT_COUNT(bact) == 2, "a bind act already past state 0: untouched");
    *(int32_t *)(bact + 0x110) = 0; *(int32_t *)(bact + 0x120) = 0;
    zb4_bind_prune(bact);
    CHECK(ACT_COUNT(bact) == 2, "state 0 on a later frame: untouched");
    *(int32_t *)(bact + 0x120) = -1; ACT_FLAGS(bact) = 0x180;
    zb4_bind_prune(bact);
    CHECK(ACT_COUNT(bact) == 2, "a cost bind act: untouched (its candidates were checked)");
    ACT_FLAGS(bact) = 0x280; ACT_PLAYER(bact) = 1;
    zb4_bind_prune(bact);
    CHECK(ACT_COUNT(bact) == 2, "player 1's bind act: untouched");
    ACT_PLAYER(bact) = 0;
    CHECK(zb4_bind_prune(bact) == 1 && ACT_COUNT(bact) == 1 && LIVE(recs) == other, "first frame of state 0 (counter -1 + 1): dropped");
    LIVE(recs) = fred2; ACT_COUNT(bact) = 1; bact[0x11C] = 1; *(int32_t *)(bact + 0x114) = 0;
    zb4_bind_prune(bact);
    CHECK(ACT_COUNT(bact) == 0, "only a Fredure: nothing left to bind (the game's state 0 goes to state 5)");
    TURN_NO(g) = 8; LIVE(recs) = fred2; ACT_COUNT(bact) = 1;
    zb4_bind_prune(bact);
    CHECK(ACT_COUNT(bact) == 1 && !zb4_bind_blocked(0, fred2), "next turn: Fredure can be bound from the drop again");
    TURN_NO(g) = 7;
    g_zb4_bind_ok = 0;
    CHECK(zb4_bind_prune(bact) == 0 && ACT_COUNT(bact) == 1, "bind detour off: nothing dropped");
    *(int16_t *)(eff + 0x68) = 672; t_zb4_orig_calls = 0;
    zb4_fight_reset();
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, tl, NULL) == (void *)1 && t_zb4_orig_calls == 1 && !g_zb4_nobind[0].serial,
          "bind detour off: action 672 goes to the game's dispatcher, no record");
    g_zb4_bind_ok = 1;
    zb4_fight_reset();
    CHECK(!zb4_bind_blocked(0, fred2), "fight reset clears the restriction");

    /* condition 1330 / number 227: Ogma's [retire up to five] with Fuamnach (weight 2) */
    memset(pact, 0, sizeof pact); memset(u1, 0, sizeof u1); memset(u2, 0, sizeof u2); memset(u3, 0, sizeof u3);
    memset(fu, 0, sizeof fu); memset(l0, 0, sizeof l0); memset(l1, 0, sizeof l1);
    *(uint32_t *)(u1 + 0x18) = 1; *(uint32_t *)(u2 + 0x18) = 2; *(uint32_t *)(u3 + 0x18) = 3; *(uint32_t *)(fu + 0x18) = 18237;
    *(int32_t *)(fu + 0x30) = 2;                                                 /* Fuamnach: status 105, amount 2 */
    memset(e0, 0, CE_SIZE); memset(e1, 0, CE_SIZE);
    *(uint32_t *)(e0 + 0x6C) = 0x50030; *(int32_t *)(e0 + 0x68) = 72;            /* retire up to five, different names */
    *(uint32_t *)(e1 + 0x6C) = 0x10002;                                          /* SB1 */
    LIVE(pact + 0x218) = vg; OWNER(pact + 0x218) = 0; *(void **)(pact + 0x210) = self; *(int32_t *)(pact + 0xDB0) = 0;
    c0[0] = fu; c0[1] = u1; c1[0] = other;
    *(int32_t *)(l0 + 0xC) = 2; *(void ***)(l0 + 0x18) = c0; *(int32_t *)(l1 + 0xC) = 1; *(void ***)(l1 + 0x18) = c1;
    plists[0] = l0; plists[1] = l1;
    *(uint8_t ***)(pact + 0x1A8) = (uint8_t **)plists; *(int32_t *)(pact + 0x1B0) = 2;
    *(int32_t *)(pact + 0x110) = 1;
    dzbt12_e4_cost_paid(pact, 1);
    CHECK(zb4_find(self, vg) == NULL, "no record while state 1 is still asking");
    pact[0x11C] = 1; *(int32_t *)(pact + 0x114) = 2;
    dzbt12_e4_cost_paid(pact, 1);
    CHECK(zb4_find(self, vg) && g_zb4_paid[0].raw[0] == 2 && g_zb4_paid[0].weighted[0] == 3 && g_zb4_paid[0].weighted[1] == 1 &&
          dzbt12_e4_number(ctx, 227) == 3, "Fuamnach + 1 rear-guard retired: 3 counted (number 227 = 3), SB1 = 1");
    *(uint32_t *)subj = 1;
    CHECK(dzbt12_e4_condition(ctx, self, 1330, subj, 3, 1) == 1 && dzbt12_e4_condition(ctx, self, 1330, subj, 4, 1) == 0,
          "condition 1330 part 0: three or more (Ogma draws), not four");
    CHECK(dzbt12_e4_condition(ctx, self, 1330, NULL, 4, 5) == 1, "condition 1330 all parts (no subject block): 3 + 1 = 4");
    CHECK(cond_hook(ctx, self, NULL, NULL, 1330, NULL, subj, 3, 1) == 1 && resolve_hook(ctx, 227, NULL, NULL) == 3,
          "condition 1330 / number 227 through the condition / number hooks");
    CHECK(cond_hook(ctx, self, NULL, NULL, 1331, NULL, subj, 0, 1) == 0 && cond_hook(ctx, self, NULL, NULL, 1339, NULL, NULL, 0, 2) == 0,
          "conditions 1331 / 1339 (reserved): false");
    c0[0] = u2; c0[1] = u1; c0[2] = u3;
    *(int32_t *)(l0 + 0xC) = 3;
    dzbt12_e4_cost_paid(pact, 1);
    CHECK(dzbt12_e4_number(ctx, 227) == 3 && g_zb4_paid[0].weighted[0] == 3, "three plain units: 3 (a second payment replaces the first)");
    c0[0] = u2; c0[1] = u1; c0[2] = u3; c0[3] = other; c0[4] = fu;
    *(int32_t *)(l0 + 0xC) = 5;
    dzbt12_e4_cost_paid(pact, 1);
    CHECK(dzbt12_e4_number(ctx, 227) == 5, "4 units + Fuamnach chosen last (6 of 5): capped at five (Fuamnach as one)");
    c0[0] = fu; c0[1] = u1; c0[2] = u2; c0[3] = u3;
    *(int32_t *)(l0 + 0xC) = 4;
    dzbt12_e4_cost_paid(pact, 1);
    CHECK(dzbt12_e4_number(ctx, 227) == 5 && dzbt12_e4_condition(ctx, self, 1330, subj, 5, 5) == 1, "Fuamnach + 3: five");
    *(int32_t *)(fu + 0x30) = 0;                                                 /* Ogma not on VC / no status: weight 1 */
    dzbt12_e4_cost_paid(pact, 1);
    CHECK(dzbt12_e4_number(ctx, 227) == 4, "Fuamnach without its status: counts one");
    *(int32_t *)(fu + 0x30) = 2;
    g_zb4_paid_ok = 0;
    dzbt12_e4_cost_paid(pact, 1);
    CHECK(dzbt12_e4_number(ctx, 227) == 4, "weight layout check failed: plain card count");
    g_zb4_paid_ok = 1;
    CHECK(dzbt12_e4_condition(ctx, (void *)0x1234, 1330, subj, 4, 5) == 1, "condition 1330: another ability object -> the card's record");
    LIVE(ctx) = other;
    CHECK(dzbt12_e4_number(ctx, 227) == 0 && dzbt12_e4_condition(ctx, NULL, 1330, subj, 1, 1) == 0, "another card: nothing paid");
    LIVE(ctx) = vg;
    TURN_NO(g) = 8;
    CHECK(dzbt12_e4_number(ctx, 227) == 0, "next turn: the record is stale");
    TURN_NO(g) = 7;
    /* through the cost payment hook (its stub game update makes the 1 -> 2 transition; the other modules' records of
       that payment are cleared afterwards) */
    {
        CardGradeFn cg0 = card_grade;
        card_grade = t_zb4_grade;
        memset(g_zb4_paid, 0, sizeof g_zb4_paid);
        pact[0x11C] = 0; *(int32_t *)(pact + 0x110) = 1; *(int32_t *)(pact + 0x114) = 0;
        c0[0] = fu; c0[1] = u1; *(int32_t *)(l0 + 0xC) = 2;
        CHECK(costpay_hook(pact) == 9 && dzbt12_e4_number(ctx, 227) == 3, "cost payment hook: 1 -> 2 transition records Fuamnach + 1 = 3");
        card_grade = cg0;
        memset(g_e5_paid, 0, sizeof g_e5_paid);
    }

    g_zb4_cost_ok = cok; g_zb4_paid_ok = pok; g_zb4_bind_ok = bok; g_zb4_trim_ok = tok;
    costsetup_orig = cs0; eff_orig = ef0; costpay_orig = cp0; g_zb4_bind_orig = bo0;
    zb4_is_original = io0; zb4_share_name = sn0; zb4_pay_kinds = pk0; zb4_weight = w0;
    zb4_fight_reset();
    memset(g_e3_paid, 0, sizeof g_e3_paid);
    g_test_game = NULL;
}
