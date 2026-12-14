/* ---- DZ-BT11 worker E1 (for v10.6.30): bind / deck / hand history -------------------------------------------
 * #included by vgdd2_engine.c after dzbt10_fixes.c. Numbers reserved for this worker: events 540-549, conditions
 * 1100-1109, actions 480-489, statuses 508-509, dynamic 145-146, history types 220-229, filter types 110-113.
 * Used: events 540-542, conditions 1100-1103, history types 220/221. Every other number of the range behaves like
 * the game's default (events 543-549 never match, conditions 1104-1109 are false; actions, statuses, dynamic
 * numbers and filters of the range are not touched at all, so the game's own code handles them as unknown).
 * Cards: DZ-BT11/011 Knight of Severance, Selivant (540), 047 Steam Gunner, Bilalama (542), 024 Rapture Fist,
 * Maskim (220 via condition 1000), 026 Steam Shooter, Amytis + 076 Steam Fighter, Gulkisar (1100 with type 93),
 * 034 Driveout Dragon (1101 / 221), 021 Venatiol, Lugeila (1102 / 1103 with type 50, v10.6.34).
 *
 * TWO NEW HOOKS (function-start detours; nobody else hooks these functions):
 *   0x1400e34e0  FightActBind state 3 = the bind act's per-card events (only caller: FightActBind vf38 case 3,
 *                0x1400e47b7). The game loops the act's cards (+0x14C count, +0x158 records of 0xB98) with the effect
 *                source r14 = EFFECT_SRC (ctx+0x10, 0x1400b1c70): when the source has a live card and is on its VC
 *                (trigger_source_on_vc_check 0x14011a380, 0x1400e358f) it fires 407 / 409 to the card's owner with the
 *                source (fire_event_source 0x140312ed0), 431 if the card came from an RC (0x1401261d0 on record +0x10),
 *                440 if from the order zone; 240 / 320 / 464 for RC cards; 254 (0xfe) to both players with an effect
 *                source (act flag 0x200); then for every card 128 (0x80) and 334 (0x14e) (fire_event 0x140313080),
 *                for rear-guards 382 / 445 / 450 and history type 93 OpponentRearguardBind for the OTHER player
 *                (0x1400c52e0); history type 38 Bind for the owner. The records: refreshed at the start
 *                (0x14016b570), except that a card that left the field keeps its field snapshot (0x14011a190).
 *                The detour runs the game's function, then walks the same records and fires:
 *     540  "this card is bound by the ability of your vanguard" (any zone; Selivant): fired to the card's owner with
 *          the source, exactly where 407/409 are (source live + on its VC), i.e. 431 without the RC test. Dispatcher:
 *          the game's own grade test of case 431 (sub_1402d7670 with event 431: grade compare = event high half,
 *          trigger grade on the source), the trigger filters on the source (trigger_filter_apply 0x1400b2510, e.g.
 *          filter 2 = name part 122 "Liael"), the event card is this card (same live card; the version is not
 *          compared because a card bound from the field keeps its field snapshot), and the source is THIS player's
 *          card ("your vanguard": the game's 431 does not check that).
 *          v10.6.42 (user replay 20261102-220038: Selivant bound from RC by Liael=Draconis paid SB1, then "call this
 *          card" found nothing): the trigger walk (event_core_walk 0x140313200) checks a unit that just left the
 *          field through its FIELD SNAPSHOT, so the AUTO's own record (trigger_check_ability 0x140313a80 local
 *          rbp+0xb50, passed by pointer to the dispatcher) holds the RC instance, and "this card" (query zone 0x23,
 *          0x14011c267: live card == self AND live +0x60 == snapshot +0xC) never matches the card in the bind zone.
 *          For its own "left the field" events (case list at 0x140313b89, e.g. 431) the game bumps that snapshot:
 *          0x140313bbe: if !0x14011a090 (instance current) && !0x14011a060 (same position) && 0x14011a190 (field
 *          snapshot of a card that left) then self +0xC++, same for the event card copy (rbp-0x50). 540 falls in the
 *          default branch (no bump), so on a 540 match the dispatcher now does exactly that (e11_follow_move; after
 *          the bump the instance is current, so a second call does nothing). Cards bound from hand/drop/deck have
 *          refreshed records: unchanged.
 *     541  "your card is bound" (any source, costs included; every bound card): fired to the card's owner (all of
 *          that player's cards, drop included). Dispatcher: the event card is this player's card + the trigger filters
 *          on the event card (a one-card list).
 *     542  "your card is bound during your main phase" (Bilalama): 541 + it is the owner's turn and main phase
 *          ([game+0x33d8] == owner, [game+0x33e0] == 4; fired only then).
 *          Each bound card fires its own events (CR 11.9.3: a trigger met several times stands by that many times).
 *          dzbt11_bind_listener (declared in vgdd2_engine.c, NULL by default) is called for each bound card after
 *          these events: (act, card record, effect source record) - for other workers (E4: cards put into the bind
 *          zone), so the bind act is detoured only once.
 *   0x1400f1990  FightActReturnDeck state 6 = the deck move's per-card events (only caller: vf38 case 6, 0x1400f3aca).
 *                Every effect / cost that puts cards into a deck (actions 39 top, 41 bottom, 105 shuffle in: all
 *                sub_1402ffb40 -> FightActReturnDeck; costs, the first-hand redraw...) passes here once, after the
 *                cards reached the deck. The game copies the act's cards now in a deck (0x1400c8670(act, 8, ..)) and
 *                writes history types 18/19/20 (bottom only) and 97. The detour runs it, then for each act card that is
 *                now in a deck (ePosition_Deck 8) and came from another zone (previous zone not the deck 8 nor the
 *                Look zone 21: cards looked at never left the deck, CR 7.7) writes
 *     220  history "a card was put into a deck (top, bottom or shuffled in)": history_write 0x1400c54c0(player 2 =
 *          both players' turn lists, as the game writes EitherCardPutSoul 71 / EitherRearguardPutDeckBottom 19), with
 *          the act's history flags (0x1400c8730: 1 by an ability, 2 by an effect, 4 for a cost) and the effect source.
 *          Condition 1000 subject 220 subject_value 9 (1 by your card + 8 by an ability) = the game's kind 262
 *          (type 71, flags 9) for the deck: "any player's card was put into deck by your card's ability this turn".
 *          dzbt11_deck_listener (declared in vgdd2_engine.c, NULL by default) is called for each such card.
 *
 * No hook (dispatch lines in existing hooks):
 *   history append (hist_append_hook): when FightActAppendHand (actions 10/11, "put into hand") appends its store
 *   record (kind 0, 0x14032de0a, resolution store hist+0x2540, cleared at every ability activation 0x14014c350)
 *   the game adds kind 0x2b records for cards that came from the damage zone (0x14032de38, previous position 12),
 *   which the game's condition 191 finds ("if you put a card from your damage zone into hand"). Here:
 *     221  store record of this resolution: the cards it put into hand from the soul (now in hand, previous zone
 *          ePosition_Soul 10); same source / flags / ability as the kind-0 record (history_append copies it).
 *   conditions (cond_hook):
 *     1100 "this turn" history like condition 1000 (subject = record type, subject_value = the game's query flags,
 *          the selector's filter pairs on the affected card, count / count_compare), read from your OPPONENT's turn
 *          list instead of yours (flags are then seen from your opponent's side: 1 = by your opponent's card, 2 = by
 *          yours). Subject 93 OpponentRearguardBind = "your rear-guard was bound this turn" (the bind act writes 93
 *          for the other player of the bound rear-guard's owner; the game's kind 349 is the same query on your own
 *          list = "your opponent's rear-guard was bound"). Step condition only (reads the subject block).
 *     1101 "this ability put a card into your hand from your soul" (store records 221 of this resolution with a card
 *          of yours, passing the selector's filter pairs if any), the soul twin of the game's kind 191. No subject
 *          block: usable as cond_kind too.
 *     1102 (v10.6.34) THIS card's LATEST record of history type `subject` in its owner's turn list, found by the live
 *          card only (any instance), matches the query flags `subject_value` (history_record_match 0x140150910).
 *          The game's per-card test (0x1402e2970 for kinds 311 / 139 ...) also compares the instance (record +0xC ==
 *          live +0x60), which changes when the card moves: a unit retired from RC into the drop no longer finds its
 *          own "placed on RC" record. Lugeila DZ-BT11/021 (tester: the EB3 was still asked after a Venatiol call):
 *          type 50 EntryRearguard, flags 0xD = "placed on RC by your vanguard's ability this turn" (kind 311's
 *          query), read while its AUTO resolves in the drop. Only the latest record counts, so being called again
 *          later (e.g. from hand) replaces an earlier vanguard call. 1103 = not (true with no record). Step
 *          conditions only (they read the subject block).
 * Every patched site and the game code the values rely on are byte-checked at install; a mismatch logs one line and
 * leaves that part off (its events never fire / match, its records are not written, its conditions are false). */
