/* ---- DZ-LBT02 worker E2 (for v10.6.67): "put on {GC} from hand or deck", "your unit intercepts from this unit's
 * column", "put into soul from hand by your vanguard's ability", "placed on {RC} from soul by your vanguard's ability" -
 * #included by vgdd2_engine.c after bt12_e1.c. Numbers of this worker: events 610-619, conditions 1170-1179, actions
 * 550-559, statuses 526-531, dynamic numbers 175-179, history types 275-279, filter types 155-159, event high halves
 * 0x109-0x10A, select places 52-53. USED: events 610 611 612 613 614. Everything else is reserved and keeps the game's
 * default: events 615-619 never match (this dispatcher says no; nothing fires them); there is no code for the other
 * numbers (conditions 1170-1179 fall through to the game's dispatcher = false, actions 550-559 to the game's effect
 * dispatcher = nothing, statuses 526-531 are never created, numbers / history types / filters / places / high halves
 * are not touched).
 *
 * NO NEW HOOK. All five events are fired from the event core hook (markers.c firecore_hook on event_core_walk
 * 0x140313200, one marked line) right after the game's own dispatch of the event they follow, to the same player with
 * the same event card and list, and matched in the trigger dispatcher hook (disp_hook 0x1402d5280, one marked line).
 * The game's fire_event 0x140313080 passes an EMPTY list; trigger_check_ability 0x140313a80 copies it and puts the
 * event card copy in (0x140313d35: empty -> [event card]), so the trigger filters (trigger_filter_apply 0x1400b2510 on
 * that list) test the EVENT CARD for 610-613; 614 follows an event fired WITH a source (fire_event_source 0x140312ed0,
 * list = [source]), so its trigger filters test the SOURCE.
 *
 *   event 610  "this unit is put on {GC} from hand or deck" = the {GC} twin of the game's 180 ("placed on {RC} from deck
 *              or hand": the RC placed events test the record's previous position 8 / 9, 0x1403155e6). The GC placed
 *              events (gc_placed_events 0x140315fd0, called by FightActPutGuardian / MoveGuardian with refreshed records:
 *              +0x10 = 7 GC, +0x12 = where the card came from) fire 6 ("this unit is put on GC") for every guardian and
 *              283 only for "from hand" (+0x12 == 9, 0x140316077); nothing fires for "from the deck". 610 follows 6 when
 *              the record shows GC with previous position 8 (deck) or 9 (hand). A card looked at stays in the deck
 *              (FightActLook 0x1400eb340 only sets card flag 0x40 via 0x140119730), so "look at the top N, call one to
 *              GC" counts as from the deck, as 180 counts it for RC. Dispatcher: "this card" (subject_this_card
 *              0x1402d7920: same live card + instance, trigger filters on it) AND that position test.
 *              DZ-LBT02/058 Araheil (180 OR 610).
 *   event 611  "your unit intercepts from another {RC} in the same column as this unit". FightActIntercept (vf38
 *              0x140332790) state 4 refreshes its records (0x14016b570 at 0x140332b56) and fires 26 ("this unit
 *              intercepts", the only fire site that runs on an intercept) for each interceptor, then 91 when +0x12 is a
 *              back-row RC (0x140125fc0 at 0x140332b8b): the record is on GC (+0x10 = 7) with the RC it left at +0x12
 *              (FightActRemoveCard sets the zone to 0, card_set_zone 0x140119760 keeps the RC in live +0x22 and does not
 *              overwrite it on the move 0 -> GC by FightActPutGuardian). 611 follows 26 for such a record.
 *              Dispatcher: this unit is on an RC (2-6), the event card is ANOTHER live card of the same player, on GC,
 *              that left an RC, the two RCs are in the same column (the game's column test 0x140126260: {1,2} {3,5}
 *              {4,6}; a back-row intercept allowed by an ability, e.g. DZ-LBT02/051 Huldael, counts too) and the
 *              trigger filters pass on the interceptor. An ability's "move this unit to GC" (FightActMoveGuardian,
 *              action 176) fires no 26, so it is not an intercept. DZ-LBT02/079 Trhy.
 *   event 612  "your card is put into soul from hand by the ability of your vanguard". FightActPutSoul's event
 *              function 0x140335670 (vf38 0x140336410 state; also the cost "put N cards into soul", cost type 4, which
 *              makes a FightActPutSoul) fires 264 for every card put into soul from an RC or from the hand (0x140335ae4:
 *              is-rear-guard record or +0x12 == 9; 0x140335af7 is the only fire site of 264). 612 follows 264 when the
 *              record is in the soul (+0x10 == 10) and came from the hand (+0x12 == 9). Dispatcher: the event card is
 *              this player's card, in the soul, from the hand; the effect source (game+0x1440, the record the game's
 *              356 "this card is put into soul by your vanguard's ability" reads through 0x1400b1c70 at 0x1402d5929) is
 *              this player's unit on VC (the game's own test 0x14011a380 as 356 makes it at 0x1402d594d, or an active
 *              D-Legion mate, which the engine treats as a vanguard); the trigger filters pass on the event card (e.g.
 *              filter 2 = name part 134 "Coral"). The source record is copied into the effect context when the ability
 *              starts, before its cost (0x14031da90: 0x14014cc60 then vf31 "has costs"), so a COST paid for the
 *              vanguard's ability counts, exactly as for 356: Aurora Star, Coral DZ-LBT01/002's {ACT} cost "put a card
 *              from hand into soul" (0x10004 on 0x40001) is what Embeliell is printed for.
 *   event 613  612 AND it is the event card owner's main phase (turn player = owner, phase 4); fired only then (and
 *              tested again in the dispatcher). DZ-LBT02/008 Embeliell #0 (613 + trigger filter 2 = 134).
 *   event 614  "your unit is placed on {RC} from soul by the ability of your vanguard". The RC placed events
 *              (0x140315350, records refreshed: +0x10 = the RC, +0x12 = where the card came from) take the effect
 *              source (0x1400b1c70 -> game+0x1440, at 0x1403156c2), and when it has a live card that passes
 *              trigger_source_on_vc_check 0x14011a380 (0x14031570b) they fire a group of events WITH that source
 *              (fire_event_source, list = [source]); among them 190 when +0x12 == 10 (soul, 0x14031578d / 0x1403157a2),
 *              to the placed card's owner. The game matches 190 with the "this card" handler 0x1402d7920 (the placed
 *              unit's own AUTO). 614 follows 190 for a record on an RC (2-6) with previous position 10. Dispatcher:
 *              the event card is this player's live card, on an RC, from the soul; the source (record 0 of the list
 *              the trigger check passes = the source copy) is this player's live unit on VC (0x14011a380, or an active
 *              D-Legion mate) - 0x14011a380 alone does not test the owner, so "your vanguard" is checked here; and the
 *              trigger filters pass on the source, i.e. on the vanguard (e.g. filter 2 = part 102 "LeVre SoeurS" AND
 *              filter 18 = 3, grade >= 3; the game's own "your unit" handler 0x1402d7aa0 applies them the same way).
 *              The placed unit may be any unit of yours: an AUTO of a card in the soul (the {Soul} ability) is checked
 *              where the card is, so the card itself, once placed from the soul, is not there to trigger. As for 612,
 *              the source is the resolving ability's card, costs included. DZ-LBT02/011 Rocclark #0.
 *   612-614 "this card" (v10.6.70; tester 2026-11-08: Rocclark paid CB1 and gave the vanguard +5000, but stayed in
 *              the soul). event_core_walk checks the units that left a circle through that circle's LEFT-FIELD
 *              snapshot records (fighter +0x9a50 + 0x80 x circle: +0x64 count, +0x70 records) BEFORE the zones'
 *              fresh records (card_ref_init), and a card found there is not checked again. So a Rocclark that went
 *              RC -> soul (her own #1, a cost) or an Embeliell retired RC -> drop keeps an AUTO record with the RC
 *              instance; "call this card" (query zone 0x23: live +0x60 == record +0xC) then finds nothing, while the
 *              cost and the other effects resolve. The game bumps that record for its own events (switch
 *              0x140313b89, e.g. 341 = Whiteout Wulberus ridden over into the soul); 612-614 fall in its default
 *              branch, so on a match the dispatcher applies the same bump (dzbt11_e1.c e11_follow_move, as for 540
 *              in v10.6.42; idempotent, only for a left-field snapshot whose card moved).
 *   615-619    reserved, never match.
 * Rules: each event is fired once per card moved, so an AUTO becomes standby once per card (CR 11.9.3); the event card
 * is read in its new zone (CR 11.9.6.1.1 hand -> soul, 11.9.6.1.3 RC -> GC), as the game's own 180 / 26 / 356 do.
 * The game code each event mirrors is memcmp-checked at install (g_l2e2_gc_ok / g_l2e2_icpt_ok / g_l2e2_soul_ok); a
 * mismatch leaves that event unfired and unmatched (logged). Everything runs under GUARDED. */

