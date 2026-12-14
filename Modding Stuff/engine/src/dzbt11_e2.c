/* ---- DZ-BT11 worker E2 (for v10.6.30): AutoMOD gauges, "placed from the order zone", the first guardian of a
 * battle, the Prison call block, the Grimoire-only order zone, "Energy Blast any number of times" --------------------
 * #included by vgdd2_engine.c after dzbt10_fixes.c. Numbers of this worker: events 550-559, conditions 1110-1119,
 * actions 490-499, statuses 510-511, dynamic numbers 147-148, history types 230-239, filter types 114-117, event high
 * halves 0x103-0x105, select places 46-49. USED: events 550 551 552, condition 1110, actions 490 491 492, statuses
 * 510 511, dynamic numbers 147 148, filter type 114. Every other number of the range keeps the game's default:
 * events 553-559 never match, conditions 1111-1119 are false, actions 493-499 go to the game's dispatcher (nothing),
 * filters 115-117 / places 46-49 / high halves 0x103-0x105 / history 230-239 are not touched.
 *
 * Hooks. THREE NEW function-start detours (nobody hooked them before; prologues memcmp-checked, a mismatch logs and
 * leaves the game's behaviour):
 *   0x140315fd0  GC placed events (player, card list, by-ability flag): fires 6 / 0x160 / 0x117 / 0x11b / 0x1bd /
 *                0x1ac / 466 / 364 for every guardian of ONE placement (its two callers: FightActPutGuardian
 *                0x140334b6c = guards from hand and calls to GC by abilities, FightActMoveGuardian 0x1400ec047 =
 *                intercepts / moves from RC). The RC twin 0x140315350 is markers.c's rcplaced_hook.
 *   0x140132c70  "can this order card be played now" (fighter, live card) -> bool: the main-phase play list
 *                (0x14012eff9, 0x14012faeb), the CPU (0x140175298, 0x140176d61, 0x14017d83e), query flags (0x14011d5c1).
 *   0x140114ea0  "can this card be put into the order zone by this source" (live card, source record, card's
 *                player) -> bool. Only callers: FightActPutOrderZone state 0 (returns to 0x1400f0172; action 84, the
 *                rule placement after a set order) and FightActImprison (0x1400ea89d). Both drop a refused card
 *                from their list, so it stays where it was (the game's own status 0xE1 "cannot be put into your
 *                order zone", Shout in Shadow DZ-BT07/095).
 * Shared hooks (one marked line each in the existing callback): history append (hist_append_hook), RC placed events
 * (markers.c rcplaced_hook), trigger dispatcher (disp_hook), AUTO trigger card gate (trig_gate_hook), effect
 * dispatcher (eff_hook), action -> status (status_of_effect), conditions (cond_hook), numbers (resolve_hook), record
 * filter pairs (recpair_hook), query filter pairs (pairbuild_hook) and criteria (criteval_hook).
 *
 * Values.
 *   event 550   "this card was put as an AutoMOD gauge". FightActPutGauge's finish 0x1400ecf60 handles each card of
 *               the act: gauge kind act+0x1D0 4 (Regress) fires the game's 392/393; kind 3 (AutoMOD) only writes
 *               history type 0x59 (0x1400ed1d7: 0x1400c8480(act, owner, 0x59, source = card_ref_init of the effect
 *               source's live card, [the gauge card], ability = [[hist+0xD80]]+8, flags 0x1400c8730(act), 1) ->
 *               0x14014f380 -> history_append(hist + 0x10 + 0x28 * owner)). The history hook sees that record
 *               (+0 type, +8 source copy, +0xBAC/+0xBB8 the card, +0xBD0 the ability) and fires 550 to the card's
 *               owner with a fresh record of the card (now in the gauge, zone 0x23 = fighter+0x9E8, which the event
 *               core visits) and the source copy as the source (fire_event_source): the trigger filters test the
 *               SOURCE, like every event fired with one. Dispatcher: subject_this_card (as the game's 392).
 *   event 551   the same, AND by an original {ACT} of your vanguard: fired only when the source is the card owner's
 *               card on VC (rec_on_vc) and the ability is an ACT (vf +0x28 == 3) and one of the card's original
 *               abilities (0x140118e30(card, ability), the game's own "original" test, as status 0x98 / 0x61 use it).
 *               DZ-BT11/029 / 088 ("by the original {ACT} of your grade 3 or greater vanguard with "Impauldio""):
 *               event 551 + trigger filters 2 = 151 (Impauldio) and 18 = 3 (on the source). Impauldio's ACT is
 *               DZ-BT04/008 #0 (action 348); Dras Evolia's AUTO and SYSTEM CODE: X-ceed's AUTO give 550 only.
 *   event 552   "this card was placed on {RC} or {GC} from an order zone": the placed record's previous position
 *               is 17 (order zone), 24 (order area) or 25 (Prison), the positions the game's own "from your order
 *               zone" test 0x140127720 (events 73/238) accepts; scouted cards are at 17 (circle code 8 matches
 *               them). Fired to the card's owner after the RC placed events (markers.c) and after the GC placed
 *               events (the new detour above), event card = the placed record. Dispatcher: subject_this_card. Any
 *               order zone: a unit called back from the opponent's Prison counts (CR: imprisoned cards are in that
 *               player's order zone). DZ-BT11/028 Combinate Nychia.
 *   filter 114  value 1: the card is one of the FIRST guardians put during the current battle (the cards of the
 *               battle's first GC placement, all of them when several are put at the same time; intercepts and
 *               calls to GC by abilities are placements too); value 0: it is not. The battle's own history
 *               (hist+0xD28, the list the battle reset 0x14014d900 clears; FightActPutGuardian / MoveGuardian
 *               write one type-1 record per guardian there, the guardian at +8, through 0x1400c7c80) tells whether a
 *               guardian outside the current placement was put earlier in this battle: the detour checks it
 *               before the game's events and keeps the first placement's cards (live card + instance +0x60, turn).
 *               Record pairs (trigger / history filters: event 466 tests the guardian, as it is fired without a
 *               source) and query pairs (selects, conditions). DZ-BT11/105 Plateshattering Brave Shooter.
 *   action 490  status 510 on the targets (generic status case): on your player card (target 0x260001, duration
 *               4 = until end of your opponent's next turn): "when your opponent would call a unit card by your
 *               Prison's ability, that unit's AUTO abilities do not activate from that call". Your opponent calls
 *               imprisoned cards with the ACTs of THEIR system card 99999 (created by 0x1402f3f90, offered by
 *               0x14012fd70: select zone 0x11000e = the opponent's Prison, effect action 4 = call). The effect hook
 *               remembers the cards an action-4 effect of a card 99999 calls (live cards, that resolution); while
 *               that resolution runs, the AUTO trigger gate refuses those cards' abilities if the Prison's owner
 *               (the other player) has an active status 510. DZ-BT11/007 Seraph Clearlight #2 (event 385 with no
 *               filters: case 385 = effect source on VC + subject_this_card, which passes 0 filters on [source]).
 *   action 491  status 511 on the targets: on your player card from a CONT {Order Zone} (target 0x260001): "you
 *               cannot put set orders other than the granting card and cards of race / race2 = status value (the
 *               effect amount; 0 = 77 Grimoire) into your order zone". Checked in the play check (a set order that
 *               fails cannot be played: no prompt, the CPU skips it too) and in the order-zone gate (action 84 and
 *               the rule placement, and imprisoning into that player's Prison). Set order = record filter 5 = 3,
 *               race = record filter 7 (master race, race2), both through the game's record_filter_pairs.
 *               DZ-BT11/EX35 Silly but Fun Journey #0.
 *   action 492  "activate the targets' original AUTO abilities that trigger when put into the order zone" without
 *               moving them: for each target in its owner's order zone (zone 17) the game's event 163 ("this card is
 *               put into your order zone", subject_this_card, fired by FightActPutOrderZone 0x1400ef17c) is fired
 *               to its owner with a fresh record of that card, so exactly its own 163 AUTOs trigger (they resolve
 *               after this ability). Nothing is queued by the dispatcher itself. DZ-BT11/EX02 Frieren #1.
 *   number 147  your energy: the cards of query zone 0xF of the ability card's owner (what an [EB] cost chooses
 *               from: cost_req_candidates 0x1402dce68).
 *   number 148  the cards still in this resolution's chosen list 0 (zone 0x1B: hist+0xD80+0xBB0 [0], refilled by
 *               every select (0x14031b0d4 clears, 0x14014c570 appends), same instance as the live card).
 *   cond 1110   number 148 compared with count (count_compare: 1 >=, 2 <=, 3 >, 4 <, 5 =, 6 !=, 0 = >=); no
 *               subject block, so it also works as cond_kind.
 * "Energy Blast any number of times" (EX02 #1): an [EB] cost part always auto-selects its energy (cost_req_flags
 * 0x1402debb5 sets req+0x298, which makes the cost UI fix the selection like +0x28E), so the player cannot pick a
 * count there. The card does it in the order the player decides anyway: step 0 chooses up to "your energy" Grimoires
 * with different names (number (147 << 16) | 0x1B; select_number 0x140311530 resolves the count and only reads the
 * raw word for "0 = all"), step 1 (if one or more were chosen, cond 1110) pays [EB x number 148] (cost_req_amount
 * resolves the cost amount word) and activates them (action 492). A step-1 cost is optional, as the game's
 * mid-ability costs are: declining = Energy Blast 0 times.
 * Every structure is layout-checked at install; a mismatch disables that piece (logged). All under GUARDED. */
