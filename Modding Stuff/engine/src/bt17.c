/* ---- v10.6.127: BT17 "Blazing Perdition" / TD17 (vintage, ours; bt17.c) -----------------------------------------------
 * #included from vgdd2_engine.c after gunits.c (uses game, TURN_NO, TURN_PLAYER, OWNER, POS, PREV_POS, LIVE, FC_ID, card_owner,
 * e5_rc / e5_same_column (dzbt11_e5.c), mk_fighter / unit_at (markers.c), hook, GUARDED, CHECK, elog).
 *
 * User 2026-11-09: "fix everything that needs engine adds" (notes/bt17_td17_20261109.md, the inexact list).
 *   marker 0x110  trigger high half on any event: AND "the event card is your opponent's and the RC it is on / it left is in this
 *                 unit's column" (the game's column test 0x140126260, as the donor's event 581). The retire act's records keep
 *                 the RC the card left at +0x10 (dzbt11_e5.c); a record that already shows the new zone has it at +0x12.
 *                 BT17/011 Dragonic Neoflame, 029 Tarayev, 067 Maleikoh, 068 Maleisei: "when your opponent's rear-guard in the
 *                 same column as this unit is put into the drop zone" (events 27 / 71).
 *   action 906    the chosen cards (targets) stay locked in their owner's next end phase: Omega lock for chosen cards (action
 *                 900 keeps all). Noted as (live card, turn number of that end phase); nounlock.c's filter keeps them.
 *                 BT17/046 Osmium, 048 Volt Line, 049 Bravefang.
 *   action 907    the trigger effect of the next trigger check of the effect player's opponent in this turn is nullified (the
 *                 card is revealed and goes where the check puts it). Read by eb09.c's FightActPhaseTriggerCheck slot for
 *                 every check; used up by the first check. BT17/003 Vortex Dragonewt: "deal one damage, during that damage
 *                 check, all trigger effects are nullified".
 *   Limit Break   0x140169a10(fighter, n) = "n or more cards in your damage zone", called only by the ability gate's keyword
 *                 26 case (0x1403193f7): fully replaced. Limit Break 4 is also on while that fighter has an unlocked rear-guard
 *                 whose card is one of the "Your vanguard's LB4 is active even when you have three or less damage" units
 *                 (BT16/061 079 095 141, BT17/066 082 121 131; their CONT row is a text row).
 *   action 908    (v10.6.128) BT17/009 Blaster Joker "choose one of your opponent's legion mates, and retire it": the Legion
 *                 mates among the targets (zone 0x2000e: the opponent's vanguards, the active mate included) that belong to
 *                 the effect player's opponent are noted for this turn. The end phase collects the attached units of BOTH
 *                 players for FightActUnattach (0x1400da390 loop, r12 < 2); the D-Legion hooks keep mates out of it and
 *                 send a leaving mate to the soul. A noted mate is collected and goes to the DROP zone instead, so the
 *                 Legion ends in the end phase of the turn the effect was used (every Legion test reads the mate's
 *                 attached flag). Approximation: the mate leaves at that end phase, not at once, and no retire event fires.
 *   cond 1067     (v10.6.128) it is the condition player's battle phase (as 1022 is the end phase). BT17/015 Tyrannoquake,
 *                 033 Magmaarmor: "during your battle phase, when your rear-guard is put into the drop zone".
 */
#define BT17_MARK_COLUMN 0x110
#define BT17_ACT_STAY_LOCKED 906
#define BT17_ACT_NULL_CHECK 907
#define BT17_ACT_BREAK_LEGION 908
#define BT17_COND_BATTLE_PHASE 1067
#define BT17_LOCK_MAX 16
#define BT17_DAMAGE_ZONE 0xC

