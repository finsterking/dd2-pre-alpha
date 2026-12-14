/* ---- DZ-BT11 worker E5 (for v10.6.30): the circle a unit left, columns, "total grade equal to" ---------------------
 * #included by vgdd2_engine.c after dzbt10_fixes.c. Numbers of E5: events 580-589, conditions 1140-1149, actions
 * 520-529, statuses 516-517, dynamic 164-169, history 260-269, filters 126-129, zone lows 0xF9-0xFC, select places
 * 36-41, cost places 65-69. USED: events 580 581 582, zone lows 0xF9 0xFA (action 520 went to declare.c in v10.6.43). Everything else is reserved and behaves
 * like the game's default (events 583-589 never match; zone lows 0xFB/0xFC add no qualifier, as the game's own
 * zone-low switch 0x1400b5f50 ignores codes above 0xA4; no condition/action/status/number/place/filter code here).
 *
 * The previous position. A live FightCard keeps its zone at +0x20 and the zone it was in before its last move at
 * +0x22: card_set_zone 0x140119760 writes new -> +0x20 and the old one -> +0x22 (unless the old one was 0 or 0x17 =
 * ePosition_Fighter). record_fill 0x14011a470 copies them into a card record (+0x10 POS, +0x12 PREV_POS). Positions
 * (ePosition): 1 VC, 2 back centre, 3 front left, 4 front right, 5 back left, 6 back right, 7 GC, 8 deck, 9 hand,
 * 10 soul, 11 drop, 14 bind; front row = 1/3/4 (0x140126030), columns {1,2} {3,5} {4,6} (0x140126260).
 * An act's card records are refreshed by 0x14016b570(list, 0) except for a card that LEFT the field (its record then
 * keeps the field snapshot, sub_14011a190): so the retire act's records (FightActRetreat per-card events 0x1403389e0)
 * and the return-to-hand events (0x1400f41b0, which first tests the record is a rear-guard, 0x14011a2a0) still show
 * the RC the card left at +0x10, while the guardian placement's records (gc_placed_events 0x140315fd0, called by
 * FightActPutGuardian 0x140334b10 = intercept, and FightActMoveGuardian 0x1400ebf00 = "move to GC" by an ability)
 * show GC at +0x10 and the circle the card came from at +0x12 (it fires 279/283 for "from hand" on +0x12 == 9, and
 * FightActIntercept state 4 tests +0x12 for "from the back row").
 *
 *   event 580  "this unit is retired from a FRONT ROW RC by the ability of your vanguard" (DZ-BT11/043 Badacohefty):
 *              the game's 301 ("retired from RC by the ability of your vanguard", fired by the retire act through
 *              fire_event_source with the act's record and the source) passed to the event core again as 580 when the
 *              record shows a front-row RC (3/4). Dispatcher: the game's case 301 itself (trigger event word set to
 *              301 for the call, as E1's 482 does: the event high half / grade compare and the trigger filters on the
 *              source are honoured exactly as for 301) AND the event card's position is 3 or 4.
 *   event 581  "your other unit is returned to hand from an RC in the same column as this unit" (DZ-BT11/066
 *              Rinlijk): the game's 124 ("your other rear-guard is returned to hand", subject handler 0x1402d7b10)
 *              passed again as 581 when the record shows an RC. Dispatcher: case 124 itself AND the game's column test
 *              0x140126260(this unit's owner, its position, the event card's owner, the RC it left) - the test the
 *              game's events 159/174 make (dispatcher 0x1402d5486 / 0x1402d5645) on the same records.
 *   event 582  "this unit was put on GC from an RC" = moved from RC to GC, by intercept or by an ability (EX10-14 the
 *              "TS" units): the game's 6 ("put on GC", gc_placed_events) passed again as 582 when its record is on GC
 *              (+0x10 == 7) with an RC at +0x12. Dispatcher: case 6 itself (subject_this_card) AND the same test.
 *   (All three are fired from the event core hook 0x140313200 in markers.c, right after the game's own dispatch of
 *   the base event, to the same player with the same event card and source list; the LKI records the core gives a
 *   card that left the field are still there.)
 *   zone low 0xF9  "in the same column as the RC this card was on before its last move" (EX10-14: "your rear-guard
 *              with X in the same column as this unit" for a unit that has just moved to GC): the query's column
 *              reference (q+0x650 live card, +0x658 instance, +0x65C position: build_card_query 0x1400b9740 fills it
 *              from the ability's card record with 0x14011b9c0) gets position = the live card's +0x22, and q+0x61F =
 *              same column. query_flag_checks 0x14011d5df compares the candidates with q+0x65C (not the live zone;
 *              a reference off VC/RC skips the "index in zone" test), so a unit on GC is referenced by the RC it
 *              left. Not an RC before (called from hand, ...) or the card moved since its record -> match nothing.
 *   zone low 0xFA  "unit cards whose total grade compares with the total grade of the cards bound for this cost"
 *              (DZ-BT11/005 Crowind #1, with number mode 0x22 count 2 + place 4 = D-BT13/011 Alden's "up to two
 *              cards ... call each of them to RC in the same column"). The game's own total-grade select: zone low
 *              0x77 + select_kind_setup 0x140311a50 case 0x22 take X from the card returned to hand (history kind
 *              0x11) and set request +4 = 0x10, +0x288 = 1 (total mode), +0x10 = X; cost_card_choosable_in 0x140166180
 *              then allows a card while sum + its grade <= X (0x14016677c), the "selection acceptable" test
 *              0x140169210 says yes while sum <= X (0x140169342), the AI adds cards in its order through the same
 *              choosable test (0x14013ccd9) and completes an unacceptable choice with 0x1401670e0. Here X = the
 *              grades (card_grade 0x140116e30, read when paid: v10.6.74, CR 11.13) of the cards paid for the last cost payment of this ability (else of
 *              this card) this turn that are now in the bind zone (14): recorded at the payment act's 1 -> 2
 *              transition (costpay_hook, act+0x1A8 lists / +0x1B0 count, the layout E3 checks), so a second payment
 *              in the same turn does not add the first one's cards (the game's zone 0x5D would). The zone low adds the
 *              per-card criterion "grade <= X" (0x1400b1de0, what 0x77 adds); select_kind_setup (new hook, after the
 *              game's code) sets +4 / +0x288 / +0x10 for a 0xFA select in mode 0x22. grade_compare 5 on the select =
 *              "EQUAL to X": two more hooks (cost_card_choosable_in, 0x140169210) make a card choosable only if the sum
 *              becomes X, or a still unchosen candidate with the missing grade exists and there is room for it, and
 *              the selection acceptable only if it is empty ("up to") or sums to exactly X. Any maximal choice (the
 *              AI's greedy one too) then sums to X; another compare keeps the game's "<= X". No record -> match
 *              nothing.
 *   zone low 0xE3  (ours, v10.6.86; 0xFD until v10.6.145, now collab_mk.c's) the same total-grade select with a FIXED X = the select's own grade (+0x20),
 *              compared by its grade_compare (BT15/007 Venus Luquier: "up to five <<Pale Moon>> with the sum of their
 *              grades being 6 or less from your soul, call them to separate RC" = zone 0x800FD, grade 6, compare 2,
 *              number 0x50022, place 0). The game's 0x77 never reads +0x20: its X is the grade of the last history
 *              kind 0x11 card (qualifier case 0x1400b709a; none -> q+0x5FC, nothing can be chosen), so a fixed limit
 *              needs its own code. X <= 0 -> match nothing.
 *
 * Hooks: NEW function-start detours select_kind_setup 0x140311a50 (15 bytes), cost_card_choosable_in 0x140166180
 * (16 bytes), select acceptable 0x140169210 (15 bytes; nobody hooked any of them before). Shared: the event core
 * 0x140313200 (markers.c firecore_hook, one call), the trigger dispatcher 0x1402d5280 (disp_hook), the zone-high
 * resolver 0x1400b8980 (zonehigh_hook), the cost payment act 0x14031eaf0 (costpay_hook). The game code the values
 * rely on is memcmp-checked at install (g_e5_layout_ok; off + logged on a mismatch: the events are not fired, the zone
 * lows match nothing, the hooks pass everything through). Everything runs under GUARDED. */