#define B11E2_EV_AUTOMOD        550
#define B11E2_EV_AUTOMOD_VG_ACT 551
#define B11E2_EV_FROM_ORDER     552
#define B11E2_EV_LAST           559
#define B11E2_COND_CHOSEN       1110
#define B11E2_COND_LAST         1119
#define B11E2_ACT_PRISON        490
#define B11E2_ACT_GRIMOIRE      491
#define B11E2_ACT_ACTIVATE_OZ   492
#define B11E2_K_PRISON          510
#define B11E2_K_GRIMOIRE        511
#define B11E2_NUM_ENERGY        147
#define B11E2_NUM_CHOSEN        148
#define B11E2_FILTER_FIRST_GC   114
#define B11E2_HIST_AUTOMOD      0x59
#define B11E2_HIST_GC           1         /* battle history: put on GC (the guardian at +8) */
#define B11E2_SYSTEM_CARD       99999
#define B11E2_GRIMOIRE          77
#define B11E2_EV_OZ_PUT         163       /* the game's "this card is put into your order zone" */
#define B11E2_POS_GC            7
#define B11E2_POS_ORDER         17
#define B11E2_ZONE_ENERGY       0xF       /* query zone */
#define B11E2_MAXREF            8
#define B11E2_HREC_SRC(r)       ((r) + 8)
#define B11E2_HREC_ABILITY(r)   (*(void **)((r) + 0xBD0))
#define B11E2_LIST_N(l)         (*(int32_t *)((uint8_t *)(l) + 0xC))
#define B11E2_LIST_REC(l, i)    (*(uint8_t **)((uint8_t *)(l) + 0x18) + (size_t)(i) * REC_SIZE)

typedef uint64_t (*B11GcPlacedFn)(uint16_t player, uint8_t *list, uint8_t flag);
typedef uint8_t (*B11PlayCheckFn)(uint8_t *fighter, uint8_t *card);
typedef uint8_t (*B11OzMoveFn)(uint8_t *card, uint8_t *src, uint16_t player);
typedef uint8_t (*B11OriginalFn)(void *card, void *ability);
typedef int32_t (*B11AbKindFn)(void *ability);
static B11GcPlacedFn b11e2_gc_orig;
static B11PlayCheckFn b11e2_play_orig;
static B11OzMoveFn b11e2_oz_orig;
static B11OriginalFn b11e2_is_original;        /* 0x140118e30 */
static int g_b11e2_gauge_ok, g_b11e2_order_ok, g_b11e2_battle_ok, g_b11e2_prison_ok, g_b11e2_chosen_ok, g_b11e2_energy_ok;
static int g_b11e2_logs;
static void *g_b11e2_fire_ability;              /* the ability of the gauge being fired (551) */

typedef struct { void *card; uint32_t ver; } B11Ref;
static B11Ref g_b11e2_first[B11E2_MAXREF];      /* the current battle's first guardians */
static int g_b11e2_first_n;
static int32_t g_b11e2_first_turn;
static struct { void *src, *ctx; void *cards[B11E2_MAXREF]; int n; int32_t turn; } g_b11e2_prison;

static void b11e2_fight_reset(void)            /* v10.6.39: a new fight starts (engine_fight_reset) */
{
    g_b11e2_fire_ability = NULL;
    memset(g_b11e2_first, 0, sizeof g_b11e2_first);
    g_b11e2_first_n = 0;
    g_b11e2_first_turn = 0;
    memset(&g_b11e2_prison, 0, sizeof g_b11e2_prison);
}

static void b11e2_log(const char *fmt, ...)
{
    va_list ap;
    if (!g_log || g_b11e2_logs++ >= 80) return;
    va_start(ap, fmt);
    fputs("DZ-BT11 E2: ", g_log);
    vfprintf(g_log, fmt, ap);
    va_end(ap);
    fputc('\n', g_log);
    fflush(g_log);
}

static int b11e2_compare(int v, int n, uint16_t cmp)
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

/* the player card of player p (fighter +0x9A18) */
static uint8_t *b11e2_player_card(uint16_t p)
{
    uint8_t *g = game(), *f;
    if (!g || p > 1) return NULL;
    f = (uint8_t *)fighter_of(g + (p + 0x1C) * 0x38);
    return f ? PLAYER_CARD(f) : NULL;
}

/* first active status `kind` on a live card (NULL if none); *value = its value (+0x20), *granter = +0 */
static uint8_t *b11e2_status(uint8_t *card, int32_t kind)
{
    int i, n;
    uint8_t *e;
    if (!card) return NULL;
    n = FC_STATUS_N(card);
    e = FC_STATUS(card);
    if (n > 512) n = 512;
    for (i = 0; e && i < n; i++, e += STATUS_SIZE)
        if (e[0x38] && *(int32_t *)(e + 0x1C) == kind) return e;
    return NULL;
}

static int32_t b11e2_status_of_action(int16_t a)
{
    return a == B11E2_ACT_PRISON ? B11E2_K_PRISON : a == B11E2_ACT_GRIMOIRE ? B11E2_K_GRIMOIRE : -1;
}
static int b11e2_status_action(int16_t a) { return a == B11E2_ACT_PRISON || a == B11E2_ACT_GRIMOIRE; }

/* ---- 550 / 551: put as an AutoMOD gauge (from hist_append_hook) ---------------------------------------------- */
static int b11e2_vg_original_act(uint8_t *src, uint16_t owner, void *ability)
{
    B11AbKindFn kind;
    if (!ability || !src || !LIVE(src) || OWNER(src) != owner || !rec_on_vc(src)) return 0;
    kind = *(B11AbKindFn *)(*(uint8_t **)ability + 0x28);
    if (!kind || kind(ability) != 3) return 0;              /* eAbilityKind 3 = ACT */
    return b11e2_is_original(LIVE(src), ability) != 0;
}

static void b11e2_history(uint8_t *list, uint8_t *rec)
{
    uint8_t *g = game(), *c;
    int i, n;
    if (!g_b11e2_gauge_ok || !g || !list || !rec || HREC_TYPE(rec) != B11E2_HIST_AUTOMOD) return;
    if (list != g + 0x6B0 + 0x10 && list != g + 0x6B0 + 0x38) return;           /* the owner's turn list */
    n = HREC_COUNT(rec);
    c = HREC_CARDS(rec);
    for (i = 0; c && i < n && i < 16; i++, c += REC_SIZE) {
        uint8_t fresh[0xBA0];
        uint8_t *src = B11E2_HREC_SRC(rec);
        if (!LIVE(c)) continue;
        rec_init(fresh, LIVE(c));
        b11e2_log("event 550 for card %u (player %u), source %u", FC_ID(LIVE(c)), OWNER(fresh),
                  LIVE(src) ? FC_ID(LIVE(src)) : 0);
        fire_event_src(OWNER(fresh), B11E2_EV_AUTOMOD, fresh, src);
        if (b11e2_vg_original_act(src, OWNER(fresh), B11E2_HREC_ABILITY(rec))) {
            b11e2_log("event 551 for card %u: by an original ACT of the vanguard %u", FC_ID(LIVE(c)), FC_ID(LIVE(src)));
            g_b11e2_fire_ability = B11E2_HREC_ABILITY(rec);
            __try { fire_event_src(OWNER(fresh), B11E2_EV_AUTOMOD_VG_ACT, fresh, src); }
            __finally { g_b11e2_fire_ability = NULL; }
        }
    }
}

/* ---- 552: placed on RC / GC from an order zone --------------------------------------------------------------- */
static int b11e2_from_order_zone(uint8_t *rec)
{
    uint16_t pos = POS(rec), prev = PREV_POS(rec);
    return pos >= 2 && pos <= B11E2_POS_GC && (prev == B11E2_POS_ORDER || prev == 24 || prev == 25);
}

static void b11e2_placed(uint8_t *rec)      /* after the game's RC / GC placed events for this record */
{
    if (!g_b11e2_order_ok || !rec || !LIVE(rec) || !b11e2_from_order_zone(rec)) return;
    b11e2_log("event 552: card %u placed on circle %u from position %u", FC_ID(LIVE(rec)), POS(rec), PREV_POS(rec));
    fire_event(OWNER(rec), B11E2_EV_FROM_ORDER, rec);
}