#define E11_EV_BOUND_BY_VG      540
#define E11_EV_CARD_BOUND       541
#define E11_EV_CARD_BOUND_MAIN  542
#define E11_EV_LAST             549
#define E11_COND_OPP_HISTORY    1100
#define E11_COND_FROM_SOUL      1101
#define E11_COND_OWN_LAST       1102     /* v10.6.34 */
#define E11_COND_OWN_LAST_NOT   1103
#define E11_COND_LAST           1109
#define E11_HIST_PUT_DECK       220
#define E11_STORE_FROM_SOUL     221
#define E11_BASE_BOUND_FROM_RC  431      /* the game's "this unit is bound from RC by your vanguard's ability" */
#define E11_STORE               0x2540   /* resolution store, relative to hist (game + 0x6B0) */
#define E11_POS_DECK            8
#define E11_POS_HAND            9
#define E11_POS_SOUL            10
#define E11_POS_LOOK            21
#define E11_MAX_CARDS           64
#define E11_HREC_SIZE           0xBD8

typedef uint8_t (*E11GradeFn)(uint16_t ev, void *list, int32_t grade, int32_t hi);
typedef uint8_t (*E11TrigFilterFn)(void *list, uint8_t *filters);
typedef uint32_t (*E11ActFlagsFn)(uint8_t *act);
static ActFn e11_bind_orig, e11_deck_orig;
static E11GradeFn e11_grade;               /* 0x1402d7670(event, source list, trigger grade, event high half) */
static E11TrigFilterFn e11_trig_filter;    /* trigger_filter_apply 0x1400b2510 */
static RecTestFn e11_src_on_vc;            /* trigger_source_on_vc_check 0x14011a380 */
static E11ActFlagsFn e11_act_flags;        /* 0x1400c8730: act flags -> history flags */
static RecPairFn e11_recpair;              /* record_filter_pairs 0x1400b1e20 (through the filter-100 hook) */
static RecTestFn e11_rec_current;          /* 0x14011a090: record +0xC == live +0x60 (v10.6.42) */
static RecTestFn e11_rec_same_pos;         /* 0x14011a060: record +0x10 == the live card's position now */
static RecTestFn e11_rec_left_field;       /* 0x14011a190: field snapshot of a card that left the field */
static int g_e11_bind_ok, g_e11_deck_ok, g_e11_hand_ok, g_e11_cond_ok, g_e11_follow_ok, g_e11_logs;

static void e11_log(const char *what, uint8_t *card, uint8_t *src)
{
    if (g_e11_logs++ < 60)
        elog("DZ-BT11 E1: %s: card %u (player %u, position %u), source %u", what,
             card && LIVE(card) ? FC_ID(LIVE(card)) : 0, card ? OWNER(card) : 0, card ? POS(card) : 0,
             src && LIVE(src) ? FC_ID(LIVE(src)) : 0);
}

/* ---- the bind act (state 3 detour) ----------------------------------------------------------------------- */
static void e11_bound(uint8_t *act)
{
    uint8_t *g = game();
    int i, n;
    if (!g_e11_bind_ok || !g || !act) return;
    n = ACT_COUNT(act);
    if (n > E11_MAX_CARDS) n = E11_MAX_CARDS;
    for (i = 0; i < n; i++) {
        uint8_t *c = ACT_CARDS(act), *src = EFFECT_SRC(g);
        uint16_t owner;
        if (!c) return;
        c += (size_t)i * REC_SIZE;                      /* re-read each time, as the game's loop does */
        owner = OWNER(c);
        if (!LIVE(c) || owner > 1) continue;
        if (LIVE(src) && e11_src_on_vc(src)) {
            e11_log("540 bound by your vanguard's ability", c, src);
            fire_event_src(owner, E11_EV_BOUND_BY_VG, c, src);
        }
        fire_event(owner, E11_EV_CARD_BOUND, c);
        if (TURN_PLAYER(g) == owner && PHASE(g) == 4) {
            e11_log("542 your card bound in your main phase", c, src);
            fire_event(owner, E11_EV_CARD_BOUND_MAIN, c);
        }
        if (dzbt11_bind_listener) dzbt11_bind_listener(act, c, src);
    }
}

static uint64_t e11_bind_hook(uint8_t *act)
{
    int gb_before = gb_bind_begin();                    /* v10.6.76 grantbind.c: bound-by records of given abilities */
    uint64_t r = e11_bind_orig(act);
    GUARDED("granted bind source", gb_bind_end(gb_before));
    GUARDED("DZ-BT11 E1 bind events", e11_bound(act));
    return r;
}

/* ---- the deck move (FightActReturnDeck state 6 detour) ---------------------------------------------------- */
static void e11_put_into_deck(uint8_t *act)
{
    uint32_t flags;
    int i, n;
    if (!g_e11_deck_ok || !game() || !act) return;
    flags = e11_act_flags(act);
    n = ACT_COUNT(act);
    if (n > E11_MAX_CARDS) n = E11_MAX_CARDS;
    for (i = 0; i < n; i++) {
        uint8_t fresh[0xBA0], *c = ACT_CARDS(act);
        void *live;
        if (!c) return;
        c += (size_t)i * REC_SIZE;
        live = LIVE(c);
        if (!live) continue;
        rec_init(fresh, live);                          /* +0x10 its zone now, +0x12 the zone it came from */
        if (POS(fresh) != E11_POS_DECK || PREV_POS(fresh) == E11_POS_DECK || PREV_POS(fresh) == E11_POS_LOOK) continue;
        e11_log("220 put into a deck", fresh, game() ? EFFECT_SRC(game()) : NULL);
        g_hist_synth++;                                 /* v10.6.40: the engine's own record (history room) */
        __try { hist_write(NULL, 2, E11_HIST_PUT_DECK, c, flags); } __finally { g_hist_synth--; }
        if (dzbt11_deck_listener) dzbt11_deck_listener(act, c, fresh);
    }
}

static uint64_t e11_deck_hook(uint8_t *act)
{
    uint64_t r = e11_deck_orig(act);
    GUARDED("DZ-BT11 E1 put into deck", e11_put_into_deck(act));
    return r;
}

/* ---- history append (put into hand from the soul) -------------------------------------------------------- */
static void dzbt11_e1_history(uint8_t *list, uint8_t *rec)
{
    static uint8_t tmp[E11_HREC_SIZE], cards[8 * REC_SIZE];
    uint8_t *g = game(), *c;
    int i, n, k = 0;
    if (!g_e11_hand_ok || !g || !list || !rec || list != g + 0x6B0 + E11_STORE || HREC_TYPE(rec) != 0) return;
    n = HREC_COUNT(rec);
    c = HREC_CARDS(rec);
    for (i = 0; c && i < n && i < E11_MAX_CARDS && k < 8; i++, c += REC_SIZE) {
        uint8_t *f = cards + (size_t)k * REC_SIZE;
        if (!LIVE(c)) continue;
        rec_init(f, LIVE(c));
        if (POS(f) == E11_POS_HAND && PREV_POS(f) == E11_POS_SOUL) k++;
    }
    if (!k) return;
    memcpy(tmp, rec, sizeof tmp);                       /* same source copy, history flags (+0xBC8), ability (+0xBD0) */
    HREC_TYPE(tmp) = E11_STORE_FROM_SOUL;
    *(uint16_t *)(tmp + 2) = 1;
    HREC_COUNT(tmp) = k;
    HREC_CARDS(tmp) = cards;
    e11_log("221 put into hand from soul", cards, HREC_SRC_LIVE(rec) ? rec + 8 : NULL);
    if (hist_no_room(list, tmp)) return;                /* v10.6.40: the trampoline is not checked by the hook */
    hist_append_orig(list, tmp);                        /* copies the record and its cards */
}

/* ---- conditions ---------------------------------------------------------------------------------------- */
static int e11_pairs_pass(uint8_t *card, uint8_t *sel)
{
    uint32_t i, nf = sel ? *(uint32_t *)(sel + 4) : 0;
    if (nf > 3) nf = 3;
    for (i = 0; i < nf; i++)
        if (!e11_recpair(card, *(int16_t *)(sel + 8 + i * 8), *(int32_t *)(sel + 0xC + i * 8))) return 0;
    return 1;
}

