/* ---- Collab worker QQ (for v10.6.96): The Quintessential Quintuplets, D-BT12/EX01-EX31 + D-PR/573 -----------------
 * #included by vgdd2_engine.c after lbt02_e5.c. Numbers of QQ: events 665-679, conditions 1225-1239, actions 605-619,
 * statuses 555-559, dynamic 197-198 (+ 205-209), history 300-304, filters 180-184, select places 60-61, cost places
 * 83-85, event high half 0x10F. USED: events 665 666 667, event high half 0x10F, condition 1225, actions 605 606,
 * dynamic numbers 197 198 205 206. Everything else is reserved and keeps the game's default (events 668-679 never
 * match, conditions 1226-1239 are false, actions 607-619 go to the game's dispatcher = nothing, numbers 207-209 are
 * returned as they are; no status / history / filter / place code exists here).
 *
 * "Memory" (CR 17.14) is the order zone of a player who has the crest "The Quintuplets' Memories" (D-BT12/EX31, card
 * 18071) in the crest zone: the cards really sit in the order zone (position 17; the game puts unit cards there for
 * its own cards too, D-BT08/044), so "N or more <Quintuplet> with different card names in your memory" is the game's
 * condition kind 72 on zone 0x490001 + race filter, and "put into memory" is its action 84 with the effect condition
 * "you have the crest" (cond_zone 0x480001, filter 1 = 18071, kind 5). What the game has no value for:
 *
 *   crest CONT 2  "When a card other than <Quintuplet> would be put into your memory, put it into drop instead."
 *              Every card that enters an order zone does so through a fight::FightActPutOrderZone (vtable
 *              0x1408044b0; made by the effect dispatcher's action 84 family 0x1402feee0 and by the rule placement
 *              of a played set order, play_order_update 0x14032575f). Its update 0x1400f0080 is detoured. On the
 *              first frame of state 0 (before the game's own "may this card be put" gate) the cards whose
 *              destination player (record +6) has the crest and that are not race 82 (record filter 7, race or
 *              race2) are the replaced ones:
 *                - all of them (the real case: a set order played, an effect of another card): the act BECOMES the
 *                  game's own fight::FightActPutDrop (vtable 0x1406e02a8): both classes are 0x1A0 bytes, built by
 *                  the same base constructors (0x1400c6240 / 0x1400c68a0 / 0x1400c65d0) with the same six-state
 *                  layout, and play_order_update builds either one from the same arguments, so swapping the
 *                  vtable before the first state runs gives exactly the game's "put into drop" (its events,
 *                  history and visuals; nothing "put into the order zone" is fired or recorded);
 *                - some of them (no card of the game can do this: every "put into memory" effect chooses
 *                  <Quintuplet> cards and no other order-zone effect can choose one): they are taken off the list,
 *                  the act puts the rest into the order zone, and when it reaches its last state (5) it is
 *                  loaded with the replaced cards and run once more as a FightActPutDrop.
 *              A replaced card that already lies in a drop zone ("choose a set order from your drop, put it into the
 *              order zone") is only taken off the list: it stays where it is.
 *   action 605   "you win the game" (EX07): CR 1.2.5 = at once, while the effect resolves. The game ends a fight
 *              through each fighter's lost flag (+0x99E0, getter 0x140136100; fight_sequence_update 0x140171bc0
 *              polls it every step: "any lost flag -> fight over", then Fight state 4 picks WIN / LOSE by the flags)
 *              and keeps the reason in game+0x33CE (eFightEndReason from the local side, slot 0). The rule check
 *              (0x1400d7f21) does the same two writes for damage / deck out. 605 sets the lost flag of the opponent
 *              of the effect's player directly (not through fighter_set_lost 0x140136720, whose replay.c detour
 *              records calls from outside the rules as a LOSS event: this loss comes from the fight's own
 *              deterministic resolution, so a replay / a spectator / the other peer repeats it by resolving the same
 *              ability) and the reason WinDamage 1 / LoseDamage 8 (the enum has no "card effect"; only statistics
 *              and the ranked history line read it).
 *   event 665    "at the beginning of your turn" (EX07): CR 9.2.2 = at the start of the stand phase, with a check
 *              timing BEFORE the turn player's cards stand. The game has no such event and its stand phase
 *              (FightStandPhase update 0x1400de9c0: 5 collect -> 6 FightActStand -> 7 FightActPhaseCheckTiming ->
 *              8 end) has one check timing, after the stand. The update is detoured: when it is about to enter
 *              state 5 the first time in a turn, 665 is fired to the turn player (empty event card; dispatcher: it
 *              is that player's turn); if a card's trigger matched, the phase is sent to state 7 first (the game's
 *              own check timing act) and from there back to 5, then on as usual. No trigger matched (every deck
 *              without Yotsuba) -> the phase runs untouched.
 *   event 666    "when this unit's attack does not hit" (EX03, EX04): CR 10.7.1.7, after the hit events. The game
 *              has none (its vintage cards test "if the attack did not hit" at the end of the battle). The damage
 *              step's hit-event state (FightBtlDamageStep state 8 -> 0x1400d1350, which fires 14 / 24 / 30 ... for
 *              each attacked unit whose hit flag battle+0xC08[i] is set) is detoured: after it, if no attacked unit
 *              of this battle was hit, 666 is fired to the attacker's owner with the attacker as the event card
 *              (dispatcher: subject_this_card).
 *   event 667    "when the attack of your <X> does not hit" (EX15): fired with 666; dispatcher = the game's "your
 *              unit" handler 0x1402d7aa0 (trigger filters on the attacker, this unit included).
 *              An attacker that left the field or its circle before the damage step is no attacker any more (state 4
 *              0x1400d1eb0 leaves act +0x1A0 NULL, nothing is compared, CR 10.7.1.2.1); "did not hit" still occurs for
 *              it (CR 10.7.1.7), so both events are then fired with the record the battle keeps of its attacker
 *              (battle +8, what battle_attacker 0x14014df00 validates), as the game fires its events for moved cards.
 *   high half 0x10F on an event: AND "the event card is your unit on (VC)" AND "the resolving ability's card is
 *              yours" (EX10: event 60 "your unit [Stand] by a card's ability" + trigger filter 1 = the vanguard).
 *   cond 1225    (EX06) "this unit was placed on a FRONT ROW (RC)": the ability card's record (the placement record
 *              of the AUTO: +0x10 the circle it is on) is on position 3 or 4 (ePosition: 1 VC, 2 back centre, 3 / 4
 *              front left / right, 5 / 6 back left / right). The game has "placed on a front row (RC)" only as whole
 *              events (133 from hand, 442 in your battle phase), none for "by your card's ability" (event 223). No
 *              subject block: usable as cond_kind too.
 *   action 606   (EX01) note, for the dynamic number 205, the unit chosen by select 0 of this step and its power
 *              now (card_power 0x1401173e0, the game's full current power); put it BEFORE the retire in the same
 *              step, with a target that always exists (0x210000). The note carries WHEN it was made: the turn
 *              (game +0x33DC), the battle number (hist +0xD78, the game's counter for condition kind 11, as
 *              oncebattle.c uses it) and the ability's card (effect source).
 *   number 205   (EX01, power amount) the noted power if the note was made in THIS battle of THIS turn by this
 *              ability's card and the noted unit has left its circle since and now lies in a drop zone (or is a
 *              token back in the token zone) = "the [Power] of the unit retired by this ability"; otherwise 10000
 *              ("If you did not retire a card, increase [Power] by +10000 instead": nothing chosen, cannot be
 *              retired, or the retire was replaced by another move). "When this unit attacks a vanguard" resolves
 *              once per battle, so a note of an earlier attack (same turn or not) can never be read: if the game
 *              ran no effect of step 0 at all (no opponent rear-guard to choose), 205 is 10000.
 *   number 197   (EX07, power amount) 5000 x (the <Quintuplet> in your memory / 2, rounded down).
 *   number 198   (EX09, power amount) 2000 x the cards in your drop.
 *   number 206   (EX31, look count) your vanguard's grade (vanguard record +0x2C, what the game's number 111 reads
 *              for the opponent).
 * 205 / 206 are above modtool's "dynamic number" note (130-199); the resolver passes every value through the hook.
 *
 * THREE NEW function-start detours (nobody hooked them before; prologues memcmp-checked, a mismatch logs and leaves
 * the game's behaviour): 0x1400f0080 FightActPutOrderZone update, 0x1400d1350 damage step hit events, 0x1400de9c0
 * FightStandPhase update. Shared hooks (one marked line each): trigger dispatcher (disp_hook + its marker block),
 * effect dispatcher (eff_hook), numbers (resolve_hook), engine_fight_reset. Everything runs under GUARDED. */