#define E5_EV_RETIRED_FRONT   580
#define E5_EV_RETURNED_COLUMN 581
#define E5_EV_RC_TO_GC        582
#define E5_EV_LAST            589
#define E5_BASE_RETIRED_BY_VG 301
#define E5_BASE_RETURNED      124
#define E5_BASE_PUT_ON_GC     6
#define E5_ZONE_PREV_COLUMN   0xF9
#define E5_ZONE_BOUND_TOTAL   0xFA
#define E5_ZONE_FIXED_TOTAL   0xE3     /* ours (v10.6.86, 0xFD until v10.6.145): X = the select's grade */
#define E5_POS_GC             7
#define E5_POS_BIND           14
#define E5_MODE_TOTAL         0x22
#define E5_LIVE_PREV(c)       (*(uint16_t *)((uint8_t *)(c) + 0x22))

typedef uint8_t (*E5ColumnFn)(uint16_t player_a, uint16_t pos_a, uint16_t player_b, uint16_t pos_b);  /* 0x140126260 */
typedef void (*E5GradeCritFn)(void *q, int16_t cmp, int32_t value, int32_t a4, uint8_t a5);        /* 0x1400b1de0 */
typedef int32_t (*E5SelSumFn)(uint8_t *sel);                                                        /* 0x140168920 */
typedef uint64_t (*E5KindSetupFn)(void *ctx, uint8_t *ability, uint8_t *entry, void *effects, uint8_t *req);
typedef uint8_t (*E5ChoosableFn)(void *card, uint64_t grade, uint64_t a3, uint64_t zone, uint8_t *req, uint8_t *sel);
typedef uint8_t (*E5AcceptFn)(uint8_t *req, uint8_t *sel, uint64_t flag);

static E5ColumnFn e5_same_column;
static E5GradeCritFn e5_grade_crit;
static E5SelSumFn e5_sel_sum;
static E5KindSetupFn e5_kindsetup_orig;
static E5ChoosableFn e5_choosable_orig;
static E5AcceptFn e5_accept_orig;
static int g_e5_layout_ok, g_e5_logs;

/* the cards paid for a cost payment (for zone low 0xFA); grades = each card's grade when it was paid (v10.6.74) */
typedef struct { void *ability, *card; int32_t turn, n; uint32_t serial; void *cards[16]; int32_t grades[16]; } E5Paid;
static E5Paid g_e5_paid[4];
static uint32_t g_e5_serial;
/* select requests in total-grade mode set up for a 0xFA select (and their copies, v10.6.73) */
#define E5_TOTAL_SLOTS        16
#define E5_REQ_SIZE           0x57B8               /* request copy 0x140120650 = memcpy(dst, src, 0x57B8) */
typedef struct { uint8_t *req; int32_t x, equal; } E5Total;
static E5Total g_e5_total[E5_TOTAL_SLOTS];
static int g_e5_copy_hooked, g_e5_copy_logs;

static void e5_fight_reset(void)               /* v10.6.39: a new fight starts (engine_fight_reset) */
{
    memset(g_e5_paid, 0, sizeof g_e5_paid);
    memset(g_e5_total, 0, sizeof g_e5_total);
    g_e5_copy_logs = 0;                         /* v10.6.73: log the first copies of every fight */
}

static int e5_rc(uint16_t pos) { return pos >= 2 && pos <= 6; }
static int e5_front_rc(uint16_t pos) { return pos == 3 || pos == 4; }

static void e5_log(const char *fmt, int a, int b, int c, int d)
{
    if (g_e5_logs++ < 60) elog(fmt, a, b, c, d);
}

/* ---- events 580-582 ---------------------------------------------------------------------------------------- */

/* From the event core hook (markers.c firecore_hook), after the game's own dispatch of `ev`. */
static void dzbt11_e5_event(uint16_t player, uint16_t ev, uint8_t *card, void *list)
{
    uint16_t nev = 0;
    if (!g_e5_layout_ok || !card || !firecore_orig) return;
    if (ev == E5_BASE_RETIRED_BY_VG && e5_front_rc(POS(card))) nev = E5_EV_RETIRED_FRONT;
    else if (ev == E5_BASE_RETURNED && e5_rc(POS(card))) nev = E5_EV_RETURNED_COLUMN;
    else if (ev == E5_BASE_PUT_ON_GC && POS(card) == E5_POS_GC && e5_rc(PREV_POS(card))) nev = E5_EV_RC_TO_GC;
    if (!nev) return;
    e5_log("DZ-BT11 E5: event %d for card %d (position %d, previous %d)", nev, LIVE(card) ? (int)FC_ID(LIVE(card)) : 0,
           POS(card), PREV_POS(card));
    firecore_orig(player, nev, card, list);
}

/* From disp_hook for events 580-589 (trig = &trigger.card: +0xC event word, +0xE high half, +0x10 grade). */
static uint8_t dzbt11_e5_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    uint8_t r = 0;
    uint16_t base = ev == E5_EV_RETIRED_FRONT ? E5_BASE_RETIRED_BY_VG : ev == E5_EV_RETURNED_COLUMN ? E5_BASE_RETURNED :
                    ev == E5_EV_RC_TO_GC ? E5_BASE_PUT_ON_GC : 0;
    if (!g_e5_layout_ok || !self || !trig || !extra || !base) return 0;
    GUARDED("DZ-BT11 E5 trigger", {
        uint16_t word = *(uint16_t *)(trig + 0xC);
        *(uint16_t *)(trig + 0xC) = base;              /* the game's case reads the trigger's event word */
        __try { r = (uint8_t)(disp_orig(self, trig, base, extra, list) != 0); }
        __finally { *(uint16_t *)(trig + 0xC) = word; }
        if (r && ev == E5_EV_RETIRED_FRONT) r = (uint8_t)e5_front_rc(POS(extra));
        if (r && ev == E5_EV_RETURNED_COLUMN)
            r = (uint8_t)(e5_rc(POS(extra)) && e5_same_column(OWNER(self), POS(self), OWNER(extra), POS(extra)));
        if (r && ev == E5_EV_RC_TO_GC) r = (uint8_t)(POS(extra) == E5_POS_GC && e5_rc(PREV_POS(extra)));
    })
    return r;
}

/* ---- the cards paid for a cost (zone low 0xFA) ------------------------------------------------------------- */

/* From costpay_hook after the game's update (state_before = the state that update ran, e3_cost_state). */
static void dzbt11_e5_cost_paid(uint8_t *act, int32_t state_before)
{
    E5Paid *r = NULL;
    uint8_t **lists;
    void *card;
    int i, j, n;
    if (!g_e5_layout_ok || !g_e3_layout_ok || !act || state_before != 1 || !act[0x11C] || *(int32_t *)(act + 0x114) != 2)
        return;
    card = LIVE(act + 0x218);
    n = *(int32_t *)(act + 0x1B0);
    lists = *(uint8_t ***)(act + 0x1A8);
    if (!card || n < 0) return;
    memset(g_e5_total, 0, sizeof g_e5_total);          /* a new payment: earlier total-grade selects are over */
    for (i = 0; i < 4 && !r; i++) if (g_e5_paid[i].card == card) r = &g_e5_paid[i];
    if (!r) {                                            /* the oldest slot */
        r = &g_e5_paid[0];
        for (i = 1; i < 4; i++) if (g_e5_paid[i].serial < r->serial) r = &g_e5_paid[i];
    }
    memset(r, 0, sizeof *r);
    r->ability = *(void **)(act + 0x210);
    r->card = card;
    r->turn = turn_no();
    r->serial = ++g_e5_serial;
    for (i = 0; i < n && i < 8 && lists; i++) {
        uint8_t *l = lists[i];
        int c = l ? *(int32_t *)(l + 0xC) : 0;
        void **d = l ? *(void ***)(l + 0x18) : NULL;
        for (j = 0; d && j < c && j < 64 && r->n < 16; j++)
            if (d[j]) {
                r->grades[r->n] = card_grade(d[j]);      /* still where it was paid from (the move comes in state 2+) */
                r->cards[r->n++] = d[j];
            }
    }
}

