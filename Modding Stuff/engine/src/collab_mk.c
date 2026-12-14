/* ---- COLLAB MK (for v10.6.96): "Mushiking: King of the Beetles" D-BT11/EX01-EX20 (cards/d_bt11_ex, ids 18001-18020)
 * and the ride lock of the three collab crests - #included by vgdd2_engine.c after approxfix.c.
 * Numbers of this owner: events 650-664, conditions 1210-1224, actions 590-604, statuses 550-554, dynamic numbers
 * 195-196, history types 295-299, filter types 175-179, select places 58-59, cost places 80-82, event high half 0x10E.
 * USED: events 650 651, conditions 1210 1211 1212, actions 591 592 593 594, status 550, filter type 175, zone low 0xFD
 * (taken from the free zone lows, reported to the lead). Everything else of the range keeps the game's default: events
 * 652-664 never match, conditions 1213-1224 are false, actions 590 and 595-604 go to the game's dispatcher (nothing),
 * statuses 551-554 are never created, numbers / history types / filters 176-179 / places / the high half are not touched.
 * Action 590 ("a rear-guard performs drive checks") is NOT implemented: the game has it (action 93 -> status 0x34, read
 * by can_drive_check 0x140117fc0: Heavenly Shock of Distinction, Lagrele D-BT03/007 #0, target + duration 2).
 *
 * NO NEW HOOK. Every piece runs from an existing callback through a one-line call marked COLLAB MK: cond_hook,
 * disp_hook, eff_hook, status_of_effect, recpair_hook, pairbuild_hook, criteval_hook, ride_hook, hist_append_hook
 * (vgdd2_engine.c), the order play check and order-zone gate detours (dzbt11_e2.c), the select kind setup detour
 * (dzbt11_e5.c), engine_fight_reset.
 *
 * The cards. The nine <Mushi> units EX01-EX09 print stats instead of abilities (Skill, Finishing Attack, Super
 * Finishing Attack); the nine Attack set orders EX11-EX19 read them off THE ATTACKING UNIT. The crest EX20
 * "Mushiking: King of the Beetles Machine" puts up to three Attack cards into the order zone when it is gained and,
 * when a <Mushi> attacks, lets its owner {REST} one of them as a cost to "use that card's Attack", which is what makes
 * that card's own "Attack-{AUTO}{Order Zone}: When this Attack is used" trigger - the same shape as the game's
 * Operate (Blitz Technology Researcher, Uber D-BT07/069: action 190 = FightActOperation 0x1400ec0e0, which fires 182 /
 * 183 / 312 for each chosen order-zone card; Freischutz D-BT07/073 #1 triggers on 183) and Song (action 143 / event 115).
 *
 *   event 650   "this Attack is used": fired by action 591 to the Attack card's owner with a fresh record of that card
 *               as the event card. Dispatcher: subject_this_card (the game's "this card" handler, as its own 183).
 *   event 651   "you get this crest": FightActGetCrest (vf38 0x1400e9ad0, made by action 200) removes the crest from
 *               the token zone (state 1), appends it to the crest zone (state 2), updates the CONT abilities (state 3)
 *               and in state 4 writes resolution-store record 0x35 with its cards (0x1400e9d62 -> 0x1400c7810 ->
 *               0x1400c7480 -> history_append(hist+0x2540)); it fires no event. The history hook fires 651 for each
 *               card of that record, to its owner, with a fresh record (now in the crest zone, position 19, from
 *               where FightAbilityBase vf2 0x1400abf00 lets crest abilities trigger). Dispatcher: subject_this_card.
 *               Any crest may use it (it is not tied to card 18020).
 *   cond 1210   the attacking unit's printed Skill compared with `count` (count_compare: 1 >=, 2 <=, 3 >, 4 <, 5 ==,
 *               6 !=, 0 = >=). The attacker = battle_attacker 0x14014df00(game+0x6B0+0x60, 1), its stats = the table
 *               below by card id, else by card name (so a later printing with another id still has them); a unit
 *               that is not in the table has no stats and matches nothing.
 *   cond 1211   the attacking unit's Finishing Attack is `count` (79 Hitting, 80 Pinching, 81 Throwing = the race ids
 *               of the Attack cards).
 *   cond 1212   the attacking unit's Super Finishing Attack is the one Attack card `count` (18011-18019) asks for
 *               (e.g. 18017 Super Dangun -> "Dangun" = Five Horned Beetle 18007).
 *               None of 1210-1212 reads the subject block: step conditions and cond_kind on entries alike.
 *   action 591  "use that card's Attack": for each card paid for cost part `amount` (0-based) of THIS resolution
 *               (the game's own per-part lists hist+0xD80+0x17F0 = hist+0x2570, filled by cost_payment_state1
 *               0x14031e759, what dynamic 100 and qualifier 0x28 read; the store is cleared when an ability starts)
 *               that is the effect player's Attack card in the order zone, event 650 is fired. Give the effect a
 *               target that always exists (target 1 = you). Nothing is queued by the dispatcher itself.
 *               v10.6.98 (user 2026-11-13: "Mushiking set orders are activating twice"): ONE use per rest. A card
 *               whose Attack was already used this turn is skipped (a paid list that names it twice, a second
 *               591 for it, a stale list), and each use lets the card's AUTO resolve once: see cond 1213.
 *   cond 1213   this card (the condition's card) has a use of its Attack waiting: set by action 591 right before
 *               it fires 650, taken back by the first effect that is dispatched while this card's ability
 *               resolves (cmk_effect_seen, from eff_hook), and only in the turn and battle of the use. It is the
 *               step-0 condition of every Attack card's AUTO, so a second pending copy of that AUTO does nothing.
 *   action 592  "change the unit being attacked to the targets": the current battle's attacked list (battle =
 *               game+0x6B0+0x60: +0xBC8 record list, count +0xBD4, records +0xBE0; parallel byte list +0xBF0, count
 *               +0xBFC; filled once by FightBtlAttackStep 0x1400cf3a5 through 0x14014dc80 and read live by the guard
 *               step, the damage step, the close step and the "being attacked" queries through 0x14014def0) is
 *               emptied and refilled with the targets, through the game's own append 0x14014dc80. Only units of the
 *               attacker's opponent on VC / RC that the game's "cannot be attacked by" test 0x140118ca0 lets through
 *               (it tests statuses, not rows: the card names a back row unit); no such target -> nothing changes.
 *   action 593  "the attacking unit also battles the targets": the same append without emptying; a unit already
 *               being attacked is not added twice.
 *   action 594  status 550 on the targets (generic status case; a CONT of the crest on your player card, target
 *               0x260001): "you cannot play set orders, and can only put set orders into the order zone with this
 *               card's ability". Checked in the order play check 0x140132c70 (a set order is not offered, the CPU
 *               skips it) and in the order-zone gate 0x140114ea0 (FightActPutOrderZone drops a set order from its
 *               list unless the effect source record it passes is the status's granter). Set order = record filter
 *               5 = 3, as DZ-BT11 E2's status 511.
 *   filter 175  value 1: an Attack card (race or race2 79 / 80 / 81 by the game's record filter 7), value 0: not one.
 *               Query pairs (selects, costs, conditions, targets) and record pairs (trigger / history filters).
 *   zone low 0xFD  on a select with number mode 0x17 ("up to N cards with different grades": select_kind_setup
 *               0x140311bf2 sets request +4 = 0xF and +0x28F): ALSO at most one card per filter pair of the select =
 *               the request's +0x291, the flag mode 0x11 sets (mode 0x11 itself is a call select, request kind 0x10).
 *               Set after the game's select_kind_setup (its only caller, table_select_setup 0x1400b0cb3, then runs the
 *               select setup 0x14030f7b0, which with +0x291 stores the pairs at +0x30C and lists each pair's
 *               matches); cost_card_choosable_in 0x140166180 applies both rules one after the other (0x140166361
 *               grades, 0x1401663db pairs). The crest's "up to one Hitting Attack, Pinching Attack and Throwing
 *               Attack, each with different grades" = one select, pairs 7 = 79 | 7 = 80 | 7 = 81.
 *   ride lock   "You cannot ride cards other than <race>" of the three collab crests: table {crest id, race}. While
 *               the riding card's owner has that crest in the crest zone (query zone 0x11, what selector zone high
 *               0x48 "if you have a ... crest" adds), the card-level ride check 0x1401151e0 (ride phase, ride deck,
 *               persona ride, rides by effects; the UI and the CPU list their candidates through it) refuses every
 *               card without that race / race2.
 * The game code the values rely on is memcmp-checked at install (g_cmk_*_ok; off + logged on a mismatch: that piece
 * keeps the game's behaviour). Everything runs under GUARDED. */