#define L2E2_EV_GC_HAND_DECK   610
#define L2E2_EV_INTERCEPT_COL  611
#define L2E2_EV_SOUL_FROM_HAND 612
#define L2E2_EV_SOUL_HAND_MAIN 613
#define L2E2_EV_RC_FROM_SOUL   614
#define L2E2_EV_LAST           619
#define L2E2_BASE_PUT_ON_GC    6        /* the game's "this unit is put on GC" (gc_placed_events) */
#define L2E2_BASE_INTERCEPT    26       /* the game's "this unit intercepts" (FightActIntercept state 4) */
#define L2E2_BASE_SOUL         264      /* the game's "put into soul from RC or hand" (FightActPutSoul events) */
#define L2E2_BASE_RC_FROM_SOUL 190      /* the game's "this unit is placed on RC from soul by your vanguard's ability" */
#define L2E2_POS_VC            1
#define L2E2_POS_GC            7
#define L2E2_POS_DECK          8
#define L2E2_POS_HAND          9
#define L2E2_POS_SOUL          10
#define L2E2_PHASE_MAIN        4

typedef uint8_t (*L2E2ColumnFn)(uint16_t player_a, uint16_t pos_a, uint16_t player_b, uint16_t pos_b);  /* 0x140126260 */
typedef uint8_t (*L2E2TrigFilterFn)(void *list, uint8_t *filters);                                    /* 0x1400b2510 */

static L2E2ColumnFn l2e2_same_column;
static L2E2TrigFilterFn l2e2_trig_filter;
static RecTestFn l2e2_src_on_vc;            /* trigger_source_on_vc_check 0x14011a380 (record) */
static int g_l2e2_gc_ok, g_l2e2_icpt_ok, g_l2e2_soul_ok, g_l2e2_rcsoul_ok, g_l2e2_logs;

static int l2e2_rc(uint16_t pos) { return pos >= 2 && pos <= 6; }

static void l2e2_log(uint16_t ev, uint8_t *card)
{
    if (g_l2e2_logs++ < 80)
        elog("DZ-LBT02 E2: event %u for card %u (player %u, position %u, previous %u)", ev,
             LIVE(card) ? FC_ID(LIVE(card)) : 0, OWNER(card), POS(card), PREV_POS(card));
}

/* trigger filters on the list the trigger check made (the event card); no list = only a trigger without filters */
static uint8_t l2e2_filters(uint8_t *trig, void *list)
{
    if (list) return (uint8_t)(l2e2_trig_filter(list, trig + 0x14) != 0);
    return (uint8_t)(*(int32_t *)(trig + 0x14) == 0);
}

/* ---- firing (from markers.c firecore_hook, after the game's own dispatch of `ev`) ------------------------------ */
static void lbt02_e2_event(uint16_t player, uint16_t ev, uint8_t *card, void *list)
{
    uint8_t *g;
    if (!card || !firecore_orig || !LIVE(card)) return;
    if (ev == L2E2_BASE_PUT_ON_GC) {
        if (!g_l2e2_gc_ok || POS(card) != L2E2_POS_GC ||
            (PREV_POS(card) != L2E2_POS_DECK && PREV_POS(card) != L2E2_POS_HAND)) return;
        l2e2_log(L2E2_EV_GC_HAND_DECK, card);
        firecore_orig(player, L2E2_EV_GC_HAND_DECK, card, list);
    } else if (ev == L2E2_BASE_INTERCEPT) {
        if (!g_l2e2_icpt_ok || POS(card) != L2E2_POS_GC || !l2e2_rc(PREV_POS(card))) return;
        l2e2_log(L2E2_EV_INTERCEPT_COL, card);
        firecore_orig(player, L2E2_EV_INTERCEPT_COL, card, list);
    } else if (ev == L2E2_BASE_SOUL) {
        if (!g_l2e2_soul_ok || POS(card) != L2E2_POS_SOUL || PREV_POS(card) != L2E2_POS_HAND) return;
        l2e2_log(L2E2_EV_SOUL_FROM_HAND, card);
        firecore_orig(player, L2E2_EV_SOUL_FROM_HAND, card, list);
        g = game();
        if (g && TURN_PLAYER(g) == OWNER(card) && PHASE(g) == L2E2_PHASE_MAIN) {
            l2e2_log(L2E2_EV_SOUL_HAND_MAIN, card);
            firecore_orig(player, L2E2_EV_SOUL_HAND_MAIN, card, list);
        }
    } else if (ev == L2E2_BASE_RC_FROM_SOUL) {
        if (!g_l2e2_rcsoul_ok || !l2e2_rc(POS(card)) || PREV_POS(card) != L2E2_POS_SOUL) return;
        l2e2_log(L2E2_EV_RC_FROM_SOUL, card);
        firecore_orig(player, L2E2_EV_RC_FROM_SOUL, card, list);    /* list = [source], as for 190 */
    }
}

