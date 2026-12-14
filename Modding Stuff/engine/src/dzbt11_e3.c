/* ---- DZ-BT11 worker E3 (for v10.6.30): damage check, heal lock, attacks, critical history, "perform two" -------
 * #included by vgdd2_engine.c after dzbt10_fixes.c. NO new hook site: every piece runs from a hook that already
 * exists (fire event 0x140313080, trigger dispatcher 0x1402d5280, effect dispatcher 0x1402f5140, action -> status
 * 0x1402f6460, conditions 0x1402e3410, numbers 0x1403175e0, status append 0x14032ae00, and DZ-BT10 E2's attack
 * result fill 0x140141060 in dzbt10_e2.c). Every game layout used is memcmp-checked at install; a mismatch logs one
 * line and that piece stays off (its event never matches, its condition is false, its number 0, its action does
 * what the game does with it, or the old approximation: action 500 = the game's 291).
 *
 * Numbers reserved for E3: events 560-569, conditions 1120-1129, actions 500-509, statuses 512-513, dynamic 149 +
 * 160-161, history types 240-249, filter types 118-121, event high half 0x106-0x108.
 * Used: event 560; conditions 1120-1126 (1126 since v10.6.145); actions 500-503; statuses 512/513; dynamic 149/160/161; history 240.
 * v10.6.33 adds ONE hook: the attack request end check 0x14014fb00 (action 500 = one attack; condition 1125).
 * All others stay the game's default (unknown event: never matches, condition: false, action: the game's dispatcher,
 * number: itself). Statuses: the exe has no table indexed by a status kind past 237 (every kind switch has a default;
 * the 0x200 compares in the exe (cmp imm 0x1f8-0x206, scanned) are 0x200-entry ability-slot tables 0x1402f2xxx and
 * containers), and 494-507 are already live in game, so 512/513 behave like 494 ([Mental Pollution]).
 *
 *  event 560   "your damage check revealed a card" (any card: unit, trigger, order). The damage check
 *              (sub_1400cb040 damage branch 0x1400cb42b) fires only 322 (mov edx,0x142 at 0x1400cb43e; the exe's only
 *              fire of 322), whose dispatcher case 0x1402d65ae rejects non-trigger (trigger type 0) and heal (4)
 *              cards before the subject handler 0x1402d7aa0. The fire hook fires 560 right after 322 with the same
 *              event card (fire_event passes an empty list; trigger_check_ability 0x140313a80 makes it [event card]
 *              at 0x140313d39, so trigger filters test the checked card). Dispatcher: the 322 case's own subject
 *              handler 0x1402d7aa0 (grade/high-half check: none for 560, trigger_filter_apply 0x1400b2510 on the
 *              list, then 0x1402d8660 "it is your card"), without the trigger-type rejections. Normal trigger
 *              filters work: filter 17 value 0x8004 / 0x8005 = other than {i:4} heal / {i:24} over (v2 NOT), race,
 *              name parts, filter 1 card ids. Events 561-569 never match.
 *  action 503  "until end of this fight, you cannot heal by your vanguard's abilities": status 512 on the targets
 *              (use target 0x260001 = your player card, duration 3 = this fight, as Rezael's action 77/88 rows);
 *              generic status case like 430/445.
 *  status 512  honoured by heal: the effect dispatcher's case 31 (0x1402f54d7 -> sub_1402fbfb0, the only creator
 *              of FightActHeal besides the heal trigger 0x1403299e0) is skipped (nothing queued, as for an unknown
 *              action) when the resolving ability's card (EFFECT_SRC, live or its record) is on VC and that card's
 *              player has an active 512 on their player card (fighter +0x9A18, the Stray Garden layout). Heal
 *              triggers are not abilities and never pass case 31.
 *  cond 1120   you cannot heal by your vanguard's abilities (status 512 on your player card); 1121 = you can.
 *              No subject block: also cond_kind.
 *  action 500  "the targets attack your opponent's VANGUARD" = the game's action 291 (dominate attack, effect
 *              dispatcher case 0x1402f5f5a: attack request {player, attackers (<= 0x48), target query} appended by
 *              sub_14014f290 to hist+0x2680 (0x8B0 each, count hist+0x2674), query at request +0x250 built with
 *              query_add_zone(q, 1 = all units, -1) for the opponent) with the request's zone 1 entries (q+4 count,
 *              q+8 {zone, sub}) changed to zone 2 (VC: is_vanguard and index 0, so never a D-Legion mate) right after
 *              the game appended it. sub_14014fb00 / the attack step read the targets only from that query. The
 *              "until end of that battle" drive status set before it (action 188, duration 2) holds: duration 2 ->
 *              status end kind 3 (sub_1402f6710), and end kind 3 is removed only by FightBtlCloseStep 0x1400d0a20
 *              (FightActUpdateAdditional kind 3 at 0x1400d0d87; the other creators use kinds 1 2 5 10 11), i.e. at
 *              the end of the requested attack's battle.
 *              v10.6.33 (tester: "Fern attacks twice"): the game keeps a request until NONE of its attackers can
 *              attack any more. Check timing (FightActPhaseCheckTiming, sub_1400d4e10 from 0x1400d819e, any phase)
 *              starts a FightActPhaseAttack for the first request while hist+0x2690 is clear (sets it), and when
 *              that task is over calls sub_14014fb00(hist) (only caller 0x1400d524d): it clears +0x2690, and the
 *              request is dropped (dominate flag 0x1000 cleared on its attackers, the rest moved down, count - 1)
 *              only if no attacker (request +8 count, +0x10 cards) passes sub_140117900 "can attack" with a
 *              target in the query; otherwise the next check timing attacks AGAIN. Maguntenbu's dominated unit
 *              is retired at the end of the battle, so its request ends; Fern is STOOD by her "at the end of that
 *              battle" helper, so she attacked a second time. Now action 500 notes the request's attackers (card,
 *              instance, turn) and the detour of 0x14014fb00 empties the attacker list of such a request (after
 *              clearing 0x1000 like the game) before the game's code runs, so the game drops it: one attack. Other
 *              requests (the game's 291) are untouched.
 *  cond 1125   the current battle's number counted from the start of THIS battle phase, compared like the
 *              game's kind 11 (`count`, `count_compare`; count 1 compare 5 = "it is the first battle of this
 *              battle phase"); false outside the battle phase (phase 5). Kind 11 (case 0x1402e3550) reads the
 *              game's battle number hist+0xD78, set to 1 at the end of the battle phase (FightBattlePhase state
 *              6, 0x1400cd7dc) and at fight start, + 1 at every battle's close step (0x1400d1041): a main-phase
 *              battle (an attack request, e.g. Fern EX01) makes the first battle of the battle phase number 2, as
 *              the rules want for "first battle of this turn" (D-BT04/014 etc.). The request end detour notes,
 *              outside the battle phase, the battles so far this turn (number - 1, per turn); 1125 subtracts them.
 *              For DZ-BT11/EX06 Stark ("first battle of this battle phase"). No subject block: also cond_kind.
 *  action 501  status 513 on the targets (generic status case; use 0x1b0000 + duration 1 = until end of turn).
 *  status 513  "when your vanguard with "Superbia" would attack, it also battles that chosen unit" (Bravern EX33):
 *              at the attack commit (E2's hook on 0x140141060, after its status 498), when the attacker is a
 *              vanguard (not dominated) with name part 230 "Superbia" (record filter 2, the trigger-filter test),
 *              every unit on the opponent's RC (field 0x140133ab0) with an active 513 granted by a card of the
 *              attacker's player is added to the attacked list (any attack target; not twice; only if the game's
 *              own "cannot be attacked by" test 0x140118ca0(unit, attacker) returns 0, as the multi-target paths
 *              of 0x140144f40 filter (they REMOVE a unit when it returns 1, 0x14014536b; the attack target list
 *              0x1401295b6 adds one only when it returns 0) - v10.6.59: v10.6.30 had this inverted;
 *              before the vanguard when the list ends with one, the order status 0x80 builds; capacity checked).
 *              The status follows the card like any status (gone when it leaves the field, at end of turn).
 *  hist 240    synthetic turn record "this card's critical was increased by an ability other than a trigger
 *              effect": written (history_write 0x1400c54c0, like types 202/203) by the status-append hook for each
 *              status-append act (0x14032ae00: card act+0x1A0, records +0x1B4/+0x1C0) with a kind 2 (critical)
 *              record whose source type +0x18 is not 3 (trigger; sub_1402f6480) and value +0x20 > 0. The game
 *              clears turn lists itself, so it means "this turn".
 *  cond 1122   this unit's critical was increased by abilities other than trigger effects this turn: an active
 *              kind 2 status with +0x18 != 3 and value > 0 on it now (the game's kind 90, sub_1402eed30, reads the
 *              same fields; it also counts decreases) OR a history 240 record of it this turn (per_card_history
 *              0x1402f1190 with the selector: zone 0 = this unit, as condition 1004). 1123 = not. Step conditions.
 *  action 502  "remember the options picked in this ability's choice": copies the game's choice result list
 *              (hist+0x1974 count / hist+0x1980 dword option indices; the list condition kind 18 reads only the
 *              first entry of, 0x1402e37a0; the hard-coded Krysrain DZ-BT01/016 copies all of it the same way,
 *              0x140085eef) into a record per player {resolving ability, card, version, turn}. Put it in the
 *              choice's own step, after the choice (effects run after the step's selects). Queues nothing.
 *  cond 1124   option `count` (0-based) is among the options picked in this resolution (the record of action
 *              502 for the resolving ability and card; without one, any entry of the game's list, empty = -1 as
 *              kind 18). Later selects / looks do not change it (they overwrite the game's list).
 *  dynamic 160 the number of options to pick (select number high half of a choice, (160 << 16) | 4): the cards
 *              chosen by select 0 of this step (chosen-card slot 0 = hist+0xD80+0xBB0 [0], instance-checked like
 *              0x14014cb50; selects of a step run one after another, D-BT06/045 #1 step 1) are four or more with all
 *              different card names (0x1402e0620, the test the hard-coded Krysrain and kind 115 use) -> 2, else 1.
 *              The table choice request takes the count at request +8 (select_number 0x140311530), as the
 *              hard-coded one sets it (sub_140302b40).
 *              v10.6.145 (user report 2026-11-17, tester replay 20261117-000842_Story.vgr "file damaged" right at
 *              Cadenza's ACT): five or more gave 4 = pick all four options, but a fighter command keeps option picks
 *              in an array of THREE (command +0x64 count / +0x70 data, allocated with 12 bytes by 0x140149530; the
 *              deserializer 0x140149ff0 writes past it unchecked, the replay check rp_gv_ok refuses D > 3). The
 *              hard-coded Krysrain DZ-BT01/016 has three options, so its "all" (3 + exact flag +0x28E) fits. Now
 *              never more than 2; for "all" Cadenza's choice select carries condition 1126 and is not asked (its
 *              option steps run anyway: kind 115 on the 0x3F0000 list).
 *  cond 1126   v10.6.145: "a Krysrain Cadenza option choice is needed": NOT (the cards chosen by select 0 of this step
 *              are five or more, still there, with all different card names) = number 160's count test. As the
 *              choice select's own cond_kind (a select condition like D-BT11/024's 0x1b0000 kind 5): the deciding
 *              fighter's think skips the select when false; the other side and replays take the delivered command
 *              as it is (select_chosen_events copies its lists, no select condition is checked there). No subject.
 *  dynamic 161 "increase or decrease that unit's power to match this unit": full power of the ability's card
 *              (0x1401173e0, boost included) minus the full power of the card chosen in select slot 0 of this step
 *              (the called unit, now on RC); use as action 1 amount on 0x1f0000. 0 without such a card.
 *              v10.6.41 (official Q&A for Krysrain Cadenza DZ-BT11/016: the called unit also gets the boost when the
 *              booster was not returned to hand): the boost counts while its booster stays on its circle (CR 10.4.1.12;
 *              end-of-battle AUTOs resolve in close step state 2 0x1400d0a20, before "until end of battle" effects end).
 *              The boost is the attacker's kind 3 status (FightActBoost state 2 0x1400e5810 -> 0x140111ff0: +0 booster
 *              live card, +0x1C kind 3, +0x44 booster version card+0x60), valued live as the booster's power
 *              (status_value 0x140112140); status_sum 0x1401128a0 reads only +0x38, so the engine itself drops a boost
 *              whose booster is not the same card (version) on a rear-guard circle any more. Before v10.6.41 it was
 *              the hard-coded DZ-BT01/016 #2's amount (0x140087e9c: power without kinds 3/4/141, 0x1401174b0).
 *  dynamic 149 the same for the critical (0x1401167d0 both sides); action 3 amount.
 */