static uint8_t e11_opp_history(void *ctx, uint8_t *sel, uint8_t *subj, int count, uint16_t cmp)
{
    uint8_t q[0x58], *g = game();
    uint16_t me = OWNER((uint8_t *)ctx), opp;
    uint32_t nf;
    if (!g || !subj || me > 1) return 0;
    opp = (uint16_t)(me ^ 1);
    memset(q, 0, sizeof q);
    *(uint16_t *)(q + 0x00) = opp;
    *(uint16_t *)(q + 0x02) = (uint16_t)*(uint32_t *)(subj + 0);         /* record type */
    *(uint32_t *)(q + 0x10) = *(uint32_t *)(subj + 4) & 0x1FF;           /* query flags */
    nf = sel ? *(uint32_t *)(sel + 4) : 0;                               /* affected-card filters */
    if (nf > 3) nf = 3;
    *(uint32_t *)(q + 0x3C) = nf;
    if (nf) memcpy(q + 0x40, sel + 8, nf * 8);
    return hist_query(g + 0x6B0, opp, q, count > 0 ? count : 1, cmp ? cmp : 1);
}

static uint8_t e11_from_soul(void *ctx, uint8_t *sel)
{
    uint8_t *g = game(), *store, **recs;
    uint16_t me = OWNER((uint8_t *)ctx);
    int i, j, n;
    if (!g) return 0;
    store = g + 0x6B0 + E11_STORE;
    n = *(int32_t *)(store + 0xC);
    recs = *(uint8_t ***)(store + 0x18);
    if (!recs || n <= 0) return 0;
    if (n > 1024) n = 1024;
    for (i = 0; i < n; i++) {
        uint8_t *r = recs[i], *c;
        int k;
        if (!r || HREC_TYPE(r) != E11_STORE_FROM_SOUL) continue;
        k = HREC_COUNT(r);
        c = HREC_CARDS(r);
        for (j = 0; c && j < k && j < E11_MAX_CARDS; j++, c += REC_SIZE)
            if (OWNER(c) == me && e11_pairs_pass(c, sel)) return 1;
    }
    return 0;
}

/* 1102: this card's latest record of type `subject` (any instance) matches the flags `subject_value`. */
static int g_e11_own_logs;
static uint8_t e11_own_last_record(void *ctx, uint8_t *subj)
{
    uint8_t q[0x58], *g = game(), *card, *list, **recs, *last = NULL;
    uint16_t me = OWNER((uint8_t *)ctx), type;
    int i, j, n, found = 0;
    uint8_t r;
    if (!g || !subj || me > 1) return 0;
    card = (uint8_t *)LIVE((uint8_t *)ctx);
    if (!card) return 0;
    type = (uint16_t)*(uint32_t *)subj;
    list = g + 0x6B0 + 0x10 + 0x28 * me;                 /* the owner's turn list (as 0x140150210) */
    n = *(int32_t *)(list + 0xC);
    recs = *(uint8_t ***)(list + 0x18);
    if (n > 4096) n = 4096;
    for (i = 0; recs && i < n; i++) {
        uint8_t *rec = recs[i], *c;
        int k;
        if (!rec || HREC_TYPE(rec) != type) continue;
        k = HREC_COUNT(rec);
        c = HREC_CARDS(rec);
        for (j = 0; c && j < k && j < E11_MAX_CARDS; j++, c += REC_SIZE)
            if (LIVE(c) == card) { last = rec; found++; break; }
    }
    if (!last) r = 0;
    else {
        memset(q, 0, sizeof q);
        *(uint16_t *)q = me;
        *(uint16_t *)(q + 2) = type;
        *(uint32_t *)(q + 0x10) = *(uint32_t *)(subj + 4) & 0x1FF;
        r = rec_match(last, q) ? 1 : 0;
    }
    if (g_e11_own_logs++ < 40)
        elog("DZ-BT11 E1: condition 1102: card %u type %u flags %#x: %d record(s) of it, latest matches %u", FC_ID(card),
             type, *(uint32_t *)(subj + 4), found, r);
    return r;
}

/* From cond_hook for kinds 1100-1109 (ctx = record of the ability's card). */
static uint8_t dzbt11_e1_condition(void *ctx, uint16_t kind, uint8_t *sel, uint8_t *subj, int count, uint16_t cmp)
{
    uint8_t r = 0;
    if (!ctx || !g_e11_cond_ok) return 0;
    GUARDED("DZ-BT11 E1 condition", {
        if (kind == E11_COND_OPP_HISTORY) r = e11_opp_history(ctx, sel, subj, count, cmp);
        else if (kind == E11_COND_FROM_SOUL) r = g_e11_hand_ok && e11_from_soul(ctx, sel);
        else if ((kind == E11_COND_OWN_LAST || kind == E11_COND_OWN_LAST_NOT) && subj) {
            r = e11_own_last_record(ctx, subj);
            if (kind == E11_COND_OWN_LAST_NOT) r = !r;
        }
    })
    return r;
}

/* ---- trigger dispatcher (events 540-549) ------------------------------------------------------------------ */
/* v10.6.42: the game's own snapshot bump for its "left the field" events (0x140313bbe), see the header.
 * v10.6.70: also used by DZ-LBT02 E2 (events 612-614, lbt02_e2.c), so the log names the event. */
static int g_e11_follow_logs;
static void e11_follow_move(uint8_t *rec, uint16_t ev, const char *what)
{
    if (!g_e11_follow_ok || !rec || !LIVE(rec)) return;
    if (e11_rec_current(rec) || e11_rec_same_pos(rec) || !e11_rec_left_field(rec)) return;
    (*(uint32_t *)(rec + 0xC))++;
    if (g_e11_follow_logs++ < 40)
        elog("engine: event %u %s: card %u left the field (snapshot position %u), instance -> %u (now current: %u)", ev,
             what, FC_ID(LIVE(rec)), POS(rec), *(uint32_t *)(rec + 0xC), e11_rec_current(rec));
}

static uint8_t dzbt11_e1_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    uint8_t r = 0;
    if (!g_e11_bind_ok || !self || !trig) return 0;
    GUARDED("DZ-BT11 E1 trigger", {
        if (ev == E11_EV_BOUND_BY_VG) {
            uint8_t *src = list && *(int32_t *)((uint8_t *)list + 0xC) > 0 ? *(uint8_t **)((uint8_t *)list + 0x18) : NULL;
            r = (uint8_t)(src && LIVE(src) && OWNER(src) == OWNER(self) && extra && LIVE(extra) && LIVE(extra) == LIVE(self) &&
                          e11_grade(E11_BASE_BOUND_FROM_RC, list, *(int32_t *)(trig + 0x10), *(int16_t *)(trig + 0xE)) &&
                          e11_trig_filter(list, trig + 0x14));
            if (r) {                                    /* "this card" = the card in the bind zone (v10.6.42) */
                e11_follow_move(self, ev, "this card");
                e11_follow_move(extra, ev, "event card");
            }
        } else if (ev == E11_EV_CARD_BOUND || ev == E11_EV_CARD_BOUND_MAIN) {
            uint8_t *g = game(), one[0x20];
            r = (uint8_t)(extra && OWNER(extra) == OWNER(self) &&
                          (ev == E11_EV_CARD_BOUND || (g && TURN_PLAYER(g) == OWNER(self) && PHASE(g) == 4)));
            if (r) {
                memset(one, 0, sizeof one);
                *(int32_t *)(one + 0xC) = 1;
                *(uint8_t **)(one + 0x18) = extra;
                r = e11_trig_filter(one, trig + 0x14);
            }
        }
    })
    return r;
}

/* ---- install ---------------------------------------------------------------------------------------------- */
static int e11_call_to(uintptr_t site, uintptr_t target)
{
    uint8_t *p = RVA(site);
    return p[0] == 0xE8 && p + 5 + *(int32_t *)(p + 1) == RVA(target);
}