/* ---- filter 114: the battle's first guardians (GC placed events detour) -------------------------------------- */
static int b11e2_in_list(uint8_t *list, void *live)
{
    int i, n = list ? B11E2_LIST_N(list) : 0;
    for (i = 0; i < n && i < 64; i++)
        if (LIVE(B11E2_LIST_REC(list, i)) == live) return 1;
    return 0;
}

/* a guardian outside `list` was put earlier in this battle (the battle's type-1 records) */
static int b11e2_earlier_guardian(uint8_t *list)
{
    uint8_t *g = game(), *bl, **recs;
    int i, n;
    if (!g) return 0;
    bl = g + 0x6B0 + 0xD28;
    n = *(int32_t *)(bl + 0xC);
    recs = *(uint8_t ***)(bl + 0x18);
    if (n > 4096) n = 4096;
    for (i = 0; recs && i < n; i++) {
        uint8_t *r = recs[i];
        void *live = r ? LIVE(B11E2_HREC_SRC(r)) : NULL;
        if (r && HREC_TYPE(r) == B11E2_HIST_GC && live && !b11e2_in_list(list, live)) return 1;
    }
    return 0;
}

static void b11e2_gc_before(uint8_t *list)
{
    uint8_t *g = game();
    int i, k, n = list ? B11E2_LIST_N(list) : 0;
    if (!g_b11e2_battle_ok || !g || n <= 0) return;
    if (!b11e2_earlier_guardian(list)) {                     /* the battle's first placement */
        g_b11e2_first_n = 0;
        g_b11e2_first_turn = TURN_NO(g);
        for (i = 0; i < n && g_b11e2_first_n < B11E2_MAXREF; i++) {
            uint8_t *live = (uint8_t *)LIVE(B11E2_LIST_REC(list, i));
            if (!live) continue;
            g_b11e2_first[g_b11e2_first_n].card = live;
            g_b11e2_first[g_b11e2_first_n].ver = FC_VERSION(live);
            g_b11e2_first_n++;
        }
        b11e2_log("first guardian placement of this battle: %d card(s)", g_b11e2_first_n);
    } else {                                                /* a later one: these are not first */
        for (i = 0; i < n; i++)
            for (k = 0; k < g_b11e2_first_n; k++)
                if (g_b11e2_first[k].card == LIVE(B11E2_LIST_REC(list, i))) g_b11e2_first[k].card = NULL;
    }
}

static int b11e2_first_guardian(uint8_t *live)
{
    uint8_t *g = game();
    int k;
    if (!g_b11e2_battle_ok || !g || !live || g_b11e2_first_turn != TURN_NO(g) || CARD_ZONE(live) != B11E2_POS_GC) return 0;
    for (k = 0; k < g_b11e2_first_n; k++)
        if (g_b11e2_first[k].card == live && g_b11e2_first[k].ver == FC_VERSION(live)) return 1;
    return 0;
}

static uint8_t b11e2_rec_filter(uint8_t *rec, int32_t value)          /* record pairs (trigger / history filters) */
{
    uint8_t r = 0;
    GUARDED("filter 114 (record)", r = (uint8_t)(b11e2_first_guardian(rec ? (uint8_t *)LIVE(rec) : NULL) == (value != 0)));
    return r;
}
static uint8_t b11e2_card_filter(uint8_t *card, int32_t value)        /* query criteria (selects, conditions) */
{
    uint8_t r = 0;
    GUARDED("filter 114 (query)", r = (uint8_t)(card && b11e2_first_guardian(card) == (value != 0)));
    return r;
}

static uint64_t b11e2_gc_hook(uint16_t player, uint8_t *list, uint8_t flag)
{
    uint64_t r;
    int i, n;
    GUARDED("DZ-BT11 E2 first guardians", b11e2_gc_before(list));
    r = b11e2_gc_orig(player, list, flag);
    GUARDED("intercept log", icept_placed(list, flag));   /* v10.6.71 diagnostic (intercept_log.c) */
    GUARDED("DZ-BT11 E2 placed on GC", {
        n = list ? B11E2_LIST_N(list) : 0;
        for (i = 0; i < n && i < 64; i++) b11e2_placed(B11E2_LIST_REC(list, i));
    })
    return r;
}

/* ---- 490 / 510: the Prison call (effect dispatcher + AUTO trigger gate) -------------------------------------- */
static int b11e2_effect(int16_t action, uint8_t *targets, void **out)
{
    uint8_t *g = game(), *src;
    int i, n;
    void **d;
    if (action == 4 && g_b11e2_prison_ok) {                  /* remember what a system card 99999 calls */
        GUARDED("DZ-BT11 E2 Prison call", {
            src = g ? (uint8_t *)LIVE(EFFECT_SRC(g)) : NULL;
            if (src && FC_ID(src) == B11E2_SYSTEM_CARD) {
                n = targets ? *(int32_t *)(targets + 0xC) : 0;
                d = targets ? *(void ***)(targets + 0x18) : NULL;
                memset(&g_b11e2_prison, 0, sizeof g_b11e2_prison);
                g_b11e2_prison.src = src;
                g_b11e2_prison.ctx = *(void **)EFFECT_CTX(g);
                g_b11e2_prison.turn = TURN_NO(g);
                for (i = 0; d && i < n && g_b11e2_prison.n < B11E2_MAXREF; i++)
                    if (d[i]) g_b11e2_prison.cards[g_b11e2_prison.n++] = d[i];
                b11e2_log("Prison call by player %u: %d card(s)", FC_PLAYER(src), g_b11e2_prison.n);
            }
        })
        return 0;
    }
    if (action == B11E2_ACT_ACTIVATE_OZ) {
        GUARDED("action 492", {
            n = targets ? *(int32_t *)(targets + 0xC) : 0;
            d = targets ? *(void ***)(targets + 0x18) : NULL;
            for (i = 0; d && i < n && i < 16; i++) {
                uint8_t rec[0xBA0];
                if (!d[i] || CARD_ZONE(d[i]) != B11E2_POS_ORDER) continue;
                rec_init(rec, d[i]);
                b11e2_log("action 492: activating the order-zone AUTOs of card %u", FC_ID(d[i]));
                fire_event(FC_PLAYER(d[i]), B11E2_EV_OZ_PUT, rec);
            }
        })
        *out = NULL;
        return 1;
    }
    return 0;
}

static uint8_t b11e2_trigger_blocked(uint8_t *rec)
{
    uint8_t *g, *pc;
    void *live;
    int i, hit = 0;
    if (!g_b11e2_prison.n || !rec || !(live = LIVE(rec))) return 0;
    g = game();
    if (!g || TURN_NO(g) != g_b11e2_prison.turn || LIVE(EFFECT_SRC(g)) != g_b11e2_prison.src ||
        *(void **)EFFECT_CTX(g) != g_b11e2_prison.ctx) return 0;
    for (i = 0; i < g_b11e2_prison.n && !hit; i++) hit = g_b11e2_prison.cards[i] == live;
    if (!hit) return 0;
    pc = b11e2_player_card(FC_PLAYER(g_b11e2_prison.src) == 1 ? 0 : 1);      /* the Prison's owner */
    if (!b11e2_status(pc, B11E2_K_PRISON)) return 0;
    b11e2_log("status 510: AUTO abilities of card %u called by the Prison do not activate", FC_ID(live));
    return 1;
}

/* ---- 491 / 511: only Grimoires (and the granting card) into the order zone ----------------------------------- */
static int b11e2_setorder_blocked(uint8_t *pc, uint8_t *card)
{
    uint8_t rec[0xBA0], *e;
    int32_t race;
    if (!pc || !card || !(e = b11e2_status(pc, B11E2_K_GRIMOIRE))) return 0;
    if (*(uint8_t **)e == card) return 0;                     /* "other than this card" */
    race = *(int32_t *)(e + 0x20);
    if (race <= 0) race = B11E2_GRIMOIRE;
    rec_init(rec, card);
    if (!recpair_orig(rec, 5, 3)) return 0;                   /* not a set order */
    if (recpair_orig(rec, 7, race)) return 0;                 /* race / race2: a Grimoire */
    b11e2_log("status 511: card %u is a set order without race %d: not into that order zone", FC_ID(card), race);
    return 1;
}

static uint8_t b11e2_play_hook(uint8_t *fighter, uint8_t *card)
{
    uint8_t r = b11e2_play_orig(fighter, card);
    if (r && fighter) GUARDED("DZ-BT11 E2 play check", if (b11e2_setorder_blocked(PLAYER_CARD(fighter), card)) r = 0);
    if (r && fighter) GUARDED("COLLAB MK play check", if (cmk_play_blocked(PLAYER_CARD(fighter), card)) r = 0);   /* COLLAB MK: status 550 */
    return r;
}