#define B3_EV_DAMAGE_CHECK     560
#define B3_EV_FIRST            560
#define B3_EV_LAST             569
#define B3_EV_GAME_DAMAGE      322
#define B3_COND_HEAL_LOCKED    1120
#define B3_COND_CAN_HEAL       1121
#define B3_COND_CRIT_UP        1122
#define B3_COND_CRIT_NOT_UP    1123
#define B3_COND_PICKED         1124
#define B3_COND_BP_BATTLE      1125
#define B3_COND_CHOICE_NEEDED  1126     /* v10.6.145 */
#define B3_REQ_COUNT           8        /* attack request +8: attacker count, +0x10: attacker cards (<= 0x48) */
#define B3_REQ_ATTACKERS       0x10
#define B3_BATTLE_NO           0xD78    /* hist +0xD78: number of the current battle (kind 11) */
#define B3_PHASE_BATTLE        5
#define B3_OWN_REQS            4
#define B3_ACT_ATTACK_VC       500
#define B3_ACT_ALSO_BATTLES    501
#define B3_ACT_REMEMBER_PICKS  502
#define B3_ACT_HEAL_LOCK       503
#define B3_ACT_HEAL            31
#define B3_ACT_DOMINATE_ATTACK 291
#define B3_K_HEAL_LOCK         512
#define B3_K_ALSO_BATTLES      513
#define B3_K_BOOST             3        /* the game's boost status (live value = the booster's power) */
#define B3_NUM_CRIT_MATCH      149
#define B3_NUM_OPTIONS         160
#define B3_NUM_POWER_MATCH     161
#define B3_HIST_CRIT_UP        240
#define B3_PART_SUPERBIA       230
#define B3_SRC_TRIGGER         3
#define B3_REQ_SIZE            0x8B0
#define B3_REQ_QUERY           0x250
#define B3_MAX_PICKS           8

typedef uint8_t (*B3ListTestFn)(void *list);
typedef uint8_t (*B3CanAttackFn)(void *unit, void *attacker);   /* 1 = cannot be attacked */
typedef int32_t (*B3StatFn)(void *card);
typedef int (*B3NameFn)(uint8_t *card, int part);
typedef struct { void *ability; void *card; uint32_t ver; int32_t turn; int n; int32_t picks[B3_MAX_PICKS]; } B3Picks;

static SubjFn b3_subj_your_card;     /* 0x1402d7aa0: the subject handler of the game's 322 / 391 */
static B3ListTestFn b3_names_differ; /* 0x1402e0620: all cards of a CardList have different card names */
static B3StatFn b3_power_own;        /* 0x1401174b0: power without the boost-type kinds 3/4/141 */
static B3StatFn b3_power;            /* 0x1401173e0: current power */
static B3StatFn b3_crit;             /* 0x1401167d0: current critical */
static B3CanAttackFn b3_cannot_attack;  /* 0x140118ca0(unit, attacker): 1 = unit cannot be attacked by attacker */
static FieldUnitFn b3_field_unit;    /* 0x140133ab0(fighter, position, 0): the unit on a circle */
static B3NameFn b3_has_part;
typedef void (*B3ReqEndFn)(uint8_t *hist);
typedef void (*B3FlagSetFn)(void *card, uint32_t flags, uint8_t on);
static B3ReqEndFn b3_req_end_orig;   /* 0x14014fb00 trampoline: drop the first attack request if nobody can attack */
static B3FlagSetFn b3_flag_set;      /* 0x1401198c0 card_flag_set(card, flags, on) */
static struct { void *card; uint32_t ver; int32_t turn; } g_b3_own_req[B3_OWN_REQS];   /* action 500 attackers */
static int g_b3_own_next;
static struct { int set; int32_t turn, before; } g_b3_bp;   /* battles this turn before the battle phase */
static int g_b3_req_ok, g_b3_bpno_ok;
static int g_b3_dmg_ok, g_b3_attack_ok, g_b3_heal_ok, g_b3_choice_ok, g_b3_crit_ok, g_b3_stat_ok, g_b3_battle_ok;
static int g_b3_boost_ok;   /* v10.6.41: boost status layout (number 161 keeps the boost) */
static int g_b3_logs[8];                /* log lines per topic (B3_LOG_*), 40 each */
static B3Picks g_b3_picks[2];

/* v10.6.39: a new fight starts (engine_fight_reset): the notes below are keyed by turn number and card, and a later
   fight has the same turn numbers (a turn-7 main-phase attack of the last fight made Stark EX06's first battle of
   turn 7 "the second": condition 1125 false, no restand) */
static void b3_fight_reset(void)
{
    memset(g_b3_own_req, 0, sizeof g_b3_own_req);
    g_b3_own_next = 0;
    memset(&g_b3_bp, 0, sizeof g_b3_bp);
    memset(g_b3_picks, 0, sizeof g_b3_picks);
}
enum { B3_LOG_EVENT, B3_LOG_HEAL, B3_LOG_ATTACK, B3_LOG_BATTLE, B3_LOG_HIST, B3_LOG_NUMBER, B3_LOG_PICKS };

static void b3_log(int topic, const char *fmt, ...)
{
    va_list ap;
    char buf[400];
    if (topic < 0 || topic >= 8 || g_b3_logs[topic]++ >= 40) return;
    va_start(ap, fmt);
    vsprintf_s(buf, sizeof buf, fmt, ap);
    va_end(ap);
    elog("DZ-BT11 E3: %s", buf);
}

static int b3_has_status(uint8_t *card, int32_t kind)
{
    int i, n;
    uint8_t *e;
    if (!card) return 0;
    n = FC_STATUS_N(card);
    e = FC_STATUS(card);
    if (!e || n <= 0 || n > 0x400) return 0;
    for (i = 0; i < n; i++, e += STATUS_SIZE)
        if (e[0x38] && *(int32_t *)(e + 0x1C) == kind) return 1;
    return 0;
}

static uint8_t *b3_fighter(uint16_t player)
{
    uint8_t *g = game();
    return g && player <= 1 ? (uint8_t *)fighter_of(g + (player + 0x1C) * 0x38) : NULL;
}

/* ---- status kinds of the new actions (status_of_effect) ---- */
static int32_t bt11e3_status_kind(int16_t a)
{
    if (a == B3_ACT_HEAL_LOCK) return B3_K_HEAL_LOCK;
    if (a == B3_ACT_ALSO_BATTLES) return B3_K_ALSO_BATTLES;
    return 0;
}

/* ---- event 560 ---- */
static void bt11e3_damage_check(uint16_t player, uint8_t *card)
{
    if (!g_b3_dmg_ok || !card || !fire_orig) return;
    b3_log(B3_LOG_EVENT, "event 560 (damage check revealed card %u) for player %u", LIVE(card) ? FC_ID(LIVE(card)) : 0, player);
    fire_orig(player, B3_EV_DAMAGE_CHECK, card);
}

static uint8_t bt11e3_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    uint8_t r = 0;
    if (ev != B3_EV_DAMAGE_CHECK || !g_b3_dmg_ok || !self || !trig || !extra) return 0;
    GUARDED("DZ-BT11 E3 event 560", r = b3_subj_your_card(self, trig, extra, list));
    return r;
}

/* ---- heal lock (status 512) ---- */
static int b3_heal_locked(uint16_t player)
{
    uint8_t *f = b3_fighter(player);
    return f && g_world_layout_ok && b3_has_status(PLAYER_CARD(f), B3_K_HEAL_LOCK);
}

static int b3_heal_blocked(void)
{
    uint8_t *g = game(), *src_rec, *src;
    if (!g || !g_b3_heal_ok) return 0;
    src_rec = EFFECT_SRC(g);
    src = (uint8_t *)LIVE(src_rec);
    if (!src || !(card_on_vc(src) || rec_on_vc(src_rec))) return 0;
    return b3_heal_locked(FC_PLAYER(src));
}

/* ---- action 500: the game's 291 aimed at the opponent's vanguard ---- */
static void *b3_attack_vanguard(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl)
{
    uint8_t *g = game(), *h = g ? g + 0x6B0 : NULL;
    int before = h ? *(int32_t *)(h + 0x2674) : 0, after, i, n, patched = 0;
    void *act = NULL;
    *(int16_t *)(eff + 0x68) = B3_ACT_DOMINATE_ATTACK;
    __try { act = eff_orig(x, a, b, c, row, eff, targets, addl); }
    __finally { *(int16_t *)(eff + 0x68) = B3_ACT_ATTACK_VC; }
    if (!h || !g_b3_attack_ok) return act;
    after = *(int32_t *)(h + 0x2674);
    if (after == before + 1 && after > 0 && *(uint8_t **)(h + 0x2680)) {
        uint8_t *req = *(uint8_t **)(h + 0x2680) + (size_t)(after - 1) * B3_REQ_SIZE, *q = req + B3_REQ_QUERY;
        n = *(int32_t *)(q + 4);
        for (i = 0; i < n && i < 5; i++)
            if (*(int32_t *)(q + 8 + i * 8) == 1) { *(int32_t *)(q + 8 + i * 8) = 2; patched++; }
        n = *(int32_t *)(req + B3_REQ_COUNT);       /* v10.6.33: remember its attackers -> one attack (request end hook) */
        for (i = 0; i < n && i < 0x48; i++) {
            uint8_t *atk = *(uint8_t **)(req + B3_REQ_ATTACKERS + i * 8);
            if (!atk) continue;
            g_b3_own_req[g_b3_own_next].card = atk;
            g_b3_own_req[g_b3_own_next].ver = FC_VERSION(atk);
            g_b3_own_req[g_b3_own_next].turn = TURN_NO(g);
            g_b3_own_next = (g_b3_own_next + 1) % B3_OWN_REQS;
        }
    }
    b3_log(B3_LOG_ATTACK, "action 500: attack request %s (%d zone entries -> the opponent's vanguard)",
           after == before + 1 ? "queued" : "not queued", patched);
    return act;
}

/* ---- v10.6.33: an action 500 request ends after its attack; battles before the battle phase ---- */
static int b3_own_slot(uint8_t *card)
{
    uint8_t *g = game();
    int k;
    if (!g || !card) return -1;
    for (k = 0; k < B3_OWN_REQS; k++)
        if (g_b3_own_req[k].card == card && g_b3_own_req[k].ver == FC_VERSION(card) && g_b3_own_req[k].turn == TURN_NO(g))
            return k;
    return -1;
}

static void b3_req_finish(uint8_t *h)
{
    uint8_t *req;
    int i, n;
    if (!g_b3_req_ok || !h || *(int32_t *)(h + 0x2674) <= 0 || !(req = *(uint8_t **)(h + 0x2680))) return;
    n = *(int32_t *)(req + B3_REQ_COUNT);
    if (n <= 0 || n > 0x48) return;
    for (i = 0; i < n; i++)                         /* every attacker came from action 500 */
        if (b3_own_slot(*(uint8_t **)(req + B3_REQ_ATTACKERS + i * 8)) < 0) return;
    for (i = 0; i < n; i++) {
        uint8_t *c = *(uint8_t **)(req + B3_REQ_ATTACKERS + i * 8);
        int k = b3_own_slot(c);
        if (k >= 0) g_b3_own_req[k].card = NULL;
        if (FC_FLAGS(c) & FC_DOMINATED) b3_flag_set(c, FC_DOMINATED, 0);   /* as the game does when it drops a request */
        b3_log(B3_LOG_ATTACK, "action 500: card %u attacked once, its attack request ends (flags %#x)", FC_ID(c), FC_FLAGS(c));
    }
    *(int32_t *)(req + B3_REQ_COUNT) = 0;           /* no attacker left: the game's code drops the request */
}

static void b3_note_battles(uint8_t *h)
{
    uint8_t *g = game();
    int32_t n;
    if (!g || !h || !g_b3_bpno_ok || PHASE(g) == B3_PHASE_BATTLE) return;
    n = *(int32_t *)(h + B3_BATTLE_NO) - 1;
    g_b3_bp.set = 1;
    g_b3_bp.turn = TURN_NO(g);
    g_b3_bp.before = n > 0 ? n : 0;
    b3_log(B3_LOG_BATTLE, "%d battle(s) this turn before the battle phase (attack request in phase %d)", g_b3_bp.before, PHASE(g));
}