/* Total grade of the cards of the last payment of `ability` (else of `card`) this turn now in the bind zone; -1 if
 * there is no such payment. v10.6.74: each card counts with the grade it had when it was paid (CR 11.13 final
 * information: a card that left the field during the ability is referenced as it was there). Before, the grade was
 * read in the bind zone, so a grade change the unit had on RC was lost (user 2026-11-09: Steam Shooter, Amytis
 * DZ-BT11/026 at grade 2 from her CONT counted as 1 for Crowind). */
static int32_t e5_bound_total(void *ability, void *card)
{
    E5Paid *best = NULL;
    int i, pass, total = 0;
    int32_t turn = turn_no();
    for (pass = 0; pass < 2 && !best; pass++)
        for (i = 0; i < 4; i++) {
            E5Paid *p = &g_e5_paid[i];
            if (!p->serial || p->turn != turn) continue;
            if (pass == 0 ? (ability && p->ability == ability) : (card && p->card == card))
                if (!best || p->serial > best->serial) best = p;
        }
    if (!best) return -1;
    for (i = 0; i < best->n; i++)
        if (CARD_ZONE(best->cards[i]) == E5_POS_BIND) total += best->grades[i];
    return total;
}

/* ---- zone lows 0xF9 / 0xFA (zone-high hook, after the game's zones) --------------------------------------------- */
static void dzbt11_e5_zone_low(uint8_t *ctx, uint8_t *sel, uint8_t *q)
{
    uint16_t low = *(uint16_t *)sel;
    uint8_t *live = ctx ? (uint8_t *)LIVE(ctx) : NULL;
    if (low != E5_ZONE_PREV_COLUMN && low != E5_ZONE_BOUND_TOTAL && low != E5_ZONE_FIXED_TOTAL) return;
    if (!g_e5_layout_ok) { q[0x5FC] = 1; return; }
    if (low == E5_ZONE_FIXED_TOTAL) {
        int32_t x = *(int32_t *)(sel + 0x20);
        if (x <= 0) { q[0x5FC] = 1; return; }
        e5_grade_crit(q, 2, x, 0, 0);                  /* each card: grade <= X, as for 0xFA */
    } else if (low == E5_ZONE_PREV_COLUMN) {
        uint16_t prev = live ? E5_LIVE_PREV(live) : 0;
        if (!live || *(uint32_t *)(ctx + 0xC) != FC_VERSION(live) || !e5_rc(prev)) { q[0x5FC] = 1; return; }
        *(void **)(q + 0x650) = live;
        *(uint32_t *)(q + 0x658) = FC_VERSION(live);
        *(uint16_t *)(q + 0x65C) = prev;               /* the RC it left: the column reference */
        q[0x61F] = 1;                                  /* same column */
    } else {
        uint8_t *g = game();
        int32_t x = e5_bound_total(g ? *(void **)EFFECT_CTX(g) : NULL, live);
        if (x < 0) { q[0x5FC] = 1; return; }
        e5_grade_crit(q, 2, x, 0, 0);                  /* each card: grade <= X (what the game's 0x77 adds) */
    }
}

/* ---- total-grade requests (select_kind_setup, choosable, acceptable) ------------------------------------------- */
static E5Total *e5_total_of(uint8_t *req)
{
    int i;
    if (!req || !req[0x288]) return NULL;
    for (i = 0; i < E5_TOTAL_SLOTS; i++)
        if (g_e5_total[i].req == req) return g_e5_total[i].x == *(int32_t *)(req + 0x10) ? &g_e5_total[i] : NULL;
    return NULL;
}

static void e5_total_forget(uint8_t *req)
{
    int i;
    for (i = 0; i < E5_TOTAL_SLOTS; i++) if (g_e5_total[i].req == req) g_e5_total[i].req = NULL;
}

/* A free slot, else the oldest one (slots are kept oldest first). */
static E5Total *e5_total_slot(void)
{
    int i;
    for (i = 0; i < E5_TOTAL_SLOTS; i++) if (!g_e5_total[i].req) return &g_e5_total[i];
    memmove(g_e5_total, g_e5_total + 1, (E5_TOTAL_SLOTS - 1) * sizeof *g_e5_total);
    return &g_e5_total[E5_TOTAL_SLOTS - 1];
}

static void e5_select_setup(void *ctx, uint8_t *ability, uint8_t *entry, uint8_t *req)
{
    int x;
    uint16_t low;
    E5Total *t;
    if (!req) return;
    e5_total_forget(req);                              /* a new setup of that request */
    if (!g_e5_layout_ok || !entry || *(int16_t *)(entry + 0x6C) != E5_MODE_TOTAL) return;
    low = *(uint16_t *)(entry + 0x40);
    if (low == E5_ZONE_FIXED_TOTAL) {
        x = *(int32_t *)(entry + 0x60);                /* the select's grade */
        if (x <= 0) return;                            /* its query matches nothing */
    } else if (low == E5_ZONE_BOUND_TOTAL) {
        x = e5_bound_total(ability, ctx ? LIVE((uint8_t *)ctx) : NULL);
        if (x < 0) return;                             /* its query matches nothing */
    } else {
        return;
    }
    *(int32_t *)(req + 4) = 0x10;                      /* as the game's case 0x22 */
    req[0x288] = 1;
    *(int32_t *)(req + 0x10) = x;
    t = e5_total_slot();
    t->req = req; t->x = x; t->equal = *(int32_t *)(entry + 0x64) == 5;
    e5_log("zone low %#x: select total grade %d (equal %d), up to %d cards", low, x, t->equal,
           *(int16_t *)(entry + 0x6E));
}

/* v10.6.73: the request copy 0x140120650 (a stub: mov r8d, 0x57B8; jmp memcpy) is REPLACED. The human selection
 * screen never uses the request the select step set up: FighterThinkUser copies it (user_ctrl_open_request
 * 0x14015bc08) and FightCardSelectUI copies that again (card_select_open_request 0x14019fa8a -> UI +0x538), and its
 * clicks and Decide button test that copy. e5_total_of matched by address only, so the human screen fell back to the
 * game's "<= X" (2026-11-08 replay: Crowind bound 3 + 3 and called 4 + 1). Now a copy of a registered request is
 * registered too (same X / equal), and a copy over a registered request drops it. */
static void e5_request_copied(uint8_t *dst, uint8_t *src)
{
    E5Total *s, *t;
    int32_t x, equal;
    if (!dst || dst == src) return;
    e5_total_forget(dst);
    s = e5_total_of(src);
    if (!s) return;
    x = s->x; equal = s->equal;                        /* e5_total_slot may move the slots */
    t = e5_total_slot();
    t->req = dst; t->x = x; t->equal = equal;
    if (g_e5_copy_logs++ < 8)
        elog("zone low 0xFA: total-grade request copied (total %d, equal %d)", t->x, t->equal);
}

static void *e5_reqcopy_hook(void *dst, const void *src)
{
    if (dst != src) memcpy(dst, src, E5_REQ_SIZE);
    if (g_e5_layout_ok) GUARDED("DZ-BT11 E5 request copy", e5_request_copied((uint8_t *)dst, (uint8_t *)src));
    return dst;
}

static uint64_t e5_kindsetup_hook(void *ctx, uint8_t *ability, uint8_t *entry, void *effects, uint8_t *req)
{
    uint64_t r = e5_kindsetup_orig(ctx, ability, entry, effects, req);
    GUARDED("DZ-BT11 E5 select setup", e5_select_setup(ctx, ability, entry, req));
    GUARDED("COLLAB MK select setup", cmk_select_setup(entry, req));   /* COLLAB MK: zone low 0xFD */
    return r;
}

static int e5_in_sel(uint8_t *sel, void *card)
{
    int i, n = *(int32_t *)(sel + 0x3C);
    void **d = *(void ***)(sel + 0x48);
    for (i = 0; d && i < n && i < 64; i++) if (d[i] == card) return 1;
    return 0;
}

/* After the game's yes: a card may join an "equal to X" selection only if the sum becomes X, or a still unchosen
 * candidate with the missing grade exists and the count leaves room for it. */