static const uint32_t g_bt17_lb_ids[] = {17861, 17879, 17895, 17941, 12766, 12782, 12821, 12831,
                                         31159, 31188,    /* + G-BT01/059 Lollipop, 088 Frog Master (vintage_g_bt01) */
                                         31265,           /* + v10.6.158 G-EB01/025 Dimensional Robo, Dailion (vintage_g_eb01) */
                                         31386, 31397,    /* + v10.6.158 G-BT02/086 Paint Otter, 097 Snowdrop Musketeer, Pilkko (vintage_g_bt02) */
                                         31578, 31608, 31624,    /* + v10.6.158 G-BT03/048 Finegas, 078 Yunayuki, 094 Mad Eye (vintage_g_bt03) */
                                         31711, 31965,    /* + v10.6.158 G-CB01/031B / 031W PRISM-Duo, Loretta (vintage_g_cb01) */
                                         31794, 31813, 31832,    /* + v10.6.158 G-BT04/054 Rumjal, 073 Mirror Angel, 092 Machining Yellowjacket */
                                         22084            /* + v10.6.158 G-BT05/084 Silver Thorn Puppet Master, Euphemia (vintage_g_bt05) */
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
                                         , 22256, 22279   /* G-TCB01/046 Stealth Beast, Kurosakazuki, 069 Cheer Girl, Elza (vintage_g_tcb01) */
                                         , 24672, 24678   /* 2026-12-07: G-CB05/S52B / S52W PR♥ISM-Duo, Loretta (vintage_g_cb05, = G-CB01/031B) */
#endif
                                         };
static struct { uint8_t *card; int32_t turn; } g_bt17_lock[BT17_LOCK_MAX];
static int32_t g_bt17_null_turn = -1;
static uint16_t g_bt17_null_owner;
static int g_bt17_logs, g_bt17_lb_replaced;
typedef uint8_t *(*Bt17ZoneFn)(void *fighter, int zone);        /* 0x140133b60: a fighter's zone list (+0xC count) */
static Bt17ZoneFn bt17_zone_list;

/* marker 0x110 from disp_hook, after the base event matched */
static uint8_t bt17_marker_column(uint8_t *self, uint8_t *extra)
{
    uint16_t pos;
    if (!self || !extra || !e5_same_column) return 0;
    pos = e5_rc(POS(extra)) ? POS(extra) : e5_rc(PREV_POS(extra)) ? PREV_POS(extra) : 0;
    return (uint8_t)(pos && OWNER(extra) != OWNER(self) && e5_same_column(OWNER(self), POS(self), OWNER(extra), pos));
}

static void bt17_note_locked(uint8_t *card, int32_t turn, int32_t now)
{
    int k, slot = 0;
    for (k = 0; k < BT17_LOCK_MAX; k++) {
        if (g_bt17_lock[k].card == card) { slot = k; break; }
        if (!g_bt17_lock[k].card || g_bt17_lock[k].turn < now) slot = k;      /* empty or past */
    }
    g_bt17_lock[slot].card = card;
    g_bt17_lock[slot].turn = turn;
}

/* action 906 from eff_hook */
static void bt17_stay_locked_effect(uint8_t *targets)
{
    GUARDED("action 906", {
        uint8_t *g = game();
        int n = targets ? *(int32_t *)(targets + 0xC) : 0;
        uint8_t **d = targets ? *(uint8_t ***)(targets + 0x18) : NULL;
        int i;
        for (i = 0; d && g && i < n && i < BT17_LOCK_MAX; i++) {
            int32_t t;
            if (!d[i]) continue;
            t = TURN_PLAYER(g) == (card_owner(d[i]) & 1) ? TURN_NO(g) : TURN_NO(g) + 1;
            bt17_note_locked(d[i], t, TURN_NO(g));
            if (g_bt17_logs++ < 40) elog("no unlock: card %u stays locked in the end phase of turn %d (action 906)", FC_ID(d[i]), t);
        }
    })
}

/* nounlock.c's filter: is this live card noted for `turn`'s end phase? */
static int bt17_card_stays_locked(uint8_t *live, int32_t turn)
{
    int k;
    for (k = 0; live && k < BT17_LOCK_MAX; k++)
        if (g_bt17_lock[k].card == live && g_bt17_lock[k].turn == turn) return 1;
    return 0;
}

/* action 907 from eff_hook: `player` = the effect's player */
static void bt17_null_check_effect(uint16_t player)
{
    GUARDED("action 907", {
        uint8_t *g = game();
        if (g) {
            g_bt17_null_turn = TURN_NO(g);
            g_bt17_null_owner = (uint16_t)((player & 1) ^ 1);
            if (g_bt17_logs++ < 40)
                elog("trigger nullify: player %u's next check in turn %d (action 907)", g_bt17_null_owner, g_bt17_null_turn);
        }
    })
}