#define CMK_EV_ATTACK_USED    650
#define CMK_EV_CREST_GOT      651
#define CMK_EV_LAST           664
#define CMK_COND_SKILL        1210
#define CMK_COND_FINISHING    1211
#define CMK_COND_SUPER        1212
#define CMK_COND_PENDING      1213     /* v10.6.98: this card's Attack use is waiting to resolve */
#define CMK_COND_LAST         1224
#define CMK_ACT_USE_ATTACK    591
#define CMK_ACT_RETARGET      592
#define CMK_ACT_ALSO_BATTLE   593
#define CMK_ACT_ORDER_LOCK    594
#define CMK_K_ORDER_LOCK      550
#define CMK_FILTER_ATTACK     175
#define CMK_ZONE_ONE_PER_PAIR 0xFD
#define CMK_RACE_HITTING      79
#define CMK_RACE_PINCHING     80
#define CMK_RACE_THROWING     81
#define CMK_STORE_CREST       0x35     /* FightActGetCrest's resolution-store record */
#define CMK_STORE_LIST        0x2540   /* resolution store list, relative to hist (game + 0x6B0) */
#define CMK_COST_LISTS        0x2570   /* cards paid per cost part of this resolution (hist + 0xD80 + 0x17F0) */
#define CMK_ZONE_CREST        0x11     /* query zone */
#define CMK_POS_ORDER         17
#define CMK_BATTLE_LIST       0xBC8    /* battle: the attacked units' record list */
#define CMK_BATTLE_BYTES      0xBF0    /* battle: one byte per attacked unit */
#define CMK_MAX_TARGETS       8
#define CMK_BATTLE_NO(g)      (*(int32_t *)((g) + 0x6B0 + 0xD78))   /* the game's battle counter (condition kind 11) */
#define CMK_USE_MAX           12

/* The printed stats of the nine <Mushi> units (cards/d_bt11_ex/_data/registry.json "mushi_stats" /
 * "mushi_attack_cards"): Skill (テクニック), Finishing Attack as the Attack race, and the Attack card whose third
 * bullet names this unit's Super Finishing Attack. */
static const struct { uint32_t id; int32_t skill, finishing; uint32_t super; } cmk_mushi[] = {
    {18001, 30, CMK_RACE_HITTING,  18011},   /* Tarandus Stag-beetle: Machine Gun Punches */
    {18002, 30, CMK_RACE_PINCHING, 18012},   /* Giraffe Stag-beetle: Bull Lock */
    {18003, 30, CMK_RACE_THROWING, 18013},   /* Hercules Beetle: Rolling Driver */
    {18004, 60, CMK_RACE_HITTING,  18014},   /* Elephant Beetle: Dragon Attack */
    {18005, 60, CMK_RACE_PINCHING, 18015},   /* Parry Stag-beetle: Rolling Clutch Hold */
    {18006, 60, CMK_RACE_THROWING, 18016},   /* Neptune Beetle: Sidescrew Throw */
    {18007, 90, CMK_RACE_HITTING,  18017},   /* Five Horned Beetle: Dangun (Super Dangun) */
    {18008, 90, CMK_RACE_PINCHING, 18018},   /* Flat Stag-beetle: Kingfisher Hug (Super Kingfisher Hug) */
    {18009, 90, CMK_RACE_THROWING, 18019},   /* Japanese Beetle: Tornado Throw (Super Tornado Throw) */
};
#define CMK_MUSHI_N ((int)(sizeof cmk_mushi / sizeof cmk_mushi[0]))

/* "You cannot ride cards other than <race>": {crest card id, race id}. */
static const struct { uint32_t crest; int32_t race; } cmk_ride_lock[] = {
    {18020, 78},   /* D-BT11/EX20 Mushiking: King of the Beetles Machine: <Mushi> */
    {18071, 82},   /* D-BT12/EX31 The Quintessential Quintuplets crest: <Quintuplet> */
    {18136, 83},   /* DZ-BT05/EX36 Love and Berry crest: <Fashionable Witch> */
};
#define CMK_RIDE_LOCK_N ((int)(sizeof cmk_ride_lock / sizeof cmk_ride_lock[0]))

typedef void (*CmkBattleAddFn)(uint8_t *battle, CardList *cards);       /* 0x14014dc80 */
typedef uint8_t (*CmkNoAttackFn)(void *unit, void *attacker);           /* 0x140118ca0: 1 = cannot be attacked */
typedef int (*CmkCrestsFn)(uint16_t player, uint32_t *ids, int max);

static CmkBattleAddFn cmk_battle_add;
static CmkNoAttackFn cmk_no_attack;
static int g_cmk_use_ok, g_cmk_crest_ok, g_cmk_battle_ok, g_cmk_select_ok, g_cmk_ride_ok, g_cmk_logs;

static void cmk_log(const char *fmt, ...);

/* v10.6.98: one use of an Attack card per rest, one resolution per use. */
static struct { void *live; int32_t turn, battle; int pending; } g_cmk_use[CMK_USE_MAX];

static void cmk_fight_reset(void) { g_cmk_logs = 0; memset(g_cmk_use, 0, sizeof g_cmk_use); }

static int cmk_use_slot(void *live, int32_t turn)        /* the slot of this card's use in this turn, or -1 */
{
    int i;
    for (i = 0; i < CMK_USE_MAX; i++)
        if (g_cmk_use[i].live == live && g_cmk_use[i].turn == turn && live) return i;
    return -1;
}

static void cmk_use_note(void *live, int32_t turn, int32_t battle)
{
    int i, k = 0;
    for (i = 0; i < CMK_USE_MAX; i++)                      /* a free slot, or one of another turn */
        if (!g_cmk_use[i].live || g_cmk_use[i].turn != turn) { k = i; break; }
    g_cmk_use[k].live = live; g_cmk_use[k].turn = turn; g_cmk_use[k].battle = battle; g_cmk_use[k].pending = 1;
}

/* From eff_hook, for every effect the game dispatches: the first one of an Attack card's own ability takes its
 * waiting use (condition 1213 is false from then on, so a second copy of that AUTO stops at its step 0). */
static void cmk_effect_seen(void)
{
    uint8_t *g = game();
    void *src;
    int k;
    for (k = 0; k < CMK_USE_MAX && !g_cmk_use[k].pending; k++) ;
    if (k == CMK_USE_MAX) return;                           /* nothing waiting: the usual case, no game read */
    if (!g || !(src = LIVE(EFFECT_SRC(g)))) return;
    k = cmk_use_slot(src, TURN_NO(g));
    if (k >= 0 && g_cmk_use[k].pending) {
        g_cmk_use[k].pending = 0;
        cmk_log("Attack card %u resolves its use (turn %d, battle %d)", FC_ID(src), TURN_NO(g), CMK_BATTLE_NO(g));
    }
}

static void cmk_log(const char *fmt, ...)
{
    va_list ap;
    if (!g_log || g_cmk_logs++ >= 120) return;
    va_start(ap, fmt);
    fputs("COLLAB MK: ", g_log);
    vfprintf(g_log, fmt, ap);
    va_end(ap);
    fputc('\n', g_log);
    fflush(g_log);
}

static int cmk_compare(int v, int n, uint16_t cmp)
{
    switch (cmp & 0xFFFF) {
    case 2: return v <= n;
    case 3: return v > n;
    case 4: return v < n;
    case 5: return v == n;
    case 6: return v != n;
    default: return v >= n;
    }
}

/* ---- filter 175: an Attack card ------------------------------------------------------------------------------ */
static int cmk_rec_is_attack(uint8_t *rec)
{
    return recpair_orig(rec, 7, CMK_RACE_HITTING) || recpair_orig(rec, 7, CMK_RACE_PINCHING) ||
           recpair_orig(rec, 7, CMK_RACE_THROWING);
}

static int cmk_card_is_attack(uint8_t *card)
{
    uint8_t rec[0xBA0];
    if (!card) return 0;
    rec_init(rec, card);
    return cmk_rec_is_attack(rec);
}

static uint8_t cmk_rec_filter(uint8_t *rec, int32_t value)          /* record pairs (trigger / history filters) */
{
    uint8_t r = 0;
    if (!rec) return 0;
    GUARDED("COLLAB MK filter 175 (record)", r = (uint8_t)((cmk_rec_is_attack(rec) != 0) == (value != 0)));
    return r;
}

static uint8_t cmk_crit(uint8_t *card, int32_t value)               /* query criteria (selects, costs, conditions) */
{
    uint8_t r = 0;
    if (!card) return 0;
    GUARDED("COLLAB MK filter 175 (query)", r = (uint8_t)((cmk_card_is_attack(card) != 0) == (value != 0)));
    return r;
}

/* ---- conditions 1210-1212: the attacking unit's printed Mushi stats ------------------------------------------ */
static int cmk_same_name(uint32_t a, uint32_t b)
{
    const wchar_t *na, *nb;
    uint32_t ia = a, ib = b;
    if (a == b) return 1;
    if (!card_name_of) return 0;
    na = card_name_of(&ia);
    nb = card_name_of(&ib);
    return na && nb && na[0] && wcscmp(na, nb) == 0;
}

static int cmk_mushi_row(uint32_t id)
{
    int i;
    for (i = 0; i < CMK_MUSHI_N; i++) if (cmk_mushi[i].id == id) return i;
    if (id < 100) return -1;
    for (i = 0; i < CMK_MUSHI_N; i++) if (cmk_same_name(id, cmk_mushi[i].id)) return i;
    return -1;
}

static int cmk_attacker_row(void)
{
    uint8_t *g = game(), *att;
    if (!g || !battle_attacker) return -1;
    att = (uint8_t *)battle_attacker(g + 0x6B0 + 0x60, 1);
    return att ? cmk_mushi_row(FC_ID(att)) : -1;
}