static void install_dzbt11_e1(void)
{
    static const uint8_t bind_bytes[] = {0x40, 0x57, 0x41, 0x55, 0x41, 0x56, 0x48, 0x83, 0xEC, 0x50, 0x48, 0x8B, 0xF9,
                                         0x33, 0xD2};                                   /* push rdi r13 r14; sub rsp,50h; mov rdi,rcx; xor edx,edx */
    static const uint8_t deck_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x20, 0x55, 0x56, 0x57, 0x41, 0x54, 0x41, 0x55, 0x41,
                                         0x56, 0x41, 0x57};                             /* mov [rsp+20h],rbx; push rbp rsi rdi r12-r15 */
    /* the bind act's loop: source = ctx + 0x10, cards +0x14C / +0x158, the 407 fire under "source live + on VC", 128 */
    static const uint8_t b_src[] = {0x49, 0x8D, 0x88, 0x80, 0x0D, 0x00, 0x00};                       /* 0x1400e351c lea rcx,[r8+0xd80] */
    static const uint8_t b_count[] = {0x8B, 0x87, 0x4C, 0x01, 0x00, 0x00};                           /* 0x1400e3530 */
    static const uint8_t b_rec[] = {0x48, 0x69, 0xD8, 0x98, 0x0B, 0x00, 0x00, 0x48, 0x03, 0x9F, 0x58, 0x01, 0x00, 0x00}; /* 0x1400e3563 */
    static const uint8_t b_live[] = {0x49, 0x83, 0xBE, 0xD0, 0x00, 0x00, 0x00, 0x00};                /* 0x1400e357a */
    static const uint8_t b_407[] = {0x0F, 0xB7, 0x4B, 0x04, 0xBA, 0x97, 0x01, 0x00, 0x00, 0x4D, 0x8B, 0xCE, 0x4C, 0x8B, 0xC3}; /* 0x1400e3598 */
    static const uint8_t b_128[] = {0x0F, 0xB7, 0x4B, 0x04, 0xBA, 0x80, 0x00, 0x00, 0x00, 0x4C, 0x8B, 0xC3}; /* 0x1400e378f */
    /* FightActReturnDeck state 6: the cards now in a deck (zone 8) are copied from the act list +0x140 */
    static const uint8_t d_copy[] = {0xBA, 0x08, 0x00, 0x00, 0x00, 0x4C, 0x8D, 0x4D, 0xD8, 0x4D, 0x8D, 0x87, 0x40, 0x01,
                                     0x00, 0x00, 0x49, 0x8B, 0xCF};                     /* 0x1400f1a57 */
    static const uint8_t d_flags[] = {0x44, 0x8B, 0x81, 0x98, 0x01, 0x00, 0x00, 0x41, 0x8B, 0xC8, 0xC1, 0xE9, 0x07}; /* 0x1400c8730 */
    static const uint8_t d_both[] = {0x66, 0x83, 0xFA, 0x02, 0x75, 0x38};                          /* 0x14014f38c player 2 = both lists */
    /* AppendHand state 3: store record kind 0, then the damage-zone kind 0x2b on the previous position +0x12 */
    static const uint8_t h_kind0[] = {0x33, 0xD2, 0x44, 0x8B, 0xC0, 0x48, 0x8B, 0xCB, 0x8B, 0xE8};  /* 0x14032de00 */
    static const uint8_t h_dmg[] = {0x66, 0x41, 0x83, 0x78, 0x12, 0x0C, 0x75, 0x10, 0xBA, 0x2B, 0x00, 0x00, 0x00}; /* 0x14032de38 */
    static const uint8_t h_store[] = {0x48, 0x8D, 0x8D, 0x40, 0x25, 0x00, 0x00};                  /* 0x1400c753c */
    static const uint8_t h_query[] = {0x8B, 0xB9, 0xCC, 0x17, 0x00, 0x00};                          /* 0x14014c264 (kind 191's store) */
    /* kind 349's query (type 0x5d) and the history query's list = hist + 0x10 + 0x28 * player */
    static const uint8_t c_349[] = {0xB8, 0x5D, 0x00, 0x00, 0x00, 0x66, 0x89, 0x85, 0xC2, 0x36, 0x00, 0x00}; /* 0x1402e710c */
    static const uint8_t c_list[] = {0x48, 0x0F, 0xBF, 0xC2, 0x48, 0x8D, 0x14, 0x80, 0x4C, 0x8D, 0x3C, 0xD1}; /* 0x14014f5d6 */
    static const uint8_t c_list2[] = {0x49, 0x8D, 0x4F, 0x10};                                      /* 0x14014f699 */
    static const uint8_t g_grade[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24,
                                      0x18, 0x57, 0x41, 0x56, 0x41, 0x57};              /* 0x1402d7670 */
    /* v10.6.42: the game's snapshot bump (trigger_check_ability 0x140313bbe) and how the self / event-card copies
     * reach the dispatcher (0x140313e39 -> FightTableAbility vf 0xE0 = trigger_loop 0x1400b0569 -> 0x1402d5280) */
    static const uint8_t f_self[] = {0x48, 0x8D, 0x8D, 0x50, 0x0B, 0x00, 0x00};                    /* lea rcx,[rbp+0xb50] */
    static const uint8_t f_inc[] = {0xFF, 0x85, 0x5C, 0x0B, 0x00, 0x00};                           /* inc dword [rbp+0xb5c] */
    static const uint8_t f_args[] = {0x4C, 0x8D, 0x4D, 0xB0, 0x4C, 0x8D, 0x85, 0x50, 0x0B, 0x00, 0x00}; /* r9 = event copy, r8 = self */
    static const uint8_t f_vcall[] = {0xFF, 0x90, 0xE0, 0x00, 0x00, 0x00};                         /* 0x140313e4b call [rax+0xe0] */
    static const uint8_t f_loop[] = {0x4D, 0x8B, 0xCC, 0x4C, 0x89, 0x7C, 0x24, 0x20, 0x45, 0x0F, 0xB7, 0xC6, 0x49, 0x8B,
                                     0xCD};                                             /* 0x1400b0569 r9 = r12, rcx = r13 */
    static const uint8_t f_cur[] = {0x48, 0x8B, 0x81, 0xD0, 0x00, 0x00, 0x00, 0x48, 0x85, 0xC0, 0x75, 0x01, 0xC3, 0x8B,
                                    0x40, 0x60, 0x39, 0x41, 0x0C, 0x0F, 0x94, 0xC0, 0xC3};  /* 0x14011a090 */
    int ok;
    e11_grade = (E11GradeFn)RVA(0x1402d7670);
    e11_trig_filter = (E11TrigFilterFn)RVA(0x1400b2510);
    e11_src_on_vc = (RecTestFn)RVA(0x14011a380);
    e11_act_flags = (E11ActFlagsFn)RVA(0x1400c8730);
    e11_recpair = (RecPairFn)RVA(0x1400b1e20);

    ok = memcmp(RVA(0x1400e351c), b_src, sizeof b_src) == 0 && e11_call_to(0x1400e3523, 0x1400b1c70) &&
         memcmp(RVA(0x1400e3530), b_count, sizeof b_count) == 0 && memcmp(RVA(0x1400e3563), b_rec, sizeof b_rec) == 0 &&
         memcmp(RVA(0x1400e357a), b_live, sizeof b_live) == 0 && e11_call_to(0x1400e358f, 0x14011a380) &&
         memcmp(RVA(0x1400e3598), b_407, sizeof b_407) == 0 && e11_call_to(0x1400e35a7, 0x140312ed0) &&
         memcmp(RVA(0x1400e378f), b_128, sizeof b_128) == 0 && e11_call_to(0x1400e379b, 0x140313080) &&
         e11_call_to(0x1400e47b7, 0x1400e34e0) &&
         memcmp(RVA(0x1402d7670), g_grade, sizeof g_grade) == 0 && e11_call_to(0x1402d7950, 0x1402d7670);
    if (ok) e11_bind_orig = (ActFn)hook("bind act events (DZ-BT11 E1)", RVA(0x1400e34e0), bind_bytes, sizeof bind_bytes,
                                        (void *)e11_bind_hook);
    g_e11_bind_ok = e11_bind_orig != NULL;
    if (!g_e11_bind_ok) elog("DZ-BT11 E1: unexpected bytes in the bind act, events 540-542 disabled");

    e11_rec_current = (RecTestFn)RVA(0x14011a090);
    e11_rec_same_pos = (RecTestFn)RVA(0x14011a060);
    e11_rec_left_field = (RecTestFn)RVA(0x14011a190);
    g_e11_follow_ok = g_e11_bind_ok &&
        memcmp(RVA(0x140313bbe), f_self, sizeof f_self) == 0 && e11_call_to(0x140313bc5, 0x14011a090) &&
        memcmp(RVA(0x140313bce), f_self, sizeof f_self) == 0 && e11_call_to(0x140313bd5, 0x14011a060) &&
        memcmp(RVA(0x140313bde), f_self, sizeof f_self) == 0 && e11_call_to(0x140313be5, 0x14011a190) &&
        memcmp(RVA(0x140313bee), f_inc, sizeof f_inc) == 0 && memcmp(RVA(0x140313e39), f_args, sizeof f_args) == 0 &&
        memcmp(RVA(0x140313e4b), f_vcall, sizeof f_vcall) == 0 && memcmp(RVA(0x1400b0569), f_loop, sizeof f_loop) == 0 &&
        e11_call_to(0x1400b0578, 0x1402d5280) && memcmp(RVA(0x14011a090), f_cur, sizeof f_cur) == 0;
    if (g_e11_bind_ok && !g_e11_follow_ok)
        elog("DZ-BT11 E1: unexpected bytes in the trigger check, 540 'this card' after leaving the field disabled");

    ok = memcmp(RVA(0x1400f1a57), d_copy, sizeof d_copy) == 0 && e11_call_to(0x1400f1a6a, 0x1400c8670) &&
         e11_call_to(0x1400f3aca, 0x1400f1990) && memcmp(RVA(0x1400c8730), d_flags, sizeof d_flags) == 0 &&
         e11_call_to(0x1400c5576, 0x1400c52e0) && e11_call_to(0x1400c8543, 0x14014f380) &&
         memcmp(RVA(0x14014f38c), d_both, sizeof d_both) == 0;
    if (ok) e11_deck_orig = (ActFn)hook("deck move events (DZ-BT11 E1)", RVA(0x1400f1990), deck_bytes, sizeof deck_bytes,
                                        (void *)e11_deck_hook);
    g_e11_deck_ok = e11_deck_orig != NULL;
    if (!g_e11_deck_ok) elog("DZ-BT11 E1: unexpected bytes in the deck move, history 220 disabled");

    g_e11_hand_ok = memcmp(RVA(0x14032de00), h_kind0, sizeof h_kind0) == 0 && e11_call_to(0x14032de0a, 0x1400c7810) &&
                    e11_call_to(0x14032de18, 0x14016b570) && memcmp(RVA(0x14032de38), h_dmg, sizeof h_dmg) == 0 &&
                    e11_call_to(0x1400c78bd, 0x1400c7480) && memcmp(RVA(0x1400c753c), h_store, sizeof h_store) == 0 &&
                    e11_call_to(0x1400c7548, 0x140150670) && memcmp(RVA(0x14014c264), h_query, sizeof h_query) == 0;
    if (!g_e11_hand_ok) elog("DZ-BT11 E1: unexpected bytes in the put-into-hand act, record 221 / condition 1101 disabled");

    g_e11_cond_ok = memcmp(RVA(0x1402e710c), c_349, sizeof c_349) == 0 && e11_call_to(0x1402e714d, 0x14014f5b0) &&
                    memcmp(RVA(0x14014f5d6), c_list, sizeof c_list) == 0 && memcmp(RVA(0x14014f699), c_list2, sizeof c_list2) == 0;
    if (!g_e11_cond_ok) elog("DZ-BT11 E1: unexpected bytes in the history query, conditions 1100/1101 disabled");
}