static int bt17_null_match(uint16_t owner, int32_t turn)
{
    if (g_bt17_null_turn != turn || owner != g_bt17_null_owner) return 0;
    g_bt17_null_turn = -1;                                       /* one check */
    return 1;
}

/* eb09.c's trigger-check slot, for every checked card (trigger or not) */
static int bt17_null_check(void *card)
{
    uint8_t *g = game();
    if (!g || !card || g_bt17_null_turn < 0) return 0;
    return bt17_null_match(card_owner(card) & 1, TURN_NO(g));
}

static int bt17_lb_card(uint32_t id)
{
    size_t i;
    for (i = 0; i < sizeof g_bt17_lb_ids / sizeof g_bt17_lb_ids[0]; i++)
        if (g_bt17_lb_ids[i] == id) return 1;
    return 0;
}

static uint8_t bt17_lb_enabled(void *fighter)
{
    uint16_t p, pos;
    if (!field_count || !field_rec) return 0;
    for (p = 0; p < 2; p++) {
        if (mk_fighter(p) != fighter) continue;
        for (pos = 2; pos <= 6; pos++) {
            uint8_t *rec = unit_at(p, pos);
            uint8_t *live = rec ? (uint8_t *)LIVE(rec) : NULL;
            if (rec && bt17_lb_card(*(uint32_t *)rec & 0x7FFFFFFFu) && !(live && (*(uint32_t *)(live + 0x5C) & 0x400u)))
                return 1;
        }
    }
    return 0;
}

/* 0x140169a10 replaced: n or more cards in the fighter's damage zone, or Limit Break 4 switched on by a rear-guard */
static uint8_t bt17_lb_hook(void *fighter, int n)
{
    uint8_t r = 0;
    uint8_t *l;
    if (!fighter) return 0;
    l = bt17_zone_list(fighter, BT17_DAMAGE_ZONE);
    if (!l) return 0;   /* the author's v10.6.316 guard (adopt-1334) */
    r = (uint8_t)(*(int32_t *)(l + 0xC) >= n);
    if (!r && n == 4) GUARDED("Limit Break 4 enabler", r = bt17_lb_enabled(fighter));
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
    if (!r && n == 5) GUARDED("LB5 as LB4 (gc1.c 916)", r = (uint8_t)(*(int32_t *)(l + 0xC) >= 4 && gc1_lb5_as_4(fighter)));
#endif
    return r;
}

static struct { uint8_t *mate; int32_t turn; } g_bt17_break[2];

/* a mate noted by action 908 in the current turn */
static int bt17_break_noted(uint8_t *mate)
{
    uint8_t *g = game();
    int k;
    for (k = 0; g && mate && k < 2; k++)
        if (g_bt17_break[k].mate == mate && g_bt17_break[k].turn == TURN_NO(g)) return 1;
    return 0;
}

/* v10.6.140 (user 2026-11-12: "we need it to do the retire effect when you do it so player knows the legion break worked"):
 * the game's unattach (action 264) moves the mate to the drop zone with no animation. FightActRetreat shows a retire through
 * FightAnim kind 0x18: its state 0x140339920 calls anim_queue (0x14034b060) once per card with a 0xA0-byte descriptor (-1 at +0,
 * the card owner's word at +4, the act's word +0x194 at +6, -1 at +0x24, 1 at +0x3C, -1 at +0x54, everything else 0), filled
 * from the live card by 0x1400f94f0 (it looks the card's view up in the animation manager 0x1400c51e0), the stagger delay at
 * +0x34, on the animation manager. The same call is made here for the noted mate before the unattach moves it (a retire's
 * animation is also queued before its move). The act word +0x194 is not known (0 used). NOT tested in game. */
typedef void (*Bt17AnimFillFn)(void *desc, void *live);
typedef void (*Bt17AnimQueueFn)(void *mgr, int32_t kind, void *desc);
typedef void *(*Bt17AnimMgrFn)(void);
static Bt17AnimFillFn bt17_anim_fill;
static Bt17AnimQueueFn bt17_anim_queue;
static Bt17AnimMgrFn bt17_anim_mgr;
static int g_bt17_anim_logs;