/* From cond_hook for kinds 1210-1224. */
static uint8_t cmk_condition(void *ctx, uint16_t kind, int count, uint16_t cmp)
{
    uint8_t r = 0;
    (void)ctx;
    if (kind == CMK_COND_PENDING) {                                     /* v10.6.98: this card's use is waiting */
        GUARDED("COLLAB MK condition 1213", {
            uint8_t *g = game();
            void *c = ctx ? LIVE((uint8_t *)ctx) : NULL;
            int k = g && c ? cmk_use_slot(c, TURN_NO(g)) : -1;
            r = (uint8_t)(k >= 0 && g_cmk_use[k].pending && g_cmk_use[k].battle == CMK_BATTLE_NO(g));
        })
        return r;
    }
    if (kind < CMK_COND_SKILL || kind > CMK_COND_SUPER) return 0;       /* 1214-1224 reserved: false */
    GUARDED("COLLAB MK condition 1210-1212", {
        int row = cmk_attacker_row();
        if (row >= 0) {
            if (kind == CMK_COND_SKILL) r = (uint8_t)cmk_compare(cmk_mushi[row].skill, count, cmp);
            else if (kind == CMK_COND_FINISHING) r = (uint8_t)(cmk_mushi[row].finishing == count);
            else r = (uint8_t)(cmk_mushi[row].super == (uint32_t)count);
        }
    })
    return r;
}

/* ---- events 650 / 651 ---------------------------------------------------------------------------------------- */
/* From disp_hook for events 650-664 (trig = &trigger.card). */
static uint8_t cmk_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    uint8_t r = 0;
    if (!self || !trig || !extra) return 0;
    if (ev != CMK_EV_ATTACK_USED && ev != CMK_EV_CREST_GOT) return 0;   /* 652-664 reserved: never */
    if (ev == CMK_EV_CREST_GOT && !g_cmk_crest_ok) return 0;
    if (ev == CMK_EV_ATTACK_USED && !g_cmk_use_ok) return 0;
    GUARDED("COLLAB MK trigger", r = subj_this_card(self, trig, extra, list));
    return r;
}

/* From hist_append_hook: FightActGetCrest's store record -> event 651 for each crest it put. */
static void cmk_history(uint8_t *list, uint8_t *rec)
{
    uint8_t *g = game(), *c;
    int i, n;
    if (!g_cmk_crest_ok || !g || !list || !rec || HREC_TYPE(rec) != CMK_STORE_CREST) return;
    if (list != g + 0x6B0 + CMK_STORE_LIST) return;
    n = HREC_COUNT(rec);
    c = HREC_CARDS(rec);
    for (i = 0; c && i < n && i < 4; i++, c += REC_SIZE) {
        uint8_t fresh[0xBA0];
        if (!LIVE(c) || CARD_ZONE(LIVE(c)) != 19) continue;   /* FightActSoulCharge writes kind 0x35 too: only a card now in the crest zone */
        rec_init(fresh, LIVE(c));
        cmk_log("event 651: player %u got crest %u", OWNER(fresh), FC_ID(LIVE(c)));
        fire_event(OWNER(fresh), CMK_EV_CREST_GOT, fresh);
    }
}

/* ---- action 591: use the Attack of the card(s) paid for cost part `amount` ----------------------------------- */
static int cmk_use_attack(uint16_t player, const uint8_t *eff)
{
    uint8_t *g = game(), *hist, **lists, *l, *recs;
    int32_t part, parts, n;
    int i, fired = 0;
    if (!g_cmk_use_ok || !g || !eff) return 0;
    hist = g + 0x6B0;
    part = *(int32_t *)(eff + 0x6C);
    parts = *(int32_t *)(hist + CMK_COST_LISTS + 8);
    lists = *(uint8_t ***)(hist + CMK_COST_LISTS);
    if (!lists || part < 0 || part >= parts || parts > 16 || !(l = lists[part])) {
        cmk_log("action 591: no cards paid for cost part %d of this ability", part);
        return 0;
    }
    n = *(int32_t *)(l + 0xC);
    recs = *(uint8_t **)(l + 0x18);
    for (i = 0; recs && i < n && i < CMK_MAX_TARGETS; i++) {
        uint8_t *live = (uint8_t *)LIVE(recs + (size_t)i * REC_SIZE);
        uint8_t fresh[0xBA0];
        if (!live || FC_PLAYER(live) != player || CARD_ZONE(live) != CMK_POS_ORDER || !cmk_card_is_attack(live)) continue;
        if (cmk_use_slot(live, TURN_NO(g)) >= 0) {           /* v10.6.98: one use per rest (rested until the stand phase) */
            cmk_log("action 591: card %u was already used this turn: not used again (entry %d of %d in the paid list)",
                    FC_ID(live), i, n);
            fired++;                                          /* not "no Attack card": say nothing more */
            continue;
        }
        cmk_use_note(live, TURN_NO(g), CMK_BATTLE_NO(g));    /* before the event: condition 1213 is read while it fires */
        rec_init(fresh, live);
        cmk_log("action 591: player %u uses the Attack of card %u (event 650)", player, FC_ID(live));
        fire_event(player, CMK_EV_ATTACK_USED, fresh);
        fired++;
    }
    if (!fired) cmk_log("action 591: the card paid for cost part %d is not an Attack card in the order zone", part);
    return fired;
}

/* ---- actions 592 / 593: the units being attacked ------------------------------------------------------------- */
static int cmk_attacked_has(uint8_t *battle, void *live)
{
    int i, n = *(int32_t *)(battle + CMK_BATTLE_LIST + 0xC);
    uint8_t *recs = *(uint8_t **)(battle + CMK_BATTLE_LIST + 0x18);
    for (i = 0; recs && i < n && i < 64; i++)
        if (LIVE(recs + (size_t)i * REC_SIZE) == live) return 1;
    return 0;
}

static int cmk_retarget(int add, uint8_t *targets)
{
    uint8_t *g = game(), *battle, *att;
    void *pick[CMK_MAX_TARGETS], **d;
    CardList l;
    int i, n, k = 0, have;
    int32_t cap;
    if (!g_cmk_battle_ok || !g || !targets || !battle_attacker) return 0;
    battle = g + 0x6B0 + 0x60;
    att = (uint8_t *)battle_attacker(battle, 1);
    if (!att) { cmk_log("action %d: no attacking unit", add ? CMK_ACT_ALSO_BATTLE : CMK_ACT_RETARGET); return 0; }
    n = *(int32_t *)(targets + 0xC);
    d = *(void ***)(targets + 0x18);
    for (i = 0; d && i < n && i < 64 && k < CMK_MAX_TARGETS; i++) {
        uint8_t *u = (uint8_t *)d[i];
        int j, dup = 0;
        if (!u || u == att || FC_PLAYER(u) == FC_PLAYER(att)) continue;
        if (CARD_ZONE(u) < 1 || CARD_ZONE(u) > 6) continue;                 /* a unit on VC / RC */
        if (cmk_no_attack(u, att)) { cmk_log("card %u cannot be attacked by card %u: not added", FC_ID(u), FC_ID(att)); continue; }
        if (add && cmk_attacked_has(battle, u)) continue;
        for (j = 0; j < k; j++) if (pick[j] == u) dup = 1;
        if (!dup) pick[k++] = u;
    }
    if (!k) { cmk_log("action %d: no unit to battle", add ? CMK_ACT_ALSO_BATTLE : CMK_ACT_RETARGET); return 0; }
    have = add ? *(int32_t *)(battle + CMK_BATTLE_LIST + 0xC) : 0;
    cap = *(int32_t *)(battle + CMK_BATTLE_LIST + 0x10);
    if (have < 0 || (cap > 0 && cap <= 4096 && have + k > cap)) return 0;
    cap = *(int32_t *)(battle + CMK_BATTLE_BYTES + 0x10);
    if (cap > 0 && cap <= 4096 && have + k > cap) return 0;
    if (!add) {                                                             /* the old targets are no longer attacked */
        *(int32_t *)(battle + CMK_BATTLE_LIST + 0xC) = 0;
        *(int32_t *)(battle + CMK_BATTLE_BYTES + 0xC) = 0;
    }
    memset(&l, 0, sizeof l);
    l.count = k; l.cap = CMK_MAX_TARGETS; l.data = pick;
    cmk_battle_add(battle, &l);
    for (i = 0; i < k; i++)
        cmk_log("card %u %s card %u (position %u)", FC_ID(att), add ? "also battles" : "now attacks", FC_ID(pick[i]),
                CARD_ZONE(pick[i]));
    return k;
}

/* From eff_hook for actions 591-593 (always handled: nothing is queued). */
static void cmk_effect(int16_t action, uint16_t player, const uint8_t *eff, uint8_t *targets)
{
    if (action == CMK_ACT_USE_ATTACK) cmk_use_attack(player, eff);
    else if (action == CMK_ACT_RETARGET) cmk_retarget(0, targets);
    else if (action == CMK_ACT_ALSO_BATTLE) cmk_retarget(1, targets);
}

/* ---- action 594 / status 550: set orders only by the crest ---------------------------------------------------- */
static int cmk_is_set_order(uint8_t *card)
{
    uint8_t rec[0xBA0];
    rec_init(rec, card);
    return recpair_orig(rec, 5, 3) != 0;
}

/* From the order play check detour (dzbt11_e2.c): pc = the player's own card. 1 = this card cannot be played. */
static int cmk_play_blocked(uint8_t *pc, uint8_t *card)
{
    if (!pc || !card || !b11e2_status(pc, CMK_K_ORDER_LOCK) || !cmk_is_set_order(card)) return 0;
    cmk_log("status 550: set order %u cannot be played", FC_ID(card));
    return 1;
}

/* From the order-zone gate detour (dzbt11_e2.c): pc = the player card of the order zone's owner, src = the effect
 * source record the game passes. 1 = this set order is not put there. */