#define QQ_CREST_ID        18071
#define QQ_RACE            82
#define QQ_POS_DROP        11
#define QQ_POS_ORDER       17
#define QQ_POS_CREST       19
#define QQ_POS_TOKEN       21
#define QQ_EV_TURN         665
#define QQ_EV_NOHIT_THIS   666
#define QQ_EV_NOHIT_YOUR   667
#define QQ_EV_LAST         679
#define QQ_MARK_VC         0x10F
#define QQ_COND_FRONT      1225
#define QQ_COND_LAST       1239
#define QQ_ACT_WIN         605
#define QQ_ACT_NOTE        606
#define QQ_ACT_LAST        619
#define QQ_NUM_MEM_PAIRS   197
#define QQ_NUM_DROP        198
#define QQ_NUM_RETIRED     205
#define QQ_NUM_VG_GRADE    206
#define QQ_LOST(f)         ((f)[0x99E0])
#define QQ_SLOT(f)         (*(uint16_t *)((f) + 0x440))
#define QQ_END_REASON(g)   (*(uint16_t *)((g) + 0x33CE))
/* a fighter's zone list of an ePosition (0x140133b60: fighter + 0x470 + position * 0x28; +0xC count, +0x18 live cards) */
#define QQ_ZLIST(f, pos)   ((uint8_t *)(f) + 0x470 + (size_t)(pos) * 0x28)
#define QQ_ZN(l)           (*(int32_t *)((l) + 0xC))
#define QQ_ZCARDS(l)       (*(uint8_t ***)((l) + 0x18))
/* FightAct state machine */
#define QQ_STATE(a)        (*(int32_t *)((a) + 0x110))
#define QQ_NEXT(a)         (*(int32_t *)((a) + 0x114))
#define QQ_SWITCH(a)       ((a)[0x11C])
#define QQ_FRAME(a)        (*(int32_t *)((a) + 0x120))
#define QQ_REC_DEST(r)     (*(uint16_t *)((r) + 6))
/* the battle's record (game + 0x6B0 + 0x60): attacked units +0xBC8 (list), hit flags +0xBFC count / +0xC08 bytes */
#define QQ_BATTLE(g)       ((g) + 0x6B0 + 0x60)
#define QQ_MAX_SPLIT       16

typedef uint64_t (*QqActFn)(uint8_t *act);
static QqActFn qq_putoz_orig, qq_hit_orig, qq_stand_orig;
static void **qq_vt_putoz, **qq_vt_putdrop;     /* 0x1408044b0 / 0x1406e02a8 */
static int g_qq_zone_ok, g_qq_oz_ok, g_qq_win_ok, g_qq_hit_ok, g_qq_stand_ok, g_qq_grade_ok;
static int g_qq_logs;
#define QQ_BATTLE_NO(g)    (*(int32_t *)((g) + 0x6B0 + 0xD78))
static struct { uint8_t *card; uint32_t version; int32_t power; int32_t turn, battle; void *src; int made; } g_qq_note;   /* action 606 */
static struct { uint8_t *act; int n; uint8_t *live[QQ_MAX_SPLIT]; } g_qq_split;                 /* a mixed put */
static struct { int32_t turn; int stage; uint8_t *act; } g_qq_stand = {-1, 0, NULL};            /* event 665 */
static int g_qq_turn_matched;

static void collab_qq_fight_reset(void)
{
    memset(&g_qq_note, 0, sizeof g_qq_note);
    memset(&g_qq_split, 0, sizeof g_qq_split);
    g_qq_stand.turn = -1; g_qq_stand.stage = 0; g_qq_stand.act = NULL;
    g_qq_turn_matched = 0; g_qq_logs = 0;
}

static uint8_t *qq_fighter(uint16_t p)
{
    uint8_t *g = game();
    if (!g || p > 1) return NULL;
    return (uint8_t *)fighter_of(g + (p + 0x1C) * 0x38);
}

/* the player has "The Quintuplets' Memories" in the crest zone = has a memory */
static int qq_has_crest(uint16_t p)
{
    uint8_t *f = qq_fighter(p), *l, **c;
    int i, n;
    if (!f || !g_qq_zone_ok) return 0;
    l = QQ_ZLIST(f, QQ_POS_CREST);
    n = QQ_ZN(l); c = QQ_ZCARDS(l);
    if (n > 64) n = 64;
    for (i = 0; c && i < n; i++)
        if (c[i] && FC_ID(c[i]) == QQ_CREST_ID) return 1;
    return 0;
}

/* <Quintuplet> = race or race2 82, as record filter 7 reads it */
static int qq_is_quint(uint8_t *live)
{
    static uint8_t rec[REC_SIZE + 0x40];
    if (!live) return 0;
    rec_init(rec, live);
    return recpair_hook(rec, 7, QQ_RACE) != 0;
}

/* the <Quintuplet> cards in the player's memory (0 without the crest) */
static int qq_memory_quints(uint16_t p)
{
    uint8_t *f = qq_fighter(p), *l, **c;
    int i, n, k = 0;
    if (!f || !qq_has_crest(p)) return 0;
    l = QQ_ZLIST(f, QQ_POS_ORDER);
    n = QQ_ZN(l); c = QQ_ZCARDS(l);
    if (n > 256) n = 256;
    for (i = 0; c && i < n; i++)
        if (c[i] && qq_is_quint(c[i])) k++;
    return k;
}

/* ---- numbers 197 / 198 / 205 / 206 ------------------------------------------------------------------------------- */
static int qq_retired_power(void *ctx)
{
    uint8_t *g = game(), *c = g_qq_note.card;
    void *me = ctx ? LIVE((uint8_t *)ctx) : NULL;
    uint16_t z;
    if (!g || !c || !g_qq_note.made) return 10000;
    if (g_qq_note.turn != TURN_NO(g) || g_qq_note.battle != QQ_BATTLE_NO(g)) return 10000;   /* an earlier attack's note */
    if (g_qq_note.src && me && g_qq_note.src != me) return 10000;                             /* another card's note */
    z = CARD_ZONE(c);
    if (FC_VERSION(c) == g_qq_note.version && z >= 2 && z <= 6) return 10000;      /* still that rear-guard */
    if (z != QQ_POS_DROP && z != QQ_POS_TOKEN) return 10000;                       /* moved, but not retired */
    return g_qq_note.power;
}

/* From resolve_hook (ctx = record of the ability's card). */
static int collab_qq_number(void *ctx, int value)
{
    int n = value;
    GUARDED("collab QQ number", {
        uint16_t p = ctx ? OWNER((uint8_t *)ctx) : 2;
        if (value == QQ_NUM_MEM_PAIRS) n = 5000 * (qq_memory_quints(p) / 2);
        else if (value == QQ_NUM_DROP) {
            uint8_t *f = qq_fighter(p);
            int k = f && g_qq_zone_ok ? QQ_ZN(QQ_ZLIST(f, QQ_POS_DROP)) : 0;
            n = 2000 * (k < 0 ? 0 : k);
        } else if (value == QQ_NUM_RETIRED) n = qq_retired_power(ctx);
        else if (value == QQ_NUM_VG_GRADE) {
            uint8_t *vc = g_qq_grade_ok ? vanguard_record(p) : NULL;
            n = vc ? *(int32_t *)(vc + 0x2C) : 0;
            if (n < 0 || n > 10) n = 0;
        }
    })
    return n;
}

/* ---- condition 1225 ---------------------------------------------------------------------------------------------- */
/* From cond_hook for kinds 1225-1239 (ctx = record of the ability's card). */
static uint8_t collab_qq_condition(void *ctx, uint16_t kind)
{
    uint8_t r = 0;
    if (!ctx || kind != QQ_COND_FRONT) return 0;
    GUARDED("collab QQ condition 1225", r = (uint8_t)(POS((uint8_t *)ctx) == 3 || POS((uint8_t *)ctx) == 4));
    return r;
}

/* ---- actions 605 / 606 ------------------------------------------------------------------------------------------- */
static void qq_win(uint16_t winner)
{
    uint8_t *g = game(), *lf;
    if (!g || winner > 1 || !g_qq_win_ok) return;
    lf = qq_fighter((uint16_t)(winner ? 0 : 1));
    if (!lf) return;
    QQ_LOST(lf) = 1;
    QQ_END_REASON(g) = (uint16_t)(QQ_SLOT(lf) == 0 ? 8 : 1);            /* LoseDamage / WinDamage, from slot 0's side */
    elog("collab QQ: action 605: player %u wins the game by a card effect (turn %d)", winner, TURN_NO(g));
}