/* ---- self test ------------------------------------------------------------------------------------------- */
static int t11_orig_calls, t11_fires, t11_n_ev[3], t11_w_calls, t11_app_calls, t11_listen, t11_dlisten, t11_hq_calls;
static int t11_filter_ok = 1, t11_pair_ok = 1, t11_hq_n, t11_hq_cmp;
static uint8_t t11_on_vc = 1, t11_hq_result;
static uint16_t t11_last_player, t11_last_ev, t11_w_player, t11_w_type, t11_hq_player;
static uint32_t t11_w_flags;
static uint8_t *t11_last_card, *t11_last_src, *t11_w_card, t11_app_rec[E11_HREC_SIZE], t11_q[0x58];
static uint64_t t11_orig(uint8_t *act) { (void)act; t11_orig_calls++; return 77; }
static void t11_fire(uint16_t p, uint16_t ev, uint8_t *card)
{
    t11_fires++; t11_last_player = p; t11_last_ev = ev; t11_last_card = card; t11_last_src = NULL;
    if (ev >= 540 && ev <= 542) t11_n_ev[ev - 540]++;
}
static void t11_fire_src(uint16_t p, uint16_t ev, uint8_t *card, uint8_t *src)
{
    t11_fire(p, ev, card); t11_last_src = src;
}
static uint8_t t11_src_vc(uint8_t *rec) { (void)rec; return t11_on_vc; }
static void *t11_rec_init(uint8_t *dst, void *live)
{
    memset(dst, 0, REC_SIZE);
    if (live) {
        LIVE(dst) = live;
        OWNER(dst) = *(uint16_t *)((uint8_t *)live + 0xC);
        POS(dst) = *(uint16_t *)((uint8_t *)live + 0x20);
        PREV_POS(dst) = *(uint16_t *)((uint8_t *)live + 0x22);
    }
    return dst;
}
static void t11_hist_write(void *u, uint16_t p, uint16_t t, uint8_t *c, uint32_t f)
{
    (void)u; t11_w_calls++; t11_w_player = p; t11_w_type = t; t11_w_card = c; t11_w_flags = f;
}
static uint32_t t11_flags(uint8_t *act) { return ACT_FLAGS(act) >> 7 & 1; }
static void *t11_append(uint8_t *list, uint8_t *rec) { (void)list; t11_app_calls++; memcpy(t11_app_rec, rec, sizeof t11_app_rec); return NULL; }
static uint8_t t11_filter(void *list, uint8_t *filters) { (void)list; (void)filters; return (uint8_t)t11_filter_ok; }
static uint8_t t11_pair(uint8_t *rec, int16_t type, int32_t value) { (void)rec; (void)type; (void)value; return (uint8_t)t11_pair_ok; }
static int t11_rm_calls;
static uint8_t *t11_rm_rec, t11_rm_q[0x58];
static uint8_t t11_recmatch(uint8_t *rec, uint8_t *q)
{
    t11_rm_calls++; t11_rm_rec = rec; memcpy(t11_rm_q, q, sizeof t11_rm_q);
    return (uint8_t)(rec[0x100] && *(uint32_t *)(q + 0x10) == 0xD);
}
static uint8_t t11_hq(void *h, uint16_t p, void *q, int n, int c)
{
    (void)h; t11_hq_calls++; t11_hq_player = p; memcpy(t11_q, q, sizeof t11_q); t11_hq_n = n; t11_hq_cmp = c; return t11_hq_result;
}
static int t11_left_ok;
static uint8_t t11_cur(uint8_t *rec) { return (uint8_t)(LIVE(rec) && *(uint32_t *)(rec + 0xC) == *(uint32_t *)((uint8_t *)LIVE(rec) + 0x60)); }
static uint8_t t11_same_pos(uint8_t *rec) { return (uint8_t)(LIVE(rec) && POS(rec) == *(uint16_t *)((uint8_t *)LIVE(rec) + 0x20)); }
static uint8_t t11_left(uint8_t *rec) { (void)rec; return (uint8_t)t11_left_ok; }
static uint8_t *t11_listen_card;
static void t11_listener(uint8_t *act, uint8_t *card, uint8_t *src) { (void)act; (void)src; t11_listen++; t11_listen_card = card; }
static void t11_dlistener(uint8_t *act, uint8_t *card, uint8_t *fresh) { (void)act; (void)card; (void)fresh; t11_dlisten++; }