static int cmk_oz_blocked(uint8_t *pc, uint8_t *card, uint8_t *src)
{
    uint8_t *e;
    if (!pc || !card || !(e = b11e2_status(pc, CMK_K_ORDER_LOCK)) || !cmk_is_set_order(card)) return 0;
    if (src && LIVE(src) && LIVE(src) == *(void **)e) return 0;         /* by the crest's own ability */
    cmk_log("status 550: set order %u is not put into the order zone (not by the crest's ability)", FC_ID(card));
    return 1;
}

/* ---- zone low 0xFD: one card per filter pair too (from the select kind setup detour, dzbt11_e5.c) -------------- */
static void cmk_select_setup(uint8_t *entry, uint8_t *req)
{
    if (!g_cmk_select_ok || !entry || !req || *(uint16_t *)(entry + 0x40) != CMK_ZONE_ONE_PER_PAIR) return;
    if (!req[0x28F]) return;                                            /* only on a "different grades" select */
    req[0x291] = 1;
}

/* ---- ride lock ----------------------------------------------------------------------------------------------- */
static int cmk_crests_game(uint16_t player, uint32_t *ids, int max)
{
    uint8_t q[0x700];                 /* on the stack: the ride check is asked from several places */
    void *buf[0xB8];
    CardList list;
    int i, n = 0;
    cq_init(q);
    *(uint16_t *)q = player;
    cq_zone(q, CMK_ZONE_CREST, -1);
    memset(&list, 0, sizeof list);
    list.alloc = game_allocator();
    list.cap = 0xB8;
    list.data = buf;
    cq_collect(q, &list);
    for (i = 0; i < list.count && i < 0xB8 && n < max; i++)
        if (list.data[i]) ids[n++] = FC_ID(list.data[i]);
    return n;
}
static CmkCrestsFn cmk_crests = cmk_crests_game;

/* From ride_hook: r = the game's (and the other ride rules') answer for riding `card`. */
static uint8_t cmk_ride(void *card, uint8_t r)
{
    uint32_t ids[8];
    uint8_t rec[0xBA0];
    int i, k, n, have_rec = 0;
    if (!r || !card || !g_cmk_ride_ok || !game()) return r;
    if (g_test_game && cmk_crests == cmk_crests_game) return r;     /* another module's self test: no real card query */
    n = cmk_crests(FC_PLAYER(card), ids, 8);
    for (i = 0; i < n; i++)
        for (k = 0; k < CMK_RIDE_LOCK_N; k++) {
            if (ids[i] != cmk_ride_lock[k].crest) continue;
            if (!have_rec) { rec_init(rec, card); have_rec = 1; }
            if (!recpair_orig(rec, 7, cmk_ride_lock[k].race)) return 0;     /* not that race: cannot be ridden */
        }
    return r;
}

/* ---- install: layout checks only ------------------------------------------------------------------------------ */
static int cmk_call_to(uintptr_t site, uintptr_t target)
{
    uint8_t *p = RVA(site);
    return p[0] == 0xE8 && p + 5 + *(int32_t *)(p + 1) == RVA(target);
}

static void install_collab_mk(void)
{
    static const uint8_t cost_bytes[] = {0x48, 0x8d, 0xaa, 0x78, 0x25, 0x00, 0x00, 0x4c, 0x8d, 0xba, 0x70, 0x25, 0x00,
                                         0x00};                         /* 0x14031e759: lea rbp,[rdx+0x2578]; lea r15,[rdx+0x2570] */
    static const uint8_t crest_bytes[] = {0xba, 0x35, 0x00, 0x00, 0x00, 0x44, 0x8b, 0xc0, 0x49, 0x8b, 0xce, 0xe8};
                                                                        /* 0x1400e9d62: FightActGetCrest state 4 */
    static const uint8_t store_bytes[] = {0x48, 0x8d, 0x8d, 0x40, 0x25, 0x00, 0x00};   /* 0x1400c753c lea rcx,[rbp+0x2540] */
    static const uint8_t pos19_bytes[] = {0x66, 0x83, 0x7b, 0x10, 0x13};               /* 0x1400abf55 cmp word [rbx+0x10],0x13 */
    static const uint8_t add_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x6c, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24,
                                        0x18, 0x57};                    /* 0x14014dc80 */
    static const uint8_t add2_bytes[] = {0x4c, 0x63, 0x87, 0xd4, 0x0b, 0x00, 0x00, 0x49, 0x69, 0xc8, 0x98, 0x0b, 0x00,
                                         0x00};                         /* 0x14014dcaf: count +0xBD4, records 0xB98 */
    static const uint8_t add3_bytes[] = {0x48, 0x63, 0x8f, 0xfc, 0x0b, 0x00, 0x00};    /* 0x14014dcd3: byte count +0xBFC */
    static const uint8_t list_bytes[] = {0x41, 0x8b, 0xae, 0xd4, 0x0b, 0x00, 0x00};    /* 0x14014de7f: the list's readers */
    static const uint8_t step_bytes[] = {0x48, 0x8b, 0xcd, 0x48, 0x8b, 0x56, 0x20, 0x48, 0x8b, 0x52, 0x08, 0xe8};
                                                                        /* 0x1400cf39a: the attack step fills it */
    static const uint8_t noatk_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x18, 0x57, 0x48, 0x83, 0xec, 0x20, 0x48, 0x8b, 0xfa,
                                          0x48, 0x8b, 0xd9};            /* 0x140118ca0 */
    static const uint8_t f291_bytes[] = {0x80, 0xbe, 0x91, 0x02, 0x00, 0x00, 0x00};    /* 0x14030fb71 cmp byte [rsi+0x291],0 */
    static const uint8_t f28f_bytes[] = {0x41, 0x38, 0xb7, 0x8f, 0x02, 0x00, 0x00};    /* 0x140166361 cmp [r15+0x28f],sil */
    static const uint8_t f291b_bytes[] = {0x41, 0x38, 0xb7, 0x91, 0x02, 0x00, 0x00};   /* 0x1401663db cmp [r15+0x291],sil */
    static const uint8_t m17_bytes[] = {0xc7, 0x43, 0x04, 0x0f, 0x00, 0x00, 0x00, 0xc6, 0x83, 0x8f, 0x02, 0x00, 0x00,
                                        0x01};                          /* 0x140311bf2: mode 0x17 */
    static const uint8_t zone11_bytes[] = {0xba, 0x11, 0x00, 0x00, 0x00};              /* 0x1400b89fd: zone high 0x48 */
    cmk_battle_add = (CmkBattleAddFn)RVA(0x14014dc80);
    cmk_no_attack = (CmkNoAttackFn)RVA(0x140118ca0);
    g_cmk_use_ok = memcmp(RVA(0x14031e759), cost_bytes, sizeof cost_bytes) == 0;
    g_cmk_crest_ok = memcmp(RVA(0x1400e9d62), crest_bytes, sizeof crest_bytes) == 0 && cmk_call_to(0x1400e9d6d, 0x1400c7810) &&
                     cmk_call_to(0x1400c78bd, 0x1400c7480) && memcmp(RVA(0x1400c753c), store_bytes, sizeof store_bytes) == 0 &&
                     memcmp(RVA(0x1400abf55), pos19_bytes, sizeof pos19_bytes) == 0;
    g_cmk_battle_ok = memcmp(RVA(0x14014dc80), add_bytes, sizeof add_bytes) == 0 &&
                      memcmp(RVA(0x14014dcaf), add2_bytes, sizeof add2_bytes) == 0 &&
                      memcmp(RVA(0x14014dcd3), add3_bytes, sizeof add3_bytes) == 0 &&
                      memcmp(RVA(0x14014de7f), list_bytes, sizeof list_bytes) == 0 &&
                      memcmp(RVA(0x1400cf39a), step_bytes, sizeof step_bytes) == 0 && cmk_call_to(0x1400cf3a5, 0x14014dc80) &&
                      memcmp(RVA(0x140118ca0), noatk_bytes, sizeof noatk_bytes) == 0 && battle_attacker != NULL;
    g_cmk_select_ok = memcmp(RVA(0x14030fb71), f291_bytes, sizeof f291_bytes) == 0 &&
                      memcmp(RVA(0x140166361), f28f_bytes, sizeof f28f_bytes) == 0 &&
                      memcmp(RVA(0x1401663db), f291b_bytes, sizeof f291b_bytes) == 0 &&
                      memcmp(RVA(0x140311bf2), m17_bytes, sizeof m17_bytes) == 0 && cmk_call_to(0x1400b0cb3, 0x140311a50);
    g_cmk_ride_ok = memcmp(RVA(0x1400b89fd), zone11_bytes, sizeof zone11_bytes) == 0;
    elog("COLLAB MK: event 650 / action 591 (use an Attack) %s, event 651 (crest gained) %s, actions 592/593 (attacked "
         "units) %s, zone low 0xFD %s, ride lock (%d crests) %s; conditions 1210-1212, filter 175, status 550 on",
         g_cmk_use_ok ? "on" : "OFF", g_cmk_crest_ok ? "on" : "OFF", g_cmk_battle_ok ? "on" : "OFF",
         g_cmk_select_ok ? "on" : "OFF", CMK_RIDE_LOCK_N, g_cmk_ride_ok ? "on" : "OFF");
}