static void bt17_retire_anim(uint8_t *mate)
{
    GUARDED("action 908 retire animation", {
        uint8_t desc[0xA0];
        void *mgr = (bt17_anim_mgr && bt17_anim_fill && bt17_anim_queue && mate) ? bt17_anim_mgr() : NULL;
        if (mgr) {
            memset(desc, 0, sizeof desc);
            *(int32_t *)(desc + 0x00) = -1;
            *(uint16_t *)(desc + 0x04) = (uint16_t)(card_owner(mate) & 1);
            *(int32_t *)(desc + 0x24) = -1;
            *(int32_t *)(desc + 0x3C) = 1;
            *(int32_t *)(desc + 0x54) = -1;
            bt17_anim_fill(desc, mate);
            *(int32_t *)(desc + 0x34) = 0;
            bt17_anim_queue(mgr, 0x18, desc);
            if (g_bt17_anim_logs++ < 10) elog("Legion break: retire animation queued for mate %u", FC_ID(mate));
        } else if (g_bt17_anim_logs++ < 10) {
            elog("Legion break: no animation manager, the mate leaves without a retire animation");
        }
    })
}

/* action 908 from eff_hook: `player` = the effect's player */
static void bt17_break_effect(uint16_t player, uint8_t *targets)
{
    GUARDED("action 908", {
        uint8_t *g = game();
        int n = targets ? *(int32_t *)(targets + 0xC) : 0;
        uint8_t **d = targets ? *(uint8_t ***)(targets + 0x18) : NULL;
        int i;
        for (i = 0; d && g && i < n; i++) {
            uint8_t *mate = !d[i] ? NULL : dl_active_mate(d[i]) ? d[i] : dl_mate_of(d[i]);
            uint16_t owner;
            if (!mate) continue;
            owner = card_owner(mate) & 1;
            if (owner == (player & 1)) continue;                  /* only the opponent's */
            g_bt17_break[owner].mate = mate;
            g_bt17_break[owner].turn = TURN_NO(g);
            elog("Legion break: mate %u of player %u leaves to the drop zone in turn %d's end phase (action 908)", FC_ID(mate), owner, TURN_NO(g));
            bt17_retire_anim(mate);
        }
    })
}

/* v10.6.135 filter 900 (ours; selects, conditions, trigger filters): value 1 = a card is on the circle BEHIND this unit
 * (the back row of its column: front-left 3 -> 5, front-right 4 -> 6, VC 1 -> 2), value 0 = none. BT17/017 Phoenixraizer
 * Drill-wing: "rear-guards in your front row with a unit in your back row of the same column" (until now any front-row
 * rear-guard could be chosen). A locked card on that circle counts too (the game's circle count). */
#define BT17_FILTER_UNIT_BEHIND 900
static uint8_t bt17_behind_filter(void *card, int32_t value)
{
    uint8_t r = 0;
    GUARDED("filter 900", {
        uint16_t pos = card ? CARD_ZONE(card) : 0;
        pos = (uint16_t)(pos == 3 ? 5 : pos == 4 ? 6 : pos == 1 ? 2 : 0);
        r = (uint8_t)(pos && unit_at(FC_PLAYER(card) & 1, pos) != NULL);
    })
    return value ? r : (uint8_t)!r;
}

static uint8_t bt17_phase_is(uint16_t turn_player, int32_t phase, uint16_t owner)
{
    return (uint8_t)(turn_player == owner && phase == 5);
}

/* condition 1067 from cond_hook */
static uint8_t bt17_battle_phase(void *ctx)
{
    uint8_t r = 0;
    GUARDED("condition 1067", {
        uint8_t *g = game();
        r = (uint8_t)(g && ctx && bt17_phase_is(TURN_PLAYER(g), PHASE(g), OWNER((uint8_t *)ctx)));
    })
    return r;
}

static void bt17_fight_reset(void)
{
    memset(g_bt17_break, 0, sizeof g_bt17_break);
    g_bt17_anim_logs = 0;
    memset(g_bt17_lock, 0, sizeof g_bt17_lock);
    g_bt17_null_turn = -1;
}