static uint8_t e5_choosable(void *card, uint64_t grade, uint8_t *req, uint8_t *sel)
{
    E5Total *t = e5_total_of(req);
    int i, n, need, max;
    void **cand;
    if (!t || !t->equal || !sel) return 1;
    need = t->x - e5_sel_sum(sel) - grade_value((int16_t)grade);
    if (need == 0) return 1;
    max = *(int32_t *)(req + 8);
    if (need < 0 || (max >= 0 && *(int32_t *)(sel + 0x3C) + 2 > max)) return 0;
    n = *(int32_t *)(req + 0x338);
    cand = (void **)(req + 0x340);
    for (i = 0; i < n && i < 0x48; i++)
        if (cand[i] && cand[i] != card && !e5_in_sel(sel, cand[i]) && card_grade(cand[i]) == need) return 1;
    return 0;
}

static uint8_t e5_choosable_hook(void *card, uint64_t grade, uint64_t a3, uint64_t zone, uint8_t *req, uint8_t *sel)
{
    uint8_t r = e5_choosable_orig(card, grade, a3, zone, req, sel);
    r = dzbt11_e4_choosable(card, grade, a3, zone, req, sel, r);   /* DZ-BT11 E4: "one per filter" (mode 0x11) as an assignment */
    if (r) GUARDED("DZ-BT11 E5 choosable", r = e5_choosable(card, grade, req, sel));
    return r;
}

static uint8_t e5_accept_hook(uint8_t *req, uint8_t *sel, uint64_t flag)
{
    uint8_t r = e5_accept_orig(req, sel, flag);
    if (r) GUARDED("DZ-BT11 E5 acceptable", {
        E5Total *t = e5_total_of(req);
        if (t && t->equal && sel && !req[0x281] && !req[0x282])     /* the game's total-grade path */
            r = (uint8_t)(*(int32_t *)(sel + 0x3C) == 0 || e5_sel_sum(sel) == t->x);
    })
    return r;
}

static void install_dzbt11_e5(void)
{
    static const uint8_t kind_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10, 0x48, 0x89, 0x7c,
                                         0x24, 0x18};                                                /* 0x140311a50 */
    static const uint8_t choose_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x18, 0x66, 0x44, 0x89, 0x4c, 0x24, 0x20, 0x66, 0x89,
                                           0x54, 0x24, 0x10};                                        /* 0x140166180 */
    static const uint8_t accept_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x10, 0x48, 0x89, 0x4c, 0x24, 0x08, 0x55, 0x56, 0x57,
                                           0x41, 0x54};                                              /* 0x140169210 */
    static const uint8_t retire_bytes[] = {0xba, 0x2d, 0x01, 0x00, 0x00, 0x4c, 0x8b, 0xcf, 0x4c, 0x8b, 0xc3, 0x0f, 0xb7,
                                           0xce, 0xe8};                                              /* 0x140338da1: 301 */
    static const uint8_t hand_bytes[] = {0xba, 0x7c, 0x00, 0x00, 0x00, 0x4c, 0x8b, 0xc6, 0x41, 0x0f, 0xb7, 0xcf, 0xe8};
                                                                                                     /* 0x1400f43ae: 124 */
    static const uint8_t gc_bytes[] = {0xba, 0x06, 0x00, 0x00, 0x00, 0x4c, 0x8b, 0xc3, 0x0f, 0xb7, 0xcf, 0x4c, 0x8b, 0xf0,
                                       0xe8};                                                        /* 0x140316054: 6 */
    static const uint8_t gcprev_bytes[] = {0x66, 0x83, 0x7b, 0x12, 0x09};                            /* 0x140316077 */
    static const uint8_t zone_bytes[] = {0x0f, 0xb7, 0x41, 0x20, 0x66, 0x89, 0x51, 0x20, 0x66, 0x85, 0xc0, 0x74, 0x0a,
                                         0x66, 0x83, 0xf8, 0x17, 0x74, 0x04, 0x66, 0x89, 0x41, 0x22, 0xc3};  /* 0x140119760 */
    static const uint8_t colref_bytes[] = {0x45, 0x38, 0xbd, 0x1f, 0x06, 0x00, 0x00};               /* 0x14011d5df */
    static const uint8_t colpos_bytes[] = {0x41, 0x0f, 0xb7, 0xbd, 0x5c, 0x06, 0x00, 0x00};         /* 0x14011d5fc */
    static const uint8_t ref_bytes[] = {0x44, 0x0f, 0xb7, 0x4a, 0x10, 0x48, 0x8b, 0x82, 0xd0, 0x00, 0x00, 0x00, 0x44, 0x8b,
                                        0x42, 0x0c, 0x48, 0x89, 0x81, 0x50, 0x06, 0x00, 0x00};       /* 0x14011b9c0 */
    static const uint8_t column_bytes[] = {0x48, 0x8b, 0xc4, 0x48, 0x89, 0x58, 0x08, 0x48, 0x89, 0x70, 0x10, 0x57};
                                                                                                     /* 0x140126260 */
    static const uint8_t crit_bytes[] = {0x48, 0x83, 0xec, 0x38, 0x0f, 0xb6, 0x44, 0x24, 0x60, 0x45, 0x8b, 0xd0, 0x88,
                                         0x44, 0x24, 0x28};                                          /* 0x1400b1de0 */
    static const uint8_t sum_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x10, 0x48, 0x89, 0x6c, 0x24, 0x18, 0x56, 0x48, 0x83, 0xec,
                                        0x20, 0x33};                                                 /* 0x140168920 */
    static const uint8_t total_bytes[] = {0xc7, 0x43, 0x04, 0x10, 0x00, 0x00, 0x00, 0xc6, 0x83, 0x88, 0x02, 0x00, 0x00,
                                          0x01};                                                     /* 0x140311d48 */
    static const uint8_t totalx_bytes[] = {0x89, 0x43, 0x10};                                        /* 0x140311d62 */
    static const uint8_t mode_bytes[] = {0x41, 0x0f, 0xbf, 0x40, 0x6c, 0xff, 0xc8};                  /* 0x140311a95 */
    static const uint8_t cmax_bytes[] = {0x41, 0x80, 0xbf, 0x88, 0x02, 0x00, 0x00, 0x00};            /* 0x14016677c */
    static const uint8_t cx_bytes[] = {0x41, 0x39, 0x47, 0x10, 0x0f, 0x8c};                          /* 0x14016679b */
    static const uint8_t cand_bytes[] = {0x49, 0x8d, 0x87, 0x38, 0x03, 0x00, 0x00};                  /* 0x1401661c7 */
    static const uint8_t amax_bytes[] = {0x80, 0xb9, 0x88, 0x02, 0x00, 0x00, 0x00};                  /* 0x140169342 */
    static const uint8_t ax_bytes[] = {0x41, 0x39, 0x46, 0x10, 0x0f, 0x9d, 0xc0};                    /* 0x140169353 */
    static const uint8_t copy_bytes[] = {0x41, 0xb8, 0xb8, 0x57, 0x00, 0x00, 0xe9, 0xb7, 0x21, 0x4e, 0x00, 0xcc, 0xcc,
                                         0xcc, 0xcc, 0xcc};      /* 0x140120650: mov r8d, 0x57B8; jmp memcpy; padding */
    e5_same_column = (E5ColumnFn)RVA(0x140126260);
    e5_grade_crit = (E5GradeCritFn)RVA(0x1400b1de0);
    e5_sel_sum = (E5SelSumFn)RVA(0x140168920);
    g_e5_layout_ok = memcmp(RVA(0x140338da1), retire_bytes, sizeof retire_bytes) == 0 &&
                     memcmp(RVA(0x1400f43ae), hand_bytes, sizeof hand_bytes) == 0 &&
                     memcmp(RVA(0x140316054), gc_bytes, sizeof gc_bytes) == 0 &&
                     memcmp(RVA(0x140316077), gcprev_bytes, sizeof gcprev_bytes) == 0 &&
                     memcmp(RVA(0x140119760), zone_bytes, sizeof zone_bytes) == 0 &&
                     memcmp(RVA(0x14011d5df), colref_bytes, sizeof colref_bytes) == 0 &&
                     memcmp(RVA(0x14011d5fc), colpos_bytes, sizeof colpos_bytes) == 0 &&
                     memcmp(RVA(0x14011b9c0), ref_bytes, sizeof ref_bytes) == 0 &&
                     memcmp(RVA(0x140126260), column_bytes, sizeof column_bytes) == 0 &&
                     memcmp(RVA(0x1400b1de0), crit_bytes, sizeof crit_bytes) == 0 &&
                     memcmp(RVA(0x140168920), sum_bytes, sizeof sum_bytes) == 0 &&
                     memcmp(RVA(0x140311d48), total_bytes, sizeof total_bytes) == 0 &&
                     memcmp(RVA(0x140311d62), totalx_bytes, sizeof totalx_bytes) == 0 &&
                     memcmp(RVA(0x140311a95), mode_bytes, sizeof mode_bytes) == 0 &&
                     memcmp(RVA(0x14016677c), cmax_bytes, sizeof cmax_bytes) == 0 &&
                     memcmp(RVA(0x14016679b), cx_bytes, sizeof cx_bytes) == 0 &&
                     memcmp(RVA(0x1401661c7), cand_bytes, sizeof cand_bytes) == 0 &&
                     memcmp(RVA(0x140169342), amax_bytes, sizeof amax_bytes) == 0 &&
                     memcmp(RVA(0x140169353), ax_bytes, sizeof ax_bytes) == 0;
    if (!g_e5_layout_ok) {
        elog("DZ-BT11 E5 (events 580-582, zone lows 0xF9/0xFA): unexpected bytes in the game's code, DISABLED");
        return;
    }
    e5_kindsetup_orig = (E5KindSetupFn)hook("select kind setup (zone low 0xFA)", RVA(0x140311a50), kind_bytes,
                                            sizeof kind_bytes, (void *)e5_kindsetup_hook);
    e5_choosable_orig = (E5ChoosableFn)hook("card choosable (total grade equal)", RVA(0x140166180), choose_bytes,
                                            sizeof choose_bytes, (void *)e5_choosable_hook);
    e5_accept_orig = (E5AcceptFn)hook("selection acceptable (total grade equal)", RVA(0x140169210), accept_bytes,
                                      sizeof accept_bytes, (void *)e5_accept_hook);
    if (!e5_kindsetup_orig || !e5_choosable_orig || !e5_accept_orig) {
        g_e5_layout_ok = 0;                            /* a missing hook: zone low 0xFA matches nothing */
        elog("DZ-BT11 E5: a total-grade hook is missing, zone lows 0xF9/0xFA and events 580-582 off");
        return;
    }
    /* v10.6.73: request copies keep "equal to X" (the human selection screen tests a copy). Fully replaced: the
     * trampoline (its jmp rel32 moved) is never called. Missing -> only the CPU keeps the exact total. */
    g_e5_copy_hooked = hook("request copy (total grade equal on copies)", RVA(0x140120650), copy_bytes, sizeof copy_bytes,
                            (void *)e5_reqcopy_hook) != NULL;
    if (!g_e5_copy_hooked) elog("DZ-BT11 E5: request copy hook missing, human total-grade selects allow '<= X'");
}