static void qq_note_chosen(void)
{
    uint8_t *g = game(), **lists, *l, *r, *c;
    memset(&g_qq_note, 0, sizeof g_qq_note);
    if (!g) return;
    g_qq_note.made = 1; g_qq_note.turn = TURN_NO(g); g_qq_note.battle = QQ_BATTLE_NO(g);
    g_qq_note.src = LIVE(EFFECT_SRC(g));
    lists = *(uint8_t ***)(g + 0x6B0 + 0xD80 + 0xBB0);                   /* this resolution's chosen lists */
    l = lists ? lists[0] : NULL;
    if (!l || *(int32_t *)(l + 0xC) <= 0) return;
    r = *(uint8_t **)(l + 0x18);
    c = r ? (uint8_t *)LIVE(r) : NULL;
    if (!c || *(uint32_t *)(r + 0xC) != FC_VERSION(c)) return;           /* the game's same-instance test */
    g_qq_note.card = c; g_qq_note.version = FC_VERSION(c); g_qq_note.power = card_power(c);
    if (g_qq_logs++ < 40) elog("collab QQ: action 606: chosen unit %u has power %d", FC_ID(c), g_qq_note.power);
}

/* From eff_hook for actions 605-619: 1 = handled (nothing queued). */
static int collab_qq_effect(int16_t action, uint16_t player)
{
    if (action == QQ_ACT_WIN) { qq_win(player); return 1; }
    if (action == QQ_ACT_NOTE) { qq_note_chosen(); return 1; }
    return 0;
}

/* ---- events 665-679, marker 0x10F -------------------------------------------------------------------------------- */
static uint8_t collab_qq_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    uint8_t r = 0;
    if (!self || !trig) return 0;
    GUARDED("collab QQ trigger", {
        if (ev == QQ_EV_TURN) {
            uint8_t *g = game();
            r = (uint8_t)(g && TURN_PLAYER(g) == OWNER(self));
            if (r) g_qq_turn_matched = 1;
        } else if (ev == QQ_EV_NOHIT_THIS) r = subj_this_card(self, trig, extra, list);
        else if (ev == QQ_EV_NOHIT_YOUR) r = b3_subj_your_card(self, trig, extra, list);
    })
    return r;
}

/* From disp_hook's marker block: the event card is this player's unit on (VC), by this player's card's ability. */
static uint8_t collab_qq_marker(uint8_t *self, uint8_t *extra)
{
    uint8_t *g = game(), *src;
    if (!self || !extra || OWNER(extra) != OWNER(self) || !rec_on_vc(extra)) return 0;
    src = g ? EFFECT_SRC(g) : NULL;
    return (uint8_t)(!src || !LIVE(src) || OWNER(src) == OWNER(self));
}

/* ---- crest CONT 2: FightActPutOrderZone update ------------------------------------------------------------------- */
static int qq_replaced(uint8_t *rec)
{
    uint16_t dest = QQ_REC_DEST(rec);
    if (dest > 1) dest = OWNER(rec);
    return LIVE(rec) && qq_has_crest(dest) && !recpair_hook(rec, 7, QQ_RACE);
}

/* 1 = the act is a FightActPutDrop now (run that class's update instead) */
static int qq_putoz_before(uint8_t *act)
{
    int state = QQ_SWITCH(act) ? QQ_NEXT(act) : QQ_STATE(act);
    int frame = QQ_SWITCH(act) ? 0 : QQ_FRAME(act) + 1;
    int i, n, nr = 0;
    uint8_t *recs;
    if (!g_qq_oz_ok || *(void ***)act != qq_vt_putoz) return 0;
    if (state == 5 && g_qq_split.act == act && g_qq_split.n > 0) {      /* the rest is in the order zone: now the others */
        recs = ACT_CARDS(act);
        for (i = 0; recs && i < g_qq_split.n; i++) rec_init(recs + (size_t)i * REC_SIZE, g_qq_split.live[i]);
        ACT_COUNT(act) = recs ? g_qq_split.n : 0;
        g_qq_split.act = NULL; g_qq_split.n = 0;
        if (!ACT_COUNT(act)) return 0;
        QQ_NEXT(act) = 0; QQ_SWITCH(act) = 1;
        *(void ***)act = qq_vt_putdrop;
        return 1;
    }
    if (state != 0 || frame != 0) return 0;
    if (g_qq_split.act == act) { g_qq_split.act = NULL; g_qq_split.n = 0; }   /* an old act's address reused */
    n = ACT_COUNT(act); recs = ACT_CARDS(act);
    if (!recs || n <= 0 || n > 64) return 0;
    for (i = 0; i < n; ) {                                              /* already in a drop zone: it stays there */
        uint8_t *r = recs + (size_t)i * REC_SIZE;
        if (POS(r) != QQ_POS_DROP || !qq_replaced(r)) { i++; continue; }
        if (i < n - 1) memmove(r, r + REC_SIZE, (size_t)(n - 1 - i) * REC_SIZE);
        n--;
    }
    ACT_COUNT(act) = n;                                                 /* (an empty list: the game's act ends at once) */
    for (i = 0; i < n; i++) nr += qq_replaced(recs + (size_t)i * REC_SIZE);
    if (!nr) return 0;
    if (g_qq_logs++ < 40)
        elog("collab QQ: %d of %d card(s) (first %u) would be put into a memory and are not <Quintuplet>: drop instead",
             nr, n, *(uint32_t *)recs & 0x7FFFFFFFu);
    if (nr == n) { *(void ***)act = qq_vt_putdrop; return 1; }
    if (nr > QQ_MAX_SPLIT) return 0;                                    /* never (a list of 64); left to the game */
    g_qq_split.act = act; g_qq_split.n = 0;
    for (i = 0; i < n; ) {
        uint8_t *r = recs + (size_t)i * REC_SIZE;
        if (!qq_replaced(r)) { i++; continue; }
        g_qq_split.live[g_qq_split.n++] = (uint8_t *)LIVE(r);
        if (i < n - 1) memmove(r, r + REC_SIZE, (size_t)(n - 1 - i) * REC_SIZE);     /* as the game's own gate does */
        n--;
    }
    ACT_COUNT(act) = n;
    return 0;
}

static uint64_t qq_putoz_hook(uint8_t *act)
{
    int drop = 0;
    if (act) GUARDED("collab QQ put into memory", drop = qq_putoz_before(act));
    if (drop) return ((QqActFn)qq_vt_putdrop[38])(act);
    return qq_putoz_orig(act);
}

/* ---- events 666 / 667: damage step, hit events ------------------------------------------------------------------- */
static int qq_any_hit(void)
{
    uint8_t *g = game(), *b, *flags;
    int i, n, nh;
    if (!g) return 1;
    b = QQ_BATTLE(g);
    n = *(int32_t *)(b + 0xBC8 + 0xC);
    nh = *(int32_t *)(b + 0xBFC);
    flags = *(uint8_t **)(b + 0xC08);
    if (n > nh) n = nh;
    if (n > 64) n = 64;
    for (i = 0; flags && i < n; i++)
        if (flags[i]) return 1;
    return 0;
}

static void qq_after_hit_events(uint8_t *attacker)
{
    static uint8_t rec[2][REC_SIZE + 0x40];
    uint8_t *g = game();
    uint16_t owner;
    if (!g || qq_any_hit()) return;
    if (attacker) {
        owner = card_owner(attacker);
        rec_init(rec[0], attacker); rec_init(rec[1], attacker);
    } else {                                    /* it left the field / its circle during the battle */
        uint8_t *b = QQ_BATTLE(g) + 8;
        if (!LIVE(b) || OWNER(b) > 1) return;
        owner = OWNER(b);
        memcpy(rec[0], b, REC_SIZE); memcpy(rec[1], b, REC_SIZE);
    }
    fire_event(owner, QQ_EV_NOHIT_THIS, rec[0]);
    fire_event(owner, QQ_EV_NOHIT_YOUR, rec[1]);
}

static uint64_t qq_hit_hook(uint8_t *act)
{
    uint8_t *attacker = NULL;
    uint64_t r;
    GUARDED("collab QQ attacker", attacker = act ? *(uint8_t **)(act + 0x1A0) : NULL);
    r = qq_hit_orig(act);
    if (g_qq_hit_ok) GUARDED("collab QQ did not hit", qq_after_hit_events(attacker));
    return r;
}