/* ---- matching (from disp_hook for events 610-619; trig = &trigger.card: +0xC event word, +0x14 filters) -------- */
static uint8_t l2e2_intercept_match(uint8_t *self, uint8_t *trig, uint8_t *extra, void *list)
{
    void *me = LIVE(self), *it = LIVE(extra);
    if (!me || !it || me == it || OWNER(extra) != OWNER(self)) return 0;          /* your OTHER unit */
    if (!l2e2_rc(POS(self)) || POS(extra) != L2E2_POS_GC || !l2e2_rc(PREV_POS(extra))) return 0;
    if (!l2e2_same_column(OWNER(self), POS(self), OWNER(extra), PREV_POS(extra))) return 0;
    return l2e2_filters(trig, list);
}

static uint8_t l2e2_soul_match(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    uint8_t *g = game(), *src;
    if (!g || !LIVE(extra) || OWNER(extra) != OWNER(self)) return 0;               /* your card */
    if (POS(extra) != L2E2_POS_SOUL || PREV_POS(extra) != L2E2_POS_HAND) return 0;  /* into soul from hand */
    if (ev == L2E2_EV_SOUL_HAND_MAIN && (TURN_PLAYER(g) != OWNER(self) || PHASE(g) != L2E2_PHASE_MAIN)) return 0;
    src = EFFECT_SRC(g);                                                           /* by the ability of ... */
    if (!LIVE(src) || OWNER(src) != OWNER(self)) return 0;                          /* ... your card ... */
    if (!l2e2_src_on_vc(src) && !((REC_FLAGS(src) & 0x2000) && rec_on_vc(src))) return 0;   /* ... on VC */
    return l2e2_filters(trig, list);
}

/* 614: list = the trigger check's copy of [source] (+0xC count, +0x18 records) */
static uint8_t l2e2_rc_soul_match(uint8_t *self, uint8_t *trig, uint8_t *extra, void *list)
{
    uint8_t *src;
    if (!list || *(int32_t *)((uint8_t *)list + 0xC) <= 0 || !*(uint8_t **)((uint8_t *)list + 0x18)) return 0;
    if (!LIVE(extra) || OWNER(extra) != OWNER(self)) return 0;                      /* your unit */
    if (!l2e2_rc(POS(extra)) || PREV_POS(extra) != L2E2_POS_SOUL) return 0;        /* placed on RC from soul */
    src = *(uint8_t **)((uint8_t *)list + 0x18);                                   /* by the ability of ... */
    if (!LIVE(src) || OWNER(src) != OWNER(self)) return 0;                          /* ... your card ... */
    if (!l2e2_src_on_vc(src) && !((REC_FLAGS(src) & 0x2000) && rec_on_vc(src))) return 0;   /* ... on VC */
    return (uint8_t)(l2e2_trig_filter(list, trig + 0x14) != 0);                    /* filters on the vanguard */
}

static uint8_t lbt02_e2_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    uint8_t r = 0;
    if (!self || !trig || !extra) return 0;
    GUARDED("DZ-LBT02 E2 trigger", {
        if (ev == L2E2_EV_GC_HAND_DECK && g_l2e2_gc_ok)
            r = (uint8_t)(POS(extra) == L2E2_POS_GC &&
                          (PREV_POS(extra) == L2E2_POS_DECK || PREV_POS(extra) == L2E2_POS_HAND) &&
                          subj_this_card(self, trig, extra, list));
        else if (ev == L2E2_EV_INTERCEPT_COL && g_l2e2_icpt_ok)
            r = l2e2_intercept_match(self, trig, extra, list);
        else if ((ev == L2E2_EV_SOUL_FROM_HAND || ev == L2E2_EV_SOUL_HAND_MAIN) && g_l2e2_soul_ok)
            r = l2e2_soul_match(self, trig, ev, extra, list);
        else if (ev == L2E2_EV_RC_FROM_SOUL && g_l2e2_rcsoul_ok)
            r = l2e2_rc_soul_match(self, trig, extra, list);
        /* v10.6.70: an AUTO of a card that left an RC is checked through the RC's left-field snapshot; "call this
         * card" (Rocclark from the soul, Embeliell from the drop) needs the game's own snapshot bump (see header) */
        if (r && ev >= L2E2_EV_SOUL_FROM_HAND && ev <= L2E2_EV_RC_FROM_SOUL) {
            e11_follow_move(self, ev, "this card");
            e11_follow_move(extra, ev, "event card");
        }
    })
    return r;                                          /* 615-619 (reserved): never */
}

/* ---- install: layout checks only ---------------------------------------------------------------------------- */
static int l2e2_call_to(uintptr_t site, uintptr_t target)
{
    uint8_t *p = RVA(site);
    return p[0] == 0xE8 && p + 5 + *(int32_t *)(p + 1) == RVA(target);
}