/* ---- self test ------------------------------------------------------------------------------------------------- */
static int t_e5_core_n, t_e5_disp_ev, t_e5_disp_word, t_e5_disp_r = 1, t_e5_crit_n, t_e5_crit_cmp, t_e5_crit_v;
static uint16_t t_e5_core_ev, t_e5_core_player;
static uint8_t *t_e5_core_card;
static void *t_e5_core_list;
static int t_e5_orig_r = 1;
static uint64_t t_e5_core(uint16_t p, uint16_t ev, uint8_t *card, void *list)
{
    t_e5_core_n++; t_e5_core_player = p; t_e5_core_ev = ev; t_e5_core_card = card; t_e5_core_list = list; return 0;
}
static uint8_t t_e5_disp(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    (void)self; (void)extra; (void)list; t_e5_disp_ev = ev; t_e5_disp_word = *(uint16_t *)(trig + 0xC);
    return (uint8_t)t_e5_disp_r;
}
static void t_e5_crit(void *q, int16_t cmp, int32_t value, int32_t a4, uint8_t a5)
{
    (void)q; (void)a4; (void)a5; t_e5_crit_n++; t_e5_crit_cmp = cmp; t_e5_crit_v = value;
}
static int32_t t_e5_grade(void *card) { return *(int32_t *)((uint8_t *)card + 0x30); }     /* fake: grade at +0x30 */
static int32_t t_e5_gvalue(int16_t g) { return g; }
static int32_t t_e5_sum(uint8_t *sel)
{
    int i, s = 0, n = *(int32_t *)(sel + 0x3C);
    void **d = *(void ***)(sel + 0x48);
    for (i = 0; i < n; i++) s += t_e5_grade(d[i]);
    return s;
}
static uint64_t t_e5_kind_orig(void *ctx, uint8_t *ability, uint8_t *entry, void *effects, uint8_t *req)
{
    (void)ctx; (void)ability; (void)entry; (void)effects; (void)req; return 5;
}
static uint8_t t_e5_choose_orig(void *card, uint64_t grade, uint64_t a3, uint64_t zone, uint8_t *req, uint8_t *sel)
{
    (void)card; (void)grade; (void)a3; (void)zone; (void)req; (void)sel; return (uint8_t)t_e5_orig_r;
}
static uint8_t t_e5_accept_orig(uint8_t *req, uint8_t *sel, uint64_t flag)
{
    (void)req; (void)sel; (void)flag; return (uint8_t)t_e5_orig_r;
}
static uint64_t t_e5_zh_orig(uint16_t player, void *ctx, void *a3, uint8_t *sel, uint8_t *q)
{
    (void)player; (void)ctx; (void)a3; (void)sel; (void)q; return 4;
}