/* ---- event 665: stand phase -------------------------------------------------------------------------------------- */
static void qq_stand_before(uint8_t *act)
{
    uint8_t *g = game();
    if (!g || !QQ_SWITCH(act) || QQ_NEXT(act) != 5) return;             /* not about to enter "collect" */
    if (g_qq_stand.turn == TURN_NO(g)) return;                          /* back from this turn's own check timing */
    g_qq_stand.turn = TURN_NO(g); g_qq_stand.stage = 0; g_qq_stand.act = act;
    g_qq_turn_matched = 0;
    fire_empty(TURN_PLAYER(g), QQ_EV_TURN);
    if (g_qq_turn_matched) { QQ_NEXT(act) = 7; g_qq_stand.stage = 1; } /* CR 9.2.2: a check timing before the stand */
}

static void qq_stand_after(uint8_t *act)
{
    if (g_qq_stand.stage == 1 && g_qq_stand.act == act && QQ_STATE(act) == 7 && QQ_SWITCH(act) && QQ_NEXT(act) == 8) {
        QQ_NEXT(act) = 5;                                               /* now stand, then the phase's own check timing */
        g_qq_stand.stage = 2;
    }
}

static uint64_t qq_stand_hook(uint8_t *act)
{
    uint64_t r;
    if (act && g_qq_stand_ok) GUARDED("collab QQ turn start", qq_stand_before(act));
    r = qq_stand_orig(act);
    if (act && g_qq_stand_ok) GUARDED("collab QQ turn start (after)", qq_stand_after(act));
    return r;
}

/* ---- install ----------------------------------------------------------------------------------------------------- */
static int qq_call_to(uint64_t site, uint64_t target)
{
    uint8_t *p = RVA(site);
    return p[0] == 0xE8 && (uint64_t)(site + 5 + (int64_t) * (int32_t *)(p + 1)) == target;
}

static void install_collab_qq(void)
{
    /* 0x140133b60 zone list of a position: movsx rax,dx; lea rax,[rax+rax*4]; lea rax,[rax+0x8e]; lea rax,[rcx+rax*8]; ret */
    static const uint8_t zone_b[] = {0x48, 0x0f, 0xbf, 0xc2, 0x48, 0x8d, 0x04, 0x80, 0x48, 0x8d, 0x80, 0x8e, 0x00, 0x00,
                                     0x00, 0x48, 0x8d, 0x04, 0xc1, 0xc3};
    /* 0x140136100 fighter lost: movzx eax, byte [rcx+0x99e0]; ret */
    static const uint8_t lost_b[] = {0x0f, 0xb6, 0x81, 0xe0, 0x99, 0x00, 0x00, 0xc3};
    /* rule check 0x1400d7ea5: mov esi,1; cmp word [r14+0x440],0; mov ecx,8; cmove si,cx ... 0x1400d7f2d mov [rax+0x33ce],si */
    static const uint8_t judge_b[] = {0xbe, 0x01, 0x00, 0x00, 0x00, 0x66, 0x41, 0x83, 0xbe, 0x40, 0x04, 0x00, 0x00, 0x00,
                                      0xb9, 0x08, 0x00, 0x00, 0x00, 0x66, 0x0f, 0x44, 0xf1};
    static const uint8_t reason_b[] = {0x66, 0x89, 0xb0, 0xce, 0x33, 0x00, 0x00};
    /* 0x1400f0080 FightActPutOrderZone update: push rbx; push rdi; sub rsp,0x38; xor edi,edi; mov rbx,rcx;
       cmp [rcx+0x11c],dil */
    static const uint8_t putoz_b[] = {0x40, 0x53, 0x57, 0x48, 0x83, 0xec, 0x38, 0x33, 0xff, 0x48, 0x8b, 0xd9, 0x40, 0x38,
                                      0xb9, 0x1c, 0x01, 0x00, 0x00};
    /* state 3 0x1400efe58: movzx ecx, word [rcx+rax+6]; mov [rbp+0x30],cx; mov [rbp+0x32],si (destination = record +6,
       position 0x11) */
    static const uint8_t dest_b[] = {0x0f, 0xb7, 0x4c, 0x01, 0x06, 0x66, 0x89, 0x4d, 0x30, 0x66, 0x89, 0x75};
    static const uint8_t size_b[] = {0xba, 0xa0, 0x01, 0x00, 0x00};      /* mov edx, 0x1a0 (both classes' allocation) */
    /* 0x1400d1350 damage step hit events: push rbp; push rbx; push rdi; push r12; push r15; lea rbp,[rsp-0x1680] */
    static const uint8_t hit_b[] = {0x40, 0x55, 0x53, 0x57, 0x41, 0x54, 0x41, 0x57, 0x48, 0x8d, 0xac, 0x24, 0x80, 0xe9,
                                    0xff, 0xff};
    static const uint8_t atk_b[] = {0x48, 0x83, 0xbb, 0xa0, 0x01, 0x00, 0x00, 0x00};   /* 0x1400d1480 cmp qword [rbx+0x1a0],0 */
    /* 0x14014d840 hit flag i: test edx,edx; js; cmp edx,[rcx+0xbfc]; jge; mov rax,[rcx+0xc08]; movsxd rdx,edx;
       movzx eax, byte [rdx+rax]; ret */
    static const uint8_t flag_b[] = {0x85, 0xd2, 0x78, 0x17, 0x3b, 0x91, 0xfc, 0x0b, 0x00, 0x00, 0x7d, 0x0f, 0x48, 0x8b,
                                     0x81, 0x08, 0x0c, 0x00, 0x00, 0x48, 0x63, 0xd2, 0x0f, 0xb6, 0x04, 0x02, 0xc3};
    static const uint8_t list_b[] = {0x48, 0x8d, 0x81, 0xc8, 0x0b, 0x00, 0x00, 0xc3};   /* 0x14014def0 lea rax,[rcx+0xbc8] */
    /* battle_attacker 0x14014df2b: lea rcx,[rbx+8]; call; test al,al; je; mov rax,[rbx+0xd8] (the attacker's record +8) */
    static const uint8_t brec_b[] = {0x48, 0x8d, 0x4b, 0x08};
    static const uint8_t blive_b[] = {0x48, 0x8b, 0x83, 0xd8, 0x00, 0x00, 0x00};
    /* 0x1400de9c0 FightStandPhase update: mov [rsp+0x18],rbx; push rbp; push rsi; push rdi; push r14; push r15;
       sub rsp,0x20 */
    static const uint8_t stand_b[] = {0x48, 0x89, 0x5c, 0x24, 0x18, 0x55, 0x56, 0x57, 0x41, 0x56, 0x41, 0x57, 0x48, 0x83,
                                      0xec, 0x20};
    static const uint8_t set_b[] = {0x89, 0x91, 0x14, 0x01, 0x00, 0x00, 0xc6, 0x81, 0x1c, 0x01, 0x00, 0x00, 0x01};   /* vf37 */
    static const uint8_t to6_b[] = {0xba, 0x06, 0x00, 0x00, 0x00, 0x48, 0x8b, 0xcf, 0xff, 0x90, 0x28, 0x01, 0x00, 0x00};
    static const uint8_t to8_b[] = {0xba, 0x08, 0x00, 0x00, 0x00};
    static const uint8_t grade_b[] = {0x8b, 0x78, 0x2c};                 /* number 111: mov edi, [rax+0x2c] */

    qq_vt_putoz = (void **)RVA(0x1408044b0);
    qq_vt_putdrop = (void **)RVA(0x1406e02a8);
    g_qq_zone_ok = memcmp(RVA(0x140133b60), zone_b, sizeof zone_b) == 0;
    g_qq_grade_ok = memcmp(RVA(0x140317b80), grade_b, sizeof grade_b) == 0;
    g_qq_win_ok = memcmp(RVA(0x140136100), lost_b, sizeof lost_b) == 0 &&
                  memcmp(RVA(0x1400d7ea5), judge_b, sizeof judge_b) == 0 &&
                  memcmp(RVA(0x1400d7f2d), reason_b, sizeof reason_b) == 0 && qq_call_to(0x1400d7f21, 0x140136720);
    if (g_qq_zone_ok && qq_vt_putoz[38] == (void *)RVA(0x1400f0080) && qq_vt_putdrop[38] == (void *)RVA(0x140334740) &&
        memcmp(RVA(0x1400efe58), dest_b, sizeof dest_b) == 0 && memcmp(RVA(0x14032571a), size_b, sizeof size_b) == 0 &&
        memcmp(RVA(0x1403255f3), size_b, sizeof size_b) == 0 && memcmp(RVA(0x1402ff01a), size_b, sizeof size_b) == 0 &&
        memcmp(RVA(0x1402fdb55), size_b, sizeof size_b) == 0 && qq_call_to(0x140325630, 0x1400c68a0) &&
        qq_call_to(0x14032575a, 0x1400c68a0) && qq_call_to(0x1402ff044, 0x1400c6240) &&
        qq_call_to(0x1402fdb79, 0x1400c6240)) {
        qq_putoz_orig = (QqActFn)hook("put into order zone (collab QQ memory)", RVA(0x1400f0080), putoz_b,
                                      sizeof putoz_b, (void *)qq_putoz_hook);
        g_qq_oz_ok = qq_putoz_orig != NULL;
    }
    if (memcmp(RVA(0x1400d1480), atk_b, sizeof atk_b) == 0 && memcmp(RVA(0x14014d840), flag_b, sizeof flag_b) == 0 &&
        memcmp(RVA(0x14014def0), list_b, sizeof list_b) == 0 && memcmp(RVA(0x14014df2b), brec_b, sizeof brec_b) == 0 &&
        memcmp(RVA(0x14014df38), blive_b, sizeof blive_b) == 0 && qq_call_to(0x1400d2720, 0x1400d1350)) {
        qq_hit_orig = (QqActFn)hook("damage step hit events (collab QQ did not hit)", RVA(0x1400d1350), hit_b,
                                    sizeof hit_b, (void *)qq_hit_hook);
        g_qq_hit_ok = qq_hit_orig != NULL;
    }
    if (memcmp(RVA(0x1400c8570), set_b, sizeof set_b) == 0 && memcmp(RVA(0x1400de989), to6_b, sizeof to6_b) == 0 &&
        memcmp(RVA(0x1400def8f), to8_b, sizeof to8_b) == 0) {
        qq_stand_orig = (QqActFn)hook("stand phase (collab QQ beginning of turn)", RVA(0x1400de9c0), stand_b,
                                      sizeof stand_b, (void *)qq_stand_hook);
        g_qq_stand_ok = qq_stand_orig != NULL;
    }
    elog("collab QQ: memory zone lists %s, non-<Quintuplet> -> drop %s, win the game (605) %s, did not hit (666/667) %s, "
         "beginning of turn (665) %s, vanguard grade (206) %s",
         g_qq_zone_ok ? "on" : "OFF", g_qq_oz_ok ? "on" : "OFF", g_qq_win_ok ? "on" : "OFF", g_qq_hit_ok ? "on" : "OFF",
         g_qq_stand_ok ? "on" : "OFF", g_qq_grade_ok ? "on" : "OFF");
}