static void install_bt17(void)
{
    /* 0x140169a10: push rbx; sub rsp,0x20; mov ebx,edx; test rcx,rcx; jne +8; xor al,al */
    static const uint8_t lb_bytes[] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x20, 0x8B, 0xDA, 0x48, 0x85, 0xC9, 0x75, 0x08, 0x32, 0xC0};
    bt17_zone_list = (Bt17ZoneFn)RVA(0x140133b60);
    bt17_anim_mgr = (Bt17AnimMgrFn)RVA(0x1400c51e0);                /* v10.6.140: the retire animation of a broken Legion */
    bt17_anim_fill = (Bt17AnimFillFn)RVA(0x1400f94f0);
    bt17_anim_queue = (Bt17AnimQueueFn)RVA(0x14034b060);
    g_bt17_lb_replaced = hook("Limit Break damage count", RVA(0x140169a10), lb_bytes, sizeof lb_bytes, (void *)bt17_lb_hook) != NULL;
    elog("v10.6.127 BT17: marker 0x110, actions 906 / 907, Limit Break 4 enablers %s", g_bt17_lb_replaced ? "on" : "NOT hooked");
}

/* ---- self test -------------------------------------------------------------------------------------------- */

static uint8_t t_bt17_col(uint16_t pa, uint16_t a, uint16_t pb, uint16_t b)
{
    static const uint16_t same[3][2] = {{1, 2}, {3, 5}, {4, 6}}, other[3][2] = {{1, 2}, {4, 6}, {3, 5}};
    int i;
    for (i = 0; i < 3; i++)
        if (same[i][0] == a || same[i][1] == a) {
            const uint16_t *row = pa == pb ? same[i] : other[i];
            return (uint8_t)(row[0] == b || row[1] == b);
        }
    return 0;
}

static void self_test_bt17(void)
{
    static uint8_t self[REC_SIZE], extra[REC_SIZE], c1[0x80], c2[0x80];
    E5ColumnFn col0 = e5_same_column;
    elog("BT17 self test");
    e5_same_column = t_bt17_col;
    memset(self, 0, sizeof self); memset(extra, 0, sizeof extra);
    OWNER(self) = 0; POS(self) = 3; OWNER(extra) = 1; POS(extra) = 4;
    CHECK(bt17_marker_column(self, extra) == 1, "0x110: the opponent's card left the facing RC -> yes");
    POS(extra) = 11; PREV_POS(extra) = 4;
    CHECK(bt17_marker_column(self, extra) == 1, "0x110: record already in the drop zone, previous RC in the column -> yes");
    PREV_POS(extra) = 5;
    CHECK(bt17_marker_column(self, extra) == 0, "0x110: another column -> no");
    PREV_POS(extra) = 4; OWNER(extra) = 0;
    CHECK(bt17_marker_column(self, extra) == 0, "0x110: your own card -> no");
    PREV_POS(extra) = 9; OWNER(extra) = 1;
    CHECK(bt17_marker_column(self, extra) == 0, "0x110: not from an RC -> no");
    e5_same_column = col0;
    bt17_fight_reset();
    bt17_note_locked(c1, 7, 6);
    CHECK(bt17_card_stays_locked(c1, 7) == 1 && bt17_card_stays_locked(c2, 7) == 0 && bt17_card_stays_locked(c1, 8) == 0,
          "906: only the noted card, only in the noted turn's end phase");
    bt17_note_locked(c2, 9, 8);
    CHECK(bt17_card_stays_locked(c2, 9) == 1, "906: a second card is noted");
    g_bt17_null_turn = 5; g_bt17_null_owner = 1;
    CHECK(bt17_null_match(0, 5) == 0 && bt17_null_match(1, 4) == 0, "907: another player's check / another turn -> not nullified");
    CHECK(bt17_null_match(1, 5) == 1 && bt17_null_match(1, 5) == 0, "907: the opponent's next check is nullified, once");
    CHECK(bt17_lb_card(12766) && bt17_lb_card(17941) && !bt17_lb_card(12701), "Limit Break 4 enabler ids");
    CHECK(bt17_phase_is(1, 5, 1) == 1 && bt17_phase_is(1, 5, 0) == 0 && bt17_phase_is(1, 4, 1) == 0, "1067: only your own battle phase");
    CHECK(bt17_break_noted(NULL) == 0 && bt17_break_noted(c1) == 0, "908: nothing noted -> a mate stays with its leader");
    CHECK(g_bt17_lb_replaced && RVA(0x140169a10)[0] == 0xFF, "Limit Break damage count replaced");
    bt17_fight_reset();
}