static void self_test_dzbt11_e5(void)
{
    static uint8_t g[0x4000], rec[REC_SIZE], self[REC_SIZE], trig[0x40], list[0x20], ctx[REC_SIZE], live[0x100],
        q[0x700], sel[0x30], act[0x1000], l0[0x20], l1[0x20], ability[8], other_ab[8], entry[0x78], req[0x600],
        csel[0x100], cards[6][0x100];
    static void *d0[2], *d1[2], *lists[2], *picked[4];
    FireCoreFn fc0 = firecore_orig; DispFn dp0 = disp_orig; ZoneHighFn zh0 = zonehigh_orig; E5GradeCritFn gc0 = e5_grade_crit;
    CardGradeFn cg0 = card_grade; GradeValueFn gv0 = grade_value; E5SelSumFn ss0 = e5_sel_sum;
    E5KindSetupFn ks0 = e5_kindsetup_orig; E5ChoosableFn ch0 = e5_choosable_orig; E5AcceptFn ac0 = e5_accept_orig;
    int ok0 = g_e5_layout_ok, e3ok0 = g_e3_layout_ok, i;

    CHECK(g_e5_layout_ok && e5_kindsetup_orig && e5_choosable_orig && e5_accept_orig && RVA(0x140311a50)[0] == 0xFF &&
          RVA(0x140166180)[0] == 0xFF && RVA(0x140169210)[0] == 0xFF,
          "E5: game code checked; select_kind_setup, cost_card_choosable_in and the acceptable test hooked");
    /* the game's own column test on the mapped image (pure code for positions 1-6) */
    CHECK(e5_same_column(0, 5, 0, 3) && e5_same_column(0, 6, 0, 4) && e5_same_column(0, 2, 0, 1) && !e5_same_column(0, 5, 0, 4) &&
          !e5_same_column(0, 3, 0, 4) && !e5_same_column(0, 2, 0, 3),
          "E5: the game's column test 0x140126260: {1,2} {3,5} {4,6}");

    firecore_orig = t_e5_core; disp_orig = t_e5_disp; zonehigh_orig = t_e5_zh_orig; e5_grade_crit = t_e5_crit;
    card_grade = t_e5_grade; grade_value = t_e5_gvalue; e5_sel_sum = t_e5_sum;
    e5_kindsetup_orig = t_e5_kind_orig; e5_choosable_orig = t_e5_choose_orig; e5_accept_orig = t_e5_accept_orig;
    memset(g, 0, sizeof g); g_test_game = g; TURN_NO(g) = 3; g_e5_layout_ok = 1; g_e3_layout_ok = 1;

    /* re-fired events */
    memset(rec, 0, sizeof rec); memset(list, 0, sizeof list); LIVE(rec) = live; OWNER(rec) = 0;
#define T_E5_FIRE(ev, pos, prev) (POS(rec) = (pos), PREV_POS(rec) = (prev), t_e5_core_n = 0, t_e5_core_ev = 0, \
                                  dzbt11_e5_event(0, (ev), rec, list), t_e5_core_n)
    CHECK(T_E5_FIRE(301, 3, 0) == 1 && t_e5_core_ev == 580 && t_e5_core_card == rec && t_e5_core_list == list &&
          T_E5_FIRE(301, 4, 0) == 1 && t_e5_core_ev == 580,
          "580 after 301 for a unit that left a front-row RC (3/4), same event card and source list");
    CHECK(T_E5_FIRE(301, 2, 0) == 0 && T_E5_FIRE(301, 5, 0) == 0 && T_E5_FIRE(301, 6, 0) == 0 && T_E5_FIRE(301, 7, 0) == 0 &&
          T_E5_FIRE(301, 1, 0) == 0, "580: not from a back-row RC, GC or VC");
    CHECK(T_E5_FIRE(124, 5, 0) == 1 && t_e5_core_ev == 581 && T_E5_FIRE(124, 2, 0) == 1 && T_E5_FIRE(124, 9, 3) == 0,
          "581 after 124 for a unit that left an RC (the record's position)");
    CHECK(T_E5_FIRE(6, 7, 3) == 1 && t_e5_core_ev == 582 && T_E5_FIRE(6, 7, 6) == 1 && T_E5_FIRE(6, 7, 9) == 0 &&
          T_E5_FIRE(6, 3, 5) == 0, "582 after 6 for a unit put on GC from an RC (not from hand)");
    CHECK(T_E5_FIRE(26, 7, 3) == 0 && T_E5_FIRE(580, 3, 0) == 0 && T_E5_FIRE(582, 7, 3) == 0 && T_E5_FIRE(91, 7, 5) == 0,
          "580-582 only after their base events (no recursion on their own fire)");
    POS(rec) = 3; t_e5_core_n = 0; t_e5_core_ev = 0;
    firecore_hook(0, 301, rec, list);
    CHECK(t_e5_core_n == 2 && t_e5_core_ev == 580, "580 through the event core hook (the game's 301 first)");
    g_e5_layout_ok = 0;
    CHECK(T_E5_FIRE(301, 3, 0) == 0, "events off when the layout check failed");
    g_e5_layout_ok = 1;