/* ---- self test --------------------------------------------------------------------------------------------------- */
static uint8_t t_qq_fighters[2][0xA000];
static void *t_qq_fighter_of(void *slot)
{
    uint8_t *g = g_test_game;
    return slot == (void *)(g + 0x620) ? (void *)t_qq_fighters[0] : slot == (void *)(g + 0x658) ? (void *)t_qq_fighters[1] : NULL;
}
static void *t_qq_rec_init(uint8_t *dst, void *live)
{
    memset(dst, 0, REC_SIZE);
    if (live) {
        *(uint32_t *)dst = FC_ID(live); OWNER(dst) = FC_PLAYER(live); QQ_REC_DEST(dst) = FC_PLAYER(live);
        POS(dst) = CARD_ZONE(live); LIVE(dst) = live; *(uint32_t *)(dst + 0xC) = FC_VERSION(live);
    }
    return dst;
}
/* race 82 = card ids 18041-18080 */
static uint8_t t_qq_recpair(uint8_t *rec, int16_t type, int32_t value)
{
    uint32_t id = *(uint32_t *)rec & 0x7FFFFFFFu;
    return (uint8_t)(type == 7 && value == QQ_RACE && id >= 18041 && id <= 18080 && id != QQ_CREST_ID);
}
static int32_t t_qq_power(void *card) { return 13000 + (int32_t)(FC_ID(card) % 10) * 1000; }
static uint16_t t_qq_owner(void *card) { return FC_PLAYER(card); }
static int t_qq_fired[4], t_qq_fire_n; static uint16_t t_qq_fire_player; static uint32_t t_qq_fire_card;
static void t_qq_fire(uint16_t player, uint16_t ev, uint8_t *card)
{
    if (t_qq_fire_n < 4) t_qq_fired[t_qq_fire_n] = ev;
    t_qq_fire_n++; t_qq_fire_player = player; t_qq_fire_card = card ? *(uint32_t *)card : 0;
    if (ev == QQ_EV_TURN && t_qq_fire_card == 0 && g_test_game && TURN_PLAYER(g_test_game) == 0) {   /* a card answers */
        static uint8_t self[REC_SIZE], trig[0x40];
        memset(self, 0, sizeof self); OWNER(self) = 0;
        (void)disp_hook(self, trig, QQ_EV_TURN, card, NULL);
    }
}
static uint8_t t_qq_subj(uint8_t *self, uint8_t *trig, uint8_t *extra, void *list)
{
    (void)trig; (void)list; return (uint8_t)(self && extra && LIVE(self) == LIVE(extra));
}
static uint8_t t_qq_subj_your(uint8_t *self, uint8_t *trig, uint8_t *extra, void *list)
{
    (void)trig; (void)list; return (uint8_t)(self && extra && OWNER(self) == OWNER(extra));
}
static int t_qq_orig_calls, t_qq_drop_calls, t_qq_orig_next;
static uint64_t t_qq_act_orig(uint8_t *act)
{
    t_qq_orig_calls++;
    if (QQ_SWITCH(act)) { QQ_STATE(act) = QQ_NEXT(act); QQ_FRAME(act) = 0; QQ_SWITCH(act) = 0; } else QQ_FRAME(act)++;
    if (t_qq_orig_next >= 0) { QQ_NEXT(act) = t_qq_orig_next; QQ_SWITCH(act) = 1; }
    return 0;
}
static uint64_t t_qq_drop_update(uint8_t *act) { (void)act; t_qq_drop_calls++; return 0; }
static void *t_qq_eff_orig(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *tg, void *ad)
{
    (void)x; (void)a; (void)b; (void)c; (void)row; (void)eff; (void)tg; (void)ad; return (void *)9;
}
static int t_qq_resolve_orig(void *ctx, int value, void *a3, void *a4) { (void)ctx; (void)a3; (void)a4; return value; }
static uint8_t t_qq_disp_orig(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    (void)self; (void)trig; (void)ev; (void)extra; (void)list; return 1;
}
static uint8_t *t_qq_vc(void *fighter) { return (uint8_t *)fighter + 0x9000; }