static void b3_req_end_hook(uint8_t *h)
{
    GUARDED("DZ-BT11 E3 action 500 request end", b3_req_finish(h));
    b3_req_end_orig(h);
    GUARDED("DZ-BT11 E3 battles before the battle phase", b3_note_battles(h));
}

static uint8_t b3_compare(int32_t v, int32_t n, uint16_t cmp)   /* the game's eCompare, 0x1402c8220 */
{
    switch (cmp) {
    case 0: return 1;
    case 1: return (uint8_t)(v >= n);
    case 2: return (uint8_t)(v <= n);
    case 3: return (uint8_t)(v > n);
    case 4: return (uint8_t)(v < n);
    case 5: return (uint8_t)(v == n);
    case 6: return (uint8_t)(v != n);
    default: return 0;
    }
}

static uint8_t b3_battle_phase_battle(int count, uint16_t cmp)
{
    uint8_t *g = game();
    int32_t n;
    if (!g || !g_b3_bpno_ok || PHASE(g) != B3_PHASE_BATTLE) return 0;
    n = *(int32_t *)(g + 0x6B0 + B3_BATTLE_NO);
    if (g_b3_bp.set && g_b3_bp.turn == TURN_NO(g)) n -= g_b3_bp.before;
    return b3_compare(n, count, cmp);
}

/* ---- action 502 / condition 1124: the options picked in this ability's choice ---- */
static void b3_remember_picks(void)
{
    uint8_t *g = game(), *h, *src;
    int32_t *arr;
    int i, n;
    B3Picks *p;
    if (!g || !g_b3_choice_ok) return;
    h = g + 0x6B0;
    src = (uint8_t *)LIVE(EFFECT_SRC(g));
    if (!src || FC_PLAYER(src) > 1) return;
    p = &g_b3_picks[FC_PLAYER(src)];
    memset(p, 0, sizeof *p);
    p->ability = *(void **)EFFECT_CTX(g);
    p->card = src;
    p->ver = FC_VERSION(src);
    p->turn = TURN_NO(g);
    n = *(int32_t *)(h + 0x1974);
    arr = *(int32_t **)(h + 0x1980);
    for (i = 0; arr && i < n && i < B3_MAX_PICKS; i++) p->picks[p->n++] = arr[i];
    b3_log(B3_LOG_PICKS, "action 502: card %u picked %d option(s): %d %d %d %d", FC_ID(src), p->n, p->n > 0 ? p->picks[0] : -1,
           p->n > 1 ? p->picks[1] : -1, p->n > 2 ? p->picks[2] : -1, p->n > 3 ? p->picks[3] : -1);
}

static uint8_t b3_picked(void *ctx, int option)
{
    uint8_t *g = game(), *h, *card;
    int32_t *arr;
    int i, n;
    if (!g || !g_b3_choice_ok || !ctx) return 0;
    card = (uint8_t *)LIVE((uint8_t *)ctx);
    if (OWNER((uint8_t *)ctx) <= 1) {
        B3Picks *p = &g_b3_picks[OWNER((uint8_t *)ctx)];
        if (card && p->card == card && p->ver == FC_VERSION(card) && p->turn == TURN_NO(g) &&
            p->ability == *(void **)EFFECT_CTX(g)) {
            for (i = 0; i < p->n; i++)
                if (p->picks[i] == option) return 1;
            return 0;
        }
    }
    h = g + 0x6B0;                                  /* no record: the game's list, every entry */
    n = *(int32_t *)(h + 0x1974);
    arr = *(int32_t **)(h + 0x1980);
    if (n <= 0 || !arr) return (uint8_t)(option == -1);
    for (i = 0; i < n && i < 64; i++)
        if (arr[i] == option) return 1;
    return 0;
}

/* ---- dynamic 160 / 161 / 149 ---- */
static uint8_t *b3_slot0_list(void)
{
    uint8_t *g = game(), **lists;
    if (!g || !g_b3_choice_ok) return NULL;
    lists = *(uint8_t ***)(g + 0x6B0 + 0xD80 + 0xBB0);
    return lists ? lists[0] : NULL;
}

/* the cards chosen by select 0 of this step that are still there, when they all have different card names: their
   number (0 when fewer than four, a shared name or no list) */
static int b3_differing_chosen(void)
{
    static void *buf[16];
    uint8_t *l = b3_slot0_list(), *recs;
    CardList cl;
    int i, n, k = 0;
    if (!l) return 0;
    n = *(int32_t *)(l + 0xC);
    recs = *(uint8_t **)(l + 0x18);
    if (n < 4 || n > 0xB8 || !recs) return 0;
    for (i = 0; i < n; i++) {
        uint8_t *rec = recs + (size_t)i * REC_SIZE, *live = (uint8_t *)LIVE(rec);
        if (!live || *(uint32_t *)(rec + 0xC) != FC_VERSION(live)) continue;   /* left since it was chosen */
        if (k >= 16) return 0;
        buf[k++] = live;
    }
    if (k < 4) return 0;
    memset(&cl, 0, sizeof cl);
    cl.count = k; cl.cap = 16; cl.data = buf;
    return b3_names_differ(&cl) ? k : 0;
}

/* number 160: 2 options with four (or more) units of different names, else 1. v10.6.145: never 4 (a command holds
   three option picks); "all" is not asked at all (condition 1126) */
static int b3_option_count(void)
{
    return b3_differing_chosen() >= 4 ? 2 : 1;
}

/* condition 1126: the choice is asked unless five or more units of different names were chosen ("perform all") */
static uint8_t b3_choice_needed(void)
{
    int k = b3_differing_chosen();
    b3_log(B3_LOG_NUMBER, "condition 1126: %d chosen unit(s) of different names -> option choice %s", k,
           k >= 5 ? "skipped (all options performed)" : "asked");
    return (uint8_t)(k < 5);
}

/* v10.6.41: this unit's power with its boost, as long as the booster is still the same card on a rear-guard circle */
static int b3_power_kept_boost(uint8_t *me)
{
    int p, i, n;
    uint8_t *e;
    if (!g_b3_boost_ok) return b3_power_own(me);
    p = b3_power(me);
    n = FC_STATUS_N(me);
    e = FC_STATUS(me);
    if (!e || n <= 0 || n > 0x400) return p;
    for (i = 0; i < n; i++, e += STATUS_SIZE) {
        uint8_t *b;
        if (!e[0x38] || *(int32_t *)(e + 0x1C) != B3_K_BOOST) continue;
        b = *(uint8_t **)e;
        if (b && *(uint32_t *)(e + 0x44) == FC_VERSION(b) && CARD_ZONE(b) >= 2 && CARD_ZONE(b) <= 6) continue;
        p -= b ? b3_power(b) : *(int32_t *)(e + 0x20);   /* = status_value of that boost */
        b3_log(B3_LOG_NUMBER, "number 161: boost of card %u dropped (booster left its circle)", b ? FC_ID(b) : 0u);
    }
    return p;
}

static int b3_match(void *ctx, int value)
{
    uint8_t *l = b3_slot0_list(), *me = ctx ? (uint8_t *)LIVE((uint8_t *)ctx) : NULL, *tg;
    if (!l || !me || !g_b3_stat_ok || *(int32_t *)(l + 0xC) <= 0 || !*(uint8_t **)(l + 0x18)) return 0;
    tg = (uint8_t *)LIVE(*(uint8_t **)(l + 0x18));
    if (!tg || tg == me || CARD_ZONE(tg) < 2 || CARD_ZONE(tg) > 6) return 0;
    return value == B3_NUM_POWER_MATCH ? b3_power_kept_boost(me) - b3_power(tg) : b3_crit(me) - b3_crit(tg);
}

static int bt11e3_number(void *ctx, int value)
{
    int r = value == B3_NUM_OPTIONS ? 1 : 0;
    GUARDED("DZ-BT11 E3 number", {
        if (value == B3_NUM_OPTIONS) r = b3_option_count();
        else if (value == B3_NUM_POWER_MATCH || value == B3_NUM_CRIT_MATCH) r = b3_match(ctx, value);
    })
    b3_log(B3_LOG_NUMBER, "number %d = %d", value, r);
    return r;
}

/* ---- history 240 / conditions 1122 / 1123 ---- */
static int b3_crit_up_now(uint8_t *card)
{
    int i, n;
    uint8_t *e;
    if (!card) return 0;
    n = FC_STATUS_N(card);
    e = FC_STATUS(card);
    if (!e || n <= 0 || n > 0x400) return 0;
    for (i = 0; i < n; i++, e += STATUS_SIZE)
        if (e[0x38] && *(int32_t *)(e + 0x1C) == 2 && *(int32_t *)(e + 0x18) != B3_SRC_TRIGGER && *(int32_t *)(e + 0x20) > 0)
            return 1;
    return 0;
}

static void bt11e3_status_append(uint8_t *act)
{
    uint8_t *card, *recs, rec[0xBA0];
    int i, n, hit = 0;
    if (!g_b3_crit_ok || !act) return;
    card = *(uint8_t **)(act + 0x1A0);
    n = *(int32_t *)(act + 0x1B4);
    recs = *(uint8_t **)(act + 0x1C0);
    if (!card || !recs || n <= 0 || n > 0x400) return;
    for (i = 0; i < n && !hit; i++) {
        uint8_t *e = recs + (size_t)i * STATUS_SIZE;
        hit = *(int32_t *)(e + 0x1C) == 2 && *(int32_t *)(e + 0x18) != B3_SRC_TRIGGER && *(int32_t *)(e + 0x20) > 0;
    }
    if (!hit) return;
    rec_init(rec, card);
    g_hist_synth++;                             /* v10.6.40: the engine's own record (history room) */
    __try { hist_write(NULL, FC_PLAYER(card), B3_HIST_CRIT_UP, rec, 3); } __finally { g_hist_synth--; }
    b3_log(B3_LOG_HIST, "history 240: card %u's critical increased by an ability", FC_ID(card));
}

static uint8_t b3_crit_increased(void *ctx, void *a2, uint8_t *sel)
{
    uint8_t q[0x58];
    if (!g_b3_crit_ok || !ctx) return 0;
    if (b3_crit_up_now((uint8_t *)LIVE((uint8_t *)ctx))) return 1;
    if (!sel) return 0;
    memset(q, 0, sizeof q);
    *(uint16_t *)q = OWNER((uint8_t *)ctx);
    *(uint16_t *)(q + 2) = B3_HIST_CRIT_UP;
    return per_card_history(ctx, a2, sel, q, NULL, NULL) != 0;
}

static uint8_t bt11e3_condition(void *ctx, void *a2, uint16_t kind, uint8_t *sel, int count, uint16_t cmp)
{
    uint8_t r = 0;
    if (!ctx) return 0;
    GUARDED("DZ-BT11 E3 condition", {
        if (kind == B3_COND_HEAL_LOCKED || kind == B3_COND_CAN_HEAL)
            r = (uint8_t)(g_b3_heal_ok && (b3_heal_locked(OWNER((uint8_t *)ctx)) == (kind == B3_COND_HEAL_LOCKED)));
        else if (kind == B3_COND_CRIT_UP || kind == B3_COND_CRIT_NOT_UP)
            r = (uint8_t)(g_b3_crit_ok && (b3_crit_increased(ctx, a2, sel) == (kind == B3_COND_CRIT_UP)));
        else if (kind == B3_COND_PICKED)
            r = b3_picked(ctx, count);
        else if (kind == B3_COND_BP_BATTLE)
            r = b3_battle_phase_battle(count, cmp);
        else if (kind == B3_COND_CHOICE_NEEDED)
            r = g_b3_choice_ok ? b3_choice_needed() : 1;    /* without the layout: ask, as before */
    })
    return r;
}

/* ---- status 513: the chosen units join the battles of your "Superbia" vanguard ---- */
static int b3_name_part(uint8_t *card, int part)
{
    uint8_t rec[0xBA0];
    rec_init(rec, card);
    return recpair_hook(rec, 2, part) != 0;
}

static int b3_marked_for(uint8_t *unit, uint16_t player)
{
    int i, n = FC_STATUS_N(unit);
    uint8_t *e = FC_STATUS(unit);
    if (!e || n <= 0 || n > 0x400) return 0;
    for (i = 0; i < n; i++, e += STATUS_SIZE)
        if (e[0x38] && *(int32_t *)(e + 0x1C) == B3_K_ALSO_BATTLES && *(uint8_t **)e && FC_PLAYER(*(uint8_t **)e) == player)
            return 1;
    return 0;
}