/* ---- self test ------------------------------------------------------------------------------------------------ */
static int t_cmk_fire_n, t_cmk_fire_ev[4], t_cmk_add_n, t_cmk_add_count, t_cmk_subj_n, t_cmk_noatk_id;
static uint16_t t_cmk_fire_player[4];
static void *t_cmk_fire_live[4], *t_cmk_att, *t_cmk_added[CMK_MAX_TARGETS];
static uint32_t t_cmk_crest_ids[4];
static int t_cmk_crest_n;
static uint16_t t_cmk_crest_player;

static void t_cmk_fire(uint16_t p, uint16_t ev, uint8_t *card)
{
    if (t_cmk_fire_n < 4) { t_cmk_fire_ev[t_cmk_fire_n] = ev; t_cmk_fire_player[t_cmk_fire_n] = p; t_cmk_fire_live[t_cmk_fire_n] = LIVE(card); }
    t_cmk_fire_n++;
}
/* fake record of a fake live card: id, owner, position, live */
static void *t_cmk_rec_init(uint8_t *dst, void *live)
{
    memset(dst, 0, REC_SIZE);
    if (live) {
        *(uint32_t *)dst = FC_ID(live);
        OWNER(dst) = FC_PLAYER(live);
        POS(dst) = CARD_ZONE(live);
        LIVE(dst) = live;
    }
    return dst;
}
/* fake master data: race by card id (78 Mushi units 18001-18009, 79-81 Attack cards, 82 / 83 the other collabs),
 * order kind 3 (set order) for 18011-18019 and 7000 */
static int32_t t_cmk_race(uint32_t id)
{
    if (id >= 18001 && id <= 18009) return 78;
    if (id >= 18011 && id <= 18019) return 79 + (int32_t)((id - 18011) % 3);
    if (id == 18041) return 82;
    if (id == 18101) return 83;
    return 0;
}
static uint8_t t_cmk_recpair(uint8_t *rec, int16_t type, int32_t value)
{
    uint32_t id = *(uint32_t *)rec & 0x7FFFFFFFu;
    if (type == 7) return (uint8_t)(t_cmk_race(id) == value && value != 0);
    if (type == 5) return (uint8_t)(value == 3 && ((id >= 18011 && id <= 18019) || id == 7000));
    return 9;
}
static void *t_cmk_attacker(void *battle, uint8_t check) { (void)battle; (void)check; return t_cmk_att; }
static uint8_t t_cmk_noatk(void *unit, void *attacker) { (void)attacker; return (uint8_t)(FC_ID(unit) == (uint32_t)t_cmk_noatk_id); }
static void t_cmk_add(uint8_t *battle, CardList *cards)
{
    int i;
    t_cmk_add_n++;
    t_cmk_add_count = *(int32_t *)(battle + CMK_BATTLE_LIST + 0xC);       /* what was left when the append ran */
    for (i = 0; i < cards->count && i < CMK_MAX_TARGETS; i++) {
        t_cmk_added[i] = cards->data[i];
        LIVE(*(uint8_t **)(battle + CMK_BATTLE_LIST + 0x18) + (size_t)(*(int32_t *)(battle + CMK_BATTLE_LIST + 0xC)) * REC_SIZE) =
            cards->data[i];
        (*(int32_t *)(battle + CMK_BATTLE_LIST + 0xC))++;
        (*(int32_t *)(battle + CMK_BATTLE_BYTES + 0xC))++;
    }
}
static uint8_t t_cmk_subj(uint8_t *self, uint8_t *trig, uint8_t *extra, void *list)
{
    (void)trig; (void)list; t_cmk_subj_n++;
    return (uint8_t)(extra && LIVE(extra) == LIVE(self));
}
static int t_cmk_crests(uint16_t player, uint32_t *ids, int max)
{
    int i;
    if (player != t_cmk_crest_player) return 0;
    for (i = 0; i < t_cmk_crest_n && i < max; i++) ids[i] = t_cmk_crest_ids[i];
    return i;
}
static const wchar_t *t_cmk_name(uint32_t *id)
{
    if (*id == 18009 || *id == 13999) return L"\x30AB\x30D6\x30C8\x30E0\x30B7";      /* Japanese Beetle and a printing */
    if (*id == 18001) return L"T";
    if (*id == 500) return L"X";
    return L"";
}
static uint8_t t_cmk_cond_orig(void *ctx, void *a2, void *a3, void *a4, uint16_t kind, uint8_t *sel, uint8_t *subj, int count,
                               uint16_t cmp)
{
    (void)ctx; (void)a2; (void)a3; (void)a4; (void)kind; (void)sel; (void)subj; (void)count; (void)cmp; return 0;
}
static uint8_t t_cmk_disp_orig(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    (void)self; (void)trig; (void)ev; (void)extra; (void)list; return 0;
}
static uint8_t t_cmk_ride_orig(void *card, void *vg, uint8_t by_effect) { (void)card; (void)vg; (void)by_effect; return 1; }
static void *t_cmk_eff_orig(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl)
{
    (void)x; (void)a; (void)b; (void)c; (void)row; (void)eff; (void)targets; (void)addl; return (void *)5;
}
static void *t_cmk_status_apply(void *x, uint16_t a, void *targets, void *records)
{
    (void)x; (void)a; (void)targets; (void)records; return (void *)6;
}
static void t_cmk_add_crit(void *q, int32_t kind, int32_t sub, int32_t value, int32_t join, uint8_t flag)
{
    (void)q; (void)sub; (void)flag; t_cmk_fire_ev[0] = kind; t_cmk_fire_ev[1] = value; t_cmk_fire_ev[2] = join;
}
static void t_cmk_pair_orig(uint8_t *pair, void *query) { (void)pair; (void)query; t_cmk_fire_ev[3]++; }
static uint8_t t_cmk_crit_orig(void *q, uint8_t *card, int32_t *crit) { (void)q; (void)card; (void)crit; return 2; }

static void t_cmk_card(uint8_t *live, uint32_t id, uint16_t player, uint16_t zone)
{
    memset(live, 0, 0x100);
    *(uint32_t *)(live + 0x18) = id; FC_PLAYER(live) = player; CARD_ZONE(live) = zone;
}