static void install_lbt02_e2(void)
{
    static const uint8_t gc6_bytes[] = {0xba, 0x06, 0x00, 0x00, 0x00, 0x4c, 0x8b, 0xc3, 0x0f, 0xb7, 0xcf, 0x4c, 0x8b, 0xf0,
                                        0xe8};                                                    /* 0x140316054: fire 6 */
    static const uint8_t gcprev_bytes[] = {0x66, 0x83, 0x7b, 0x12, 0x09};                         /* 0x140316077: 283 = from hand */
    static const uint8_t rc180_bytes[] = {0x0f, 0xb7, 0x43, 0x12, 0x66, 0x83, 0xe8, 0x08, 0x66, 0x83, 0xf8, 0x01, 0x77, 0x10,
                                          0xba, 0xb4, 0x00, 0x00, 0x00};                          /* 0x1403155e6: 180 = deck/hand */
    static const uint8_t zone_bytes[] = {0x0f, 0xb7, 0x41, 0x20, 0x66, 0x89, 0x51, 0x20, 0x66, 0x85, 0xc0, 0x74, 0x0a, 0x66,
                                         0x83, 0xf8, 0x17, 0x74, 0x04, 0x66, 0x89, 0x41, 0x22, 0xc3}; /* 0x140119760 card_set_zone */
    static const uint8_t refresh_bytes[] = {0x48, 0x8d, 0x8b, 0x40, 0x01, 0x00, 0x00, 0x33, 0xd2, 0xe8};   /* 0x140332b4d */
    static const uint8_t ev26_bytes[] = {0x48, 0x63, 0xc6, 0xba, 0x1a, 0x00, 0x00, 0x00, 0x48, 0x69, 0xf8, 0x98, 0x0b, 0x00,
                                         0x00, 0x48, 0x03, 0xbb, 0x58, 0x01, 0x00, 0x00, 0x4c, 0x8b, 0xc7, 0x0f, 0xb7, 0x4f,
                                         0x04, 0xe8};                                             /* 0x140332b65: fire 26 */
    static const uint8_t ev91_bytes[] = {0x0f, 0xb7, 0x4f, 0x12, 0xe8};                           /* 0x140332b87: +0x12 back row */
    static const uint8_t column_bytes[] = {0x48, 0x8b, 0xc4, 0x48, 0x89, 0x58, 0x08, 0x48, 0x89, 0x70, 0x10, 0x57};
                                                                                                  /* 0x140126260 */
    static const uint8_t soulref_bytes[] = {0x48, 0x8d, 0x8f, 0x40, 0x01, 0x00, 0x00, 0x33, 0xd2, 0x44, 0x8b, 0xe0, 0xe8};
                                                                                                  /* 0x140335715 */
    static const uint8_t soul264_bytes[] = {0x66, 0x83, 0x7b, 0x12, 0x09, 0x75, 0x11, 0xba, 0x08, 0x01, 0x00, 0x00, 0x4c,
                                            0x8b, 0xc3, 0x41, 0x0f, 0xb7, 0xcf, 0xe8};            /* 0x140335af0: fire 264 */
    static const uint8_t src_bytes[] = {0x48, 0x8d, 0x41, 0x10, 0xc3};                            /* 0x1400b1c70 */
    static const uint8_t onvc_bytes[] = {0x40, 0x53, 0x48, 0x83, 0xec, 0x20, 0x83, 0xb9, 0x24, 0x03, 0x00, 0x00, 0x01};
                                                                                                  /* 0x14011a380 */
    static const uint8_t c356_bytes[] = {0x48, 0x83, 0xb8, 0xd0, 0x00, 0x00, 0x00, 0x00, 0x0f, 0x84};   /* 0x1402d592e */
    static const uint8_t tfa_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x6c, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24,
                                        0x18};                                                    /* 0x1400b2510 */
    static const uint8_t rcowner_bytes[] = {0x0f, 0xb7, 0x7a, 0x04, 0x48, 0x8b, 0xda};            /* 0x14031536a: di = owner */
    static const uint8_t rcsrc_bytes[] = {0x49, 0x8b, 0xc8, 0xe8};                                /* 0x1403156c2: source */
    static const uint8_t rcvc_bytes[] = {0x48, 0x8b, 0xce, 0xe8};                                 /* 0x14031570b: on VC */
    static const uint8_t rc190_bytes[] = {0x66, 0x83, 0x7b, 0x12, 0x0a, 0x75, 0x13, 0xba, 0xbe, 0x00, 0x00, 0x00, 0x4c, 0x8b,
                                          0xce, 0x4c, 0x8b, 0xc3, 0x0f, 0xb7, 0xcf, 0xe8};        /* 0x14031578d: fire 190 */
    l2e2_same_column = (L2E2ColumnFn)RVA(0x140126260);
    l2e2_trig_filter = (L2E2TrigFilterFn)RVA(0x1400b2510);
    l2e2_src_on_vc = (RecTestFn)RVA(0x14011a380);
    g_l2e2_gc_ok = memcmp(RVA(0x140316054), gc6_bytes, sizeof gc6_bytes) == 0 && l2e2_call_to(0x140316062, 0x140313080) &&
                   memcmp(RVA(0x140316077), gcprev_bytes, sizeof gcprev_bytes) == 0 &&
                   memcmp(RVA(0x1403155e6), rc180_bytes, sizeof rc180_bytes) == 0 &&
                   memcmp(RVA(0x140119760), zone_bytes, sizeof zone_bytes) == 0 &&
                   l2e2_call_to(0x140334b6c, 0x140315fd0) && l2e2_call_to(0x1400ec047, 0x140315fd0);
    g_l2e2_icpt_ok = memcmp(RVA(0x140332b4d), refresh_bytes, sizeof refresh_bytes) == 0 &&
                     l2e2_call_to(0x140332b56, 0x14016b570) &&
                     memcmp(RVA(0x140332b65), ev26_bytes, sizeof ev26_bytes) == 0 && l2e2_call_to(0x140332b82, 0x140313080) &&
                     memcmp(RVA(0x140332b87), ev91_bytes, sizeof ev91_bytes) == 0 && l2e2_call_to(0x140332b8b, 0x140125fc0) &&
                     memcmp(RVA(0x140119760), zone_bytes, sizeof zone_bytes) == 0 &&
                     memcmp(RVA(0x140126260), column_bytes, sizeof column_bytes) == 0 &&
                     memcmp(RVA(0x1400b2510), tfa_bytes, sizeof tfa_bytes) == 0;
    g_l2e2_soul_ok = memcmp(RVA(0x140335715), soulref_bytes, sizeof soulref_bytes) == 0 &&
                     l2e2_call_to(0x140335721, 0x14016b570) &&
                     memcmp(RVA(0x140335af0), soul264_bytes, sizeof soul264_bytes) == 0 &&
                     l2e2_call_to(0x140335b03, 0x140313080) && l2e2_call_to(0x140335ae7, 0x14011a2a0) &&
                     memcmp(RVA(0x1400b1c70), src_bytes, sizeof src_bytes) == 0 &&
                     memcmp(RVA(0x14011a380), onvc_bytes, sizeof onvc_bytes) == 0 &&
                     memcmp(RVA(0x1402d592e), c356_bytes, sizeof c356_bytes) == 0 &&
                     l2e2_call_to(0x1402d5929, 0x1400b1c70) && l2e2_call_to(0x1402d594d, 0x14011a380) &&
                     memcmp(RVA(0x1400b2510), tfa_bytes, sizeof tfa_bytes) == 0;
    g_l2e2_rcsoul_ok = memcmp(RVA(0x14031536a), rcowner_bytes, sizeof rcowner_bytes) == 0 &&
                       memcmp(RVA(0x1403156c2), rcsrc_bytes, sizeof rcsrc_bytes) == 0 &&
                       l2e2_call_to(0x1403156c5, 0x1400b1c70) &&
                       memcmp(RVA(0x14031570b), rcvc_bytes, sizeof rcvc_bytes) == 0 &&
                       l2e2_call_to(0x14031570e, 0x14011a380) &&
                       memcmp(RVA(0x14031578d), rc190_bytes, sizeof rc190_bytes) == 0 &&
                       l2e2_call_to(0x1403157a2, 0x140312ed0) &&
                       memcmp(RVA(0x1400b1c70), src_bytes, sizeof src_bytes) == 0 &&
                       memcmp(RVA(0x14011a380), onvc_bytes, sizeof onvc_bytes) == 0 &&
                       memcmp(RVA(0x1400b2510), tfa_bytes, sizeof tfa_bytes) == 0;
    elog("DZ-LBT02 E2: event 610 (GC from hand/deck) %s, 611 (intercept in this column) %s, 612/613 (soul from hand by "
         "your vanguard) %s, 614 (RC from soul by your vanguard) %s", g_l2e2_gc_ok ? "on" : "OFF",
         g_l2e2_icpt_ok ? "on" : "OFF", g_l2e2_soul_ok ? "on" : "OFF", g_l2e2_rcsoul_ok ? "on" : "OFF");
}