static void bt11e3_attack_list(uint8_t *attacker, uint8_t *target, uint8_t *list)
{
    uint8_t *f, **d;
    uint16_t me, pos;
    int n, cap, i, added = 0;
    (void)target;
    if (!g_b3_battle_ok || !attacker || !list || !card_on_vc(attacker) || (FC_FLAGS(attacker) & FC_DOMINATED)) return;
    me = FC_PLAYER(attacker);
    if (me > 1 || !(b3_has_part(attacker, B3_PART_SUPERBIA) || approxfix_multibattle(attacker))) return;   /* v10.6.138: + Knuckle Buster (approxfix.c) */
    f = b3_fighter((uint16_t)(1 - me));
    n = *(int32_t *)(list + 0xC);
    cap = *(int32_t *)(list + 0x10);
    d = *(uint8_t ***)(list + 0x18);
    if (!f || !d || n < 0 || n > cap) return;
    for (pos = 2; pos <= 6; pos++) {
        uint8_t *u = (uint8_t *)b3_field_unit(f, pos, 0);
        int dup = 0;
        if (!u || !b3_marked_for(u, me)) continue;
        for (i = 0; i < n; i++) if (d[i] == u) dup = 1;
        if (dup || b3_cannot_attack(u, attacker)) continue;   /* v10.6.59: was inverted */
        if (n >= cap) { b3_log(B3_LOG_BATTLE, "status 513: attacked list full (%d), card %u not added", cap, FC_ID(u)); break; }
        if (n > 0 && card_on_vc(d[n - 1])) { d[n] = d[n - 1]; d[n - 1] = u; }   /* [rear-guards..., vanguard] */
        else d[n] = u;
        n++; added++;
        b3_log(B3_LOG_BATTLE, "status 513: card %u also battles card %u (RC %u)", FC_ID(attacker), FC_ID(u), pos);
    }
    if (added) *(int32_t *)(list + 0xC) = n;
}

/* ---- effect dispatcher branch (actions 31 and 500-509) ---- */
static void *bt11e3_effect(int16_t action, void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff,
                           uint8_t *targets, void *addl, int *handled)
{
    *handled = 0;
    if (action == B3_ACT_HEAL) {
        if (b3_heal_blocked()) {
            *handled = 1;
            b3_log(B3_LOG_HEAL, "heal skipped: your vanguard's abilities cannot heal this fight (status 512)");
        }
        return NULL;
    }
    if (action == B3_ACT_HEAL_LOCK || action == B3_ACT_ALSO_BATTLES) {
        *handled = 1;
        return status_apply(x, a, targets, addl);
    }
    if (action == B3_ACT_REMEMBER_PICKS) {
        *handled = 1;
        b3_remember_picks();
        return NULL;
    }
    if (action == B3_ACT_ATTACK_VC) {
        *handled = 1;
        return b3_attack_vanguard(x, a, b, c, row, eff, targets, addl);
    }
    return NULL;                                    /* 504-509: the game's dispatcher (unknown action) */
}

static int b3_call_to(uintptr_t site, uintptr_t target)
{
    uint8_t *p = RVA(site);
    return p[0] == 0xE8 && p + 5 + *(int32_t *)(p + 1) == RVA(target);
}

static void install_dzbt11_e3(void)
{
    static const uint8_t dmg_bytes[] = {0xba, 0x42, 0x01, 0x00, 0x00, 0x4c, 0x8d, 0x85, 0x18, 0x0b, 0x00, 0x00, 0x0f,
                                        0xb7, 0x8f, 0x94, 0x01, 0x00, 0x00};                      /* 0x1400cb43e */
    static const uint8_t subj_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x6c, 0x24, 0x10, 0x48, 0x89, 0x74,
                                         0x24, 0x18, 0x57};                                        /* 0x1402d7aa0 */
    static const uint8_t c322_bytes[] = {0x48, 0x8b, 0xcb, 0xe8};                                  /* 0x1402d56b5 */
    static const uint8_t zone_bytes[] = {0xba, 0x01, 0x00, 0x00, 0x00, 0x41, 0xb8, 0xff, 0xff, 0xff, 0xff, 0x48, 0x8d,
                                         0x4c, 0x24, 0x50};                                        /* 0x1402f5fe7 */
    static const uint8_t qcopy_bytes[] = {0x48, 0x8d, 0x8d, 0x00, 0x08, 0x00, 0x00, 0x48, 0x8d, 0x54, 0x24, 0x50, 0x41,
                                          0xb8, 0x60, 0x06, 0x00, 0x00};                           /* 0x1402f6003 */
    static const uint8_t reqadd_bytes[] = {0x48, 0x8d, 0x95, 0xb0, 0x05, 0x00, 0x00, 0x48, 0x8b, 0xcb};   /* 0x1402f602f */
    static const uint8_t req_bytes[] = {0x40, 0x57, 0x48, 0x83, 0xec, 0x20, 0x4c, 0x63, 0x81, 0x74, 0x26, 0x00, 0x00,
                                        0x48, 0x8b, 0xfa, 0x44, 0x3b, 0x81, 0x78, 0x26, 0x00, 0x00};  /* 0x14014f290 */
    static const uint8_t reqsz_bytes[] = {0x49, 0x69, 0xd8, 0xb0, 0x08, 0x00, 0x00, 0x89, 0x81, 0x74, 0x26, 0x00, 0x00};
    static const uint8_t reqarr_bytes[] = {0x48, 0x03, 0x99, 0x80, 0x26, 0x00, 0x00};               /* 0x14014f2c1 */
    static const uint8_t heal_bytes[] = {0x4c, 0x8b, 0x85, 0xb0, 0x11, 0x00, 0x00, 0x48, 0x8b, 0xcb};    /* 0x1402f54d7 */
    static const uint8_t choice_bytes[] = {0x48, 0x8d, 0x87, 0x80, 0x19, 0x00, 0x00, 0x48, 0x81, 0xc7, 0x74, 0x19, 0x00,
                                           0x00, 0x83, 0x3f, 0x00};                                /* 0x1402e37a0 */
    static const uint8_t slot_bytes[] = {0x48, 0x8b, 0x80, 0xb0, 0x0b, 0x00, 0x00};                  /* 0x14014cb71 */
    static const uint8_t slot2_bytes[] = {0x48, 0x8b, 0x2c, 0xc8, 0x44, 0x8b, 0x75, 0x0c};          /* 0x14014cb91 */
    static const uint8_t names_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18, 0x48, 0x89, 0x7c,
                                          0x24, 0x20, 0x55};                                       /* 0x1402e0620 */
    static const uint8_t count_bytes[] = {0x41, 0x0f, 0xbf, 0x51, 0x6e};                           /* 0x140311569: movsx edx,[r9+0x6e] */
    static const uint8_t count2_bytes[] = {0x41, 0x89, 0x5e, 0x08};                                /* 0x1403119b3: [r14+8] = count */
    static const uint8_t app_n_bytes[] = {0x45, 0x8b, 0xae, 0xb4, 0x01, 0x00, 0x00};               /* 0x14032ae4e */
    static const uint8_t app_r_bytes[] = {0x48, 0x69, 0xf0, 0xb8, 0x02, 0x00, 0x00, 0x49, 0x03, 0xb6, 0xc0, 0x01, 0x00,
                                          0x00};                                                   /* 0x14032ae82 */
    static const uint8_t app_c_bytes[] = {0x49, 0x8d, 0xbe, 0xa0, 0x01, 0x00, 0x00};               /* 0x14032aee2 */
    static const uint8_t k90_bytes[] = {0x83, 0x78, 0x1c, 0x02, 0x75, 0x06, 0x83, 0x78, 0x18, 0x03};  /* 0x1402eeea8 */
    static const uint8_t pown_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x57, 0x48, 0x83, 0xec, 0x20, 0x8b, 0x41, 0x5c};
    static const uint8_t pcur_bytes[] = {0x40, 0x57, 0x48, 0x83, 0xec, 0x20, 0x8b, 0x41, 0x5c};    /* 0x1401173e0 */
    static const uint8_t crit_bytes[] = {0x40, 0x53, 0x48, 0x83, 0xec, 0x20, 0x8b, 0x41, 0x5c};    /* 0x1401167d0 */
    static const uint8_t canatk_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x18, 0x57, 0x48, 0x83, 0xec, 0x20, 0x48, 0x8b, 0xfa,
                                           0x48, 0x8b, 0xd9};                                      /* 0x140118ca0 */
    static const uint8_t field_bytes[] = {0x45, 0x85, 0xc0, 0x78, 0x26, 0x48, 0x0f, 0xbf, 0xd2};   /* 0x140133ab0 */
    b3_subj_your_card = (SubjFn)RVA(0x1402d7aa0);
    b3_names_differ = (B3ListTestFn)RVA(0x1402e0620);
    b3_power_own = (B3StatFn)RVA(0x1401174b0);
    b3_power = (B3StatFn)RVA(0x1401173e0);
    b3_crit = (B3StatFn)RVA(0x1401167d0);
    b3_cannot_attack = (B3CanAttackFn)RVA(0x140118ca0);
    b3_field_unit = (FieldUnitFn)RVA(0x140133ab0);
    b3_has_part = b3_name_part;
    g_b3_dmg_ok = memcmp(RVA(0x1400cb43e), dmg_bytes, sizeof dmg_bytes) == 0 && b3_call_to(0x1400cb451, 0x140313080) &&
                  memcmp(RVA(0x1402d7aa0), subj_bytes, sizeof subj_bytes) == 0 &&
                  memcmp(RVA(0x1402d56b5), c322_bytes, sizeof c322_bytes) == 0 && b3_call_to(0x1402d56b8, 0x1402d7aa0) &&
                  b3_call_to(0x1402d7ae0, 0x1400b2510) && fire_orig != NULL;
    g_b3_attack_ok = memcmp(RVA(0x1402f5fe7), zone_bytes, sizeof zone_bytes) == 0 && b3_call_to(0x1402f5ff7, 0x14011ae80) &&
                     memcmp(RVA(0x1402f6003), qcopy_bytes, sizeof qcopy_bytes) == 0 &&
                     memcmp(RVA(0x1402f602f), reqadd_bytes, sizeof reqadd_bytes) == 0 && b3_call_to(0x1402f6039, 0x14014f290) &&
                     memcmp(RVA(0x14014f290), req_bytes, sizeof req_bytes) == 0 &&
                     memcmp(RVA(0x14014f2b2), reqsz_bytes, sizeof reqsz_bytes) == 0 &&
                     memcmp(RVA(0x14014f2c1), reqarr_bytes, sizeof reqarr_bytes) == 0;
    g_b3_heal_ok = memcmp(RVA(0x1402f54d7), heal_bytes, sizeof heal_bytes) == 0 && b3_call_to(0x1402f54e1, 0x1402fbfb0) &&
                   g_world_layout_ok;
    g_b3_choice_ok = memcmp(RVA(0x1402e37a0), choice_bytes, sizeof choice_bytes) == 0 &&
                     memcmp(RVA(0x14014cb71), slot_bytes, sizeof slot_bytes) == 0 &&
                     memcmp(RVA(0x14014cb91), slot2_bytes, sizeof slot2_bytes) == 0 &&
                     memcmp(RVA(0x1402e0620), names_bytes, sizeof names_bytes) == 0 &&
                     memcmp(RVA(0x140311569), count_bytes, sizeof count_bytes) == 0 &&
                     memcmp(RVA(0x1403119b3), count2_bytes, sizeof count2_bytes) == 0;
    g_b3_crit_ok = memcmp(RVA(0x14032ae4e), app_n_bytes, sizeof app_n_bytes) == 0 &&
                   memcmp(RVA(0x14032ae82), app_r_bytes, sizeof app_r_bytes) == 0 &&
                   memcmp(RVA(0x14032aee2), app_c_bytes, sizeof app_c_bytes) == 0 &&
                   memcmp(RVA(0x1402eeea8), k90_bytes, sizeof k90_bytes) == 0 && append_exec_orig != NULL;
    g_b3_stat_ok = g_b3_choice_ok && memcmp(RVA(0x1401174b0), pown_bytes, sizeof pown_bytes) == 0 &&
                   memcmp(RVA(0x1401173e0), pcur_bytes, sizeof pcur_bytes) == 0 &&
                   memcmp(RVA(0x1401167d0), crit_bytes, sizeof crit_bytes) == 0;
    {   /* v10.6.41: boost status = kind 3, +0 booster, +0x44 its version, valued live (number 161 keeps the boost) */
        static const uint8_t bkind_bytes[] = {0xc7, 0x44, 0x24, 0x30, 0x03, 0x00, 0x00, 0x00};     /* 0x1400e5889 */
        static const uint8_t bver_bytes[] = {0x8b, 0x45, 0x60, 0x89, 0x46, 0x44};                  /* 0x14011205a */
        static const uint8_t bval_bytes[] = {0x8b, 0x49, 0x1c, 0x83, 0xe9, 0x03, 0x74, 0x3a};      /* 0x140112155 */
        g_b3_boost_ok = g_b3_stat_ok && memcmp(RVA(0x1400e5889), bkind_bytes, sizeof bkind_bytes) == 0 &&
                        b3_call_to(0x1400e58ae, 0x140111ff0) &&
                        memcmp(RVA(0x14011205a), bver_bytes, sizeof bver_bytes) == 0 &&
                        memcmp(RVA(0x140112155), bval_bytes, sizeof bval_bytes) == 0;
        if (g_b3_stat_ok && !g_b3_boost_ok)
            elog("DZ-BT11 E3: unexpected boost status code, number 161 leaves the boost out (as before v10.6.41)");
    }
    g_b3_battle_ok = memcmp(RVA(0x140118ca0), canatk_bytes, sizeof canatk_bytes) == 0 &&
                     memcmp(RVA(0x140133ab0), field_bytes, sizeof field_bytes) == 0 && atkfill_orig != NULL;
    {   /* v10.6.33: attack request end check 0x14014fb00 (action 500 = one attack) + battle number (condition 1125) */
        static const uint8_t end_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x18, 0x48, 0x89, 0x4c, 0x24, 0x08, 0x55, 0x56, 0x57,
                                            0x41, 0x54};                                           /* 0x14014fb00 */
        static const uint8_t att_bytes[] = {0x4c, 0x8d, 0x66, 0x08, 0x33, 0xdb, 0x44, 0x8b, 0xfb, 0x45, 0x8b, 0x2c, 0x24};
        static const uint8_t att2_bytes[] = {0x49, 0x8b, 0x4c, 0xc4, 0x08};                         /* 0x14014fb71 */
        static const uint8_t pop_bytes[] = {0x41, 0x8b, 0x85, 0x74, 0x26, 0x00, 0x00, 0x83, 0xe8, 0x01};   /* 0x14014fdc9 */
        static const uint8_t k11_bytes[] = {0x48, 0x8d, 0xba, 0x78, 0x0d, 0x00, 0x00, 0x8b, 0x95, 0x38, 0x68, 0x00, 0x00,
                                            0x8b, 0x0f};                                           /* 0x1402e3576 */
        static const uint8_t inc_bytes[] = {0x48, 0x81, 0xc2, 0x78, 0x0d, 0x00, 0x00, 0xff, 0x02};    /* 0x1400d103a */
        b3_flag_set = (B3FlagSetFn)RVA(0x1401198c0);
        g_b3_bpno_ok = memcmp(RVA(0x1402e3576), k11_bytes, sizeof k11_bytes) == 0 && b3_call_to(0x1402e3585, 0x1402c8220) &&
                       memcmp(RVA(0x1400d103a), inc_bytes, sizeof inc_bytes) == 0;
        if (memcmp(RVA(0x14014fb4f), att_bytes, sizeof att_bytes) == 0 &&
            memcmp(RVA(0x14014fb71), att2_bytes, sizeof att2_bytes) == 0 && b3_call_to(0x14014fb76, 0x140117900) &&
            memcmp(RVA(0x14014fdc9), pop_bytes, sizeof pop_bytes) == 0 && b3_call_to(0x14014fdc0, 0x1401198c0) &&
            b3_call_to(0x1400d524d, 0x14014fb00))
            b3_req_end_orig = (B3ReqEndFn)hook("attack request end (DZ-BT11 E3)", RVA(0x14014fb00), end_bytes,
                                               sizeof end_bytes, (void *)b3_req_end_hook);
        g_b3_req_ok = b3_req_end_orig != NULL;
        if (!g_b3_req_ok) elog("DZ-BT11 E3: unexpected attack request end code, action 500 may attack again after a stand; "
                               "condition 1125 = kind 11 in the battle phase");
        if (!g_b3_bpno_ok) elog("DZ-BT11 E3: unexpected battle number code, condition 1125 off (false)");
    }
    if (!g_b3_dmg_ok) elog("DZ-BT11 E3: unexpected damage check / 322 code, event 560 off");
    if (!g_b3_attack_ok) elog("DZ-BT11 E3: unexpected action 291 / attack request code, action 500 = the game's 291");
    if (!g_b3_heal_ok) elog("DZ-BT11 E3: unexpected heal / player card code, status 512 and conditions 1120/1121 off");
    if (!g_b3_choice_ok) elog("DZ-BT11 E3: unexpected choice / chosen-card code, action 502, condition 1124, numbers 149/160/161 off");
    if (!g_b3_crit_ok) elog("DZ-BT11 E3: unexpected status append code, history 240 and conditions 1122/1123 off");
    if (!g_b3_stat_ok) elog("DZ-BT11 E3: unexpected power / critical getters, numbers 149/161 off");
    if (!g_b3_battle_ok) elog("DZ-BT11 E3: unexpected attack code (or E2's fill hook missing), status 513 battles off");
}