static void self_test_collab_mk(void)
{
    static uint8_t g[0x4000], ctx[0x40], self[REC_SIZE], extra[REC_SIZE], trig[0x40], eff[0x100], pc0[0x100], pc1[0x100];
    static uint8_t att[0x100], u_vc[0x100], u_rc[0x100], u_back[0x100], u_own[0x100], atk1[0x100], atk2[0x100], unit[0x100];
    static uint8_t crest[0x100], other[0x100], paid[4 * REC_SIZE], attacked[8 * REC_SIZE], hrec[0xBD8], hcards[2 * REC_SIZE];
    static uint8_t targets[0x20], costlist[0x20], statuses[2 * STATUS_SIZE], entry[0x80], req[0x400], src[REC_SIZE];
    static uint8_t *listp[2];
    static void *tptr[8];
    FireFn f0 = fire_event; RecInitFn ri0 = rec_init; RecPairFn rp0 = recpair_orig; AttackerFn ba0 = battle_attacker;
    CmkNoAttackFn na0 = cmk_no_attack; CmkBattleAddFn bd0 = cmk_battle_add; SubjFn sj0 = subj_this_card;
    CmkCrestsFn cr0 = cmk_crests; CardNameFn nm0 = card_name_of; CondFn co0 = cond_orig; DispFn dp0 = disp_orig;
    RideFn rd0 = ride_orig; EffFn ef0 = eff_orig; StatusApplyFn sa0 = status_apply; AddCritFn ac0 = add_criterion;
    PairBuildFn pb0 = pairbuild_orig; CritEvalFn ce0 = criteval_orig; HistAppendFn ha0 = hist_append_orig;
    int uok = g_cmk_use_ok, cok = g_cmk_crest_ok, bok = g_cmk_battle_ok, sok = g_cmk_select_ok, rok = g_cmk_ride_ok;
    uint8_t *battle = g + 0x6B0 + 0x60, *hist = g + 0x6B0, pair[8];
    int32_t crit[3];
    int i;

    elog("self test: COLLAB MK (Mushiking: events 650-651, conditions 1210-1212, actions 591-594, filter 175, ride lock)");
    CHECK(g_cmk_use_ok, "COLLAB MK: cost_payment_state1 fills the per-part paid lists hist+0x2570 / +0x2578 (action 591 on)");
    CHECK(g_cmk_crest_ok, "COLLAB MK: FightActGetCrest state 4 writes store record 0x35 to hist+0x2540; crest abilities work "
                          "from position 19 (event 651 on)");
    CHECK(g_cmk_battle_ok, "COLLAB MK: the battle's attacked list (+0xBC8 / +0xBD4, bytes +0xBFC), its append 0x14014dc80 "
                           "called by the attack step, cannot_be_attacked_by 0x140118ca0 (actions 592 / 593 on)");
    CHECK(g_cmk_select_ok, "COLLAB MK: select request +0x28F (different grades, mode 0x17) and +0x291 (one per filter pair) "
                           "are both tested by cost_card_choosable_in; select_kind_setup has one caller (zone low 0xFD on)");
    CHECK(g_cmk_ride_ok, "COLLAB MK: selector zone high 0x48 = query zone 0x11, the crest zone (ride lock on)");
    CHECK(CMK_RIDE_LOCK_N == 3 && cmk_ride_lock[0].crest == 18020 && cmk_ride_lock[0].race == 78 &&
          cmk_ride_lock[1].crest == 18071 && cmk_ride_lock[1].race == 82 && cmk_ride_lock[2].crest == 18136 &&
          cmk_ride_lock[2].race == 83, "ride lock table: {18020, 78} {18071, 82} {18136, 83}");

    fire_event = t_cmk_fire; rec_init = t_cmk_rec_init; recpair_orig = t_cmk_recpair; battle_attacker = t_cmk_attacker;
    cmk_no_attack = t_cmk_noatk; cmk_battle_add = t_cmk_add; subj_this_card = t_cmk_subj; cmk_crests = t_cmk_crests;
    card_name_of = t_cmk_name; cond_orig = t_cmk_cond_orig; disp_orig = t_cmk_disp_orig; ride_orig = t_cmk_ride_orig;
    eff_orig = t_cmk_eff_orig; status_apply = t_cmk_status_apply;
    g_cmk_use_ok = g_cmk_crest_ok = g_cmk_battle_ok = g_cmk_select_ok = g_cmk_ride_ok = 1;
    memset(g, 0, sizeof g); g_test_game = g;
    memset(ctx, 0, sizeof ctx);

    /* ---- the stats table ---- */
    {
        int ok = CMK_MUSHI_N == 9;
        for (i = 0; ok && i < 9; i++)
            ok = cmk_mushi[i].id == 18001u + (uint32_t)i && cmk_mushi[i].skill == 30 * (i / 3 + 1) &&
                 cmk_mushi[i].finishing == 79 + i % 3 && cmk_mushi[i].super == 18011u + (uint32_t)i;
        CHECK(ok, "stats table: EX01-EX09 = Skill 30 / 60 / 90 by grade 3 / 2 / 1, Hitting / Pinching / Throwing, super "
                  "finishing attack = the Attack card ten numbers up");
    }

    /* ---- conditions 1210-1212 ---- */
    t_cmk_card(att, 18004, 0, 3); t_cmk_att = att;                       /* Elephant Beetle: Skill 60, Hitting, Dragon Attack */
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1210, NULL, NULL, 50, 1) == 1 && cond_hook(ctx, NULL, NULL, NULL, 1210, NULL, NULL, 20, 0) == 1 &&
          cond_hook(ctx, NULL, NULL, NULL, 1210, NULL, NULL, 60, 1) == 1,
          "1210: Elephant Beetle (Skill 60) has Skill 50 / 20 / 60 or greater (through cond_hook)");
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1210, NULL, NULL, 80, 1) == 0, "1210: ... but not Skill 80 or greater");
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1211, NULL, NULL, 79, 0) == 1 && cond_hook(ctx, NULL, NULL, NULL, 1211, NULL, NULL, 80, 0) == 0 &&
          cond_hook(ctx, NULL, NULL, NULL, 1211, NULL, NULL, 81, 0) == 0, "1211: its Finishing Attack is Hitting (79) only");
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1212, NULL, NULL, 18014, 0) == 1 && cond_hook(ctx, NULL, NULL, NULL, 1212, NULL, NULL, 18011, 0) == 0 &&
          cond_hook(ctx, NULL, NULL, NULL, 1212, NULL, NULL, 18017, 0) == 0,
          "1212: its Super Finishing Attack is Dragon Attack (18014), not Machine Gun Punches / Dangun");
    t_cmk_card(att, 18007, 0, 1);                                        /* Five Horned Beetle on VC */
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1212, NULL, NULL, 18017, 0) == 1 && cond_hook(ctx, NULL, NULL, NULL, 1210, NULL, NULL, 80, 1) == 1 &&
          cond_hook(ctx, NULL, NULL, NULL, 1211, NULL, NULL, 79, 0) == 1,
          "Five Horned Beetle: Super Dangun (18017) asks for its \"Dangun\"; Skill 90 >= 80; Hitting");
    t_cmk_card(att, 18001, 0, 1);
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1210, NULL, NULL, 50, 1) == 0 && cond_hook(ctx, NULL, NULL, NULL, 1210, NULL, NULL, 20, 1) == 1,
          "Tarandus Stag-beetle (Skill 30): 20 or greater yes, 50 or greater no");
    t_cmk_card(att, 13999, 0, 4);                                        /* another printing of Japanese Beetle */
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1212, NULL, NULL, 18019, 0) == 1 && cond_hook(ctx, NULL, NULL, NULL, 1211, NULL, NULL, 81, 0) == 1,
          "a card with another id and the same card name as Japanese Beetle has its stats (Tornado Throw, Throwing)");
    t_cmk_card(att, 500, 0, 1);
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1210, NULL, NULL, 0, 1) == 0 && cond_hook(ctx, NULL, NULL, NULL, 1211, NULL, NULL, 79, 0) == 0 &&
          cond_hook(ctx, NULL, NULL, NULL, 1212, NULL, NULL, 18011, 0) == 0,
          "a unit without printed stats matches no bullet (not even Skill 0 or greater)");
    t_cmk_att = NULL;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1210, NULL, NULL, 20, 1) == 0 && cond_hook(ctx, NULL, NULL, NULL, 1212, NULL, NULL, 18011, 0) == 0,
          "1210-1212: no attacking unit -> false");
    t_cmk_card(att, 18004, 0, 3); t_cmk_att = att;
    for (i = 1214; i <= CMK_COND_LAST; i++) if (cond_hook(ctx, NULL, NULL, NULL, (uint16_t)i, NULL, NULL, 0, 0)) break;
    CHECK(i > CMK_COND_LAST, "conditions 1214-1224 (reserved, unused) are false");

    /* ---- filter 175 ---- */
    add_criterion = t_cmk_add_crit; pairbuild_orig = t_cmk_pair_orig; criteval_orig = t_cmk_crit_orig;
    memset(pair, 0, sizeof pair);
    *(int16_t *)pair = CMK_FILTER_ATTACK; *(int16_t *)(pair + 2) = 2; *(int32_t *)(pair + 4) = 1;
    memset(t_cmk_fire_ev, 0, sizeof t_cmk_fire_ev);
    pairbuild_hook(pair, NULL);
    CHECK(t_cmk_fire_ev[0] == CMK_FILTER_ATTACK && t_cmk_fire_ev[1] == 1 && t_cmk_fire_ev[2] == 2 && t_cmk_fire_ev[3] == 0,
          "filter 175: the pair becomes criterion 175 (value and join word kept), through the pair builder hook");
    *(int16_t *)pair = 176;
    pairbuild_hook(pair, NULL);
    CHECK(t_cmk_fire_ev[3] == 1, "filter 176 (reserved, unused): the game's pair builder");
    t_cmk_card(atk1, 18011, 0, CMK_POS_ORDER); t_cmk_card(atk2, 18018, 0, CMK_POS_ORDER); t_cmk_card(unit, 18003, 0, 9);
    crit[0] = CMK_FILTER_ATTACK; crit[1] = 0; crit[2] = 1;
    CHECK(criteval_hook(NULL, atk1, crit) == 1 && criteval_hook(NULL, atk2, crit) == 1 && criteval_hook(NULL, unit, crit) == 0,
          "filter 175 value 1: Machine Gun Punches (Hitting) and Super Kingfisher Hug (Pinching) match, a <Mushi> unit does not");
    crit[2] = 0;
    CHECK(criteval_hook(NULL, atk1, crit) == 0 && criteval_hook(NULL, unit, crit) == 1 && criteval_hook(NULL, NULL, crit) == 0,
          "filter 175 value 0: not an Attack card; no card -> no");
    crit[0] = 177;
    CHECK(criteval_hook(NULL, atk1, crit) == 2, "criterion 177 (reserved, unused): the game's evaluator");
    t_cmk_rec_init(self, atk2);
    CHECK(recpair_hook(self, CMK_FILTER_ATTACK, 1) == 1 && recpair_hook(self, CMK_FILTER_ATTACK, 0) == 0 &&
          recpair_hook(self, 178, 1) == 9, "filter 175 on a card record; record filter 178 (reserved) = the game's test");

    /* ---- event 650 / action 591 ---- */
    memset(paid, 0, sizeof paid); memset(costlist, 0, sizeof costlist); memset(eff, 0, sizeof eff);
    LIVE(paid) = atk1;
    *(int32_t *)(costlist + 0xC) = 1; *(uint8_t **)(costlist + 0x18) = paid;
    listp[0] = costlist; listp[1] = NULL;
    *(uint8_t ***)(hist + CMK_COST_LISTS) = listp; *(int32_t *)(hist + CMK_COST_LISTS + 8) = 1;
    *(int16_t *)(eff + 0x68) = CMK_ACT_USE_ATTACK; *(int32_t *)(eff + 0x6C) = 0;
    t_cmk_fire_n = 0;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == NULL && t_cmk_fire_n == 1 && t_cmk_fire_ev[0] == 650 &&
          t_cmk_fire_player[0] == 0 && t_cmk_fire_live[0] == atk1,
          "action 591: the Attack card rested for cost part 0 gets event 650 (to its owner, event card = that card); nothing "
          "queued, through eff_hook");
    t_cmk_fire_n = 0; *(int32_t *)(eff + 0x6C) = 1;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == NULL && t_cmk_fire_n == 0, "action 591: no cards paid for that cost part -> nothing");
    *(int32_t *)(eff + 0x6C) = 0; LIVE(paid) = unit;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == NULL && t_cmk_fire_n == 0, "action 591: a paid card that is not an Attack card -> nothing");
    LIVE(paid) = atk1; CARD_ZONE(atk1) = 11;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == NULL && t_cmk_fire_n == 0, "action 591: an Attack card that left the order zone -> nothing");
    CARD_ZONE(atk1) = CMK_POS_ORDER;
    CHECK(eff_hook(NULL, 1, 0, NULL, NULL, eff, NULL, NULL) == NULL && t_cmk_fire_n == 0, "action 591: the other player's card -> nothing");
    g_cmk_use_ok = 0;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == NULL && t_cmk_fire_n == 0, "action 591 off when the layout check failed");
    g_cmk_use_ok = 1;
    *(uint8_t ***)(hist + CMK_COST_LISTS) = NULL; *(int32_t *)(hist + CMK_COST_LISTS + 8) = 0;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == NULL && t_cmk_fire_n == 0, "action 591: no cost lists -> nothing");
    /* ---- v10.6.98: one use per rest, one resolution per use ---- */
    cmk_fight_reset();
    *(uint8_t ***)(hist + CMK_COST_LISTS) = listp; *(int32_t *)(hist + CMK_COST_LISTS + 8) = 1;
    *(int16_t *)(eff + 0x68) = CMK_ACT_USE_ATTACK; *(int32_t *)(eff + 0x6C) = 0;
    memset(paid, 0, sizeof paid); LIVE(paid) = atk1; LIVE(paid + REC_SIZE) = atk1; *(int32_t *)(costlist + 0xC) = 2;
    TURN_NO(g) = 3; CMK_BATTLE_NO(g) = 2; t_cmk_fire_n = 0;
    memset(ctx, 0, sizeof ctx); LIVE(ctx) = atk1;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1213, NULL, NULL, 0, 0) == 0, "1213: no use waiting before the Attack is used");
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == NULL && t_cmk_fire_n == 1 && t_cmk_fire_live[0] == atk1,
          "action 591: a paid list that names the card twice fires 650 once");
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1213, NULL, NULL, 0, 0) == 1, "1213: the use is waiting after action 591");
    LIVE(ctx) = atk2;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1213, NULL, NULL, 0, 0) == 0, "1213: not for another Attack card");
    LIVE(ctx) = atk1; *(int32_t *)(costlist + 0xC) = 1;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == NULL && t_cmk_fire_n == 1,
          "action 591: a second 591 for a card already used this turn fires nothing");
    *(int16_t *)(eff + 0x68) = 1; LIVE(EFFECT_SRC(g)) = crest;
    eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL);
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1213, NULL, NULL, 0, 0) == 1, "1213: an effect of another card's ability leaves the use waiting");
    LIVE(EFFECT_SRC(g)) = atk1;
    eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL);
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1213, NULL, NULL, 0, 0) == 0,
          "1213: false once the card's own ability dispatched an effect (a second copy of the AUTO stops at step 0)");
    *(int16_t *)(eff + 0x68) = CMK_ACT_USE_ATTACK; LIVE(EFFECT_SRC(g)) = crest; LIVE(paid) = atk2;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == NULL && t_cmk_fire_n == 2 && t_cmk_fire_live[1] == atk2,
          "action 591: another Attack card can be used in the same turn");
    LIVE(ctx) = atk2; CMK_BATTLE_NO(g) = 3;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1213, NULL, NULL, 0, 0) == 0, "1213: a use that was not resolved in its battle does not carry over");
    TURN_NO(g) = 5; CMK_BATTLE_NO(g) = 1; LIVE(paid) = atk1; LIVE(ctx) = atk1;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == NULL && t_cmk_fire_n == 3 && t_cmk_fire_live[2] == atk1 &&
          cond_hook(ctx, NULL, NULL, NULL, 1213, NULL, NULL, 0, 0) == 1,
          "action 591: the card can be used again in a later turn (it stood in the stand phase)");
    cmk_fight_reset();
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1213, NULL, NULL, 0, 0) == 0, "1213: cleared at fight setup");
    TURN_NO(g) = 0; CMK_BATTLE_NO(g) = 0; LIVE(EFFECT_SRC(g)) = NULL; LIVE(paid) = atk1; LIVE(paid + REC_SIZE) = NULL;
    *(uint8_t ***)(hist + CMK_COST_LISTS) = NULL; *(int32_t *)(hist + CMK_COST_LISTS + 8) = 0;
    *(int16_t *)(eff + 0x68) = 590;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)5, "action 590 (not implemented: the game's action 93 does it) goes to the game's dispatcher");
    *(int16_t *)(eff + 0x68) = 595;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)5, "action 595 (reserved, unused) goes to the game's dispatcher");

    memset(self, 0, sizeof self); memset(extra, 0, sizeof extra); memset(trig, 0, sizeof trig);
    LIVE(self) = atk1; LIVE(extra) = atk1; *(uint16_t *)(trig + 0xC) = 650; t_cmk_subj_n = 0;
    CHECK(disp_hook(self, trig, 650, extra, NULL) == 1 && t_cmk_subj_n == 1, "650: this card's own Attack trigger matches (subject_this_card), through disp_hook");
    LIVE(extra) = atk2;
    CHECK(disp_hook(self, trig, 650, extra, NULL) == 0, "650: another Attack card in the order zone does not trigger");
    LIVE(extra) = crest; t_cmk_card(crest, 18020, 0, 19); LIVE(self) = crest; *(uint16_t *)(trig + 0xC) = 651;
    CHECK(disp_hook(self, trig, 651, extra, NULL) == 1, "651: the crest that was gained matches");
    LIVE(self) = atk1;
    CHECK(disp_hook(self, trig, 651, extra, NULL) == 0, "651: other cards do not");
    LIVE(self) = crest; g_cmk_crest_ok = 0;
    CHECK(disp_hook(self, trig, 651, extra, NULL) == 0, "651 off when the layout check failed");
    g_cmk_crest_ok = 1;
    for (i = 652; i <= CMK_EV_LAST; i++) {
        *(uint16_t *)(trig + 0xC) = (uint16_t)i;
        if (disp_hook(self, trig, (uint16_t)i, extra, NULL)) break;
    }
    CHECK(i > CMK_EV_LAST, "652-664 (reserved) never match");

    /* ---- event 651 from the history hook ---- */
    memset(hrec, 0, sizeof hrec); memset(hcards, 0, sizeof hcards);
    HREC_TYPE(hrec) = CMK_STORE_CREST; HREC_COUNT(hrec) = 1; HREC_CARDS(hrec) = hcards; LIVE(hcards) = crest;
    t_cmk_fire_n = 0;
    cmk_history(hist + CMK_STORE_LIST, hrec);
    CHECK(t_cmk_fire_n == 1 && t_cmk_fire_ev[0] == 651 && t_cmk_fire_player[0] == 0 && t_cmk_fire_live[0] == crest,
          "651 is fired for the crest of a FightActGetCrest store record (type 0x35), to its owner");
    t_cmk_fire_n = 0;
    cmk_history(hist + 0x10, hrec);
    HREC_TYPE(hrec) = 0x34; cmk_history(hist + CMK_STORE_LIST, hrec);
    HREC_TYPE(hrec) = CMK_STORE_CREST; LIVE(hcards) = NULL; cmk_history(hist + CMK_STORE_LIST, hrec);
    CHECK(t_cmk_fire_n == 0, "651: not from a turn list, not for another record type, not without a live card");
    LIVE(hcards) = crest; CARD_ZONE(crest) = 7; cmk_history(hist + CMK_STORE_LIST, hrec); CARD_ZONE(crest) = 19;
    CHECK(t_cmk_fire_n == 0, "651: not for a kind-0x35 record whose card is not in the crest zone (a soul charge)");
    LIVE(hcards) = crest; g_cmk_crest_ok = 0; cmk_history(hist + CMK_STORE_LIST, hrec);
    CHECK(t_cmk_fire_n == 0, "651 not fired when the layout check failed");
    g_cmk_crest_ok = 1;

    /* ---- actions 592 / 593 ---- */
    t_cmk_card(att, 18006, 0, 3);                                        /* Neptune Beetle attacking from the front row */
    t_cmk_card(u_vc, 600, 1, 1); t_cmk_card(u_rc, 601, 1, 3); t_cmk_card(u_back, 602, 1, 5); t_cmk_card(u_own, 603, 0, 4);
    memset(attacked, 0, sizeof attacked);
    *(uint8_t **)(battle + CMK_BATTLE_LIST + 0x18) = attacked; *(int32_t *)(battle + CMK_BATTLE_LIST + 0x10) = 8;
    *(int32_t *)(battle + CMK_BATTLE_BYTES + 0x10) = 8;
    LIVE(attacked) = u_vc; *(int32_t *)(battle + CMK_BATTLE_LIST + 0xC) = 1; *(int32_t *)(battle + CMK_BATTLE_BYTES + 0xC) = 1;
    memset(targets, 0, sizeof targets); tptr[0] = u_back;
    *(int32_t *)(targets + 0xC) = 1; *(void ***)(targets + 0x18) = tptr;
    *(int16_t *)(eff + 0x68) = CMK_ACT_RETARGET; t_cmk_add_n = 0; t_cmk_noatk_id = -1;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, targets, NULL) == NULL && t_cmk_add_n == 1 && t_cmk_add_count == 0 &&
          t_cmk_added[0] == u_back && *(int32_t *)(battle + CMK_BATTLE_LIST + 0xC) == 1 && LIVE(attacked) == u_back &&
          *(int32_t *)(battle + CMK_BATTLE_BYTES + 0xC) == 1,
          "action 592: the attacked list is emptied and refilled with the chosen back row rear-guard (the game's append)");
    *(int16_t *)(eff + 0x68) = CMK_ACT_ALSO_BATTLE; tptr[0] = u_vc; t_cmk_add_n = 0;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, targets, NULL) == NULL && t_cmk_add_n == 1 && t_cmk_add_count == 1 &&
          *(int32_t *)(battle + CMK_BATTLE_LIST + 0xC) == 2 && LIVE(attacked) == u_back && LIVE(attacked + REC_SIZE) == u_vc &&
          *(int32_t *)(battle + CMK_BATTLE_BYTES + 0xC) == 2,
          "action 593: the opponent's vanguard is added: the attacker battles the rear-guard and the vanguard");
    t_cmk_add_n = 0;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, targets, NULL) == NULL && t_cmk_add_n == 0 && *(int32_t *)(battle + CMK_BATTLE_LIST + 0xC) == 2,
          "action 593: a unit already being attacked is not added twice");
    *(int16_t *)(eff + 0x68) = CMK_ACT_RETARGET; tptr[0] = u_own; t_cmk_add_n = 0;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, targets, NULL) == NULL && t_cmk_add_n == 0 && *(int32_t *)(battle + CMK_BATTLE_LIST + 0xC) == 2,
          "action 592: the attacker's own side cannot become the target; the list is left alone");
    tptr[0] = u_rc; t_cmk_noatk_id = 601;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, targets, NULL) == NULL && t_cmk_add_n == 0 && *(int32_t *)(battle + CMK_BATTLE_LIST + 0xC) == 2,
          "action 592: a unit the game says cannot be attacked is not made the target");
    t_cmk_noatk_id = -1; CARD_ZONE(u_rc) = 11;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, targets, NULL) == NULL && t_cmk_add_n == 0, "action 592: a card that is no longer a unit on the field -> nothing");
    CARD_ZONE(u_rc) = 3; t_cmk_att = NULL;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, targets, NULL) == NULL && t_cmk_add_n == 0, "action 592: no attacking unit -> nothing");
    t_cmk_att = att; *(int32_t *)(targets + 0xC) = 0;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, targets, NULL) == NULL && t_cmk_add_n == 0 && *(int32_t *)(battle + CMK_BATTLE_LIST + 0xC) == 2,
          "action 592: no target chosen -> the attack is unchanged");
    *(int32_t *)(targets + 0xC) = 1; g_cmk_battle_ok = 0;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, targets, NULL) == NULL && t_cmk_add_n == 0, "actions 592 / 593 off when the layout check failed");
    g_cmk_battle_ok = 1;
    *(uint8_t **)(battle + CMK_BATTLE_LIST + 0x18) = NULL; *(int32_t *)(battle + CMK_BATTLE_LIST + 0xC) = 0;
    *(int32_t *)(battle + CMK_BATTLE_BYTES + 0xC) = 0;

    /* ---- action 594 / status 550 ---- */
    *(int16_t *)(eff + 0x68) = CMK_ACT_ORDER_LOCK;
    CHECK(status_of_effect(eff) == CMK_K_ORDER_LOCK && eff_hook(NULL, 0, 0, NULL, NULL, eff, targets, NULL) == (void *)6,
          "action 594 -> status 550 through the generic status case");
    memset(pc0, 0, sizeof pc0); memset(pc1, 0, sizeof pc1); memset(statuses, 0, sizeof statuses);
    FC_STATUS(pc0) = statuses; FC_STATUS_N(pc0) = 1;
    *(void **)statuses = crest; *(int32_t *)(statuses + 0x1C) = CMK_K_ORDER_LOCK; statuses[0x38] = 1;
    t_cmk_card(other, 7000, 0, 9);                                        /* some set order in hand */
    CHECK(cmk_play_blocked(pc0, atk1) == 1 && cmk_play_blocked(pc0, other) == 1,
          "status 550: set orders (an Attack card, another set order) cannot be played");
    CHECK(cmk_play_blocked(pc0, unit) == 0 && cmk_play_blocked(pc1, atk1) == 0,
          "status 550: units / other cards are not touched; a player without the crest plays set orders");
    memset(src, 0, sizeof src); LIVE(src) = crest;
    CHECK(cmk_oz_blocked(pc0, atk1, src) == 0, "status 550: the crest's own ability puts a set order into the order zone");
    LIVE(src) = unit;
    CHECK(cmk_oz_blocked(pc0, atk1, src) == 1 && cmk_oz_blocked(pc0, other, src) == 1,
          "status 550: another card's ability does not put a set order into the order zone");
    LIVE(src) = NULL;
    CHECK(cmk_oz_blocked(pc0, atk1, src) == 1 && cmk_oz_blocked(pc0, atk1, NULL) == 1, "status 550: nor does a rule placement (no source)");
    CHECK(cmk_oz_blocked(pc0, unit, src) == 0 && cmk_oz_blocked(pc1, atk1, src) == 0,
          "status 550: a unit card (e.g. into memory / a Prison) passes; no crest -> the game's own gate");
    statuses[0x38] = 0;
    CHECK(cmk_play_blocked(pc0, atk1) == 0 && cmk_oz_blocked(pc0, atk1, NULL) == 0, "status 550 inactive (the CONT stopped applying) -> nothing");

    /* ---- zone low 0xFD ---- */
    memset(entry, 0, sizeof entry); memset(req, 0, sizeof req);
    *(uint16_t *)(entry + 0x40) = CMK_ZONE_ONE_PER_PAIR; *(uint16_t *)(entry + 0x42) = 0x15; *(int16_t *)(entry + 0x6C) = 0x17;
    req[0x28F] = 1;
    cmk_select_setup(entry, req);
    CHECK(req[0x291] == 1 && req[0x28F] == 1, "zone low 0xFD on a mode 0x17 select: the request also gets 'one card per filter pair' (+0x291)");
    req[0x291] = 0; req[0x28F] = 0;
    cmk_select_setup(entry, req);
    CHECK(req[0x291] == 0, "zone low 0xFD without the game's 'different grades' flag: nothing");
    req[0x28F] = 1; *(uint16_t *)(entry + 0x40) = 1;
    cmk_select_setup(entry, req);
    CHECK(req[0x291] == 0, "another zone low: the request is left alone");
    *(uint16_t *)(entry + 0x40) = CMK_ZONE_ONE_PER_PAIR; g_cmk_select_ok = 0;
    cmk_select_setup(entry, req);
    CHECK(req[0x291] == 0, "zone low 0xFD off when the layout check failed");
    g_cmk_select_ok = 1;

    /* ---- ride lock ---- */
    t_cmk_crest_player = 0; t_cmk_crest_n = 1; t_cmk_crest_ids[0] = 18020;
    t_cmk_card(unit, 18003, 0, 9); t_cmk_card(other, 600, 0, 9);
    CHECK(ride_hook(unit, NULL, 0) == 1 && ride_hook(other, NULL, 0) == 0 && ride_hook(other, NULL, 1) == 0,
          "ride lock: with the Mushiking crest a <Mushi> can be ridden, another card cannot (by an effect either), through ride_hook");
    FC_PLAYER(other) = 1;
    CHECK(ride_hook(other, NULL, 0) == 1, "ride lock: the other player (no crest) rides anything");
    FC_PLAYER(other) = 0; t_cmk_crest_ids[0] = 493;
    CHECK(ride_hook(other, NULL, 0) == 1, "ride lock: a crest that is not in the table changes nothing");
    t_cmk_crest_ids[0] = 18071; t_cmk_card(u_own, 18041, 0, 9);
    CHECK(ride_hook(u_own, NULL, 0) == 1 && ride_hook(unit, NULL, 0) == 0, "ride lock: Quintuplets crest 18071 = only <Quintuplet> (82)");
    t_cmk_crest_ids[0] = 18136; t_cmk_card(u_own, 18101, 0, 9);
    CHECK(ride_hook(u_own, NULL, 0) == 1 && ride_hook(unit, NULL, 0) == 0, "ride lock: Love and Berry crest 18136 = only <Fashionable Witch> (83)");
    t_cmk_crest_n = 0;
    CHECK(ride_hook(unit, NULL, 0) == 1 && ride_hook(other, NULL, 0) == 1, "ride lock: no crest -> the game's answer");
    t_cmk_crest_n = 1; t_cmk_crest_ids[0] = 18020; g_cmk_ride_ok = 0;
    CHECK(ride_hook(other, NULL, 0) == 1, "ride lock off when the layout check failed");
    g_cmk_ride_ok = 1;
    CHECK(cmk_ride(other, 0) == 0, "ride lock never turns a 'no' of the game into a 'yes'");

    g_cmk_logs = 5; cmk_fight_reset();
    CHECK(g_cmk_logs == 0, "fight setup resets the log counter (the module keeps no per-fight notes)");

    g_test_game = NULL; t_cmk_att = NULL;
    fire_event = f0; rec_init = ri0; recpair_orig = rp0; battle_attacker = ba0; cmk_no_attack = na0; cmk_battle_add = bd0;
    subj_this_card = sj0; cmk_crests = cr0; card_name_of = nm0; cond_orig = co0; disp_orig = dp0; ride_orig = rd0;
    eff_orig = ef0; status_apply = sa0; add_criterion = ac0; pairbuild_orig = pb0; criteval_orig = ce0; hist_append_orig = ha0;
    g_cmk_use_ok = uok; g_cmk_crest_ok = cok; g_cmk_battle_ok = bok; g_cmk_select_ok = sok; g_cmk_ride_ok = rok;
    g_cmk_logs = 0;
}