static void self_test_collab_qq(void)
{
    static uint8_t g[0x4000], cards[12][0x100], act[0x200], recs[4 * REC_SIZE], ctx[REC_SIZE], self[REC_SIZE], trig[0x40];
    static uint8_t extra[REC_SIZE], eff[0x100], clist[0x28], crec[REC_SIZE], hitflags[4];
    static uint8_t *zc[2][4][8], *chosen[1];
    static void *vt_oz[40], *vt_drop[40];
    FighterFn fo0 = fighter_of; RecInitFn ri0 = rec_init; RecPairFn rp0 = recpair_orig; PowerFn cp0 = card_power;
    OwnerFn co0 = card_owner; FireFn fe0 = fire_event; SubjFn sj0 = subj_this_card, sy0 = b3_subj_your_card;
    EffFn ef0 = eff_orig; ResolveFn rs0 = resolve_orig; DispFn dp0 = disp_orig; VcFn vo0 = vanguard_of;
    QqActFn po0 = qq_putoz_orig, ho0 = qq_hit_orig, so0 = qq_stand_orig;
    void **vz0 = qq_vt_putoz, **vd0 = qq_vt_putdrop;
    int zk = g_qq_zone_ok, ok = g_qq_oz_ok, wk = g_qq_win_ok, hk = g_qq_hit_ok, sk = g_qq_stand_ok, gk = g_qq_grade_ok;
    uint8_t *saved_game = g_test_game;
    int i, p;

    CHECK(g_qq_zone_ok, "collab QQ: zone list of a position = fighter + 0x470 + position * 0x28 (0x140133b60)");
    CHECK(g_qq_win_ok, "collab QQ: lost flag fighter +0x99E0, end reason game +0x33CE, rule check sets both (action 605 on)");
    CHECK(g_qq_oz_ok && RVA(0x1400f0080)[0] == 0xFF,
          "collab QQ: FightActPutOrderZone update hooked; FightActPutDrop has the same size and constructors");
    CHECK(g_qq_hit_ok && RVA(0x1400d1350)[0] == 0xFF, "collab QQ: damage step hit events hooked (events 666 / 667)");
    CHECK(g_qq_stand_ok && RVA(0x1400de9c0)[0] == 0xFF, "collab QQ: FightStandPhase update hooked (event 665)");
    CHECK(g_qq_grade_ok, "collab QQ: a vanguard record's grade is at +0x2C (number 206)");

    memset(g, 0, sizeof g); memset(t_qq_fighters, 0, sizeof t_qq_fighters); memset(cards, 0, sizeof cards);
    memset(zc, 0, sizeof zc);
    g_test_game = g;
    fighter_of = t_qq_fighter_of; rec_init = t_qq_rec_init; recpair_orig = t_qq_recpair; card_power = t_qq_power;
    card_owner = t_qq_owner; fire_event = t_qq_fire; subj_this_card = t_qq_subj; b3_subj_your_card = t_qq_subj_your;
    eff_orig = t_qq_eff_orig; resolve_orig = t_qq_resolve_orig; disp_orig = t_qq_disp_orig; vanguard_of = t_qq_vc;
    g_qq_zone_ok = g_qq_oz_ok = g_qq_win_ok = g_qq_hit_ok = g_qq_stand_ok = g_qq_grade_ok = 1;
    collab_qq_fight_reset();
    for (p = 0; p < 2; p++) {
        QQ_SLOT(t_qq_fighters[p]) = (uint16_t)p;
        *(uint8_t ***)(QQ_ZLIST(t_qq_fighters[p], QQ_POS_CREST) + 0x18) = zc[p][0];
        *(uint8_t ***)(QQ_ZLIST(t_qq_fighters[p], QQ_POS_ORDER) + 0x18) = zc[p][1];
        *(uint8_t ***)(QQ_ZLIST(t_qq_fighters[p], QQ_POS_DROP) + 0x18) = zc[p][2];
    }
    /* cards: 0 crest, 1-5 Quintuplets (18041, 18041, 18047, 18052, 18080), 6 a set order 7000, 7 an opponent unit 6105 */
    {
        static const uint32_t ids[8] = {QQ_CREST_ID, 18041, 18041, 18047, 18052, 18080, 7000, 6105};
        for (i = 0; i < 8; i++) { *(uint32_t *)(cards[i] + 0x18) = ids[i]; FC_PLAYER(cards[i]) = (uint16_t)(i == 7); FC_VERSION(cards[i]) = 3; }
    }
    memset(ctx, 0, sizeof ctx); OWNER(ctx) = 0;

    /* ---- memory, numbers 197 / 198 / 206 ---- */
    for (i = 0; i < 5; i++) zc[0][1][i] = cards[1 + i];
    zc[0][1][5] = cards[6];
    QQ_ZN(QQ_ZLIST(t_qq_fighters[0], QQ_POS_ORDER)) = 6;
    CHECK(qq_has_crest(0) == 0 && resolve_hook(ctx, QQ_NUM_MEM_PAIRS, NULL, NULL) == 0,
          "no crest: no memory, number 197 = 0 (even with <Quintuplet> cards in the order zone)");
    zc[0][0][0] = cards[0]; QQ_ZN(QQ_ZLIST(t_qq_fighters[0], QQ_POS_CREST)) = 1;
    CHECK(qq_has_crest(0) == 1 && qq_has_crest(1) == 0, "the crest 18071 in the crest zone: that player has a memory");
    CHECK(qq_memory_quints(0) == 5 && resolve_hook(ctx, QQ_NUM_MEM_PAIRS, NULL, NULL) == 10000,
          "number 197: five <Quintuplet> in memory (a set order there is not one) = 2 pairs = 10000, through resolve_hook");
    QQ_ZN(QQ_ZLIST(t_qq_fighters[0], QQ_POS_ORDER)) = 4;
    CHECK(resolve_hook(ctx, QQ_NUM_MEM_PAIRS, NULL, NULL) == 10000, "number 197: four = 10000");
    QQ_ZN(QQ_ZLIST(t_qq_fighters[0], QQ_POS_ORDER)) = 1;
    CHECK(resolve_hook(ctx, QQ_NUM_MEM_PAIRS, NULL, NULL) == 0, "number 197: one = 0");
    QQ_ZN(QQ_ZLIST(t_qq_fighters[0], QQ_POS_DROP)) = 7;
    CHECK(resolve_hook(ctx, QQ_NUM_DROP, NULL, NULL) == 14000, "number 198: 2000 x 7 cards in your drop");
    OWNER(ctx) = 1;
    CHECK(resolve_hook(ctx, QQ_NUM_DROP, NULL, NULL) == 0, "number 198: the other player's drop is his own (0 cards)");
    OWNER(ctx) = 0;
    *(int32_t *)(t_qq_fighters[0] + 0x9000 + 0x2C) = 3;
    CHECK(resolve_hook(ctx, QQ_NUM_VG_GRADE, NULL, NULL) == 3, "number 206: your vanguard's grade");
    CHECK(resolve_hook(ctx, 207, NULL, NULL) == 207 && resolve_hook(ctx, 209, NULL, NULL) == 209 &&
          resolve_hook(ctx, 204, NULL, NULL) == 204 && resolve_hook(ctx, 199, NULL, NULL) == 199,
          "numbers 207-209 (reserved, unused) and their neighbours 199 / 204: the game's resolver");

    /* ---- condition 1225 ---- */
    POS(ctx) = 3;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, QQ_COND_FRONT, NULL, NULL, 0, 0) == 1, "1225: the card's record is on the front left (RC) (3), through cond_hook");
    POS(ctx) = 4;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, QQ_COND_FRONT, NULL, NULL, 0, 0) == 1, "1225: front right (4)");
    POS(ctx) = 2;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, QQ_COND_FRONT, NULL, NULL, 0, 0) == 0, "1225: back centre (2) -> no");
    POS(ctx) = 6;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, QQ_COND_FRONT, NULL, NULL, 0, 0) == 0, "1225: back right (6) -> no");
    POS(ctx) = 1;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, QQ_COND_FRONT, NULL, NULL, 0, 0) == 0, "1225: (VC) -> no");
    POS(ctx) = 3;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1226, NULL, NULL, 0, 0) == 0 && cond_hook(ctx, NULL, NULL, NULL, QQ_COND_LAST, NULL, NULL, 0, 0) == 0,
          "conditions 1226 / 1239 (reserved, unused) are false");
    POS(ctx) = 0;

    /* ---- actions 606 + number 205 ---- */
    memset(eff, 0, sizeof eff); memset(clist, 0, sizeof clist); memset(crec, 0, sizeof crec);
    chosen[0] = clist;
    *(uint8_t ***)(g + 0x6B0 + 0xD80 + 0xBB0) = chosen;
    CARD_ZONE(cards[7]) = 3;
    t_qq_rec_init(crec, cards[7]);
    *(int32_t *)(clist + 0xC) = 1; *(uint8_t **)(clist + 0x18) = crec;
    *(int16_t *)(eff + 0x68) = QQ_ACT_NOTE;
    TURN_NO(g) = 5; QQ_BATTLE_NO(g) = 1; LIVE(EFFECT_SRC(g)) = cards[1]; LIVE(ctx) = cards[1];
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == NULL && g_qq_note.card == cards[7] && g_qq_note.power == 18000,
          "action 606: the unit chosen by select 0 and its power now are noted, through eff_hook (nothing queued)");
    CHECK(resolve_hook(ctx, QQ_NUM_RETIRED, NULL, NULL) == 10000, "number 205: the unit is still that rear-guard (not retired) = 10000");
    CARD_ZONE(cards[7]) = QQ_POS_DROP; FC_VERSION(cards[7]) = 4;
    CHECK(resolve_hook(ctx, QQ_NUM_RETIRED, NULL, NULL) == 18000, "number 205: retired (in the drop now) = the power it had");
    CARD_ZONE(cards[7]) = 9;
    CHECK(resolve_hook(ctx, QQ_NUM_RETIRED, NULL, NULL) == 10000, "number 205: it left the field another way (hand) = 10000");
    CARD_ZONE(cards[7]) = QQ_POS_TOKEN;
    CHECK(resolve_hook(ctx, QQ_NUM_RETIRED, NULL, NULL) == 18000, "number 205: a retired token (token zone) = its power");
    CARD_ZONE(cards[7]) = QQ_POS_DROP;
    QQ_BATTLE_NO(g) = 2;                    /* the next attack: no rear-guard to choose, step 0's effects never ran */
    CHECK(resolve_hook(ctx, QQ_NUM_RETIRED, NULL, NULL) == 10000,
          "number 205: no rear-guard after an earlier retire (a later battle, action 606 did not run) -> 10000, not the old unit's power");
    QQ_BATTLE_NO(g) = 1; TURN_NO(g) = 7;
    CHECK(resolve_hook(ctx, QQ_NUM_RETIRED, NULL, NULL) == 10000, "number 205: the same battle number in a later turn -> 10000");
    TURN_NO(g) = 5; LIVE(ctx) = cards[2];
    CHECK(resolve_hook(ctx, QQ_NUM_RETIRED, NULL, NULL) == 10000, "number 205: asked by another card than the one that noted -> 10000");
    LIVE(ctx) = cards[1];
    CHECK(resolve_hook(ctx, QQ_NUM_RETIRED, NULL, NULL) == 18000, "number 205: this battle, this turn, this card again -> the retired unit's power");
    *(int32_t *)(clist + 0xC) = 0;
    (void)eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL);
    CHECK(g_qq_note.card == NULL && resolve_hook(ctx, QQ_NUM_RETIRED, NULL, NULL) == 10000,
          "action 606 with nothing chosen clears the note: number 205 = 10000");
    *(int32_t *)(clist + 0xC) = 1; CARD_ZONE(cards[7]) = 3; *(uint32_t *)(crec + 0xC) = 2;
    (void)eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL);
    CHECK(g_qq_note.card == NULL, "action 606: a chosen record of another instance of the card is not noted");
    *(int16_t *)(eff + 0x68) = 607;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)9, "action 607 (reserved, unused): the game's dispatcher");
    *(int16_t *)(eff + 0x68) = QQ_ACT_LAST;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)9, "action 619 (reserved, unused): the game's dispatcher");

    /* ---- action 605 ---- */
    *(int16_t *)(eff + 0x68) = QQ_ACT_WIN;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == NULL && QQ_LOST(t_qq_fighters[1]) == 1 &&
          QQ_LOST(t_qq_fighters[0]) == 0 && QQ_END_REASON(g) == 1,
          "action 605 by player 0: player 1's lost flag, reason WinDamage (slot 0 is the winner), nothing queued");
    QQ_LOST(t_qq_fighters[1]) = 0; QQ_END_REASON(g) = 0;
    CHECK(eff_hook(NULL, 1, 0, NULL, NULL, eff, NULL, NULL) == NULL && QQ_LOST(t_qq_fighters[0]) == 1 &&
          QQ_LOST(t_qq_fighters[1]) == 0 && QQ_END_REASON(g) == 8,
          "action 605 by player 1: player 0's lost flag, reason LoseDamage (slot 0 lost)");
    QQ_LOST(t_qq_fighters[0]) = 0; QQ_END_REASON(g) = 0; g_qq_win_ok = 0;
    (void)eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL);
    CHECK(QQ_LOST(t_qq_fighters[1]) == 0, "action 605 is off when the layout check failed");
    g_qq_win_ok = 1;

    /* ---- crest CONT 2: FightActPutOrderZone ---- */
    memset(vt_oz, 0, sizeof vt_oz); memset(vt_drop, 0, sizeof vt_drop);
    vt_drop[38] = (void *)t_qq_drop_update;
    qq_vt_putoz = vt_oz; qq_vt_putdrop = vt_drop; qq_putoz_orig = t_qq_act_orig;
    memset(act, 0, sizeof act); memset(recs, 0, sizeof recs);
    *(void ***)act = vt_oz; ACT_CARDS(act) = recs; QQ_FRAME(act) = -1;
    t_qq_rec_init(recs, cards[6]);                                            /* the set order, to player 0's order zone */
    ACT_COUNT(act) = 1; t_qq_orig_calls = t_qq_drop_calls = 0; t_qq_orig_next = -1;
    (void)qq_putoz_hook(act);
    CHECK(*(void ***)act == vt_drop && t_qq_drop_calls == 1 && t_qq_orig_calls == 0 && ACT_COUNT(act) == 1,
          "crest: a card other than <Quintuplet> put into your memory: the act becomes a FightActPutDrop before its first state");
    (void)qq_putoz_hook(act);
    CHECK(t_qq_orig_calls == 1 && t_qq_drop_calls == 1,
          "(a FightActPutDrop is never run by this update: the swapped object goes through its own vtable)");
    *(void ***)act = vt_oz; QQ_FRAME(act) = -1; QQ_STATE(act) = 0; QQ_SWITCH(act) = 0;
    t_qq_rec_init(recs, cards[3]); t_qq_orig_calls = t_qq_drop_calls = 0;
    (void)qq_putoz_hook(act);
    CHECK(*(void ***)act == vt_oz && t_qq_orig_calls == 1 && t_qq_drop_calls == 0, "crest: a <Quintuplet> goes into memory (the game's act)");
    QQ_FRAME(act) = -1; t_qq_rec_init(recs, cards[6]); QQ_REC_DEST(recs) = 1; OWNER(recs) = 0; t_qq_orig_calls = 0;
    (void)qq_putoz_hook(act);
    CHECK(*(void ***)act == vt_oz && t_qq_orig_calls == 1, "a card put into the order zone of a player without the crest: untouched");
    QQ_FRAME(act) = 3; QQ_REC_DEST(recs) = 0; t_qq_orig_calls = 0;
    (void)qq_putoz_hook(act);
    CHECK(*(void ***)act == vt_oz && t_qq_orig_calls == 1, "only the first frame of state 0 is looked at");
    QQ_FRAME(act) = -1; QQ_STATE(act) = 0; QQ_SWITCH(act) = 0; *(void ***)act = vt_oz;
    t_qq_rec_init(recs, cards[6]); POS(recs) = QQ_POS_DROP; ACT_COUNT(act) = 1; t_qq_orig_calls = t_qq_drop_calls = 0;
    (void)qq_putoz_hook(act);
    CHECK(*(void ***)act == vt_oz && ACT_COUNT(act) == 0 && t_qq_orig_calls == 1 && t_qq_drop_calls == 0,
          "crest: a replaced card that already lies in the drop is taken off the list (the game's act ends with nothing to put)");
    /* a mixed list: Quintuplet, set order, Quintuplet */
    QQ_FRAME(act) = -1; QQ_STATE(act) = 0; QQ_SWITCH(act) = 0;
    t_qq_rec_init(recs, cards[1]); t_qq_rec_init(recs + REC_SIZE, cards[6]); t_qq_rec_init(recs + 2 * REC_SIZE, cards[4]);
    ACT_COUNT(act) = 3; t_qq_orig_calls = t_qq_drop_calls = 0;
    (void)qq_putoz_hook(act);
    CHECK(*(void ***)act == vt_oz && ACT_COUNT(act) == 2 && LIVE(recs) == cards[1] && LIVE(recs + REC_SIZE) == cards[4] &&
          g_qq_split.act == act && g_qq_split.n == 1 && g_qq_split.live[0] == cards[6] && t_qq_orig_calls == 1,
          "a mixed list: the other card is taken off, the <Quintuplet> cards go on in the game's act");
    QQ_NEXT(act) = 5; QQ_SWITCH(act) = 1;                                     /* the game's act reaches its last state */
    (void)qq_putoz_hook(act);
    CHECK(*(void ***)act == vt_drop && ACT_COUNT(act) == 1 && LIVE(recs) == cards[6] && QQ_NEXT(act) == 0 && QQ_SWITCH(act) == 1 &&
          t_qq_drop_calls == 1 && t_qq_orig_calls == 1 && g_qq_split.act == NULL,
          "... and at its last state it is loaded with the taken card and runs once more as a FightActPutDrop from state 0");
    *(void ***)act = vt_oz; g_qq_oz_ok = 0; QQ_FRAME(act) = -1; QQ_STATE(act) = 0; QQ_SWITCH(act) = 0;
    t_qq_rec_init(recs, cards[6]); ACT_COUNT(act) = 1; t_qq_orig_calls = 0;
    (void)qq_putoz_hook(act);
    CHECK(*(void ***)act == vt_oz && t_qq_orig_calls == 1, "off when the layout check failed: the game's act");
    g_qq_oz_ok = 1;

    /* ---- events 666 / 667 ---- */
    qq_hit_orig = t_qq_act_orig;
    memset(act, 0, sizeof act); memset(hitflags, 0, sizeof hitflags);
    *(uint8_t **)(act + 0x1A0) = cards[3];
    *(int32_t *)(QQ_BATTLE(g) + 0xBC8 + 0xC) = 2; *(int32_t *)(QQ_BATTLE(g) + 0xBFC) = 2;
    *(uint8_t **)(QQ_BATTLE(g) + 0xC08) = hitflags;
    t_qq_fire_n = 0; t_qq_orig_calls = 0; t_qq_orig_next = -1;
    (void)qq_hit_hook(act);
    CHECK(t_qq_orig_calls == 1 && t_qq_fire_n == 2 && t_qq_fired[0] == QQ_EV_NOHIT_THIS && t_qq_fired[1] == QQ_EV_NOHIT_YOUR &&
          t_qq_fire_player == 0 && t_qq_fire_card == 18047,
          "no attacked unit was hit: 666 and 667 fired to the attacker's owner after the game's hit events, event card = the attacker");
    hitflags[1] = 1; t_qq_fire_n = 0;
    (void)qq_hit_hook(act);
    CHECK(t_qq_fire_n == 0, "one of the attacked units was hit: nothing fired");
    hitflags[1] = 0; *(uint8_t **)(act + 0x1A0) = NULL;
    (void)qq_hit_hook(act);
    CHECK(t_qq_fire_n == 0, "no attacker in the damage step and none in the battle record: nothing fired");
    *(uint32_t *)(QQ_BATTLE(g) + 8) = 18052; OWNER(QQ_BATTLE(g) + 8) = 1; LIVE(QQ_BATTLE(g) + 8) = cards[4];
    (void)qq_hit_hook(act);
    CHECK(t_qq_fire_n == 2 && t_qq_fired[1] == QQ_EV_NOHIT_YOUR && t_qq_fire_player == 1 && t_qq_fire_card == 18052,
          "the attacker left the field during the battle: 666 / 667 fired with the battle's record of it (CR 10.7.1.7)");
    LIVE(QQ_BATTLE(g) + 8) = NULL; *(uint32_t *)(QQ_BATTLE(g) + 8) = 0; OWNER(QQ_BATTLE(g) + 8) = 0;
    memset(self, 0, sizeof self); memset(trig, 0, sizeof trig); memset(extra, 0, sizeof extra);
    LIVE(self) = cards[3]; OWNER(self) = 0; LIVE(extra) = cards[3]; OWNER(extra) = 0;
    *(uint16_t *)(trig + 0xC) = QQ_EV_NOHIT_THIS;
    CHECK(disp_hook(self, trig, QQ_EV_NOHIT_THIS, extra, NULL) == 1, "666: matches for the attacker itself (subject_this_card), through disp_hook");
    LIVE(self) = cards[4];
    CHECK(disp_hook(self, trig, QQ_EV_NOHIT_THIS, extra, NULL) == 0 && disp_hook(self, trig, QQ_EV_NOHIT_YOUR, extra, NULL) == 1,
          "another unit of that player: 666 no, 667 yes (the game's 'your unit' handler)");
    OWNER(self) = 1;
    CHECK(disp_hook(self, trig, QQ_EV_NOHIT_YOUR, extra, NULL) == 0, "667: not for the other player's cards");
    CHECK(disp_hook(self, trig, 668, extra, NULL) == 0 && disp_hook(self, trig, QQ_EV_LAST, extra, NULL) == 0,
          "events 668 / 679 (reserved, unused) never match");

    /* ---- marker 0x10F ---- */
    OWNER(self) = 0; LIVE(self) = cards[4];
    memset(extra, 0, sizeof extra); OWNER(extra) = 0; POS(extra) = 1; LIVE(extra) = cards[5];
    *(uint16_t *)(trig + 0xC) = 60; *(uint16_t *)(trig + 0xE) = QQ_MARK_VC;
    OWNER(EFFECT_SRC(g)) = 0; LIVE(EFFECT_SRC(g)) = cards[5];
    CHECK(disp_hook(self, trig, 60, extra, NULL) == 1 && *(uint16_t *)(trig + 0xE) == QQ_MARK_VC,
          "marker 0x10F: your vanguard, by your card's ability -> the base event's answer");
    POS(extra) = 3;
    CHECK(disp_hook(self, trig, 60, extra, NULL) == 0, "marker 0x10F: a rear-guard with that name does not match");
    POS(extra) = 1; OWNER(EFFECT_SRC(g)) = 1;
    CHECK(disp_hook(self, trig, 60, extra, NULL) == 0, "marker 0x10F: stood by the other player's card: no");
    OWNER(EFFECT_SRC(g)) = 0; OWNER(extra) = 1;
    CHECK(disp_hook(self, trig, 60, extra, NULL) == 0, "marker 0x10F: the other player's vanguard: no");
    LIVE(EFFECT_SRC(g)) = NULL; *(uint16_t *)(trig + 0xE) = 0;

    /* ---- event 665 ---- */
    qq_stand_orig = t_qq_act_orig;
    memset(act, 0, sizeof act);
    TURN_NO(g) = 4; TURN_PLAYER(g) = 0;
    QQ_STATE(act) = 4; QQ_NEXT(act) = 5; QQ_SWITCH(act) = 1;
    t_qq_fire_n = 0; t_qq_orig_calls = 0; t_qq_orig_next = 8;                 /* the stub: any state ends by asking for 8 */
    (void)qq_stand_hook(act);
    CHECK(t_qq_fire_n == 1 && t_qq_fired[0] == QQ_EV_TURN && t_qq_fire_player == 0 && g_qq_stand.stage == 2 &&
          QQ_STATE(act) == 7 && QQ_NEXT(act) == 5 && QQ_SWITCH(act) == 1,
          "665: fired to the turn player before the stand; a card answered -> the check timing (state 7) runs first, then back to 5");
    t_qq_orig_next = 6;
    (void)qq_stand_hook(act);
    CHECK(t_qq_fire_n == 1 && QQ_STATE(act) == 5 && QQ_NEXT(act) == 6, "665: the second entry of state 5 in that turn fires nothing");
    t_qq_orig_next = 8; QQ_NEXT(act) = 7;
    (void)qq_stand_hook(act);
    CHECK(QQ_STATE(act) == 7 && QQ_NEXT(act) == 8, "... and the phase's own check timing ends the phase as usual (state 8)");
    TURN_NO(g) = 5; TURN_PLAYER(g) = 1;
    QQ_STATE(act) = 4; QQ_NEXT(act) = 5; QQ_SWITCH(act) = 1; t_qq_fire_n = 0; t_qq_orig_next = 6;
    (void)qq_stand_hook(act);
    CHECK(t_qq_fire_n == 1 && t_qq_fire_player == 1 && g_qq_stand.stage == 0 && QQ_STATE(act) == 5 && QQ_NEXT(act) == 6,
          "665 in a turn where no card answers: the stand phase runs untouched");
    memset(self, 0, sizeof self); OWNER(self) = 0; *(uint16_t *)(trig + 0xC) = QQ_EV_TURN;
    CHECK(disp_hook(self, trig, QQ_EV_TURN, extra, NULL) == 0, "665: not on the other player's turn");
    OWNER(self) = 1;
    CHECK(disp_hook(self, trig, QQ_EV_TURN, extra, NULL) == 1, "665: matches on its owner's turn");
    collab_qq_fight_reset();
    CHECK(g_qq_stand.turn == -1 && g_qq_note.card == NULL && g_qq_note.made == 0 && g_qq_split.act == NULL, "fight reset clears the notes");

    *(uint8_t ***)(g + 0x6B0 + 0xD80 + 0xBB0) = NULL;
    g_test_game = saved_game;
    fighter_of = fo0; rec_init = ri0; recpair_orig = rp0; card_power = cp0; card_owner = co0; fire_event = fe0;
    subj_this_card = sj0; b3_subj_your_card = sy0; eff_orig = ef0; resolve_orig = rs0; disp_orig = dp0; vanguard_of = vo0;
    qq_putoz_orig = po0; qq_hit_orig = ho0; qq_stand_orig = so0; qq_vt_putoz = vz0; qq_vt_putdrop = vd0;
    g_qq_zone_ok = zk; g_qq_oz_ok = ok; g_qq_win_ok = wk; g_qq_hit_ok = hk; g_qq_stand_ok = sk; g_qq_grade_ok = gk;
}