/* ---- self test ------------------------------------------------------------------------------------------------ */
static int t_b3_fires, t_b3_fire_ev[4];
static uint16_t t_b3_fire_player;
static uint8_t *t_b3_fire_card;
static uint64_t t_b3_fire(uint16_t player, uint16_t ev, uint8_t *card)
{
    if (t_b3_fires < 4) t_b3_fire_ev[t_b3_fires] = ev;
    t_b3_fires++; t_b3_fire_player = player; t_b3_fire_card = card;
    return 5;
}
static int t_b3_subj_calls;
static uint8_t t_b3_subj(uint8_t *self, uint8_t *trig, uint8_t *extra, void *list)
{
    (void)self; (void)trig; (void)list; t_b3_subj_calls++; return (uint8_t)(extra != NULL);
}
static int t_b3_eff_calls, t_b3_eff_action, t_b3_eff_append;
static uint8_t *t_b3_hist, *t_b3_req_attacker;
static void *t_b3_eff_orig(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *tg, void *ad)
{
    (void)x; (void)a; (void)b; (void)c; (void)row; (void)tg; (void)ad;
    t_b3_eff_calls++; t_b3_eff_action = *(int16_t *)(eff + 0x68);
    if (t_b3_eff_append && t_b3_eff_action == B3_ACT_DOMINATE_ATTACK) {   /* the game's case 291: one request */
        int k = (*(int32_t *)(t_b3_hist + 0x2674))++;
        uint8_t *req = *(uint8_t **)(t_b3_hist + 0x2680) + (size_t)k * B3_REQ_SIZE, *q = req + B3_REQ_QUERY;
        memset(q, 0, 0x660);
        *(int32_t *)(q + 4) = 1; *(int32_t *)(q + 8) = 1; *(int32_t *)(q + 0xC) = -1;
        *(int32_t *)(req + B3_REQ_COUNT) = t_b3_req_attacker ? 1 : 0;
        *(uint8_t **)(req + B3_REQ_ATTACKERS) = t_b3_req_attacker;
    }
    return (void *)1;
}
/* the game's 0x14014fb00, as disassembled: drop the first request only if none of its attackers can attack
   (here: flag bit 0); then clear 0x1000 on its attackers, move the rest down, count - 1 */
static int t_b3_end_calls;
static void t_b3_req_end(uint8_t *h)
{
    uint8_t *arr = *(uint8_t **)(h + 0x2680);
    int i, n, cnt = *(int32_t *)(h + 0x2674);
    t_b3_end_calls++;
    *(uint8_t *)(h + 0x2690) = 0;
    if (cnt <= 0 || !arr) return;
    n = *(int32_t *)(arr + B3_REQ_COUNT);
    for (i = 0; i < n; i++)
        if (FC_FLAGS(*(uint8_t **)(arr + B3_REQ_ATTACKERS + i * 8)) & 1) return;   /* someone can attack: kept */
    for (i = 0; i < n; i++) FC_FLAGS(*(uint8_t **)(arr + B3_REQ_ATTACKERS + i * 8)) &= ~(uint32_t)FC_DOMINATED;
    if (cnt > 1) memmove(arr, arr + B3_REQ_SIZE, (size_t)(cnt - 1) * B3_REQ_SIZE);
    *(int32_t *)(h + 0x2674) = cnt - 1;
}
static void t_b3_flag_set(void *card, uint32_t flags, uint8_t on)
{
    if (on) FC_FLAGS(card) |= flags; else FC_FLAGS(card) &= ~flags;
}
static void *t_b3_status_apply(void *x, uint16_t a, void *tg, void *rec) { (void)x; (void)a; (void)tg; (void)rec; return (void *)2; }
static uint8_t *t_b3_fighters[2], *t_b3_rc[2][8];
static void *t_b3_fighter_of(void *slot)
{
    ptrdiff_t i = ((uint8_t *)slot - g_test_game) / 0x38 - 0x1C;
    return (i == 0 || i == 1) ? t_b3_fighters[i] : NULL;
}
static void *t_b3_field(void *fighter, uint16_t pos, int32_t index)
{
    int side = fighter == t_b3_fighters[1];
    return index == 0 && pos < 8 ? t_b3_rc[side][pos] : NULL;
}
static int t_b3_part_ok = 1, t_b3_cannot = 0;
static int t_b3_part(uint8_t *card, int part) { (void)card; return t_b3_part_ok && part == B3_PART_SUPERBIA; }
static uint8_t t_b3_cannot_attack(void *unit, void *attacker) { (void)unit; (void)attacker; return (uint8_t)t_b3_cannot; }
static int t_b3_fill_n;
static void t_b3_fill(void *result, uint8_t *attacker, uint8_t *target, uint8_t *list)
{
    (void)result; (void)attacker; (void)target; t_b3_fill_n = *(int32_t *)(list + 0xC);
}
static int t_b3_hw_calls;
static uint16_t t_b3_hw_type, t_b3_hw_player;
static void t_b3_hist_write(void *u, uint16_t p, uint16_t t, uint8_t *c, uint32_t f)
{
    (void)u; (void)c; (void)f; t_b3_hw_calls++; t_b3_hw_type = t; t_b3_hw_player = p;
}
static void *t_b3_rec_init(uint8_t *dst, void *live) { memset(dst, 0, 0x10); LIVE(dst) = live; return dst; }
static uint64_t t_b3_append_orig(uint8_t *act) { (void)act; return 9; }
static int t_b3_pch_result, t_b3_pch_type;
static uint8_t t_b3_per_card(void *ctx, void *a2, uint8_t *sel, uint8_t *q, void *a5, void *a6)
{
    (void)ctx; (void)a2; (void)sel; (void)a5; (void)a6; t_b3_pch_type = *(uint16_t *)(q + 2); return (uint8_t)t_b3_pch_result;
}
static int t_b3_differ = 1;
static uint8_t t_b3_names_differ(void *list) { return (uint8_t)(t_b3_differ && *(int32_t *)((uint8_t *)list + 0xC) > 0); }
static int32_t t_b3_pow_own(void *c) { return *(int32_t *)((uint8_t *)c + 0x90); }
static int32_t t_b3_pow(void *c) { return *(int32_t *)((uint8_t *)c + 0x94); }
static int32_t t_b3_crit(void *c) { return *(int32_t *)((uint8_t *)c + 0x98); }