static void self_test_dzbt11_e1(void)
{
    static uint8_t g[0x4000], act[0x200], cards[3 * REC_SIZE], live_a[0x100], live_b[0x100], live_c[0x100],
        live_src[0x100], self[REC_SIZE], trig[0x40], srclist[0x20], srcrec[REC_SIZE], hrec[E11_HREC_SIZE],
        hcards[2 * REC_SIZE], storerec[E11_HREC_SIZE], storecards[REC_SIZE], ctx[0x40], sel[0x30], subj[8];
    static uint8_t *store_ptrs[2];
    ActFn bo0 = e11_bind_orig, do0 = e11_deck_orig; FireFn f0 = fire_event; FireSrcFn fs0 = fire_event_src;
    RecInitFn ri0 = rec_init; RecTestFn sv0 = e11_src_on_vc; HistWriteFn hw0 = hist_write; E11ActFlagsFn af0 = e11_act_flags;
    HistAppendFn ha0 = hist_append_orig; E11TrigFilterFn tf0 = e11_trig_filter; RecPairFn rp0 = e11_recpair;
    HistQuery hq0 = hist_query;
    int bok = g_e11_bind_ok, dok = g_e11_deck_ok, hok = g_e11_hand_ok, cok = g_e11_cond_ok;
    uint8_t *h = g + 0x6B0, *store = g + 0x6B0 + E11_STORE, *src = g + 0x1440;

    CHECK(g_e11_bind_ok && e11_bind_orig && RVA(0x1400e34e0)[0] == 0xFF && e11_grade == (E11GradeFn)RVA(0x1402d7670),
          "E1 (DZ-BT11): bind act events 0x1400e34e0 hooked (its loop, sources, 407 / 128 fires and only caller match)");
    CHECK(g_e11_deck_ok && e11_deck_orig && RVA(0x1400f1990)[0] == 0xFF,
          "E1 (DZ-BT11): deck move events 0x1400f1990 hooked (zone-8 copy, act flags, both-lists writer match)");
    CHECK(g_e11_hand_ok && g_e11_cond_ok, "E1 (DZ-BT11): put-into-hand store records and the history query layout match");
    CHECK(g_e11_follow_ok && e11_rec_current == (RecTestFn)RVA(0x14011a090),
          "E1 (DZ-BT11) v10.6.42: the game's left-the-field snapshot bump (0x140313bbe) and the trigger loop's self / "
          "event-copy arguments match");
    {   /* the game's own 'instance current' test, real code on a fake record */
        static uint8_t fr[REC_SIZE], fl[0x100];
        memset(fr, 0, sizeof fr); memset(fl, 0, sizeof fl);
        LIVE(fr) = fl; *(uint32_t *)(fr + 0xC) = 7; *(uint32_t *)(fl + 0x60) = 8;
        CHECK(e11_rec_current(fr) == 0, "0x14011a090: snapshot instance 7, card instance 8 -> not current (real code)");
        *(uint32_t *)(fr + 0xC) = 8;
        CHECK(e11_rec_current(fr) == 1, "0x14011a090: ... 8 / 8 -> current (real code)");
    }

    e11_bind_orig = t11_orig; e11_deck_orig = t11_orig; fire_event = t11_fire; fire_event_src = t11_fire_src;
    rec_init = t11_rec_init; e11_src_on_vc = t11_src_vc; hist_write = t11_hist_write; e11_act_flags = t11_flags;
    hist_append_orig = t11_append; e11_recpair = t11_pair; hist_query = t11_hq;
    g_test_game = g; g_e11_bind_ok = g_e11_deck_ok = g_e11_hand_ok = g_e11_cond_ok = 1;

    /* live cards: a (player 0), b (player 1), c (player 0), src = the ability's card (player 0) */
    *(uint16_t *)(live_a + 0xC) = 0; *(uint32_t *)(live_a + 0x18) = 11511;
    *(uint16_t *)(live_b + 0xC) = 1; *(uint32_t *)(live_b + 0x18) = 11547;
    *(uint16_t *)(live_c + 0xC) = 0; *(uint32_t *)(live_c + 0x18) = 11534;
    *(uint16_t *)(live_src + 0xC) = 0; *(uint32_t *)(live_src + 0x18) = 10510;
    /* the bind act: cards a (player 0, from hand), b (player 1, from RC); source = player 0's vanguard */
    memset(act, 0, sizeof act); memset(cards, 0, sizeof cards);
    ACT_COUNT(act) = 2; ACT_CARDS(act) = cards;
    LIVE(cards) = live_a; OWNER(cards) = 0; POS(cards) = 14; PREV_POS(cards) = 9;
    LIVE(cards + REC_SIZE) = live_b; OWNER(cards + REC_SIZE) = 1; POS(cards + REC_SIZE) = 3;
    memset(src, 0, REC_SIZE); LIVE(src) = live_src; OWNER(src) = 0; POS(src) = 1;
    TURN_PLAYER(g) = 0; PHASE(g) = 4;
    t11_orig_calls = t11_fires = 0; memset(t11_n_ev, 0, sizeof t11_n_ev); t11_listen = 0;
    dzbt11_bind_listener = t11_listener;
    CHECK(((ActFn)RVA(0x1400e34e0))(act) == 77 && t11_orig_calls == 1 && t11_n_ev[0] == 2 && t11_n_ev[1] == 2 &&
          t11_n_ev[2] == 1 && t11_listen == 2 && t11_listen_card == cards + REC_SIZE,
          "bind act: the game's events first, then 540 + 541 per card, 542 for player 0 in player 0's main phase, listener per card");
    t11_fires = 0; memset(t11_n_ev, 0, sizeof t11_n_ev);
    ACT_COUNT(act) = 1;
    e11_bind_hook(act);
    CHECK(t11_n_ev[0] == 1 && t11_last_player == 0 && t11_last_card == cards && t11_n_ev[2] == 1,
          "bind act: one card -> 540 (with the source) / 541 / 542 to its owner");
    dzbt11_bind_listener = NULL;
    t11_on_vc = 0; memset(t11_n_ev, 0, sizeof t11_n_ev);
    e11_bind_hook(act);
    CHECK(t11_n_ev[0] == 0 && t11_n_ev[1] == 1, "bind act: source not on its VC -> no 540, 541 still");
    t11_on_vc = 1; LIVE(src) = NULL; memset(t11_n_ev, 0, sizeof t11_n_ev);
    e11_bind_hook(act);
    CHECK(t11_n_ev[0] == 0 && t11_n_ev[1] == 1, "bind act: no effect source (a rule) -> no 540, 541 still");
    LIVE(src) = live_src; PHASE(g) = 5; memset(t11_n_ev, 0, sizeof t11_n_ev);
    e11_bind_hook(act);
    CHECK(t11_n_ev[2] == 0 && t11_n_ev[1] == 1, "bind act: battle phase -> no 542");
    PHASE(g) = 4; TURN_PLAYER(g) = 1; memset(t11_n_ev, 0, sizeof t11_n_ev);
    e11_bind_hook(act);
    CHECK(t11_n_ev[2] == 0, "bind act: opponent's main phase -> no 542 for player 0's card");
    TURN_PLAYER(g) = 0; g_e11_bind_ok = 0; t11_fires = 0;
    e11_bind_hook(act);
    CHECK(t11_fires == 0, "bind act: off when the layout check failed");
    g_e11_bind_ok = 1; ACT_COUNT(act) = 2;

    /* dispatcher 540 with the game's own grade test (event 431) and trigger_filter_apply (no filters) */
    memset(srclist, 0, sizeof srclist); memset(srcrec, 0, sizeof srcrec);
    *(int32_t *)(srclist + 0xC) = 1; *(uint8_t **)(srclist + 0x18) = srcrec;
    LIVE(srcrec) = live_src; OWNER(srcrec) = 0; *(int32_t *)(srcrec + 0x2C) = 3;
    memset(self, 0, sizeof self); LIVE(self) = live_a; OWNER(self) = 0; POS(self) = 14;
    memset(trig, 0, sizeof trig); *(uint16_t *)(trig + 0xC) = 540; *(uint16_t *)(trig + 0xE) = 1; *(int32_t *)(trig + 0x10) = 3;
    e11_trig_filter = tf0;
    CHECK(dzbt11_e1_dispatch(self, trig, 540, cards, srclist) == 1 && disp_hook(self, trig, 540, cards, srclist) == 1,
          "540: this card, your grade 3 vanguard (high half 1 = >= 3: the game's grade test of case 431, real code), "
          "also through the dispatcher hook");
    *(int32_t *)(srcrec + 0x2C) = 2;
    CHECK(dzbt11_e1_dispatch(self, trig, 540, cards, srclist) == 0, "540: grade 3 or greater, source grade 2 -> no");
    *(uint16_t *)(trig + 0xE) = 0;
    CHECK(dzbt11_e1_dispatch(self, trig, 540, cards, srclist) == 1, "540: event high half 0 -> no grade test (any vanguard)");
    CHECK(dzbt11_e1_dispatch(self, trig, 540, cards + REC_SIZE, srclist) == 0, "540: another card was bound -> no");
    OWNER(srcrec) = 1;
    CHECK(dzbt11_e1_dispatch(self, trig, 540, cards, srclist) == 0, "540: bound by your opponent's vanguard -> no");
    OWNER(srcrec) = 0;
    CHECK(dzbt11_e1_dispatch(self, trig, 540, cards, NULL) == 0, "540: no source -> no");
    e11_trig_filter = t11_filter; t11_filter_ok = 0;
    CHECK(dzbt11_e1_dispatch(self, trig, 540, cards, srclist) == 0, "540: trigger filters on the source must pass");
    t11_filter_ok = 1;
    {   /* v10.6.42: bound from RC -> the AUTO's own record and the event copy follow the card into the bind zone */
        RecTestFn c0 = e11_rec_current, p0 = e11_rec_same_pos, l0 = e11_rec_left_field;
        static uint8_t evc[REC_SIZE];
        int fok = g_e11_follow_ok;
        e11_rec_current = t11_cur; e11_rec_same_pos = t11_same_pos; e11_rec_left_field = t11_left; g_e11_follow_ok = 1;
        *(uint32_t *)(live_a + 0x60) = 6; *(uint16_t *)(live_a + 0x20) = 14;        /* now in the bind zone, instance 6 */
        POS(self) = 3; *(uint32_t *)(self + 0xC) = 5;                                /* RC snapshot, instance 5 */
        memcpy(evc, cards, REC_SIZE); POS(evc) = 3; *(uint32_t *)(evc + 0xC) = 5;
        t11_left_ok = 1;
        CHECK(dzbt11_e1_dispatch(self, trig, 540, evc, srclist) == 1 && *(uint32_t *)(self + 0xC) == 6 &&
              *(uint32_t *)(evc + 0xC) == 6 && POS(self) == 3,
              "540 from RC: match, the snapshot instance follows the card (5 -> 6 = 'this card' finds it in the bind zone), "
              "the position is left as the game leaves it");
        CHECK(dzbt11_e1_dispatch(self, trig, 540, evc, srclist) == 1 && *(uint32_t *)(self + 0xC) == 6,
              "540: a second trigger of the same ability does not bump twice (instance already current)");
        *(uint32_t *)(self + 0xC) = 5; *(uint32_t *)(evc + 0xC) = 5;
        CHECK(dzbt11_e1_dispatch(self, trig, 540, cards + REC_SIZE, srclist) == 0 && *(uint32_t *)(self + 0xC) == 5,
              "540: no match (another card was bound) -> nothing changed");
        t11_left_ok = 0;
        CHECK(dzbt11_e1_dispatch(self, trig, 540, evc, srclist) == 1 && *(uint32_t *)(self + 0xC) == 5,
              "540: not a left-the-field snapshot (0x14011a190 false) -> left alone");
        t11_left_ok = 1; POS(self) = 14;
        CHECK(dzbt11_e1_dispatch(self, trig, 540, evc, srclist) == 1 && *(uint32_t *)(self + 0xC) == 5,
              "540: snapshot already at the card's position (0x14011a060) -> left alone");
        POS(self) = 3; g_e11_follow_ok = 0;
        CHECK(dzbt11_e1_dispatch(self, trig, 540, evc, srclist) == 1 && *(uint32_t *)(self + 0xC) == 5,
              "540: bump off when its byte check failed (match unchanged)");
        g_e11_follow_ok = fok; e11_rec_current = c0; e11_rec_same_pos = p0; e11_rec_left_field = l0; t11_left_ok = 0;
        *(uint32_t *)(live_a + 0x60) = 0; *(uint16_t *)(live_a + 0x20) = 0;
        POS(self) = 14; *(uint32_t *)(self + 0xC) = 0;
    }
    /* 541 / 542 */
    LIVE(self) = live_c; POS(self) = 11;
    CHECK(dzbt11_e1_dispatch(self, trig, 541, cards, NULL) == 1 && disp_hook(self, trig, 542, cards, NULL) == 1,
          "541/542: your card bound (in your main phase), through the dispatcher hook");
    CHECK(dzbt11_e1_dispatch(self, trig, 541, cards + REC_SIZE, NULL) == 0, "541: your opponent's card bound -> no");
    PHASE(g) = 5;
    CHECK(dzbt11_e1_dispatch(self, trig, 542, cards, NULL) == 0 && dzbt11_e1_dispatch(self, trig, 541, cards, NULL) == 1,
          "542: not in the battle phase (541 still)");
    PHASE(g) = 4; TURN_PLAYER(g) = 1;
    CHECK(dzbt11_e1_dispatch(self, trig, 542, cards, NULL) == 0, "542: not on your opponent's turn");
    TURN_PLAYER(g) = 0; t11_filter_ok = 0;
    CHECK(dzbt11_e1_dispatch(self, trig, 541, cards, NULL) == 0, "541: trigger filters on the bound card must pass");
    t11_filter_ok = 1;
    CHECK(dzbt11_e1_dispatch(self, trig, 543, cards, srclist) == 0 && disp_hook(self, trig, 549, cards, srclist) == 0,
          "543-549 (reserved) never match");
    g_e11_bind_ok = 0;
    CHECK(dzbt11_e1_dispatch(self, trig, 541, cards, NULL) == 0, "541: off when the layout check failed");
    g_e11_bind_ok = 1;

    /* deck move: a from drop -> deck, b from the Look zone -> deck, c from drop -> still in drop (not moved) */
    *(uint16_t *)(live_a + 0x20) = E11_POS_DECK; *(uint16_t *)(live_a + 0x22) = 11;
    *(uint16_t *)(live_b + 0x20) = E11_POS_DECK; *(uint16_t *)(live_b + 0x22) = E11_POS_LOOK;
    *(uint16_t *)(live_c + 0x20) = 11; *(uint16_t *)(live_c + 0x22) = 3;
    LIVE(cards + 2 * REC_SIZE) = live_c; ACT_COUNT(act) = 3; ACT_FLAGS(act) = 0x80;
    t11_orig_calls = t11_w_calls = 0; dzbt11_deck_listener = t11_dlistener; t11_dlisten = 0;
    CHECK(((ActFn)RVA(0x1400f1990))(act) == 77 && t11_orig_calls == 1 && t11_w_calls == 1 && t11_w_player == 2 &&
          t11_w_type == 220 && t11_w_card == cards && t11_w_flags == 1 && t11_dlisten == 1,
          "deck move: 220 for the card put into a deck from drop (both lists, act flags), not from the Look zone / not moved");
    dzbt11_deck_listener = NULL;
    *(uint16_t *)(live_b + 0x22) = 3; t11_w_calls = 0;
    e11_deck_hook(act);
    CHECK(t11_w_calls == 2 && t11_w_card == cards + REC_SIZE, "deck move: a rear-guard put into a deck counts too");
    *(uint16_t *)(live_b + 0x22) = E11_POS_DECK; t11_w_calls = 0;
    e11_deck_hook(act);
    CHECK(t11_w_calls == 1, "deck move: deck -> deck (e.g. top card to the bottom) does not count");
    g_e11_deck_ok = 0; t11_w_calls = 0;
    e11_deck_hook(act);
    CHECK(t11_w_calls == 0, "deck move: off when the layout check failed");
    g_e11_deck_ok = 1;

    /* put into hand: the AppendHand store record (kind 0) with a (soul -> hand) and c (drop -> hand) */
    *(uint16_t *)(live_a + 0x20) = E11_POS_HAND; *(uint16_t *)(live_a + 0x22) = E11_POS_SOUL;
    *(uint16_t *)(live_c + 0x20) = E11_POS_HAND; *(uint16_t *)(live_c + 0x22) = 11;
    memset(hrec, 0, sizeof hrec); memset(hcards, 0, sizeof hcards);
    HREC_TYPE(hrec) = 0; *(uint32_t *)(hrec + 0xBC8) = 1; LIVE(hrec + 8) = live_src; OWNER(hrec + 8) = 0;
    HREC_COUNT(hrec) = 2; HREC_CARDS(hrec) = hcards; LIVE(hcards) = live_c; LIVE(hcards + REC_SIZE) = live_a;
    t11_app_calls = 0;
    hist_append_hook(store, hrec);
    CHECK(t11_app_calls == 2 && HREC_TYPE(t11_app_rec) == 221 && HREC_COUNT(t11_app_rec) == 1 &&
          LIVE(HREC_CARDS(t11_app_rec)) == live_a && *(uint32_t *)(t11_app_rec + 0xBC8) == 1 &&
          LIVE(t11_app_rec + 8) == live_src && HREC_TYPE(hrec) == 0,
          "221: after the game's own append, a store record of the card put into hand from the soul only (same source / "
          "flags), through the history hook");
    *(uint16_t *)(live_a + 0x22) = 11; t11_app_calls = 0;
    dzbt11_e1_history(store, hrec);
    CHECK(t11_app_calls == 0, "221: nothing when no card came from the soul");
    *(uint16_t *)(live_a + 0x22) = E11_POS_SOUL; t11_app_calls = 0;
    dzbt11_e1_history(h + 0x10, hrec);
    HREC_TYPE(hrec) = 8;
    dzbt11_e1_history(store, hrec);
    CHECK(t11_app_calls == 0, "221: only for the put-into-hand record (kind 0) of the resolution store");
    HREC_TYPE(hrec) = 0;

    /* condition 1101 on the store */
    memset(storerec, 0, sizeof storerec); memset(storecards, 0, sizeof storecards);
    HREC_TYPE(storerec) = 221; HREC_COUNT(storerec) = 1; HREC_CARDS(storerec) = storecards; OWNER(storecards) = 0;
    LIVE(storecards) = live_a;
    store_ptrs[0] = hrec; store_ptrs[1] = storerec;
    *(int32_t *)(store + 0xC) = 2; *(uint8_t ***)(store + 0x18) = store_ptrs;
    memset(ctx, 0, sizeof ctx); OWNER(ctx) = 0; memset(sel, 0, sizeof sel);
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1101, sel, NULL, 0, 0) == 1, "1101: you put a card from your soul into hand");
    OWNER(ctx) = 1;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1101, sel, NULL, 0, 0) == 0, "1101: your opponent's card -> no");
    OWNER(ctx) = 0; *(uint32_t *)(sel + 4) = 1; t11_pair_ok = 0;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1101, sel, NULL, 0, 0) == 0, "1101: the filter pairs must pass");
    t11_pair_ok = 1;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1101, sel, NULL, 0, 0) == 1, "1101: ... and do");
    *(int32_t *)(store + 0xC) = 1;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1101, sel, NULL, 0, 0) == 0, "1101: no record 221 in this resolution -> no");
    *(int32_t *)(store + 0xC) = 0;

    /* condition 1100: the history query on the opponent's list */
    *(uint32_t *)subj = 93; *(uint32_t *)(subj + 4) = 0x10000001; *(uint32_t *)(sel + 4) = 1;
    *(uint32_t *)(sel + 8) = 18; *(uint32_t *)(sel + 0xC) = 1;
    t11_hq_calls = 0; t11_hq_result = 1;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1100, sel, subj, 0, 0) == 1 && t11_hq_calls == 1 && t11_hq_player == 1 &&
          *(uint16_t *)t11_q == 1 && *(uint16_t *)(t11_q + 2) == 93 && *(uint32_t *)(t11_q + 0x10) == 1 &&
          *(uint32_t *)(t11_q + 0x3C) == 1 && *(uint32_t *)(t11_q + 0x40) == 18 && *(uint32_t *)(t11_q + 0x44) == 1 &&
          t11_hq_n == 1 && t11_hq_cmp == 1,
          "1100: type 93 queried on your opponent's list (flags masked, affected-card filter, count 1+)");
    OWNER(ctx) = 1;
    cond_hook(ctx, NULL, NULL, NULL, 1100, sel, subj, 2, 3);
    CHECK(t11_hq_player == 0 && *(uint16_t *)t11_q == 0 && t11_hq_n == 2 && t11_hq_cmp == 3, "1100: player 1 -> player 0's list, count / compare passed");
    t11_hq_result = 0;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1100, sel, subj, 0, 0) == 0, "1100: no record -> false");
    t11_hq_calls = 0;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1100, sel, NULL, 0, 0) == 0 && t11_hq_calls == 0, "1100 without a subject block -> false");
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1104, sel, subj, 0, 0) == 0 && cond_hook(ctx, NULL, NULL, NULL, 1109, sel, subj, 0, 0) == 0,
          "conditions 1104-1109 (reserved) are false");

    {   /* v10.6.34 condition 1102 / 1103: this card's latest record of a type (any instance), with the query flags */
        static uint8_t r1[E11_HREC_SIZE], r2[E11_HREC_SIZE], r3[E11_HREC_SIZE], c1[2 * REC_SIZE], c2[REC_SIZE], c3[REC_SIZE];
        static uint8_t *tl[3], octx[REC_SIZE];
        uint8_t *tlist = h + 0x10;
        RecMatchFn rm0 = rec_match;
        rec_match = t11_recmatch;
        memset(r1, 0, sizeof r1); memset(r2, 0, sizeof r2); memset(r3, 0, sizeof r3);
        memset(c1, 0, sizeof c1); memset(c2, 0, sizeof c2); memset(c3, 0, sizeof c3);
        /* r1: type 50, cards c (other) + a (by your vanguard's ability, old instance 5); r2: type 49 a; r3 later */
        HREC_TYPE(r1) = 50; HREC_COUNT(r1) = 2; HREC_CARDS(r1) = c1; r1[0x100] = 1;
        LIVE(c1) = live_c; LIVE(c1 + REC_SIZE) = live_a; *(uint32_t *)(c1 + REC_SIZE + 0xC) = 5;
        HREC_TYPE(r2) = 49; HREC_COUNT(r2) = 1; HREC_CARDS(r2) = c2; r2[0x100] = 0; LIVE(c2) = live_a;
        HREC_TYPE(r3) = 50; HREC_COUNT(r3) = 1; HREC_CARDS(r3) = c3; r3[0x100] = 0; LIVE(c3) = live_a;
        tl[0] = r1; tl[1] = r2; tl[2] = r3;
        *(int32_t *)(tlist + 0xC) = 2; *(uint8_t ***)(tlist + 0x18) = tl;
        *(uint32_t *)(live_a + 0x60) = 6;                    /* it moved since: another instance now */
        memset(octx, 0, sizeof octx); OWNER(octx) = 0; LIVE(octx) = live_a;
        *(uint32_t *)subj = 50; *(uint32_t *)(subj + 4) = 0xD; t11_rm_calls = 0;
        CHECK(cond_hook(octx, NULL, NULL, NULL, 1102, sel, subj, 0, 0) == 1 && t11_rm_calls == 1 && t11_rm_rec == r1 &&
              *(uint16_t *)t11_rm_q == 0 && *(uint16_t *)(t11_rm_q + 2) == 50 && *(uint32_t *)(t11_rm_q + 0x10) == 0xD &&
              cond_hook(octx, NULL, NULL, NULL, 1103, sel, subj, 0, 0) == 0,
              "1102: this card's type 50 record found by the live card although its instance changed (retired into the "
              "drop), the record matches flags 0xD (by your vanguard's ability); 1103 = not");
        *(int32_t *)(tlist + 0xC) = 3; t11_rm_calls = 0;
        CHECK(cond_hook(octx, NULL, NULL, NULL, 1102, sel, subj, 0, 0) == 0 && t11_rm_rec == r3 &&
              cond_hook(octx, NULL, NULL, NULL, 1103, sel, subj, 0, 0) == 1,
              "1102: only the LATEST type 50 record of this card counts (called again, not by an ability) -> false; 1103 true");
        LIVE(octx) = live_b; t11_rm_calls = 0;
        CHECK(cond_hook(octx, NULL, NULL, NULL, 1102, sel, subj, 0, 0) == 0 && t11_rm_calls == 0 &&
              cond_hook(octx, NULL, NULL, NULL, 1103, sel, subj, 0, 0) == 1,
              "1102: no record of this card -> false (no record matched), 1103 true");
        LIVE(octx) = live_a; OWNER(octx) = 1;
        CHECK(cond_hook(octx, NULL, NULL, NULL, 1102, sel, subj, 0, 0) == 0, "1102: player 1 reads player 1's turn list (empty)");
        OWNER(octx) = 0; *(int32_t *)(tlist + 0xC) = 2;
        CHECK(cond_hook(octx, NULL, NULL, NULL, 1102, sel, NULL, 0, 0) == 0 && cond_hook(octx, NULL, NULL, NULL, 1103, sel, NULL, 0, 0) == 0,
              "1102 / 1103 without a subject block -> false");
        *(uint32_t *)(subj + 4) = 0x9;
        CHECK(cond_hook(octx, NULL, NULL, NULL, 1102, sel, subj, 0, 0) == 0, "1102: the query flags are passed to the record match");
        *(uint32_t *)subj = 49; *(uint32_t *)(subj + 4) = 0xD; t11_rm_calls = 0;
        CHECK(cond_hook(octx, NULL, NULL, NULL, 1102, sel, subj, 0, 0) == 0 && t11_rm_rec == r2, "1102: the subject picks the record type");
        *(int32_t *)(tlist + 0xC) = 0; *(uint8_t ***)(tlist + 0x18) = NULL; *(uint32_t *)(live_a + 0x60) = 0;
        rec_match = rm0;
        *(uint32_t *)subj = 93; *(uint32_t *)(subj + 4) = 0x10000001;
    }
    g_e11_cond_ok = 0; t11_hq_result = 1;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1100, sel, subj, 0, 0) == 0, "1100: off when the layout check failed");
    g_e11_cond_ok = 1; g_test_game = NULL;
    CHECK(dzbt11_e1_condition(ctx, 1100, sel, subj, 0, 0) == 0, "1100: outside a fight -> false");

    g_test_game = NULL; g_e11_bind_ok = bok; g_e11_deck_ok = dok; g_e11_hand_ok = hok; g_e11_cond_ok = cok;
    e11_bind_orig = bo0; e11_deck_orig = do0; fire_event = f0; fire_event_src = fs0; rec_init = ri0; e11_src_on_vc = sv0;
    hist_write = hw0; e11_act_flags = af0; hist_append_orig = ha0; e11_trig_filter = tf0; e11_recpair = rp0; hist_query = hq0;
    dzbt11_bind_listener = NULL; dzbt11_deck_listener = NULL;
}