/* ---- self test ------------------------------------------------------------------------------------------------ */
static int t_l2_core_n, t_l2_core_evs[4], t_l2_subj_r = 1, t_l2_filter_r = 1, t_l2_filter_n, t_l2_onvc_r = 1;
static uint16_t t_l2_core_player;
static uint8_t *t_l2_core_card;
static void *t_l2_core_list, *t_l2_filter_list;
static uint64_t t_l2_core(uint16_t p, uint16_t ev, uint8_t *card, void *list)
{
    if (t_l2_core_n < 4) t_l2_core_evs[t_l2_core_n] = ev;
    t_l2_core_n++; t_l2_core_player = p; t_l2_core_card = card; t_l2_core_list = list;
    return 0;
}
static uint8_t t_l2_subj(uint8_t *self, uint8_t *trig, uint8_t *extra, void *list)
{
    (void)trig; (void)list;
    return (uint8_t)(t_l2_subj_r && extra && LIVE(extra) == LIVE(self));
}
static uint8_t t_l2_filter(void *list, uint8_t *filters)
{
    (void)filters; t_l2_filter_n++; t_l2_filter_list = list; return (uint8_t)t_l2_filter_r;
}
static uint8_t t_l2_onvc(uint8_t *rec) { return (uint8_t)(t_l2_onvc_r && POS(rec) == 1); }
static uint8_t t_l2_disp_orig(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    (void)self; (void)trig; (void)ev; (void)extra; (void)list; return 0;
}

static void self_test_lbt02_e2(void)
{
    static uint8_t g[0x4000], self[REC_SIZE], extra[REC_SIZE], trig[0x40], list[0x20], live_self[0x100], live_x[0x100],
        live_src[0x100];
    FireCoreFn fc0 = firecore_orig; DispFn dp0 = disp_orig; SubjFn sj0 = subj_this_card;
    L2E2TrigFilterFn tf0 = l2e2_trig_filter; RecTestFn ov0 = l2e2_src_on_vc;
    static uint8_t srclist[0x20], srcrec[REC_SIZE];
    int gc0 = g_l2e2_gc_ok, ic0 = g_l2e2_icpt_ok, so0 = g_l2e2_soul_ok, rs0 = g_l2e2_rcsoul_ok, i;
    uint16_t ev;
    elog("self test: DZ-LBT02 E2 (events 610-614)");
    CHECK(g_l2e2_gc_ok && g_l2e2_icpt_ok && g_l2e2_soul_ok && g_l2e2_rcsoul_ok,
          "DZ-LBT02 E2: GC placed / intercept / put-into-soul / RC placed game code checked (events 610-614 on)");
    /* the game's own column test on the mapped image (pure code for positions 1-6) */
    CHECK(l2e2_same_column(0, 5, 0, 3) && l2e2_same_column(0, 3, 0, 5) && l2e2_same_column(0, 6, 0, 4) &&
          l2e2_same_column(0, 2, 0, 1) && !l2e2_same_column(0, 5, 0, 4) && !l2e2_same_column(0, 3, 0, 4) &&
          !l2e2_same_column(0, 2, 0, 3) && !l2e2_same_column(0, 6, 0, 3),
          "DZ-LBT02 E2: the game's column test 0x140126260 ({1,2} {3,5} {4,6})");

    firecore_orig = t_l2_core; disp_orig = t_l2_disp_orig; subj_this_card = t_l2_subj; l2e2_trig_filter = t_l2_filter;
    l2e2_src_on_vc = t_l2_onvc;
    g_l2e2_gc_ok = g_l2e2_icpt_ok = g_l2e2_soul_ok = g_l2e2_rcsoul_ok = 1;
    memset(g, 0, sizeof g); g_test_game = g;
    memset(self, 0, sizeof self); memset(extra, 0, sizeof extra); memset(trig, 0, sizeof trig); memset(list, 0, sizeof list);
    LIVE(self) = live_self; LIVE(extra) = live_x; OWNER(self) = 0; OWNER(extra) = 0;

#define T_L2_FIRE(e, pos, prev) (POS(extra) = (pos), PREV_POS(extra) = (prev), t_l2_core_n = 0, \
                                 memset(t_l2_core_evs, 0, sizeof t_l2_core_evs), lbt02_e2_event(0, (e), extra, list), t_l2_core_n)
    /* 610: after 6, GC from deck or hand */
    CHECK(T_L2_FIRE(6, 7, 8) == 1 && t_l2_core_evs[0] == 610 && t_l2_core_card == extra && t_l2_core_list == list &&
          t_l2_core_player == 0 && T_L2_FIRE(6, 7, 9) == 1 && t_l2_core_evs[0] == 610,
          "610 after 6 for a guardian from the deck (8) or the hand (9), same player, event card and list");
    CHECK(T_L2_FIRE(6, 7, 3) == 0 && T_L2_FIRE(6, 7, 11) == 0 && T_L2_FIRE(6, 7, 17) == 0 && T_L2_FIRE(6, 3, 8) == 0,
          "610: not from an RC (intercept), the drop or the order zone; only on GC");
    /* 611: after 26, interceptor on GC that left an RC */
    CHECK(T_L2_FIRE(26, 7, 3) == 1 && t_l2_core_evs[0] == 611 && T_L2_FIRE(26, 7, 5) == 1 && t_l2_core_evs[0] == 611,
          "611 after 26 for an interceptor on GC that left an RC (front or back row)");
    CHECK(T_L2_FIRE(26, 7, 9) == 0 && T_L2_FIRE(26, 3, 3) == 0 && T_L2_FIRE(6, 7, 4) == 0,
          "611: not without an RC as previous position, not off GC, not after 6");
    /* 612 / 613: after 264, soul from hand; 613 only in the owner's main phase */
    TURN_PLAYER(g) = 0; PHASE(g) = 4;
    CHECK(T_L2_FIRE(264, 10, 9) == 2 && t_l2_core_evs[0] == 612 && t_l2_core_evs[1] == 613,
          "612 + 613 after 264 for a card put into soul from hand in its owner's main phase");
    PHASE(g) = 5;
    CHECK(T_L2_FIRE(264, 10, 9) == 1 && t_l2_core_evs[0] == 612, "612 only in the battle phase");
    PHASE(g) = 4; TURN_PLAYER(g) = 1;
    CHECK(T_L2_FIRE(264, 10, 9) == 1 && t_l2_core_evs[0] == 612, "612 only in the opponent's main phase");
    TURN_PLAYER(g) = 0;
    CHECK(T_L2_FIRE(264, 10, 3) == 0 && T_L2_FIRE(264, 10, 8) == 0 && T_L2_FIRE(264, 11, 9) == 0 &&
          T_L2_FIRE(212, 10, 9) == 0 && T_L2_FIRE(356, 10, 9) == 0,
          "612/613: not from an RC or the deck, not into the drop, only after 264");
    /* 614: after 190, placed on RC from the soul */
    CHECK(T_L2_FIRE(190, 3, 10) == 1 && t_l2_core_evs[0] == 614 && t_l2_core_list == list && T_L2_FIRE(190, 6, 10) == 1,
          "614 after 190 for a unit placed on an RC from the soul (same list = [source])");
    CHECK(T_L2_FIRE(190, 3, 11) == 0 && T_L2_FIRE(190, 7, 10) == 0 && T_L2_FIRE(190, 1, 10) == 0 && T_L2_FIRE(157, 3, 10) == 0,
          "614: not from the drop, not on GC / VC, only after 190");
    CHECK(T_L2_FIRE(610, 7, 8) == 0 && T_L2_FIRE(611, 7, 3) == 0 && T_L2_FIRE(612, 10, 9) == 0 && T_L2_FIRE(613, 10, 9) == 0 &&
          T_L2_FIRE(614, 3, 10) == 0, "610-614 never re-fire themselves");
    LIVE(extra) = NULL;
    CHECK(T_L2_FIRE(6, 7, 8) == 0 && T_L2_FIRE(26, 7, 3) == 0, "no live card -> nothing fired");
    LIVE(extra) = live_x;
    POS(extra) = 7; PREV_POS(extra) = 8; t_l2_core_n = 0;
    firecore_hook(0, 6, extra, list);
    CHECK(t_l2_core_n >= 2 && t_l2_core_evs[0] == 6 && t_l2_core_evs[t_l2_core_n - 1] == 610,
          "610 through the event core hook (the game's 6 first)");
    g_l2e2_gc_ok = g_l2e2_icpt_ok = g_l2e2_soul_ok = g_l2e2_rcsoul_ok = 0;
    CHECK(T_L2_FIRE(6, 7, 8) == 0 && T_L2_FIRE(26, 7, 3) == 0 && T_L2_FIRE(264, 10, 9) == 0 && T_L2_FIRE(190, 3, 10) == 0,
          "events off when the layout checks failed");
    g_l2e2_gc_ok = g_l2e2_icpt_ok = g_l2e2_soul_ok = g_l2e2_rcsoul_ok = 1;