static uint8_t b11e2_oz_hook(uint8_t *card, uint8_t *src, uint16_t player)
{
    uint8_t *ret = (uint8_t *)_ReturnAddress();
    uint8_t r = b11e2_oz_orig(card, src, player);
    if (r && card) GUARDED("DZ-BT11 E2 order zone gate", {
        int dest = ret == RVA(0x1400f0172) ? player : ret == RVA(0x1400ea89d) ? (player == 1 ? 0 : 1) : -1;
        if (dest >= 0 && b11e2_setorder_blocked(b11e2_player_card((uint16_t)dest), card)) r = 0;
        if (r && ret == RVA(0x1400f0172) && cmk_oz_blocked(b11e2_player_card(player), card, src)) r = 0;   /* COLLAB MK: status 550 */
    })
    return r;
}

/* ---- 147 / 148 / 1110 ---------------------------------------------------------------------------------------- */
static int b11e2_chosen_count(void)
{
    uint8_t *g = game(), **lists, *l;
    int i, n, k = 0;
    if (!g || !g_b11e2_chosen_ok) return 0;
    lists = *(uint8_t ***)(g + 0x6B0 + 0xD80 + 0xBB0);
    l = lists ? lists[0] : NULL;
    n = l ? B11E2_LIST_N(l) : 0;
    for (i = 0; i < n && i < 64; i++) {
        uint8_t *r = B11E2_LIST_REC(l, i);
        if (LIVE(r) && *(uint32_t *)(r + 0xC) == FC_VERSION(LIVE(r))) k++;     /* the game's same-instance test */
    }
    return k;
}

static int b11e2_number(void *ctx, int value)
{
    int n = 0;
    GUARDED("number 147/148", {
        if (value == B11E2_NUM_CHOSEN) n = b11e2_chosen_count();
        else if (value == B11E2_NUM_ENERGY && ctx && g_b11e2_energy_ok && game()) {
            static uint8_t q[0x700];
            cq_init(q);
            *(uint16_t *)q = OWNER((uint8_t *)ctx);
            cq_zone(q, B11E2_ZONE_ENERGY, -1);
            n = cq_count(q);
        }
    })
    return n;
}

static uint8_t b11e2_condition(void *ctx, uint16_t kind, int count, uint16_t cmp)
{
    uint8_t r = 0;
    (void)ctx;
    if (kind == B11E2_COND_CHOSEN) GUARDED("condition 1110", r = (uint8_t)b11e2_compare(b11e2_chosen_count(), count, cmp));
    return r;
}

/* ---- dispatcher: events 550-559 ------------------------------------------------------------------------------ */
static uint8_t b11e2_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    uint8_t r = 0;
    if (!self || !trig) return 0;
    GUARDED("DZ-BT11 E2 trigger", {
        if ((ev == B11E2_EV_AUTOMOD || ev == B11E2_EV_AUTOMOD_VG_ACT) && g_b11e2_gauge_ok)
            r = subj_this_card(self, trig, extra, list);
        else if (ev == B11E2_EV_FROM_ORDER && g_b11e2_order_ok)
            r = subj_this_card(self, trig, extra, list);
    })
    return r;
}

/* ---- install ------------------------------------------------------------------------------------------------- */
static int b11e2_call_to(uintptr_t site, uintptr_t target)
{
    uint8_t *p = RVA(site);
    return p[0] == 0xE8 && p + 5 + *(int32_t *)(p + 1) == RVA(target);
}

static void install_dzbt11_e2(void)
{
    static const uint8_t gc_bytes[] = {0x44, 0x88, 0x44, 0x24, 0x18, 0x53, 0x55, 0x56, 0x41, 0x54, 0x41, 0x55, 0x48, 0x83,
                                       0xec, 0x20};                                              /* 0x140315fd0 */
    static const uint8_t play_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10, 0x55, 0x57, 0x41, 0x54,
                                         0x41, 0x56};                                            /* 0x140132c70 */
    static const uint8_t oz_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10, 0x57, 0x48, 0x83, 0xec,
                                       0x30};                                                    /* 0x140114ea0 */
    static const uint8_t automod_bytes[] = {0x41, 0x83, 0xbe, 0xd0, 0x01, 0x00, 0x00, 0x03};    /* 0x1400ed0af */
    static const uint8_t hist59_bytes[] = {0x41, 0xb8, 0x59, 0x00, 0x00, 0x00};                 /* 0x1400ed1d7 */
    static const uint8_t abil_bytes[] = {0x48, 0x8b, 0x84, 0x24, 0x38, 0x0c, 0x00, 0x00, 0x48, 0x89, 0x84, 0x24, 0xf0,
                                         0x0b, 0x00, 0x00};                                      /* 0x1400c84f4 */
    static const uint8_t turn_bytes[] = {0x48, 0x0f, 0xbf, 0xc2, 0x48, 0x8b, 0xd6, 0x48, 0x8d, 0x0c, 0x85, 0x02, 0x00, 0x00,
                                         0x00};                                                  /* 0x14014f3ca */
    static const uint8_t oz_test_bytes[] = {0x45, 0x0f, 0xbf, 0xc8, 0x41, 0x83, 0xe9, 0x11, 0x74, 0x0f, 0x41, 0x83, 0xe9,
                                            0x07, 0x74, 0x09, 0x41, 0x83, 0xf9, 0x01, 0x74, 0x03}; /* 0x140127720 */
    static const uint8_t battle_bytes[] = {0x48, 0x8d, 0x8d, 0x28, 0x0d, 0x00, 0x00};           /* 0x1400c7f0c */
    static const uint8_t reset_bytes[] = {0x44, 0x89, 0xbf, 0xd4, 0x0c, 0x00, 0x00};            /* 0x14014dac5 */
    static const uint8_t ev466_bytes[] = {0xba, 0xd2, 0x01, 0x00, 0x00, 0x4c, 0x8b, 0xc3};      /* 0x14031610d */
    static const uint8_t sys_bytes[] = {0xba, 0x9f, 0x86, 0x01, 0x00, 0x41, 0xb8, 0x03, 0x00, 0x00, 0x00}; /* 0x1402f3fac */
    static const uint8_t sys2_bytes[] = {0x3d, 0x9f, 0x86, 0x01, 0x00};                         /* 0x14012fe66 */
    static const uint8_t chosen_bytes[] = {0x48, 0x8b, 0x80, 0xb0, 0x0b, 0x00, 0x00};           /* 0x14014cb71 */
    static const uint8_t energy_bytes[] = {0xba, 0x0f, 0x00, 0x00, 0x00, 0x41, 0xb8, 0xff, 0xff, 0xff, 0xff}; /* 0x1402dce68 */
    static const uint8_t ozret_bytes[] = {0x84, 0xc0, 0x75, 0x4d, 0x8b, 0x83, 0x4c, 0x01, 0x00, 0x00};  /* 0x1400f0172 / 0x1400ea89d */
    b11e2_is_original = (B11OriginalFn)RVA(0x140118e30);
    g_b11e2_gauge_ok = memcmp(RVA(0x1400ed0af), automod_bytes, sizeof automod_bytes) == 0 &&
                       memcmp(RVA(0x1400ed1d7), hist59_bytes, sizeof hist59_bytes) == 0 &&
                       b11e2_call_to(0x1400ed20e, 0x1400c8480) &&
                       memcmp(RVA(0x1400c84f4), abil_bytes, sizeof abil_bytes) == 0 &&
                       b11e2_call_to(0x1400c8543, 0x14014f380) &&
                       memcmp(RVA(0x14014f3ca), turn_bytes, sizeof turn_bytes) == 0 &&
                       memcmp(RVA(0x140118e30), "\x48\x89\x5c\x24\x08", 5) == 0;
    g_b11e2_order_ok = memcmp(RVA(0x140127720), oz_test_bytes, sizeof oz_test_bytes) == 0;
    g_b11e2_battle_ok = memcmp(RVA(0x1400c7f0c), battle_bytes, sizeof battle_bytes) == 0 &&
                        memcmp(RVA(0x14014dac5), reset_bytes, sizeof reset_bytes) == 0 &&
                        memcmp(RVA(0x14031610d), ev466_bytes, sizeof ev466_bytes) == 0 &&
                        b11e2_call_to(0x140334b6c, 0x140315fd0) && b11e2_call_to(0x1400ec047, 0x140315fd0);
    g_b11e2_prison_ok = memcmp(RVA(0x1402f3fac), sys_bytes, sizeof sys_bytes) == 0 &&
                        memcmp(RVA(0x14012fe66), sys2_bytes, sizeof sys2_bytes) == 0;
    g_b11e2_chosen_ok = memcmp(RVA(0x14014cb71), chosen_bytes, sizeof chosen_bytes) == 0 &&
                        b11e2_call_to(0x14031b0d4, 0x14014c500) && b11e2_call_to(0x14031b130, 0x14014c570);
    g_b11e2_energy_ok = memcmp(RVA(0x1402dce68), energy_bytes, sizeof energy_bytes) == 0;
    if (g_b11e2_battle_ok || g_b11e2_order_ok)
        b11e2_gc_orig = (B11GcPlacedFn)hook("GC placed events (DZ-BT11 E2)", RVA(0x140315fd0), gc_bytes, sizeof gc_bytes,
                                            (void *)b11e2_gc_hook);
    if (!b11e2_gc_orig) g_b11e2_battle_ok = 0;
    if (memcmp(RVA(0x1400f0172), ozret_bytes, sizeof ozret_bytes) == 0 && memcmp(RVA(0x1400ea89d), ozret_bytes,
                                                                                    sizeof ozret_bytes) == 0 &&
        b11e2_call_to(0x1400f016d, 0x140114ea0) && b11e2_call_to(0x1400ea898, 0x140114ea0)) {
        b11e2_play_orig = (B11PlayCheckFn)hook("order play check (DZ-BT11 E2)", RVA(0x140132c70), play_bytes,
                                               sizeof play_bytes, (void *)b11e2_play_hook);
        b11e2_oz_orig = (B11OzMoveFn)hook("order zone gate (DZ-BT11 E2)", RVA(0x140114ea0), oz_bytes, sizeof oz_bytes,
                                          (void *)b11e2_oz_hook);
    }
    elog("DZ-BT11 E2: events 550/551 %s, 552 %s, filter 114 %s, status 510 %s, status 511 %s, numbers %s/%s",
         g_b11e2_gauge_ok ? "on" : "OFF", g_b11e2_order_ok && b11e2_gc_orig ? "on" : g_b11e2_order_ok ? "RC only" : "OFF",
         g_b11e2_battle_ok ? "on" : "OFF", g_b11e2_prison_ok ? "on" : "OFF",
         b11e2_play_orig && b11e2_oz_orig ? "on" : b11e2_play_orig || b11e2_oz_orig ? "PARTLY" : "OFF",
         g_b11e2_energy_ok ? "147 on" : "147 OFF", g_b11e2_chosen_ok ? "148 on" : "148 OFF");
}