static void self_test_dzbt11_e3(void)
{
    static uint8_t g[0x4000], rec[REC_SIZE], vc0[0x100], rg0[0x100], vc1[0x100], rg1[0x100], rg1b[0x100], tok[0x100],
        f0[0x9A40], f1[0x9A40], pc0[0x100], st[4 * STATUS_SIZE], st1[2 * STATUS_SIZE], st2[2 * STATUS_SIZE], eff[0x90],
        trig[0x40], reqs[3 * B3_REQ_SIZE], list[0x20], result[0x40], act[0x200], recs[2 * STATUS_SIZE], sel[0x30],
        slot0[0x20], slotrecs[6 * REC_SIZE], units[6][0x100], bst[2 * STATUS_SIZE];
    static uint8_t *slots[3], *data[8];
    static int32_t picks[4];
    FireRetFn fo0 = fire_orig; SubjFn sj0 = b3_subj_your_card; EffFn e0 = eff_orig; StatusApplyFn sa0 = status_apply;
    FighterFn fg0 = fighter_of; FieldUnitFn fu0 = b3_field_unit; B3NameFn hp0 = b3_has_part; B3CanAttackFn ca0 = b3_cannot_attack;
    AtkFillFn af0 = atkfill_orig; HistWriteFn hw0 = hist_write; RecInitFn ri0 = rec_init; ActFn ap0 = append_exec_orig;
    PerCardFn pc0f = per_card_history; B3ListTestFn nd0 = b3_names_differ; B3StatFn po0 = b3_power_own, pw0 = b3_power,
        cr0 = b3_crit;
    int ok_layout = g_world_layout_ok, i, handled;
    uint8_t *h = g + 0x6B0;

    CHECK(g_b3_dmg_ok && g_b3_attack_ok && g_b3_heal_ok && g_b3_choice_ok && g_b3_crit_ok && g_b3_stat_ok && g_b3_battle_ok,
          "DZ-BT11 E3: every game layout it reads matches (damage check, 291 request, heal, choice list, slots, status append, getters, attack fill)");
    memset(g, 0, sizeof g);
    g_test_game = g;
    fire_orig = t_b3_fire; b3_subj_your_card = t_b3_subj; eff_orig = t_b3_eff_orig; status_apply = t_b3_status_apply;
    fighter_of = t_b3_fighter_of; b3_field_unit = t_b3_field; b3_has_part = t_b3_part; b3_cannot_attack = t_b3_cannot_attack;
    atkfill_orig = t_b3_fill; hist_write = t_b3_hist_write; rec_init = t_b3_rec_init; append_exec_orig = t_b3_append_orig;
    per_card_history = t_b3_per_card; b3_names_differ = t_b3_names_differ; b3_power_own = t_b3_pow_own;
    b3_power = t_b3_pow; b3_crit = t_b3_crit; g_world_layout_ok = 1;
    t_b3_fighters[0] = f0; t_b3_fighters[1] = f1;
    memset(f0, 0, sizeof f0); memset(f1, 0, sizeof f1); memset(pc0, 0, sizeof pc0);
    PLAYER_CARD(f0) = pc0; PLAYER_CARD(f1) = NULL;

    /* event 560 after the game's 322, same card; other events untouched */
    memset(rec, 0, sizeof rec);
    t_b3_fires = 0;
    CHECK(fire_hook(1, B3_EV_GAME_DAMAGE, rec) == 5 && t_b3_fires == 2 && t_b3_fire_ev[0] == 322 && t_b3_fire_ev[1] == 560 &&
          t_b3_fire_player == 1 && t_b3_fire_card == rec, "event 560 fired after 322 (damage check) to the same player, same card");
    t_b3_fires = 0; fire_hook(1, 321, rec);
    CHECK(t_b3_fires == 1 && t_b3_fire_ev[0] == 321, "other events: no 560");
    g_b3_dmg_ok = 0; t_b3_fires = 0; fire_hook(0, B3_EV_GAME_DAMAGE, rec);
    CHECK(t_b3_fires == 1, "layout check failed: 322 only");
    g_b3_dmg_ok = 1;
    memset(trig, 0, sizeof trig); t_b3_subj_calls = 0;
    CHECK(disp_hook(rec, trig, 560, rec, NULL) == 1 && t_b3_subj_calls == 1,
          "560 through the dispatcher hook = the 322 case's subject handler (trigger filters on the checked card, your card)");
    CHECK(disp_hook(rec, trig, 561, rec, NULL) == 0 && disp_hook(rec, trig, 569, rec, NULL) == 0 && t_b3_subj_calls == 1,
          "events 561-569 (reserved) never match");
    g_b3_dmg_ok = 0;
    CHECK(disp_hook(rec, trig, 560, rec, NULL) == 0, "560 off when the layout check failed");
    g_b3_dmg_ok = 1;

    /* status 512: heal by your vanguard's abilities skipped; conditions 1120 / 1121 */
    memset(eff, 0, sizeof eff); memset(vc0, 0, sizeof vc0); memset(rg0, 0, sizeof rg0); memset(st, 0, sizeof st);
    FC_PLAYER(vc0) = 0; CARD_ZONE(vc0) = 1; FC_PLAYER(rg0) = 0; CARD_ZONE(rg0) = 3;
    *(int16_t *)(eff + 0x68) = B3_ACT_HEAL_LOCK;
    CHECK(status_of_effect(eff) == B3_K_HEAL_LOCK && eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)2,
          "action 503 -> status 512 through the generic status case");
    *(int32_t *)(st + 0x1C) = B3_K_HEAL_LOCK; st[0x38] = 1;
    FC_STATUS_N(pc0) = 1; FC_STATUS(pc0) = st;
    LIVE(EFFECT_SRC(g)) = vc0; POS(EFFECT_SRC(g)) = 1;
    *(int16_t *)(eff + 0x68) = B3_ACT_HEAL; t_b3_eff_calls = 0;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == NULL && t_b3_eff_calls == 0,
          "heal (action 31) by your vanguard's ability with status 512 on your player card: nothing queued");
    LIVE(EFFECT_SRC(g)) = rg0; POS(EFFECT_SRC(g)) = 3;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)1 && t_b3_eff_calls == 1,
          "heal by a rear-guard's ability: the game's heal");
    LIVE(EFFECT_SRC(g)) = vc0; POS(EFFECT_SRC(g)) = 1; FC_PLAYER(vc0) = 1;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)1 && t_b3_eff_calls == 2,
          "heal by the OTHER player's vanguard (no lock there): the game's heal");
    FC_PLAYER(vc0) = 0; st[0x38] = 0;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)1 && t_b3_eff_calls == 3,
          "inactive status 512: the game's heal");
    st[0x38] = 1;
    memset(rec, 0, sizeof rec); OWNER(rec) = 0; LIVE(rec) = vc0;
    CHECK(cond_hook(rec, NULL, NULL, NULL, 1120, NULL, NULL, 0, 0) == 1 && cond_hook(rec, NULL, NULL, NULL, 1121, NULL, NULL, 0, 0) == 0,
          "1120 / 1121: you cannot heal by your vanguard's abilities");
    OWNER(rec) = 1;
    CHECK(cond_hook(rec, NULL, NULL, NULL, 1120, NULL, NULL, 0, 0) == 0 && cond_hook(rec, NULL, NULL, NULL, 1121, NULL, NULL, 0, 0) == 1,
          "1120 / 1121: the other player (no player card / no status) can heal");
    OWNER(rec) = 0;
    CHECK(cond_hook(rec, NULL, NULL, NULL, 1127, NULL, NULL, 0, 0) == 0 && cond_hook(rec, NULL, NULL, NULL, 1129, NULL, NULL, 0, 0) == 0,
          "conditions 1127-1129 (reserved) are false");
    g_b3_heal_ok = 0;
    CHECK(cond_hook(rec, NULL, NULL, NULL, 1120, NULL, NULL, 0, 0) == 0 && cond_hook(rec, NULL, NULL, NULL, 1121, NULL, NULL, 0, 0) == 0 &&
          eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)1, "heal lock off when the layout check failed");
    g_b3_heal_ok = 1;

    /* action 500: the game's 291 with the request's target query on the opponent's VC */
    memset(reqs, 0, sizeof reqs);
    *(uint8_t **)(h + 0x2680) = reqs; *(int32_t *)(h + 0x2674) = 0; *(int32_t *)(h + 0x2678) = 3;
    t_b3_hist = h; t_b3_eff_append = 1; t_b3_eff_calls = 0;
    *(int16_t *)(eff + 0x68) = B3_ACT_ATTACK_VC;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)1 && t_b3_eff_calls == 1 &&
          t_b3_eff_action == B3_ACT_DOMINATE_ATTACK && *(int16_t *)(eff + 0x68) == B3_ACT_ATTACK_VC,
          "action 500 runs the game's case 291 (the effect's action word restored)");
    CHECK(*(int32_t *)(h + 0x2674) == 1 && *(int32_t *)(reqs + B3_REQ_QUERY + 4) == 1 && *(int32_t *)(reqs + B3_REQ_QUERY + 8) == 2 &&
          *(int32_t *)(reqs + B3_REQ_QUERY + 0xC) == -1, "action 500: the attack request targets zone 2 (the vanguard) instead of 1");
    *(int16_t *)(eff + 0x68) = B3_ACT_DOMINATE_ATTACK;
    eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL);
    CHECK(*(int32_t *)(h + 0x2674) == 2 && *(int32_t *)(reqs + B3_REQ_SIZE + B3_REQ_QUERY + 8) == 1 &&
          *(int32_t *)(reqs + B3_REQ_QUERY + 8) == 2, "action 291 itself unchanged (all units), the earlier request untouched");
    t_b3_eff_append = 0; *(int16_t *)(eff + 0x68) = B3_ACT_ATTACK_VC;
    eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL);
    CHECK(*(int32_t *)(h + 0x2674) == 2 && *(int32_t *)(reqs + B3_REQ_SIZE + B3_REQ_QUERY + 8) == 1,
          "action 500 with no request appended: nothing patched");
    *(int16_t *)(eff + 0x68) = 504; t_b3_eff_calls = 0;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)1 && t_b3_eff_calls == 1 && status_of_effect(eff) == -1,
          "action 504 (reserved): the game's dispatcher, no status");

    /* v10.6.33: an action 500 request ends after its one attack (Fern EX01); condition 1125 (Stark EX06) */
    {
        static uint8_t fern[0x100], other[0x100];
        B3ReqEndFn re0 = b3_req_end_orig;
        B3FlagSetFn fs0 = b3_flag_set;
        int ok_req = g_b3_req_ok, ok_bp = g_b3_bpno_ok;
        CHECK(ok_req && ok_bp && RVA(0x14014fb00)[0] == 0xFF,
              "v10.6.33: attack request end 0x14014fb00 hooked (caller 0x1400d524d, attacker list, pop code) and the battle number code (kind 11, close step) matches");
        b3_req_end_orig = t_b3_req_end; b3_flag_set = t_b3_flag_set; g_b3_req_ok = 1; g_b3_bpno_ok = 1;
        memset(fern, 0, sizeof fern); memset(other, 0, sizeof other); memset(reqs, 0, sizeof reqs);
        memset(g_b3_own_req, 0, sizeof g_b3_own_req); memset(&g_b3_bp, 0, sizeof g_b3_bp);
        FC_VERSION(fern) = 7; FC_FLAGS(fern) = 1; FC_FLAGS(other) = 1; TURN_NO(g) = 6; PHASE(g) = 4;
        *(uint8_t **)(h + 0x2680) = reqs; *(int32_t *)(h + 0x2674) = 0; *(int32_t *)(h + B3_BATTLE_NO) = 1;
        t_b3_eff_append = 1; t_b3_req_attacker = fern; *(int16_t *)(eff + 0x68) = B3_ACT_ATTACK_VC;
        eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL);
        CHECK(*(int32_t *)(h + 0x2674) == 1 && b3_own_slot(fern) >= 0, "action 500 remembers its request's attacker");
        *(int32_t *)(h + B3_BATTLE_NO) = 2;             /* her battle closed; her helper stood her again */
        t_b3_end_calls = 0;
        b3_req_end_hook(h);
        CHECK(t_b3_end_calls == 1 && *(int32_t *)(h + 0x2674) == 0 && b3_own_slot(fern) < 0,
              "action 500's request ends after one attack although the attacker stands again (no second attack)");
        CHECK(g_b3_bp.set && g_b3_bp.turn == 6 && g_b3_bp.before == 1, "main phase: one battle noted before the battle phase");
        t_b3_req_attacker = other; *(int16_t *)(eff + 0x68) = B3_ACT_DOMINATE_ATTACK;
        eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL);
        b3_req_end_hook(h);
        CHECK(*(int32_t *)(h + 0x2674) == 1, "the game's 291 request is kept while its attacker can attack (unchanged)");
        FC_FLAGS(other) = FC_DOMINATED;
        b3_req_end_hook(h);
        CHECK(*(int32_t *)(h + 0x2674) == 0 && FC_FLAGS(other) == 0, "... and dropped by the game's code once it cannot");
        FC_FLAGS(other) = 1;
        eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL);                 /* 291 (other) first */
        t_b3_req_attacker = fern; *(int16_t *)(eff + 0x68) = B3_ACT_ATTACK_VC;
        eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL);                 /* then Fern's */
        b3_req_end_hook(h);
        CHECK(*(int32_t *)(h + 0x2674) == 2, "a 291 request first: nothing dropped, Fern's request waits");
        FC_FLAGS(other) = 0; b3_req_end_hook(h);
        CHECK(*(int32_t *)(h + 0x2674) == 1 && *(uint8_t **)(reqs + B3_REQ_ATTACKERS) == fern, "the 291 request dropped, Fern's first now");
        b3_req_end_hook(h);
        CHECK(*(int32_t *)(h + 0x2674) == 0, "... and it ends after her attack");
        eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL);
        FC_VERSION(fern) = 8; b3_req_end_hook(h);
        CHECK(*(int32_t *)(h + 0x2674) == 1, "the attacker is another instance now (it moved): the game's rule");
        FC_VERSION(fern) = 7; TURN_NO(g) = 7; b3_req_end_hook(h);
        CHECK(*(int32_t *)(h + 0x2674) == 1, "a request noted last turn: the game's rule");
        TURN_NO(g) = 6; g_b3_req_ok = 0; b3_req_end_hook(h);
        CHECK(*(int32_t *)(h + 0x2674) == 1, "request end off when the layout check failed: the game's rule");
        g_b3_req_ok = 1; b3_req_end_hook(h);
        CHECK(*(int32_t *)(h + 0x2674) == 0, "request end on again: dropped");

        memset(rec, 0, sizeof rec); OWNER(rec) = 0; LIVE(rec) = vc0;
        memset(&g_b3_bp, 0, sizeof g_b3_bp);
        PHASE(g) = 4; *(int32_t *)(h + B3_BATTLE_NO) = 2; b3_req_end_hook(h);   /* a main-phase attack was battle 1 */
        PHASE(g) = 5;
        CHECK(cond_hook(rec, NULL, NULL, NULL, 1125, NULL, NULL, 1, 5) == 1,
              "1125: battle 2 of the turn after one main-phase battle = the first battle of this battle phase");
        *(int32_t *)(h + B3_BATTLE_NO) = 3;
        CHECK(cond_hook(rec, NULL, NULL, NULL, 1125, NULL, NULL, 1, 5) == 0 && cond_hook(rec, NULL, NULL, NULL, 1125, NULL, NULL, 2, 5) == 1 &&
              cond_hook(rec, NULL, NULL, NULL, 1125, NULL, NULL, 2, 1) == 1 && cond_hook(rec, NULL, NULL, NULL, 1125, NULL, NULL, 3, 4) == 1,
              "1125: the next battle is the second (count / count_compare as kind 11)");
        TURN_NO(g) = 7; *(int32_t *)(h + B3_BATTLE_NO) = 1;
        CHECK(cond_hook(rec, NULL, NULL, NULL, 1125, NULL, NULL, 1, 5) == 1, "1125: no battle before the battle phase: battle 1 = first (= kind 11)");
        *(int32_t *)(h + B3_BATTLE_NO) = 2;
        CHECK(cond_hook(rec, NULL, NULL, NULL, 1125, NULL, NULL, 1, 5) == 0, "1125: last turn's note is not used");
        /* v10.6.39: the last fight's note (a main-phase battle on ITS turn 7) is gone when a new fight is set up */
        g_b3_bp.set = 1; g_b3_bp.turn = 7; g_b3_bp.before = 1; *(int32_t *)(h + B3_BATTLE_NO) = 1;
        CHECK(cond_hook(rec, NULL, NULL, NULL, 1125, NULL, NULL, 1, 5) == 0,
              "1125: a turn-7 note left from the last fight hides turn 7's first battle (the tester's Stark EX06 replay)");
        b3_fight_reset();
        CHECK(!g_b3_bp.set && cond_hook(rec, NULL, NULL, NULL, 1125, NULL, NULL, 1, 5) == 1,
              "v10.6.39: fight setup clears the note: turn 7's first battle of the battle phase is the first again");
        *(int32_t *)(h + B3_BATTLE_NO) = 2;
        PHASE(g) = 4; *(int32_t *)(h + B3_BATTLE_NO) = 1;
        CHECK(cond_hook(rec, NULL, NULL, NULL, 1125, NULL, NULL, 1, 5) == 0, "1125: false outside the battle phase");
        PHASE(g) = 5; g_b3_bpno_ok = 0;
        CHECK(cond_hook(rec, NULL, NULL, NULL, 1125, NULL, NULL, 1, 5) == 0, "1125 off (false) when the layout check failed");
        g_b3_bpno_ok = 1; memset(&g_b3_bp, 0, sizeof g_b3_bp); *(int32_t *)(h + B3_BATTLE_NO) = 3;
        b3_req_end_hook(h);
        CHECK(!g_b3_bp.set, "an attack request in the battle phase is not a battle before it");

        b3_req_end_orig = re0; b3_flag_set = fs0; g_b3_req_ok = ok_req; g_b3_bpno_ok = ok_bp;
        t_b3_eff_append = 0; t_b3_req_attacker = NULL;
        memset(g_b3_own_req, 0, sizeof g_b3_own_req); memset(&g_b3_bp, 0, sizeof g_b3_bp);
        PHASE(g) = 0; TURN_NO(g) = 0; *(int32_t *)(h + 0x2674) = 0; *(int32_t *)(h + B3_BATTLE_NO) = 0;
    }

    /* action 501 / status 513: the chosen opponent rear-guards join the battles of a "Superbia" vanguard */
    *(int16_t *)(eff + 0x68) = B3_ACT_ALSO_BATTLES;
    CHECK(status_of_effect(eff) == B3_K_ALSO_BATTLES && eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)2,
          "action 501 -> status 513 through the generic status case");
    memset(vc1, 0, sizeof vc1); memset(rg1, 0, sizeof rg1); memset(rg1b, 0, sizeof rg1b); memset(tok, 0, sizeof tok);
    memset(st1, 0, sizeof st1); memset(st2, 0, sizeof st2); memset(t_b3_rc, 0, sizeof t_b3_rc);
    FC_PLAYER(vc0) = 0; CARD_ZONE(vc0) = 1;
    FC_PLAYER(vc1) = 1; CARD_ZONE(vc1) = 1; FC_PLAYER(rg1) = 1; CARD_ZONE(rg1) = 2; FC_PLAYER(rg1b) = 1; CARD_ZONE(rg1b) = 4;
    FC_PLAYER(tok) = 0; CARD_ZONE(tok) = 0x11;
    *(void **)st1 = tok; *(int32_t *)(st1 + 0x1C) = B3_K_ALSO_BATTLES; st1[0x38] = 1;
    FC_STATUS_N(rg1) = 1; FC_STATUS(rg1) = st1;
    *(void **)st2 = vc1; *(int32_t *)(st2 + 0x1C) = B3_K_ALSO_BATTLES; st2[0x38] = 1;   /* granted by the opponent's own card */
    FC_STATUS_N(rg1b) = 1; FC_STATUS(rg1b) = st2;
    t_b3_rc[1][2] = rg1; t_b3_rc[1][4] = rg1b;