#undef T_E5_FIRE

    /* dispatcher */
    memset(self, 0, sizeof self); memset(trig, 0, sizeof trig);
    OWNER(self) = 0; POS(self) = 5; LIVE(self) = live;
    *(uint16_t *)(trig + 0xC) = 580; *(uint16_t *)(trig + 0xE) = 1; *(int32_t *)(trig + 0x10) = 3;
    POS(rec) = 3; t_e5_disp_ev = 0; t_e5_disp_r = 1;
    CHECK(dzbt11_e5_dispatch(self, trig, 580, rec, list) == 1 && t_e5_disp_ev == 301 && t_e5_disp_word == 301 &&
          *(uint16_t *)(trig + 0xC) == 580 && *(uint16_t *)(trig + 0xE) == 1,
          "580: the game's case 301 (event word 301 during the call, restored; grade half kept), front row");
    CHECK(disp_hook(self, trig, 580, rec, list) == 1, "580 through the dispatcher hook");
    POS(rec) = 5;
    CHECK(dzbt11_e5_dispatch(self, trig, 580, rec, list) == 0, "580: a back-row RC does not match");
    POS(rec) = 4; t_e5_disp_r = 0;
    CHECK(dzbt11_e5_dispatch(self, trig, 580, rec, list) == 0, "580: case 301 itself must match (source, grade, filters)");
    t_e5_disp_r = 1; *(uint16_t *)(trig + 0xC) = 581;
    POS(rec) = 3; OWNER(rec) = 0;
    CHECK(dzbt11_e5_dispatch(self, trig, 581, rec, list) == 1 && t_e5_disp_ev == 124 && t_e5_disp_word == 124,
          "581: case 124 + the returned unit left an RC in this unit's column (back left 5 / front left 3)");
    POS(rec) = 4;
    CHECK(dzbt11_e5_dispatch(self, trig, 581, rec, list) == 0, "581: another column does not match");
    POS(rec) = 6; POS(self) = 4;
    CHECK(dzbt11_e5_dispatch(self, trig, 581, rec, list) == 1, "581: front right 4 / back right 6");
    POS(rec) = 9;
    CHECK(dzbt11_e5_dispatch(self, trig, 581, rec, list) == 0, "581: the event card must show the RC it left");
    *(uint16_t *)(trig + 0xC) = 582; POS(rec) = 7; PREV_POS(rec) = 3;
    CHECK(dzbt11_e5_dispatch(self, trig, 582, rec, list) == 1 && t_e5_disp_ev == 6 && t_e5_disp_word == 6,
          "582: case 6 (this unit) + put on GC from an RC");
    PREV_POS(rec) = 9;
    CHECK(dzbt11_e5_dispatch(self, trig, 582, rec, list) == 0, "582: not when called from hand");
    CHECK(dzbt11_e5_dispatch(self, trig, 583, rec, list) == 0 && disp_hook(self, trig, 589, rec, list) == 0,
          "583-589 (reserved) never match");

    /* zone low 0xF9: the column of the RC the ability's card left */
    memset(ctx, 0, sizeof ctx); memset(live, 0, sizeof live); memset(sel, 0, sizeof sel); memset(q, 0, sizeof q);
    LIVE(ctx) = live; *(uint32_t *)(ctx + 0xC) = 8; FC_VERSION(live) = 8; CARD_ZONE(live) = 7; E5_LIVE_PREV(live) = 3;
    *(uint16_t *)sel = 0xF9; *(uint16_t *)(sel + 2) = 3;
    CHECK(zonehigh_hook(0, ctx, NULL, sel, q) == 4 && *(void **)(q + 0x650) == live && *(uint32_t *)(q + 0x658) == 8 &&
          *(uint16_t *)(q + 0x65C) == 3 && q[0x61F] == 1 && q[0x5FC] == 0,
          "zone 0x300F9: RC + same column as the RC this unit left (reference position = its previous one)");
    memset(q, 0, sizeof q); E5_LIVE_PREV(live) = 9;
    CHECK(zonehigh_hook(0, ctx, NULL, sel, q) == 4 && q[0x5FC] == 1 && q[0x61F] == 0, "0xF9: not from an RC -> match nothing");
    memset(q, 0, sizeof q); E5_LIVE_PREV(live) = 5; FC_VERSION(live) = 9;
    CHECK(zonehigh_hook(0, ctx, NULL, sel, q) == 4 && q[0x5FC] == 1, "0xF9: the card moved since its record -> match nothing");
    memset(q, 0, sizeof q); *(uint16_t *)sel = 0xFB; FC_VERSION(live) = 8;
    CHECK(zonehigh_hook(0, ctx, NULL, sel, q) == 4 && q[0x5FC] == 0 && q[0x61F] == 0 && *(void **)(q + 0x650) == NULL,
          "zone low 0xFB (reserved) adds nothing");
    /* zone low 0xFD (ours): fixed X = the select's grade */
    memset(q, 0, sizeof q); *(uint16_t *)sel = E5_ZONE_FIXED_TOTAL; *(uint16_t *)(sel + 2) = 8; *(int32_t *)(sel + 0x20) = 6; t_e5_crit_n = 0;
    CHECK(zonehigh_hook(0, ctx, NULL, sel, q) == 4 && t_e5_crit_n == 1 && t_e5_crit_cmp == 2 && t_e5_crit_v == 6 && q[0x5FC] == 0,
          "zone 0x800FD grade 6: soul + each card's grade <= 6 (no history card needed)");
    memset(q, 0, sizeof q); *(int32_t *)(sel + 0x20) = 0; t_e5_crit_n = 0;
    CHECK(zonehigh_hook(0, ctx, NULL, sel, q) == 4 && t_e5_crit_n == 0 && q[0x5FC] == 1, "0xFD with grade 0 -> match nothing");
    memset(sel, 0, sizeof sel);

    /* the cost payment record and zone low 0xFA */
    memset(act, 0, sizeof act); memset(l0, 0, sizeof l0); memset(l1, 0, sizeof l1); memset(cards, 0, sizeof cards);
    memset(g_e5_paid, 0, sizeof g_e5_paid);
    for (i = 0; i < 6; i++) CARD_ZONE(cards[i]) = 5;
    *(int32_t *)(cards[0] + 0x30) = 1; CARD_ZONE(cards[0]) = 12;                 /* CB: a damage card (grade 1) */
    *(int32_t *)(cards[1] + 0x30) = 1; *(int32_t *)(cards[2] + 0x30) = 2;       /* the two bound rear-guards */
    d0[0] = cards[0]; *(int32_t *)(l0 + 0xC) = 1; *(void ***)(l0 + 0x18) = d0;
    d1[0] = cards[1]; d1[1] = cards[2]; *(int32_t *)(l1 + 0xC) = 2; *(void ***)(l1 + 0x18) = d1;
    lists[0] = l0; lists[1] = l1;
    *(uint8_t ***)(act + 0x1A8) = (uint8_t **)lists; *(int32_t *)(act + 0x1B0) = 2;
    *(void **)(act + 0x210) = ability; LIVE(act + 0x218) = live;
    act[0x11C] = 1; *(int32_t *)(act + 0x114) = 2;
    dzbt11_e5_cost_paid(act, 0);
    CHECK(!g_e5_paid[0].serial && !g_e5_paid[1].serial && !g_e5_paid[2].serial && !g_e5_paid[3].serial,
          "cost paid: nothing recorded outside the 1 -> 2 transition");
    dzbt11_e5_cost_paid(act, 1);
    CHECK(e5_bound_total(ability, live) == 0, "cost paid: recorded; before the bind (cards not in the bind zone) the total is 0");
    CARD_ZONE(cards[1]) = 14; CARD_ZONE(cards[2]) = 14;
    CHECK(e5_bound_total(ability, live) == 3 && e5_bound_total(other_ab, live) == 3 && e5_bound_total(other_ab, NULL) == -1,
          "bound total = grades of this payment's cards now in the bind zone (1 + 2; the CB card is not), by ability or card");
    *(int32_t *)(cards[2] + 0x30) = 1;                                          /* its grade changes after the bind */
    CHECK(e5_bound_total(ability, live) == 3, "v10.6.74: bound total uses each card's grade when paid (2), not its grade in the bind zone (1)");
    *(int32_t *)(cards[2] + 0x30) = 2;
    {   /* Amytis: printed grade 1, grade 2 from her CONT on RC when paid; in the bind zone she is grade 1 again */
        CARD_ZONE(cards[1]) = 5; CARD_ZONE(cards[2]) = 5; *(int32_t *)(cards[1] + 0x30) = 2;
        dzbt11_e5_cost_paid(act, 1);
        CARD_ZONE(cards[1]) = 14; CARD_ZONE(cards[2]) = 14; *(int32_t *)(cards[1] + 0x30) = 1;
        CHECK(e5_bound_total(ability, live) == 4, "v10.6.74: a unit at grade 2 by a CONT when bound counts as 2 (2 + 2 = 4)");
        CARD_ZONE(cards[1]) = 5;
        CHECK(e5_bound_total(ability, live) == 2, "v10.6.74: a paid card that is not in the bind zone still does not count");
        CARD_ZONE(cards[1]) = 14;
        dzbt11_e5_cost_paid(act, 1);                                             /* back to the 1 + 2 record */
        CHECK(e5_bound_total(ability, live) == 3, "v10.6.74: re-recorded 1 + 2");
    }
    TURN_NO(g) = 4;
    CHECK(e5_bound_total(ability, live) == -1, "bound total: only this turn's payments");
    TURN_NO(g) = 3;
    *(void **)EFFECT_CTX(g) = ability;
    memset(q, 0, sizeof q); *(uint16_t *)sel = 0xFA; *(uint16_t *)(sel + 2) = 5; t_e5_crit_n = 0;
    CHECK(zonehigh_hook(0, ctx, NULL, sel, q) == 4 && t_e5_crit_n == 1 && t_e5_crit_cmp == 2 && t_e5_crit_v == 3 && q[0x5FC] == 0,
          "zone 0x500FA: deck + each card's grade <= the bound total (3)");
    memset(q, 0, sizeof q); LIVE(ctx) = NULL; *(void **)EFFECT_CTX(g) = other_ab; t_e5_crit_n = 0;
    CHECK(zonehigh_hook(0, ctx, NULL, sel, q) == 4 && t_e5_crit_n == 0 && q[0x5FC] == 1, "0xFA: no payment found -> match nothing");
    LIVE(ctx) = live;

    /* select_kind_setup: a 0xFA select in mode 0x22 becomes a total-grade request */
    memset(entry, 0, sizeof entry); memset(req, 0, sizeof req);
    *(uint16_t *)(entry + 0x40) = 0xFA; *(uint16_t *)(entry + 0x42) = 5; *(int32_t *)(entry + 0x64) = 5;
    *(int16_t *)(entry + 0x6C) = 0x22; *(int16_t *)(entry + 0x6E) = 2;
    CHECK(e5_kindsetup_hook(ctx, ability, entry, NULL, req) == 5 && *(int32_t *)(req + 4) == 0x10 && req[0x288] == 1 &&
          *(int32_t *)(req + 0x10) == 3 && e5_total_of(req) && e5_total_of(req)->equal,
          "0xFA + mode 0x22: request +4 0x10, +0x288 total mode, +0x10 = 3, grade_compare 5 = equal");
    /* choosable / acceptable: candidates of grade 0 1 2 3 3 ... X = 3, up to two */
    *(int32_t *)(req + 8) = 2;
    *(int32_t *)(cards[0] + 0x30) = 0; *(int32_t *)(cards[1] + 0x30) = 1; *(int32_t *)(cards[2] + 0x30) = 2;
    *(int32_t *)(cards[3] + 0x30) = 3; *(int32_t *)(cards[4] + 0x30) = 1; *(int32_t *)(cards[5] + 0x30) = 1;
    *(int32_t *)(req + 0x338) = 4;
    for (i = 0; i < 4; i++) *(void **)(req + 0x340 + 8 * i) = cards[i];        /* 0 1 2 3 */
    memset(csel, 0, sizeof csel); *(void ***)(csel + 0x48) = picked;
    t_e5_orig_r = 1;
    CHECK(e5_choosable_hook(cards[3], 3, 0, 8, req, csel) == 1 && e5_choosable_hook(cards[1], 1, 0, 8, req, csel) == 1 &&
          e5_choosable_hook(cards[2], 2, 0, 8, req, csel) == 1,
          "equal 3: grade 3 alone, grade 1 (a 2 is left) and grade 2 (a 1 is left) are choosable");
    CHECK(e5_choosable_hook(cards[0], 0, 0, 8, req, csel) == 1, "equal 3: grade 0 is choosable while a grade 3 is left");
    *(int32_t *)(req + 0x338) = 3;                                               /* candidates 0 1 2 only */
    CHECK(e5_choosable_hook(cards[0], 0, 0, 8, req, csel) == 0 && e5_choosable_hook(cards[1], 1, 0, 8, req, csel) == 1,
          "equal 3: grade 0 without a grade 3 candidate is not choosable (no pair can reach 3)");
    *(int32_t *)(req + 0x338) = 4;
    picked[0] = cards[1]; *(int32_t *)(csel + 0x3C) = 1;                          /* chose the 1 */
    CHECK(e5_choosable_hook(cards[2], 2, 0, 8, req, csel) == 1 && e5_choosable_hook(cards[3], 3, 0, 8, req, csel) == 0 &&
          e5_choosable_hook(cards[0], 0, 0, 8, req, csel) == 0,
          "equal 3 after a 1: only the 2 completes it (0 would leave no room, 3 is too much)");
    CHECK(e5_accept_hook(req, csel, 1) == 0, "equal 3: a lone 1 is not acceptable");
    picked[1] = cards[2]; *(int32_t *)(csel + 0x3C) = 2;
    CHECK(e5_accept_hook(req, csel, 1) == 1, "equal 3: 1 + 2 is acceptable");
    *(int32_t *)(csel + 0x3C) = 0;
    CHECK(e5_accept_hook(req, csel, 1) == 1, "equal 3: nothing chosen ('up to') is acceptable");
    t_e5_orig_r = 0;
    CHECK(e5_choosable_hook(cards[3], 3, 0, 8, req, csel) == 0 && e5_accept_hook(req, csel, 1) == 0,
          "the game's own no stays no");
    t_e5_orig_r = 1;
    *(int32_t *)(entry + 0x64) = 2;                                              /* "<= X": the game's rule */
    e5_kindsetup_hook(ctx, ability, entry, NULL, req);
    picked[0] = cards[1]; *(int32_t *)(csel + 0x3C) = 1;
    CHECK(e5_total_of(req) && !e5_total_of(req)->equal && e5_accept_hook(req, csel, 1) == 1 &&
          e5_choosable_hook(cards[0], 0, 0, 8, req, csel) == 1, "grade_compare 2: the game's '<= X' unchanged");
    *(int16_t *)(entry + 0x6C) = 2; *(int32_t *)(entry + 0x64) = 5; req[0x288] = 0;
    e5_kindsetup_hook(ctx, ability, entry, NULL, req);
    CHECK(!e5_total_of(req) && req[0x288] == 0, "0xFA in another number mode: no total-grade request");
    *(int16_t *)(entry + 0x6C) = 0x22; *(uint16_t *)(entry + 0x40) = 0x77; req[0x288] = 1; *(int32_t *)(req + 0x10) = 2;
    e5_kindsetup_hook(ctx, ability, entry, NULL, req);
    CHECK(!e5_total_of(req) && e5_accept_hook(req, csel, 1) == 1 && *(int32_t *)(req + 0x10) == 2,
          "the game's own 0x77 total-grade select (Alden) is left alone");
    *(uint16_t *)(entry + 0x40) = 0xFA; req[0x288] = 0;
    e5_kindsetup_hook(ctx, ability, entry, NULL, req);
    act[0x11C] = 1; *(int32_t *)(act + 0x114) = 2;
    CHECK(e5_total_of(req) != NULL, "total-grade request registered");
    dzbt11_e5_cost_paid(act, 1);
    CHECK(e5_total_of(req) == NULL, "a new cost payment ends the earlier total-grade requests");
    /* 0xFD (ours): the same request with X = the select's grade, no cost payment needed */
    memset(entry, 0, sizeof entry); memset(req, 0, sizeof req); memset(g_e5_paid, 0, sizeof g_e5_paid);
    *(uint16_t *)(entry + 0x40) = E5_ZONE_FIXED_TOTAL; *(uint16_t *)(entry + 0x42) = 8; *(int32_t *)(entry + 0x60) = 6;
    *(int32_t *)(entry + 0x64) = 2; *(int16_t *)(entry + 0x6C) = 0x22; *(int16_t *)(entry + 0x6E) = 5;
    CHECK(e5_kindsetup_hook(ctx, ability, entry, NULL, req) == 5 && *(int32_t *)(req + 4) == 0x10 && req[0x288] == 1 &&
          *(int32_t *)(req + 0x10) == 6 && e5_total_of(req) && !e5_total_of(req)->equal,
          "0xFD grade 6 + mode 0x22: request +4 0x10, +0x288 total mode, +0x10 = 6, '<= 6'");
    memset(req, 0, sizeof req); *(int32_t *)(entry + 0x60) = 0;
    e5_kindsetup_hook(ctx, ability, entry, NULL, req);
    CHECK(!e5_total_of(req) && req[0x288] == 0, "0xFD with grade 0: no total-grade request");

    /* v10.6.73: copies of the request (the human selection screen tests a copy) */
    {
        static uint8_t ra[E5_REQ_SIZE], rb[E5_REQ_SIZE], rc[E5_REQ_SIZE], rz[E5_REQ_SIZE];
        memset(ra, 0, sizeof ra); memset(rb, 0, sizeof rb); memset(rc, 0, sizeof rc); memset(rz, 0, sizeof rz);
        /* ours: the entry is left as the 0xFD test set it; a fixed X = 3 does the same as their bound total of 3 */
        *(uint16_t *)(entry + 0x40) = E5_ZONE_FIXED_TOTAL; *(int32_t *)(entry + 0x60) = 3; *(int16_t *)(entry + 0x6C) = 0x22;
        *(int32_t *)(entry + 0x64) = 5;
        e5_kindsetup_hook(ctx, ability, entry, NULL, ra);
        *(int32_t *)(ra + 8) = 2; *(int32_t *)(ra + 0x338) = 4;
        for (i = 0; i < 4; i++) *(void **)(ra + 0x340 + 8 * i) = cards[i];      /* grades 0 1 2 3, X = 3 */
        *(int32_t *)(cards[4] + 0x30) = 1;
        CHECK(e5_total_of(ra) && e5_total_of(ra)->x == 3 && e5_total_of(rb) == NULL, "copy: the original is registered (X 3)");
        CHECK(e5_reqcopy_hook(rb, ra) == rb && memcmp(ra, rb, sizeof ra) == 0 && e5_total_of(rb) &&
              e5_total_of(rb)->equal && e5_total_of(rb)->x == 3 && e5_total_of(ra),
              "copy: the whole 0x57B8-byte request is copied and the copy keeps 'equal to 3'");
        picked[0] = cards[1]; *(int32_t *)(csel + 0x3C) = 1;                     /* chose a 1 on the copy */
        CHECK(e5_choosable_hook(cards[4], 1, 0, 8, rb, csel) == 0 && e5_choosable_hook(cards[2], 2, 0, 8, rb, csel) == 1,
              "copy: after a 1, another 1 (total 2) is refused, the 2 (total 3) is allowed");
        picked[1] = cards[4]; *(int32_t *)(csel + 0x3C) = 2;
        CHECK(e5_accept_hook(rb, csel, 0) == 0, "copy: Decide with 1 + 1 (total 2 of 3) is refused");
        picked[1] = cards[2];
        CHECK(e5_accept_hook(rb, csel, 0) == 1, "copy: Decide with 1 + 2 is accepted");
        e5_reqcopy_hook(rc, rb);
        CHECK(e5_total_of(rc) && e5_total_of(rc)->equal, "copy of a copy (think -> user ctrl -> select screen) keeps it");
        e5_reqcopy_hook(rb, rz);
        CHECK(e5_total_of(rb) == NULL && e5_total_of(rc) && e5_total_of(ra), "an unregistered request copied over a copy drops it");
        for (i = 0; i < E5_TOTAL_SLOTS + 2; i++) e5_reqcopy_hook(i & 1 ? rb : rc, ra);
        CHECK(e5_total_of(ra) && e5_total_of(rb) && e5_total_of(rc), "repeated copies reuse their slot (no overflow)");
        e5_reqcopy_hook(rz, rz);
        CHECK(e5_total_of(rz) == NULL, "copy onto itself: nothing registered");
        *(int32_t *)(csel + 0x3C) = 0;
    }

    g_test_game = NULL; g_e5_layout_ok = ok0; g_e3_layout_ok = e3ok0;
    memset(g_e5_paid, 0, sizeof g_e5_paid); memset(g_e5_total, 0, sizeof g_e5_total);
    firecore_orig = fc0; disp_orig = dp0; zonehigh_orig = zh0; e5_grade_crit = gc0; card_grade = cg0; grade_value = gv0;
    e5_sel_sum = ss0; e5_kindsetup_orig = ks0; e5_choosable_orig = ch0; e5_accept_orig = ac0;
}