/* ---- self test ----------------------------------------------------------------------------------------------- */
static int t_b2_fires, t_b2_fire_ev[8], t_b2_fire_n;
static uint16_t t_b2_fire_player[8];
static void *t_b2_fire_live[8], *t_b2_fire_src[8], *t_b2_fire_ability[8];
static void t_b2_fire_src_fn(uint16_t p, uint16_t ev, uint8_t *card, uint8_t *src)
{
    if (t_b2_fire_n < 8) {
        t_b2_fire_ev[t_b2_fire_n] = ev; t_b2_fire_player[t_b2_fire_n] = p; t_b2_fire_live[t_b2_fire_n] = LIVE(card);
        t_b2_fire_src[t_b2_fire_n] = src; t_b2_fire_ability[t_b2_fire_n] = g_b11e2_fire_ability; t_b2_fire_n++;
    }
    t_b2_fires++;
}
static void t_b2_fire_fn(uint16_t p, uint16_t ev, uint8_t *card) { t_b2_fire_src_fn(p, ev, card, NULL); }
static void *t_b2_rec_init(uint8_t *dst, void *live)      /* fake live card: +0xC player, +0x20 zone, +0x60 version */
{
    memset(dst, 0, REC_SIZE);
    if (live) {
        LIVE(dst) = live;
        OWNER(dst) = FC_PLAYER(live);
        POS(dst) = CARD_ZONE(live);
        *(uint32_t *)(dst + 0xC) = FC_VERSION(live);
        *(uint32_t *)(dst + 0x324) = *(uint32_t *)((uint8_t *)live + 0x90);       /* test: card kind */
        *(uint32_t *)(dst + 0x328) = *(uint32_t *)((uint8_t *)live + 0x94);       /* test: order type */
        *(uint32_t *)(dst + 0x300) = *(uint32_t *)((uint8_t *)live + 0x98);       /* test: race */
    }
    return dst;
}
static uint8_t t_b2_recpair(uint8_t *rec, int16_t type, int32_t value)
{
    if (type == 5) return *(uint32_t *)(rec + 0x324) == 2 && *(uint32_t *)(rec + 0x328) == (uint32_t)value;
    if (type == 7) return *(uint32_t *)(rec + 0x300) == (uint32_t)value;
    return 0;
}
static int t_b2_orig_result = 1;
static uint8_t t_b2_original(void *card, void *ab) { (void)card; (void)ab; return (uint8_t)t_b2_orig_result; }
static int32_t t_b2_kind_value;
static int32_t t_b2_kind(void *ab) { (void)ab; return t_b2_kind_value; }
static uint8_t t_b2_subj(uint8_t *self, uint8_t *trig, uint8_t *extra, void *list)
{
    (void)trig; (void)list; return extra && LIVE(extra) == LIVE(self);
}
static int t_b2_gc_calls, t_b2_gc_first_seen;
static uint64_t t_b2_gc_orig(uint16_t player, uint8_t *list, uint8_t flag)
{
    (void)player; (void)flag; t_b2_gc_calls++;
    t_b2_gc_first_seen = list && B11E2_LIST_N(list) > 0 && b11e2_first_guardian((uint8_t *)LIVE(B11E2_LIST_REC(list, 0)));
    return 9;
}
static int t_b2_play_result = 1, t_b2_oz_result = 1;
static uint8_t t_b2_play_orig(uint8_t *f, uint8_t *c) { (void)f; (void)c; return (uint8_t)t_b2_play_result; }
static uint8_t t_b2_oz_orig(uint8_t *c, uint8_t *s, uint16_t p) { (void)c; (void)s; (void)p; return (uint8_t)t_b2_oz_result; }
static uint8_t *t_b2_fighters[2];
static void *t_b2_fighter(void *slot)
{
    ptrdiff_t i = ((uint8_t *)slot - g_test_game) / 0x38 - 0x1C;
    return (i == 0 || i == 1) ? t_b2_fighters[i] : NULL;
}
static int t_b2_q_player, t_b2_q_zone, t_b2_energy[2];
static void *t_b2_cq_init(void *q) { memset(q, 0, 16); return q; }
static void t_b2_cq_zone(void *q, int zone, int sub) { (void)sub; t_b2_q_player = *(uint16_t *)q; t_b2_q_zone = zone; }
static int t_b2_cq_count(void *q) { (void)q; return t_b2_q_zone == B11E2_ZONE_ENERGY && t_b2_q_player <= 1 ? t_b2_energy[t_b2_q_player] : -1; }
static void *t_b2_eff_orig(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *tg, void *ad)
{
    (void)x; (void)a; (void)b; (void)c; (void)row; (void)eff; (void)tg; (void)ad; return (void *)1;
}
static void *t_b2_status_apply(void *x, uint16_t a, void *tg, void *rec) { (void)x; (void)a; (void)tg; (void)rec; return (void *)2; }
static uint8_t t_b2_gate_orig(uint8_t *rec) { (void)rec; return 1; }
static uint8_t t_b2_disp_orig(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    (void)self; (void)trig; (void)ev; (void)extra; (void)list; return 7;
}
static uint64_t t_b2_rcplaced_orig(uint16_t p, uint8_t *rec, uint8_t flag) { (void)p; (void)rec; (void)flag; return 5; }
static void *t_b2_hist_append(uint8_t *list, uint8_t *rec) { (void)list; (void)rec; return NULL; }
static uint8_t t_b2_criteval_orig(void *q, uint8_t *card, int32_t *crit) { (void)q; (void)card; (void)crit; return 3; }
static int t_b2_cond_orig_calls;
static uint8_t t_b2_cond_orig(void *ctx, void *a2, void *a3, void *a4, uint16_t kind, uint8_t *sel, uint8_t *subj, int c, uint16_t cmp)
{
    (void)ctx; (void)a2; (void)a3; (void)a4; (void)kind; (void)sel; (void)subj; (void)c; (void)cmp; t_b2_cond_orig_calls++; return 0;
}
static int t_b2_resolve_orig(void *ctx, int value, void *a3, void *a4) { (void)ctx; (void)a3; (void)a4; return -value; }