#define T_B3_LIST(n, cap, a0, a1) do { memset(list, 0, sizeof list); memset(data, 0, sizeof data); data[0] = (a0); data[1] = (a1); \
        *(int32_t *)(list + 0xC) = (n); *(int32_t *)(list + 0x10) = (cap); *(uint8_t ***)(list + 0x18) = data; } while (0)
    T_B3_LIST(1, 4, vc1, NULL);
    atkfill_hook(result, vc0, vc1, list);
    CHECK(*(int32_t *)(list + 0xC) == 2 && data[0] == rg1 && data[1] == vc1 && t_b3_fill_n == 2,
          "status 513: the Superbia vanguard's attack on the vanguard also battles the chosen unit ([RC, VC]), before the game's fill");
    T_B3_LIST(1, 4, rg1b, NULL);
    atkfill_hook(result, vc0, rg1b, list);
    CHECK(*(int32_t *)(list + 0xC) == 2 && data[0] == rg1b && data[1] == rg1, "status 513: an attack on a rear-guard adds it after the target");
    T_B3_LIST(1, 4, rg1, NULL);
    atkfill_hook(result, vc0, rg1, list);
    CHECK(*(int32_t *)(list + 0xC) == 1 && data[0] == rg1, "status 513: the chosen unit is the target already: not twice");
    T_B3_LIST(1, 1, vc1, NULL);
    atkfill_hook(result, vc0, vc1, list);
    CHECK(*(int32_t *)(list + 0xC) == 1, "status 513: no list capacity -> unchanged");
    t_b3_part_ok = 0; T_B3_LIST(1, 4, vc1, NULL);
    atkfill_hook(result, vc0, vc1, list);
    CHECK(*(int32_t *)(list + 0xC) == 1, "status 513: a vanguard without \"Superbia\" -> unchanged");
    t_b3_part_ok = 1; CARD_ZONE(vc0) = 3; T_B3_LIST(1, 4, vc1, NULL);
    atkfill_hook(result, vc0, vc1, list);
    CHECK(*(int32_t *)(list + 0xC) == 1, "status 513: a rear-guard attacker -> unchanged");
    CARD_ZONE(vc0) = 1; FC_FLAGS(vc0) = FC_DOMINATED; T_B3_LIST(1, 4, vc1, NULL);
    atkfill_hook(result, vc0, vc1, list);
    CHECK(*(int32_t *)(list + 0xC) == 1, "status 513: a dominated vanguard -> unchanged");
    FC_FLAGS(vc0) = 0; t_b3_cannot = 1; T_B3_LIST(1, 4, vc1, NULL);
    atkfill_hook(result, vc0, vc1, list);
    CHECK(*(int32_t *)(list + 0xC) == 1, "status 513: a unit that cannot be attacked by it (0x140118ca0 = 1) -> not added");
    t_b3_cannot = 0; st1[0x38] = 0; T_B3_LIST(1, 4, vc1, NULL);
    atkfill_hook(result, vc0, vc1, list);
    CHECK(*(int32_t *)(list + 0xC) == 1, "status 513: inactive (end of turn) -> not added");
    st1[0x38] = 1; g_b3_battle_ok = 0; T_B3_LIST(1, 4, vc1, NULL);
    atkfill_hook(result, vc0, vc1, list);
    CHECK(*(int32_t *)(list + 0xC) == 1, "status 513 off when the layout check failed");
    g_b3_battle_ok = 1;