#undef T_L2_FIRE

    /* dispatch 610: this card, on GC from deck / hand */
    *(uint16_t *)(trig + 0xC) = 610; LIVE(extra) = live_self; POS(extra) = 7; PREV_POS(extra) = 8; t_l2_subj_r = 1;
    CHECK(lbt02_e2_dispatch(self, trig, 610, extra, list) == 1 && disp_hook(self, trig, 610, extra, list) == 1,
          "610: this card put on GC from the deck (also through the dispatcher hook)");
    PREV_POS(extra) = 9;
    CHECK(lbt02_e2_dispatch(self, trig, 610, extra, list) == 1, "610: this card put on GC from the hand");
    PREV_POS(extra) = 4;
    CHECK(lbt02_e2_dispatch(self, trig, 610, extra, list) == 0, "610: not when it came from an RC");
    PREV_POS(extra) = 8; LIVE(extra) = live_x;
    CHECK(lbt02_e2_dispatch(self, trig, 610, extra, list) == 0, "610: another card does not match (this card only)");
    LIVE(extra) = live_self; t_l2_subj_r = 0;
    CHECK(lbt02_e2_dispatch(self, trig, 610, extra, list) == 0, "610: subject_this_card itself must match (filters)");
    t_l2_subj_r = 1;

    /* dispatch 611: your other unit intercepts from an RC in this unit's column */
    *(uint16_t *)(trig + 0xC) = 611; LIVE(extra) = live_x; OWNER(extra) = 0; POS(extra) = 7; PREV_POS(extra) = 3;
    POS(self) = 5; t_l2_filter_r = 1; t_l2_filter_n = 0; t_l2_filter_list = NULL;
    CHECK(lbt02_e2_dispatch(self, trig, 611, extra, list) == 1 && t_l2_filter_n == 1 && t_l2_filter_list == list &&
          disp_hook(self, trig, 611, extra, list) == 1,
          "611: front-left interceptor, this unit back-left (same column); trigger filters on the interceptor's list");
    POS(self) = 3; PREV_POS(extra) = 5;
    CHECK(lbt02_e2_dispatch(self, trig, 611, extra, list) == 1, "611: back-row intercept (ability) in front of this unit");
    POS(self) = 6; PREV_POS(extra) = 4;
    CHECK(lbt02_e2_dispatch(self, trig, 611, extra, list) == 1, "611: right column (4 / 6)");
    POS(self) = 5; PREV_POS(extra) = 4;
    CHECK(lbt02_e2_dispatch(self, trig, 611, extra, list) == 0, "611: an interceptor from another column does not match");
    PREV_POS(extra) = 3; POS(self) = 7;
    CHECK(lbt02_e2_dispatch(self, trig, 611, extra, list) == 0, "611: this unit must be on an RC");
    POS(self) = 1;
    CHECK(lbt02_e2_dispatch(self, trig, 611, extra, list) == 0, "611: not on VC");
    POS(self) = 5; OWNER(extra) = 1;
    CHECK(lbt02_e2_dispatch(self, trig, 611, extra, list) == 0, "611: the opponent's unit does not match");
    OWNER(extra) = 0; LIVE(extra) = live_self;
    CHECK(lbt02_e2_dispatch(self, trig, 611, extra, list) == 0, "611: this unit itself does not match (another RC)");
    LIVE(extra) = live_x; PREV_POS(extra) = 9;
    CHECK(lbt02_e2_dispatch(self, trig, 611, extra, list) == 0, "611: the interceptor must have left an RC");
    PREV_POS(extra) = 3; POS(extra) = 3;
    CHECK(lbt02_e2_dispatch(self, trig, 611, extra, list) == 0, "611: the interceptor must be on GC");
    POS(extra) = 7; t_l2_filter_r = 0;
    CHECK(lbt02_e2_dispatch(self, trig, 611, extra, list) == 0, "611: failing trigger filters do not match");
    t_l2_filter_r = 1;
    CHECK(lbt02_e2_dispatch(self, trig, 611, extra, NULL) == 1, "611: no list + no trigger filters = match");
    *(int32_t *)(trig + 0x14) = 1;
    CHECK(lbt02_e2_dispatch(self, trig, 611, extra, NULL) == 0, "611: no list + trigger filters = no match");
    *(int32_t *)(trig + 0x14) = 0;

    /* dispatch 612 / 613: your card into soul from hand by your vanguard's ability */
    memset(EFFECT_SRC(g), 0, REC_SIZE);
    LIVE(EFFECT_SRC(g)) = live_src; OWNER(EFFECT_SRC(g)) = 0; POS(EFFECT_SRC(g)) = 1;
    OWNER(extra) = 0; POS(extra) = 10; PREV_POS(extra) = 9; POS(self) = 11;              /* Embeliell in the drop */
    TURN_PLAYER(g) = 0; PHASE(g) = 4; t_l2_onvc_r = 1; t_l2_filter_r = 1;
    for (ev = 612; ev <= 613; ev++) {
        *(uint16_t *)(trig + 0xC) = ev;
        CHECK(lbt02_e2_dispatch(self, trig, ev, extra, list) == 1 && disp_hook(self, trig, ev, extra, list) == 1,
              ev == 612 ? "612: your card from hand into soul by your vanguard's ability" :
                          "613: the same in your main phase");
    }
    PHASE(g) = 5;
    CHECK(lbt02_e2_dispatch(self, trig, 612, extra, list) == 1 && lbt02_e2_dispatch(self, trig, 613, extra, list) == 0,
          "613: not in the battle phase (612 still matches)");
    PHASE(g) = 4; TURN_PLAYER(g) = 1;
    CHECK(lbt02_e2_dispatch(self, trig, 613, extra, list) == 0, "613: not in the opponent's main phase");
    TURN_PLAYER(g) = 0; POS(EFFECT_SRC(g)) = 4;
    CHECK(lbt02_e2_dispatch(self, trig, 613, extra, list) == 0, "612/613: a rear-guard's ability does not count");
    POS(EFFECT_SRC(g)) = 1; OWNER(EFFECT_SRC(g)) = 1;
    CHECK(lbt02_e2_dispatch(self, trig, 613, extra, list) == 0, "612/613: the opponent's vanguard does not count");
    OWNER(EFFECT_SRC(g)) = 0; LIVE(EFFECT_SRC(g)) = NULL;
    CHECK(lbt02_e2_dispatch(self, trig, 613, extra, list) == 0, "612/613: no resolving ability (rules) does not count");
    LIVE(EFFECT_SRC(g)) = live_src; t_l2_onvc_r = 0;
    CHECK(lbt02_e2_dispatch(self, trig, 613, extra, list) == 0, "612/613: the game's 'source on VC' test must pass");
    t_l2_onvc_r = 1; PREV_POS(extra) = 8;
    CHECK(lbt02_e2_dispatch(self, trig, 613, extra, list) == 0, "612/613: not from the deck");
    PREV_POS(extra) = 3;
    CHECK(lbt02_e2_dispatch(self, trig, 613, extra, list) == 0, "612/613: not from an RC");
    PREV_POS(extra) = 9; POS(extra) = 11;
    CHECK(lbt02_e2_dispatch(self, trig, 613, extra, list) == 0, "612/613: the card must be in the soul");
    POS(extra) = 10; OWNER(extra) = 1;
    CHECK(lbt02_e2_dispatch(self, trig, 613, extra, list) == 0, "612/613: the opponent's card does not count");
    OWNER(extra) = 0; t_l2_filter_r = 0;
    CHECK(lbt02_e2_dispatch(self, trig, 613, extra, list) == 0, "612/613: trigger filters on the card (e.g. \"Coral\")");
    t_l2_filter_r = 1; g_l2e2_soul_ok = 0;
    CHECK(lbt02_e2_dispatch(self, trig, 613, extra, list) == 0, "612/613 off when the layout check failed");
    g_l2e2_soul_ok = 1;

    /* dispatch 614: your unit placed on RC from soul by your vanguard's ability; filters on the source */
    memset(srclist, 0, sizeof srclist); memset(srcrec, 0, sizeof srcrec);
    *(int32_t *)(srclist + 0xC) = 1; *(uint8_t **)(srclist + 0x18) = srcrec;
    LIVE(srcrec) = live_src; OWNER(srcrec) = 0; POS(srcrec) = 1;
    *(uint16_t *)(trig + 0xC) = 614; LIVE(extra) = live_x; OWNER(extra) = 0; POS(extra) = 4; PREV_POS(extra) = 10;
    POS(self) = 10; t_l2_onvc_r = 1; t_l2_filter_r = 1; t_l2_filter_n = 0; t_l2_filter_list = NULL;  /* Rocclark in the soul */
    CHECK(lbt02_e2_dispatch(self, trig, 614, extra, srclist) == 1 && t_l2_filter_n == 1 && t_l2_filter_list == srclist &&
          disp_hook(self, trig, 614, extra, srclist) == 1,
          "614: your unit placed on RC from soul by your vanguard's ability; trigger filters on the [source] list");
    t_l2_filter_r = 0;
    CHECK(lbt02_e2_dispatch(self, trig, 614, extra, srclist) == 0,
          "614: the source's trigger filters (\"LeVre SoeurS\", grade >= 3) must pass");
    t_l2_filter_r = 1; POS(srcrec) = 3;
    CHECK(lbt02_e2_dispatch(self, trig, 614, extra, srclist) == 0, "614: a rear-guard's ability does not count");
    POS(srcrec) = 1; OWNER(srcrec) = 1;
    CHECK(lbt02_e2_dispatch(self, trig, 614, extra, srclist) == 0, "614: the opponent's vanguard does not count");
    OWNER(srcrec) = 0; LIVE(srcrec) = NULL;
    CHECK(lbt02_e2_dispatch(self, trig, 614, extra, srclist) == 0, "614: a source without a live card does not count");
    LIVE(srcrec) = live_src; t_l2_onvc_r = 0;
    CHECK(lbt02_e2_dispatch(self, trig, 614, extra, srclist) == 0, "614: the game's 'source on VC' test must pass");
    t_l2_onvc_r = 1; PREV_POS(extra) = 11;
    CHECK(lbt02_e2_dispatch(self, trig, 614, extra, srclist) == 0, "614: not from the drop");
    PREV_POS(extra) = 10; POS(extra) = 7;
    CHECK(lbt02_e2_dispatch(self, trig, 614, extra, srclist) == 0, "614: the unit must be on an RC");
    POS(extra) = 2; OWNER(extra) = 1;
    CHECK(lbt02_e2_dispatch(self, trig, 614, extra, srclist) == 0, "614: the opponent's unit does not count");
    OWNER(extra) = 0;
    CHECK(lbt02_e2_dispatch(self, trig, 614, extra, srclist) == 1, "614: back-centre RC (2) counts");
    *(int32_t *)(srclist + 0xC) = 0;
    CHECK(lbt02_e2_dispatch(self, trig, 614, extra, srclist) == 0 && lbt02_e2_dispatch(self, trig, 614, extra, NULL) == 0,
          "614: no source in the list -> no match");
    *(int32_t *)(srclist + 0xC) = 1; g_l2e2_rcsoul_ok = 0;
    CHECK(lbt02_e2_dispatch(self, trig, 614, extra, srclist) == 0, "614 off when the layout check failed");
    g_l2e2_rcsoul_ok = 1;

    {   /* v10.6.70: an AUTO found through an RC's left-field snapshot follows its card (the game's bump, as 540) */
        RecTestFn c0 = e11_rec_current, p0 = e11_rec_same_pos, l0 = e11_rec_left_field;
        int fok = g_e11_follow_ok;
        e11_rec_current = t11_cur; e11_rec_same_pos = t11_same_pos; e11_rec_left_field = t11_left; g_e11_follow_ok = 1;
        t11_left_ok = 1;
        *(uint32_t *)(live_self + 0x60) = 6; *(uint16_t *)(live_self + 0x20) = 10;   /* Rocclark now in the soul, v6 */
        POS(self) = 3; *(uint32_t *)(self + 0xC) = 5;                                /* her RC snapshot, v5 */
        *(uint32_t *)(live_x + 0x60) = 2; *(uint16_t *)(live_x + 0x20) = 2; *(uint32_t *)(extra + 0xC) = 2;  /* placed */
        CHECK(lbt02_e2_dispatch(self, trig, 614, extra, srclist) == 1 && *(uint32_t *)(self + 0xC) == 6 && POS(self) == 3 &&
              *(uint32_t *)(extra + 0xC) == 2,
              "614, Rocclark checked through her old RC snapshot: instance 5 -> 6 ('call this card' finds her in the "
              "soul), position left as the game leaves it, the placed unit's fresh record untouched");
        CHECK(lbt02_e2_dispatch(self, trig, 614, extra, srclist) == 1 && *(uint32_t *)(self + 0xC) == 6,
              "614: a second trigger of the same record does not bump twice");
        *(uint32_t *)(self + 0xC) = 5; t_l2_filter_r = 0;
        CHECK(lbt02_e2_dispatch(self, trig, 614, extra, srclist) == 0 && *(uint32_t *)(self + 0xC) == 5,
              "614: no match -> the record is left alone");
        t_l2_filter_r = 1; t11_left_ok = 0;
        CHECK(lbt02_e2_dispatch(self, trig, 614, extra, srclist) == 1 && *(uint32_t *)(self + 0xC) == 5,
              "614: not a left-field snapshot (0x14011a190 false) -> left alone");
        t11_left_ok = 1; g_e11_follow_ok = 0;
        CHECK(lbt02_e2_dispatch(self, trig, 614, extra, srclist) == 1 && *(uint32_t *)(self + 0xC) == 5,
              "614: bump off when its byte check failed (match unchanged)");
        g_e11_follow_ok = 1; POS(self) = 10; *(uint32_t *)(self + 0xC) = 6;
        CHECK(lbt02_e2_dispatch(self, trig, 614, extra, srclist) == 1 && *(uint32_t *)(self + 0xC) == 6,
              "614: a fresh soul record (already current) is left alone");
        /* 613: Embeliell retired from RC 4 to the drop, then a Coral card goes from hand into soul */
        *(uint16_t *)(trig + 0xC) = 613; *(uint16_t *)(live_self + 0x20) = 11; POS(self) = 4; *(uint32_t *)(self + 0xC) = 5;
        LIVE(extra) = live_x; OWNER(extra) = 0; POS(extra) = 10; PREV_POS(extra) = 9;
        *(uint16_t *)(live_x + 0x20) = 10; TURN_PLAYER(g) = 0; PHASE(g) = 4;
        CHECK(lbt02_e2_dispatch(self, trig, 613, extra, list) == 1 && *(uint32_t *)(self + 0xC) == 6 &&
              *(uint32_t *)(extra + 0xC) == 2,
              "613, Embeliell checked through her old RC snapshot: instance 5 -> 6 ('call this card' finds her in the drop)");
        *(uint32_t *)(self + 0xC) = 5;
        CHECK(lbt02_e2_dispatch(self, trig, 612, extra, list) == 1 && *(uint32_t *)(self + 0xC) == 6, "612: the same bump");
        g_e11_follow_ok = fok; e11_rec_current = c0; e11_rec_same_pos = p0; e11_rec_left_field = l0; t11_left_ok = 0;
        *(uint32_t *)(live_self + 0x60) = 0; *(uint16_t *)(live_self + 0x20) = 0; *(uint32_t *)(live_x + 0x60) = 0;
        *(uint16_t *)(live_x + 0x20) = 0; *(uint32_t *)(self + 0xC) = 0; *(uint32_t *)(extra + 0xC) = 0; POS(self) = 10;
    }

    /* reserved */
    for (i = 615; i <= L2E2_EV_LAST; i++) {
        *(uint16_t *)(trig + 0xC) = (uint16_t)i;
        if (lbt02_e2_dispatch(self, trig, (uint16_t)i, extra, list) || disp_hook(self, trig, (uint16_t)i, extra, list)) break;
    }
    CHECK(i > L2E2_EV_LAST, "615-619 (reserved) never match");

    g_test_game = NULL; g_l2e2_logs = 0;
    firecore_orig = fc0; disp_orig = dp0; subj_this_card = sj0; l2e2_trig_filter = tf0; l2e2_src_on_vc = ov0;
    g_l2e2_gc_ok = gc0; g_l2e2_icpt_ok = ic0; g_l2e2_soul_ok = so0; g_l2e2_rcsoul_ok = rs0;
}