static void self_test_dzbt11_e2(void)
{
    static uint8_t g[0x4000], f0[0x9A20], f1[0x9A20], pc0[0x100], pc1[0x100], st0[2 * STATUS_SIZE], st1[2 * STATUS_SIZE],
        gauge[0x100], impauldio[0x100], other[0x100], hrec[0xBD8], hcards[REC_SIZE], self[REC_SIZE], trig[0x40],
        ab[0x60], abvt[0x40], unit[0x100], unit2[0x100], unit3[0x100], rec[REC_SIZE], list[0x20], lrecs[2 * REC_SIZE],
        list2[0x20], lrecs2[REC_SIZE], brec1[0xBD8], brec2[0xBD8], brec3[0xBD8], sys[0x100], eff[0x90], tl[0x20],
        so[0x100], gr[0x100], ex35[0x100], ctxrec[REC_SIZE], chl[0x20], chrecs[3 * REC_SIZE];
    static uint8_t *brecs[3], *tdata[4], *chlists[1];
    static int32_t crit_a[3] = {114, 0, 1}, crit_b[3] = {114, 0, 0}, crit_c[3] = {115, 0, 1};
    static void *actx[2];
    FireFn fe0 = fire_event; FireSrcFn fs0 = fire_event_src; RecInitFn ri0 = rec_init; RecPairFn rp0 = recpair_orig;
    B11OriginalFn io0 = b11e2_is_original; SubjFn sj0 = subj_this_card; B11GcPlacedFn gc0 = b11e2_gc_orig;
    B11PlayCheckFn pl0 = b11e2_play_orig; B11OzMoveFn oz0 = b11e2_oz_orig; FighterFn fo0 = fighter_of;
    CQInit ci0 = cq_init; CQZone cz0 = cq_zone; CQCount cc0 = cq_count; EffFn e0 = eff_orig; StatusApplyFn sa0 = status_apply;
    RecGateFn tg0 = trig_gate_orig; DispFn d0 = disp_orig; RcPlacedFn rc0 = rcplaced_orig; HistAppendFn ha0 = hist_append_orig;
    CritEvalFn ce0 = criteval_orig; CondFn co0 = cond_orig; ResolveFn re0 = resolve_orig;
    int ok_g = g_b11e2_gauge_ok, ok_o = g_b11e2_order_ok, ok_b = g_b11e2_battle_ok, ok_p = g_b11e2_prison_ok,
        ok_c = g_b11e2_chosen_ok, ok_e = g_b11e2_energy_ok;
    uint8_t *h = g + 0x6B0;

    CHECK(g_b11e2_gauge_ok && g_b11e2_order_ok && g_b11e2_battle_ok && g_b11e2_prison_ok && g_b11e2_chosen_ok &&
          g_b11e2_energy_ok && b11e2_is_original == (B11OriginalFn)RVA(0x140118e30),
          "DZ-BT11 E2: the exe's AutoMOD history write, order-zone test, battle history, system card 99999, chosen lists and energy zone match");
    CHECK(b11e2_gc_orig && b11e2_play_orig && b11e2_oz_orig && RVA(0x140315fd0)[0] == 0xFF && RVA(0x140132c70)[0] == 0xFF &&
          RVA(0x140114ea0)[0] == 0xFF, "DZ-BT11 E2: GC placed events, order play check and order zone gate hooked");
    fire_event = t_b2_fire_fn; fire_event_src = t_b2_fire_src_fn; rec_init = t_b2_rec_init; recpair_orig = t_b2_recpair;
    b11e2_is_original = t_b2_original; subj_this_card = t_b2_subj; b11e2_gc_orig = t_b2_gc_orig; b11e2_play_orig = t_b2_play_orig;
    b11e2_oz_orig = t_b2_oz_orig; fighter_of = t_b2_fighter; cq_init = t_b2_cq_init; cq_zone = t_b2_cq_zone;
    cq_count = t_b2_cq_count; eff_orig = t_b2_eff_orig; status_apply = t_b2_status_apply; trig_gate_orig = t_b2_gate_orig;
    disp_orig = t_b2_disp_orig; rcplaced_orig = t_b2_rcplaced_orig; hist_append_orig = t_b2_hist_append;
    criteval_orig = t_b2_criteval_orig; cond_orig = t_b2_cond_orig; resolve_orig = t_b2_resolve_orig;
    g_b11e2_gauge_ok = g_b11e2_order_ok = g_b11e2_battle_ok = g_b11e2_prison_ok = g_b11e2_chosen_ok = g_b11e2_energy_ok = 1;
    memset(g, 0, sizeof g); g_test_game = g; TURN_NO(g) = 5; TURN_PLAYER(g) = 0;
    memset(f0, 0, sizeof f0); memset(f1, 0, sizeof f1); t_b2_fighters[0] = f0; t_b2_fighters[1] = f1;
    PLAYER_CARD(f0) = pc0; PLAYER_CARD(f1) = pc1;
    memset(pc0, 0, sizeof pc0); memset(pc1, 0, sizeof pc1); memset(st0, 0, sizeof st0); memset(st1, 0, sizeof st1);
    FC_STATUS(pc0) = st0; FC_STATUS(pc1) = st1;

    /* 550 / 551: the AutoMOD history record (type 0x59) in player 0's turn list */
    memset(gauge, 0, sizeof gauge); FC_PLAYER(gauge) = 0; *(uint32_t *)(gauge + 0x18) = 11529; CARD_ZONE(gauge) = 0x23;
    memset(impauldio, 0, sizeof impauldio); FC_PLAYER(impauldio) = 0; *(uint32_t *)(impauldio + 0x18) = 7307;
    memset(hrec, 0, sizeof hrec); HREC_TYPE(hrec) = 0x59; HREC_COUNT(hrec) = 1; HREC_CARDS(hrec) = hcards;
    memset(hcards, 0, sizeof hcards); LIVE(hcards) = gauge;
    LIVE(B11E2_HREC_SRC(hrec)) = impauldio; OWNER(B11E2_HREC_SRC(hrec)) = 0; POS(B11E2_HREC_SRC(hrec)) = 1;
    memset(ab, 0, sizeof ab); memset(abvt, 0, sizeof abvt); *(uint8_t **)ab = abvt; *(B11AbKindFn *)(abvt + 0x28) = t_b2_kind;
    B11E2_HREC_ABILITY(hrec) = ab; t_b2_kind_value = 3; t_b2_orig_result = 1;
    t_b2_fire_n = 0;
    b11e2_history(h + 0x10, hrec);
    CHECK(t_b2_fire_n == 2 && t_b2_fire_ev[0] == 550 && t_b2_fire_ev[1] == 551 && t_b2_fire_player[0] == 0 &&
          t_b2_fire_live[0] == gauge && t_b2_fire_src[0] == B11E2_HREC_SRC(hrec) && t_b2_fire_ability[1] == ab &&
          g_b11e2_fire_ability == NULL, "550 + 551: put as an AutoMOD gauge by the original ACT of your vanguard (source = the vanguard)");
    t_b2_fire_n = 0;
    hist_append_hook(h + 0x10, hrec);
    CHECK(t_b2_fire_n == 2 && t_b2_fire_ev[1] == 551, "550/551 through the history append hook");
    t_b2_fire_n = 0; b11e2_history(h + 0x2540, hrec);
    CHECK(t_b2_fire_n == 0, "550: only for the record in a turn list (fired once)");
    t_b2_kind_value = 2; t_b2_fire_n = 0; b11e2_history(h + 0x10, hrec);
    CHECK(t_b2_fire_n == 1 && t_b2_fire_ev[0] == 550, "551: not by an AUTO ability (Dras Evolia from soul)");
    t_b2_kind_value = 3; t_b2_orig_result = 0; t_b2_fire_n = 0; b11e2_history(h + 0x10, hrec);
    CHECK(t_b2_fire_n == 1, "551: not by a granted (non-original) ACT");
    t_b2_orig_result = 1; POS(B11E2_HREC_SRC(hrec)) = 17; t_b2_fire_n = 0; b11e2_history(h + 0x10, hrec);
    CHECK(t_b2_fire_n == 1 && t_b2_fire_ev[0] == 550, "551: not by an order-zone card (SYSTEM CODE: X-ceed's AUTO)");
    POS(B11E2_HREC_SRC(hrec)) = 1; OWNER(B11E2_HREC_SRC(hrec)) = 1; t_b2_fire_n = 0; b11e2_history(h + 0x10, hrec);
    CHECK(t_b2_fire_n == 1, "551: not by your opponent's vanguard");
    OWNER(B11E2_HREC_SRC(hrec)) = 0; HREC_TYPE(hrec) = 0x58; t_b2_fire_n = 0; b11e2_history(h + 0x10, hrec);
    CHECK(t_b2_fire_n == 0, "550: other history types fire nothing");
    HREC_TYPE(hrec) = 0x59; g_b11e2_gauge_ok = 0; t_b2_fire_n = 0; b11e2_history(h + 0x10, hrec);
    CHECK(t_b2_fire_n == 0, "550/551 off when the layout check failed");
    g_b11e2_gauge_ok = 1;
    /* dispatcher: 550-552 = this card; 553-559 never match */
    memset(self, 0, sizeof self); LIVE(self) = gauge; OWNER(self) = 0;
    memset(rec, 0, sizeof rec); LIVE(rec) = gauge; memset(trig, 0, sizeof trig);
    CHECK(disp_hook(self, trig, 550, rec, NULL) == 1 && disp_hook(self, trig, 551, rec, NULL) == 1 &&
          disp_hook(self, trig, 552, rec, NULL) == 1, "550/551/552 match this card (through the dispatcher hook)");
    LIVE(rec) = other;
    CHECK(disp_hook(self, trig, 551, rec, NULL) == 0, "551: not another card");
    CHECK(disp_hook(self, trig, 553, rec, NULL) == 0 && disp_hook(self, trig, 559, self, NULL) == 0,
          "events 553-559 (reserved) never match");

    /* 552: placed on RC (markers.c hook) / GC from an order zone */
    memset(unit, 0, sizeof unit); FC_PLAYER(unit) = 0; *(uint32_t *)(unit + 0x18) = 11528; CARD_ZONE(unit) = 3;
    memset(rec, 0, sizeof rec); LIVE(rec) = unit; OWNER(rec) = 0; POS(rec) = 3; PREV_POS(rec) = 17;
    t_b2_fire_n = 0; t_b2_fighters[0] = t_b2_fighters[1] = NULL;     /* no Bomb markers to look at */
    CHECK(rcplaced_hook(0, rec, 0) == 5 && t_b2_fire_n == 1 && t_b2_fire_ev[0] == 552 && t_b2_fire_live[0] == unit,
          "552: placed on RC from the order zone (scouted / order zone, position 17) through the RC placed hook");
    t_b2_fighters[0] = f0; t_b2_fighters[1] = f1;
    PREV_POS(rec) = 25; t_b2_fire_n = 0; b11e2_placed(rec);
    CHECK(t_b2_fire_n == 1, "552: from a Prison (position 25)");
    PREV_POS(rec) = 9; t_b2_fire_n = 0; b11e2_placed(rec);
    CHECK(t_b2_fire_n == 0, "552: not from hand");
    PREV_POS(rec) = 17; POS(rec) = 10; t_b2_fire_n = 0; b11e2_placed(rec);
    CHECK(t_b2_fire_n == 0, "552: not when put into soul");

    /* filter 114 + 552 through the GC placed events detour: battle history hist+0xD28 */
    memset(unit2, 0, sizeof unit2); FC_PLAYER(unit2) = 1; CARD_ZONE(unit2) = 7; FC_VERSION(unit2) = 4;
    memset(unit3, 0, sizeof unit3); FC_PLAYER(unit3) = 1; CARD_ZONE(unit3) = 7; FC_VERSION(unit3) = 2;
    CARD_ZONE(unit) = 7; FC_PLAYER(unit) = 1; FC_VERSION(unit) = 9;
    memset(list, 0, sizeof list); memset(lrecs, 0, sizeof lrecs);
    B11E2_LIST_N(list) = 2; *(uint8_t **)(list + 0x18) = lrecs;
    LIVE(lrecs) = unit2; OWNER(lrecs) = 1; POS(lrecs) = 7; PREV_POS(lrecs) = 9;
    LIVE(lrecs + REC_SIZE) = unit; OWNER(lrecs + REC_SIZE) = 1; POS(lrecs + REC_SIZE) = 7; PREV_POS(lrecs + REC_SIZE) = 17;
    memset(brec1, 0, sizeof brec1); memset(brec2, 0, sizeof brec2); memset(brec3, 0, sizeof brec3);
    HREC_TYPE(brec1) = 1; LIVE(B11E2_HREC_SRC(brec1)) = unit2;
    HREC_TYPE(brec2) = 6; LIVE(B11E2_HREC_SRC(brec2)) = unit3;            /* type 6: not a placement record */
    HREC_TYPE(brec3) = 1; LIVE(B11E2_HREC_SRC(brec3)) = unit;
    brecs[0] = brec1; brecs[1] = brec2; brecs[2] = brec3;
    *(int32_t *)(h + 0xD28 + 0xC) = 3; *(uint8_t ***)(h + 0xD28 + 0x18) = brecs;
    t_b2_fire_n = 0; t_b2_gc_calls = 0;
    CHECK(b11e2_gc_hook(1, list, 0) == 9 && t_b2_gc_calls == 1 && t_b2_gc_first_seen == 1 && t_b2_fire_n == 1 &&
          t_b2_fire_ev[0] == 552 && t_b2_fire_live[0] == unit,
          "GC detour: the battle's first placement (2 guardians, records of these only) are first; 552 for the one from the order zone");
    memset(rec, 0, sizeof rec); LIVE(rec) = unit2; *(uint32_t *)(rec + 0xC) = 4;
    CHECK(recpair_hook(rec, 114, 1) == 1 && recpair_hook(rec, 114, 0) == 0, "filter 114 (record): a first guardian");
    CHECK(criteval_hook(NULL, unit, crit_a) == 1 && criteval_hook(NULL, unit3, crit_a) == 0 &&
          criteval_hook(NULL, unit3, crit_b) == 1 && criteval_hook(NULL, unit, crit_c) == 3,
          "filter 114 (query): first / not first; 115 left to the game");
    /* a second placement in the same battle (unit3, intercept): not first; the first ones stay first */
    memset(list2, 0, sizeof list2); memset(lrecs2, 0, sizeof lrecs2);
    B11E2_LIST_N(list2) = 1; *(uint8_t **)(list2 + 0x18) = lrecs2; LIVE(lrecs2) = unit3; POS(lrecs2) = 7; PREV_POS(lrecs2) = 3;
    HREC_TYPE(brec2) = 1;                                                   /* its record is in the battle list now */
    t_b2_fire_n = 0;
    b11e2_gc_hook(1, list2, 0);
    CHECK(t_b2_gc_first_seen == 0 && t_b2_fire_n == 0 && b11e2_first_guardian(unit2) && b11e2_first_guardian(unit),
          "GC detour: a later placement of the battle is not first (the first two still are)");
    FC_VERSION(unit2) = 5;
    CHECK(!b11e2_first_guardian(unit2), "filter 114: a new instance of the card is not that guardian");
    FC_VERSION(unit2) = 4; CARD_ZONE(unit2) = 11;
    CHECK(!b11e2_first_guardian(unit2), "filter 114: not once it left the GC");
    CARD_ZONE(unit2) = 7; TURN_NO(g) = 6;
    CHECK(!b11e2_first_guardian(unit2), "filter 114: stale on the next turn");
    TURN_NO(g) = 5;
    /* the next battle: the battle reset cleared the list -> the next placement is first again */
    *(int32_t *)(h + 0xD28 + 0xC) = 1; brecs[0] = brec2;
    b11e2_gc_hook(1, list2, 0);
    CHECK(t_b2_gc_first_seen == 1 && !b11e2_first_guardian(unit2), "GC detour: the next battle's first placement replaces them");
    g_b11e2_battle_ok = 0;
    CHECK(!b11e2_first_guardian(unit3) && recpair_hook(rec, 114, 1) == 0, "filter 114 off when the layout check failed");
    g_b11e2_battle_ok = 1;

    /* 490 / 510: Prison call (system card 99999 of player 1 calls unit, player 0 has status 510) */
    memset(sys, 0, sizeof sys); FC_PLAYER(sys) = 1; *(uint32_t *)(sys + 0x18) = B11E2_SYSTEM_CARD;
    memset(eff, 0, sizeof eff); *(int16_t *)(eff + 0x68) = B11E2_ACT_PRISON;
    CHECK(status_of_effect(eff) == B11E2_K_PRISON && eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)2,
          "action 490 -> status 510 through the generic status case");
    *(int16_t *)(eff + 0x68) = B11E2_ACT_GRIMOIRE;
    CHECK(status_of_effect(eff) == B11E2_K_GRIMOIRE && eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)2,
          "action 491 -> status 511 through the generic status case");
    *(int16_t *)(eff + 0x68) = 493;
    CHECK(status_of_effect(eff) == -1 && eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)1,
          "action 493 (reserved) -> no status, the game's dispatcher");
    LIVE(EFFECT_SRC(g)) = sys; actx[0] = ab; *(void **)EFFECT_CTX(g) = actx;
    FC_PLAYER(unit) = 1; CARD_ZONE(unit) = 3;
    memset(tl, 0, sizeof tl); *(int32_t *)(tl + 0xC) = 1; tdata[0] = unit; *(uint8_t ***)(tl + 0x18) = tdata;
    *(int16_t *)(eff + 0x68) = 4;
    CHECK(eff_hook(NULL, 1, 0, NULL, NULL, eff, tl, NULL) == (void *)1 && g_b11e2_prison.n == 1 && g_b11e2_prison.src == sys,
          "action 4 by a system card 99999: the called card is remembered, the call goes to the game");
    memset(rec, 0, sizeof rec); LIVE(rec) = unit; OWNER(rec) = 1; POS(rec) = 3;
    CHECK(trig_gate_hook(rec) == 1, "no status 510: the called unit's AUTO abilities may trigger");
    FC_STATUS_N(pc0) = 1; *(int32_t *)(st0 + 0x1C) = B11E2_K_PRISON; st0[0x38] = 1;
    CHECK(trig_gate_hook(rec) == 0, "status 510 on the Prison owner's player card: the called unit's AUTOs do not activate");
    LIVE(rec) = other;
    CHECK(trig_gate_hook(rec) == 1, "status 510: other cards' AUTOs still trigger");
    LIVE(rec) = unit; LIVE(EFFECT_SRC(g)) = other;
    CHECK(trig_gate_hook(rec) == 1, "status 510: not after the Prison ability's resolution");
    LIVE(EFFECT_SRC(g)) = sys; actx[0] = NULL; *(void **)EFFECT_CTX(g) = actx + 1;
    CHECK(trig_gate_hook(rec) == 1, "status 510: not in another resolution of the system card");
    *(void **)EFFECT_CTX(g) = actx; st0[0x38] = 0;
    CHECK(trig_gate_hook(rec) == 1, "status 510 inactive (ended): no block");
    st0[0x38] = 1; FC_STATUS_N(pc0) = 0; FC_STATUS_N(pc1) = 1; *(int32_t *)(st1 + 0x1C) = B11E2_K_PRISON; st1[0x38] = 1;
    CHECK(trig_gate_hook(rec) == 1, "status 510 on the caller's own player card does nothing");
    FC_STATUS_N(pc1) = 0; FC_STATUS_N(pc0) = 1;
    *(uint32_t *)(sys + 0x18) = 1234; *(int16_t *)(eff + 0x68) = 4; memset(&g_b11e2_prison, 0, sizeof g_b11e2_prison);
    eff_hook(NULL, 1, 0, NULL, NULL, eff, tl, NULL);
    CHECK(g_b11e2_prison.n == 0 && trig_gate_hook(rec) == 1, "a call by any other card is not a Prison call");
    *(uint32_t *)(sys + 0x18) = B11E2_SYSTEM_CARD; memset(&g_b11e2_prison, 0, sizeof g_b11e2_prison);
    FC_STATUS_N(pc0) = 0;

    /* 491 / 511: set orders into the order zone */
    memset(so, 0, sizeof so); FC_PLAYER(so) = 0; *(uint32_t *)(so + 0x90) = 2; *(uint32_t *)(so + 0x94) = 3; *(uint32_t *)(so + 0x98) = 68;
    memset(gr, 0, sizeof gr); FC_PLAYER(gr) = 0; *(uint32_t *)(gr + 0x90) = 2; *(uint32_t *)(gr + 0x94) = 3; *(uint32_t *)(gr + 0x98) = 77;
    memset(ex35, 0, sizeof ex35); FC_PLAYER(ex35) = 0; *(uint32_t *)(ex35 + 0x90) = 2; *(uint32_t *)(ex35 + 0x94) = 3; *(uint32_t *)(ex35 + 0x98) = 68;
    memset(other, 0, sizeof other); FC_PLAYER(other) = 0; *(uint32_t *)(other + 0x90) = 2; *(uint32_t *)(other + 0x94) = 1;
    t_b2_play_result = 1;
    CHECK(b11e2_play_hook(f0, so) == 1, "no status 511: a set order can be played");
    FC_STATUS_N(pc0) = 1; *(int32_t *)(st0 + 0x1C) = B11E2_K_GRIMOIRE; *(int32_t *)(st0 + 0x20) = 77; st0[0x38] = 1;
    *(uint8_t **)st0 = ex35;
    CHECK(b11e2_play_hook(f0, so) == 0 && b11e2_play_hook(f0, gr) == 1 && b11e2_play_hook(f0, other) == 1 &&
          b11e2_play_hook(f0, ex35) == 1, "status 511: a non-Grimoire set order cannot be played; Grimoires, normal orders, the granting card can");
    CHECK(b11e2_play_hook(f1, so) == 1, "status 511: only its owner's set orders");
    *(int32_t *)(st0 + 0x20) = 0;
    CHECK(b11e2_play_hook(f0, so) == 0 && b11e2_play_hook(f0, gr) == 1, "status 511 with value 0 = race 77 (Grimoire)");
    t_b2_play_result = 0;
    CHECK(b11e2_play_hook(f0, gr) == 0, "the game's own 'cannot play' stays");
    t_b2_play_result = 1; t_b2_oz_result = 1;
    CHECK(b11e2_oz_hook(so, NULL, 0) == 1, "order zone gate: other callers unchanged (return address test)");
    CHECK(b11e2_setorder_blocked(pc0, so) == 1 && b11e2_setorder_blocked(pc0, gr) == 0 && b11e2_setorder_blocked(pc1, so) == 0,
          "order zone gate test: a non-Grimoire set order into that player's order zone is refused");
    st0[0x38] = 0;
    CHECK(b11e2_play_hook(f0, so) == 1, "status 511 gone (the CONT stopped): set orders can be played");
    FC_STATUS_N(pc0) = 0;

    /* 492: activate the chosen order-zone cards' put-into-order-zone AUTOs (event 163) */
    CARD_ZONE(gr) = 17; CARD_ZONE(so) = 11;
    tdata[0] = gr; tdata[1] = so; *(int32_t *)(tl + 0xC) = 2;
    *(int16_t *)(eff + 0x68) = B11E2_ACT_ACTIVATE_OZ; t_b2_fire_n = 0;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, tl, NULL) == NULL && t_b2_fire_n == 1 && t_b2_fire_ev[0] == 163 &&
          t_b2_fire_live[0] == gr && t_b2_fire_player[0] == 0, "action 492: event 163 for the card in the order zone only, nothing queued");

    /* 147 / 148 / 1110 */
    memset(ctxrec, 0, sizeof ctxrec); OWNER(ctxrec) = 1; t_b2_energy[0] = 2; t_b2_energy[1] = 6;
    CHECK(resolve_hook(ctxrec, 147, NULL, NULL) == 6, "number 147 = your energy (query zone 0xF)");
    memset(chl, 0, sizeof chl); memset(chrecs, 0, sizeof chrecs); chlists[0] = chl;
    *(uint8_t ***)(h + 0xD80 + 0xBB0) = chlists; B11E2_LIST_N(chl) = 3; *(uint8_t **)(chl + 0x18) = chrecs;
    FC_VERSION(gr) = 1; FC_VERSION(so) = 2;
    LIVE(chrecs) = gr; *(uint32_t *)(chrecs + 0xC) = 1;
    LIVE(chrecs + REC_SIZE) = so; *(uint32_t *)(chrecs + REC_SIZE + 0xC) = 1;   /* moved since: not counted */
    LIVE(chrecs + 2 * REC_SIZE) = ex35; *(uint32_t *)(chrecs + 2 * REC_SIZE + 0xC) = FC_VERSION(ex35);
    CHECK(resolve_hook(ctxrec, 148, NULL, NULL) == 2, "number 148 = cards still in the chosen list 0 (same instance)");
    CHECK(cond_hook(ctxrec, NULL, NULL, NULL, 1110, NULL, NULL, 1, 1) == 1 && cond_hook(ctxrec, NULL, NULL, NULL, 1110, NULL, NULL, 3, 1) == 0 &&
          cond_hook(ctxrec, NULL, NULL, NULL, 1110, NULL, NULL, 2, 5) == 1, "condition 1110: chosen cards >= 1 yes, >= 3 no, = 2 yes");
    t_b2_cond_orig_calls = 0;
    CHECK(cond_hook(ctxrec, NULL, NULL, NULL, 1111, NULL, NULL, 0, 0) == 0 && cond_hook(ctxrec, NULL, NULL, NULL, 1119, NULL, NULL, 0, 0) == 0 &&
          t_b2_cond_orig_calls == 0, "conditions 1111-1119 (reserved) are false");
    B11E2_LIST_N(chl) = 0;
    CHECK(resolve_hook(ctxrec, 148, NULL, NULL) == 0 && cond_hook(ctxrec, NULL, NULL, NULL, 1110, NULL, NULL, 1, 1) == 0,
          "number 148 / condition 1110 with nothing chosen");
    g_test_game = NULL;
    CHECK(resolve_hook(ctxrec, 147, NULL, NULL) == 0 && resolve_hook(ctxrec, 148, NULL, NULL) == 0, "numbers 147/148 outside a fight: 0");

    g_b11e2_gauge_ok = ok_g; g_b11e2_order_ok = ok_o; g_b11e2_battle_ok = ok_b; g_b11e2_prison_ok = ok_p;
    g_b11e2_chosen_ok = ok_c; g_b11e2_energy_ok = ok_e;
    fire_event = fe0; fire_event_src = fs0; rec_init = ri0; recpair_orig = rp0; b11e2_is_original = io0; subj_this_card = sj0;
    b11e2_gc_orig = gc0; b11e2_play_orig = pl0; b11e2_oz_orig = oz0; fighter_of = fo0; cq_init = ci0; cq_zone = cz0;
    cq_count = cc0; eff_orig = e0; status_apply = sa0; trig_gate_orig = tg0; disp_orig = d0; rcplaced_orig = rc0;
    hist_append_orig = ha0; criteval_orig = ce0; cond_orig = co0; resolve_orig = re0;
    memset(&g_b11e2_prison, 0, sizeof g_b11e2_prison); g_b11e2_first_n = 0; g_b11e2_logs = 0;
}