#undef T_B3_LIST

    /* history 240 and conditions 1122 / 1123 */
    memset(act, 0, sizeof act); memset(recs, 0, sizeof recs); memset(units[0], 0, sizeof units[0]);
    FC_PLAYER(units[0]) = 1;
    *(void **)(act + 0x1A0) = units[0]; *(int32_t *)(act + 0x1B4) = 2; *(uint8_t **)(act + 0x1C0) = recs;
    *(int32_t *)(recs + 0x1C) = 1; *(int32_t *)(recs + 0x18) = 5; *(int32_t *)(recs + 0x20) = 5000;
    *(int32_t *)(recs + STATUS_SIZE + 0x1C) = 2; *(int32_t *)(recs + STATUS_SIZE + 0x18) = 5; *(int32_t *)(recs + STATUS_SIZE + 0x20) = 1;
    t_b3_hw_calls = 0;
    CHECK(append_exec_hook(act) == 9 && t_b3_hw_calls == 1 && t_b3_hw_type == B3_HIST_CRIT_UP && t_b3_hw_player == 1,
          "history 240 written when an AUTO's critical +1 is appended (its unit's player)");
    *(int32_t *)(recs + STATUS_SIZE + 0x18) = B3_SRC_TRIGGER; t_b3_hw_calls = 0; append_exec_hook(act);
    CHECK(t_b3_hw_calls == 0, "history 240: not for a trigger effect (source type 3)");
    *(int32_t *)(recs + STATUS_SIZE + 0x18) = 4; *(int32_t *)(recs + STATUS_SIZE + 0x20) = -1; t_b3_hw_calls = 0; append_exec_hook(act);
    CHECK(t_b3_hw_calls == 0, "history 240: not for a critical decrease");
    *(int32_t *)(recs + STATUS_SIZE + 0x20) = 2; *(int32_t *)(recs + STATUS_SIZE + 0x1C) = 1; t_b3_hw_calls = 0; append_exec_hook(act);
    CHECK(t_b3_hw_calls == 0, "history 240: not for power");
    memset(rec, 0, sizeof rec); OWNER(rec) = 0; LIVE(rec) = units[1]; memset(units[1], 0, sizeof units[1]);
    memset(sel, 0, sizeof sel); memset(st, 0, sizeof st);
    t_b3_pch_result = 0; t_b3_pch_type = 0;
    CHECK(cond_hook(rec, NULL, NULL, NULL, 1122, sel, NULL, 0, 0) == 0 && cond_hook(rec, NULL, NULL, NULL, 1123, sel, NULL, 0, 0) == 1 &&
          t_b3_pch_type == B3_HIST_CRIT_UP, "1122 / 1123: no critical status, no history 240 -> not increased");
    t_b3_pch_result = 1;
    CHECK(cond_hook(rec, NULL, NULL, NULL, 1122, sel, NULL, 0, 0) == 1 && cond_hook(rec, NULL, NULL, NULL, 1123, sel, NULL, 0, 0) == 0,
          "1122 / 1123: a history 240 record of this unit this turn (an expired 'until end of battle' +1) -> increased");
    t_b3_pch_result = 0;
    *(int32_t *)(st + 0x1C) = 2; *(int32_t *)(st + 0x18) = 6; *(int32_t *)(st + 0x20) = 1; st[0x38] = 1;
    FC_STATUS_N(units[1]) = 1; FC_STATUS(units[1]) = st;
    CHECK(cond_hook(rec, NULL, NULL, NULL, 1122, sel, NULL, 0, 0) == 1 && cond_hook(rec, NULL, NULL, NULL, 1123, sel, NULL, 0, 0) == 0,
          "1122 / 1123: an active CONT critical +1 now -> increased");
    *(int32_t *)(st + 0x18) = B3_SRC_TRIGGER;
    CHECK(cond_hook(rec, NULL, NULL, NULL, 1123, sel, NULL, 0, 0) == 1, "1123: a critical trigger's +1 does not count");
    g_b3_crit_ok = 0;
    CHECK(cond_hook(rec, NULL, NULL, NULL, 1123, sel, NULL, 0, 0) == 0 && cond_hook(rec, NULL, NULL, NULL, 1122, sel, NULL, 0, 0) == 0,
          "1122 / 1123 off (false) when the layout check failed");
    g_b3_crit_ok = 1;

    /* number 160, action 502, condition 1124 (Krysrain Cadenza) */
    memset(slot0, 0, sizeof slot0); memset(slotrecs, 0, sizeof slotrecs);
    for (i = 0; i < 6; i++) {
        memset(units[i], 0, sizeof units[i]);
        FC_VERSION(units[i]) = 3; LIVE(slotrecs + i * REC_SIZE) = units[i]; *(uint32_t *)(slotrecs + i * REC_SIZE + 0xC) = 3;
    }
    slots[0] = slot0; slots[1] = NULL; slots[2] = NULL;
    *(uint8_t ***)(h + 0xD80 + 0xBB0) = slots;
    *(uint8_t **)(slot0 + 0x18) = slotrecs;
    *(int32_t *)(slot0 + 0xC) = 3;
    CHECK(resolve_hook(rec, 160, NULL, NULL) == 1, "number 160: three units chosen -> 1 option");
    CHECK(cond_hook(rec, NULL, NULL, NULL, 1126, NULL, NULL, 0, 0) == 1, "1126: three units chosen -> the option choice is asked");
    *(int32_t *)(slot0 + 0xC) = 4;
    CHECK(resolve_hook(rec, 160, NULL, NULL) == 2, "number 160: four units with different names -> 2 options");
    CHECK(cond_hook(rec, NULL, NULL, NULL, 1126, NULL, NULL, 0, 0) == 1, "1126: four units with different names -> asked (pick two)");
    *(int32_t *)(slot0 + 0xC) = 5;
    CHECK(resolve_hook(rec, 160, NULL, NULL) == 2,
          "v10.6.145 number 160: five units with different names -> 2, never 4 (a fighter command holds three option picks)");
    CHECK(cond_hook(rec, NULL, NULL, NULL, 1126, NULL, NULL, 0, 0) == 0,
          "v10.6.145 1126: five units with different names -> the option choice is skipped (all four are performed)");
    *(int32_t *)(slot0 + 0xC) = 6;
    CHECK(cond_hook(rec, NULL, NULL, NULL, 1126, NULL, NULL, 0, 0) == 0 && resolve_hook(rec, 160, NULL, NULL) == 2,
          "1126 / 160: six units with different names -> skipped / 2");
    *(int32_t *)(slot0 + 0xC) = 5;
    t_b3_differ = 0;
    CHECK(resolve_hook(rec, 160, NULL, NULL) == 1, "number 160: a shared name -> 1 option");
    CHECK(cond_hook(rec, NULL, NULL, NULL, 1126, NULL, NULL, 0, 0) == 1, "1126: five units with a shared name -> asked (pick one)");
    t_b3_differ = 1; *(int32_t *)(slot0 + 0xC) = 4; *(uint32_t *)(slotrecs + 0xC) = 2;
    CHECK(resolve_hook(rec, 160, NULL, NULL) == 1, "number 160: a chosen unit that moved since does not count");
    *(uint32_t *)(slotrecs + 0xC) = 3; *(uint8_t ***)(h + 0xD80 + 0xBB0) = NULL;
    CHECK(resolve_hook(rec, 160, NULL, NULL) == 1, "number 160: no chosen-card slots -> 1");
    CHECK(cond_hook(rec, NULL, NULL, NULL, 1126, NULL, NULL, 0, 0) == 1, "1126: no chosen-card slots -> asked");
    *(uint8_t ***)(h + 0xD80 + 0xBB0) = slots;
    picks[0] = 3; picks[1] = 1;
    *(int32_t *)(h + 0x1974) = 2; *(int32_t **)(h + 0x1980) = picks;
    memset(vc0, 0, sizeof vc0); FC_PLAYER(vc0) = 0; FC_VERSION(vc0) = 8; CARD_ZONE(vc0) = 1;
    LIVE(EFFECT_SRC(g)) = vc0; *(void **)EFFECT_CTX(g) = (void *)trig; TURN_NO(g) = 4;
    memset(rec, 0, sizeof rec); OWNER(rec) = 0; LIVE(rec) = vc0;
    *(int16_t *)(eff + 0x68) = B3_ACT_REMEMBER_PICKS; t_b3_eff_calls = 0;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == NULL && t_b3_eff_calls == 0 && status_of_effect(eff) == -1,
          "action 502 queues nothing (remembers the picks)");
    picks[0] = 0; *(int32_t *)(h + 0x1974) = 1;     /* a later select overwrote the game's list */
    CHECK(cond_hook(rec, NULL, NULL, NULL, 1124, NULL, NULL, 3, 0) == 1 && cond_hook(rec, NULL, NULL, NULL, 1124, NULL, NULL, 1, 0) == 1 &&
          cond_hook(rec, NULL, NULL, NULL, 1124, NULL, NULL, 0, 0) == 0 && cond_hook(rec, NULL, NULL, NULL, 1124, NULL, NULL, 2, 0) == 0,
          "1124: options 3 and 1 picked (remembered), a later select does not change it");
    *(void **)EFFECT_CTX(g) = (void *)sel;          /* another ability resolving: the game's list, every entry */
    picks[0] = 2; picks[1] = 0; *(int32_t *)(h + 0x1974) = 2;
    CHECK(cond_hook(rec, NULL, NULL, NULL, 1124, NULL, NULL, 0, 0) == 1 && cond_hook(rec, NULL, NULL, NULL, 1124, NULL, NULL, 3, 0) == 0,
          "1124 without a record for this resolution: any entry of the game's list");
    *(int32_t *)(h + 0x1974) = 0;
    CHECK(cond_hook(rec, NULL, NULL, NULL, 1124, NULL, NULL, -1, 0) == 1 && cond_hook(rec, NULL, NULL, NULL, 1124, NULL, NULL, 0, 0) == 0,
          "1124 with an empty list: like kind 18 (-1)");
    *(void **)EFFECT_CTX(g) = (void *)trig; TURN_NO(g) = 5;
    CHECK(cond_hook(rec, NULL, NULL, NULL, 1124, NULL, NULL, 3, 0) == 0, "1124: last turn's record is not used");

    /* numbers 161 / 149: match the called unit to this unit (v10.6.41: boost kept while its booster stays) */
    *(int32_t *)(vc0 + 0x90) = 23000; *(int32_t *)(vc0 + 0x94) = 33000; *(int32_t *)(vc0 + 0x98) = 2;
    memset(bst, 0, sizeof bst);                     /* vc0 is boosted by units[1] (10000) on RC */
    *(uint8_t **)bst = units[1]; *(int32_t *)(bst + 0x1C) = B3_K_BOOST; *(uint32_t *)(bst + 0x44) = 3; bst[0x38] = 1;
    *(int32_t *)(bst + STATUS_SIZE + 0x1C) = 1; *(int32_t *)(bst + STATUS_SIZE + 0x20) = 5000; bst[STATUS_SIZE + 0x38] = 1;
    FC_STATUS_N(vc0) = 2; FC_STATUS(vc0) = bst;
    CARD_ZONE(units[1]) = 5; FC_VERSION(units[1]) = 3; *(int32_t *)(units[1] + 0x94) = 10000;
    CARD_ZONE(units[0]) = 3; *(int32_t *)(units[0] + 0x94) = 10000; *(int32_t *)(units[0] + 0x98) = 1;
    *(int32_t *)(slot0 + 0xC) = 1;
    CHECK(g_b3_boost_ok, "number 161: the game's boost status layout matches (kind 3, booster +0, version +0x44)");
    CHECK(resolve_hook(rec, 161, NULL, NULL) == 23000 && resolve_hook(rec, 149, NULL, NULL) == 1,
          "numbers 161 / 149: this unit's power WITH the boost (booster still on RC) / critical minus the called unit's");
    FC_VERSION(units[1]) = 4; CARD_ZONE(units[1]) = 0x0F;
    CHECK(resolve_hook(rec, 161, NULL, NULL) == 13000, "number 161: booster returned to hand -> its boost is left out");
    CARD_ZONE(units[1]) = 3;
    CHECK(resolve_hook(rec, 161, NULL, NULL) == 13000, "number 161: booster back on RC as a new card -> no boost");
    FC_VERSION(units[1]) = 3; CARD_ZONE(units[1]) = 5; bst[0x38] = 0; *(int32_t *)(vc0 + 0x94) = 23000;
    CHECK(resolve_hook(rec, 161, NULL, NULL) == 13000, "number 161: an ended boost status is not taken off twice");
    bst[0x38] = 1; *(int32_t *)(vc0 + 0x94) = 33000; g_b3_boost_ok = 0;
    CHECK(resolve_hook(rec, 161, NULL, NULL) == 13000, "number 161 without the boost layout: power without boost (pre-v10.6.41)");
    g_b3_boost_ok = 1;
    *(int32_t *)(units[0] + 0x94) = 40000; *(int32_t *)(units[0] + 0x98) = 3;
    CHECK(resolve_hook(rec, 161, NULL, NULL) == -7000 && resolve_hook(rec, 149, NULL, NULL) == -1,
          "numbers 161 / 149: a stronger called unit is decreased");
    CARD_ZONE(units[0]) = 9;
    CHECK(resolve_hook(rec, 161, NULL, NULL) == 0 && resolve_hook(rec, 149, NULL, NULL) == 0,
          "numbers 161 / 149: the chosen card was not called (not on RC) -> 0");
    *(int32_t *)(slot0 + 0xC) = 0;
    CHECK(resolve_hook(rec, 161, NULL, NULL) == 0, "numbers 161: nothing chosen -> 0");

    g_test_game = NULL;
    fire_orig = fo0; b3_subj_your_card = sj0; eff_orig = e0; status_apply = sa0; fighter_of = fg0; b3_field_unit = fu0;
    b3_has_part = hp0; b3_cannot_attack = ca0; atkfill_orig = af0; hist_write = hw0; rec_init = ri0; append_exec_orig = ap0;
    per_card_history = pc0f; b3_names_differ = nd0; b3_power_own = po0; b3_power = pw0; b3_crit = cr0;
    g_world_layout_ok = ok_layout;
    memset(g_b3_picks, 0, sizeof g_b3_picks);
    memset(g_b3_logs, 0, sizeof g_b3_logs);
    (void)handled;
    CHECK(((ResolveFn)RVA(0x1403175e0))(rec, 162, NULL, NULL) == 162, "number 162 (not E3's) through the trampoline unchanged");
}
