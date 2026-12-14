/* ---- v10.6.137: APPROX audit fixes (approxfix.c, ours; 2026-11-11) --------------------------------------------------
 * #included from vgdd2_engine.c after namesel.c (uses game, TURN_NO, OWNER, LIVE, vanguard_record, dl_mate_of, ns_same_name /
 * NsSameNameFn (namesel.c), mid_hook, Regs, RVA, GUARDED, CHECK, elog, g_test_game).
 *
 * THIS REPO: merged in v10.6.95 (GitHub PR 4 by Tristen, reviewed 2026-11-13). The other version labels in this file are
 * the contributor's own engine numbers, not this repo's.
 * WIRED HERE: only action 909 and conditions 1068-1070 (eff_hook / cond_hook). NOT in this repo: bt17.c (its unattach hooks
 * and action 908), the dzbt11_e3.c attack-list call of approxfix_multibattle, and the wiring of filters 901 / 902, zone
 * lows 0xE0 / 0xE1 and marker 0x111; install_approxfix (the mid hook at 0x14011d3e5) is NOT called. The self test still
 * runs that logic on fake data so later sets can wire it.
 *
 * User 2026-11-11 "then fix the engine if there are gaps" (Modding Stuff/notes/approx_audit_20261111.md, section D):
 *   action 909     amount N (slot 0-7): the effect's player used turn slot N this turn (game +0x33DC); the first target's
 *                  live card is noted with it (target 0x230000 = this card, 0x1b0000 = the chosen card). Separate from
 *                  oncebattle.c's per-battle slots (1063 / 904 stay as they are).
 *   condition 1068 count N: slot N of the condition's player (context +4) was NOT used this turn. EB12/005 Midnight Regalia,
 *                  Nyx #1 "this ability cannot be used for the rest of that turn": its rows are hidden rows on every Nyx /
 *                  Hemera card that leaves the soul, so the game's 1/Turn flag was per copy; slot 1 is shared by all.
 *   condition 1069 count N: slot N of the condition's player was used this turn BY THIS CARD (the context record's live
 *                  card is the noted one). EB09/002 Cruel Dragon: #1 (ACT from the hand) marks slot 0 on itself, the hidden
 *                  ride row #3 needs it - a second Cruel Dragon in the hand no longer rides.
 *   zone low 0xE0  the same name as a unit on your VC: your vanguard's name OR its Legion mate's. The game's 0x2E builds the
 *                  vanguard's name only (vanguard snapshot). Name criteria through query_add_same_name_live 0x1400bf740 with
 *                  namesel.c's arguments (1, 2 = joined with OR); no vanguard = match nothing (q+0x5FC, as the game's empty
 *                  0x1f). BT17/044 Star-vader, Astro-reaper, BT17/084 Ancient Dragon, Babysaurus.
 *   zone low 0xE1  your opponent's units NOT in the current battle: q+0 = the opponent (as zone low 0xE does through
 *                  0x140126e60), q+0x60B = 2. The game's 0x2C / 0x93 write q+0x60B = 1 (0x1400b6506 / 0x1400b7745); the
 *                  only reader is query_flag_checks at 0x14011d3e5 (exe scan for disp32 0x60B, 2026-11-11), where a mid
 *                  hook runs the test. The battle (game +0x6B0 +0x60, reset by 0x14014d900) holds the attacker's record
 *                  at +8 (live card +0xD8, battle_attacker 0x14014df00), the boosters at +0xBA0 (the event 118 list,
 *                  sub_14014e190 in attack_declared_events) and the attacked units at +0xBC8 (sub_14014def0; retail
 *                  0x2C = "your units being attacked", 0x93 = "the battle opponent"); lists: +0xC count, +0x18 records
 *                  of 0xB98, live card +0xD0. 1 = in the +0xBC8 list (the game's own code, unchanged), 2 = none of the
 *                  three. EB11/009 Witch of Cursed Talisman, Etain: "an opponent's rear-guard not attacking or boosting".
 *                  The stolen bytes hold a je rel32 and a rip-relative load, so the hook always resumes.
 *
 * v10.6.138 (user 2026-11-11 "do the work on Big Bang Knuckle Buster, Blaster Joker's immediate unattach, Dracokid / Haoka's
 * column check, and Squirm Deletor's battle-only duration"):
 *   condition 1070 count N: battle slot N of the condition's player (oncebattle.c, action 904) was marked in the CURRENT
 *                  battle (the opposite of 1063). BT16/113 Squirm Deletor: #0 (drive check, grade 3) marks slot 2, the granted
 *                  hidden row #2 needs it: the grant lasts to the end of the turn but only works in the battle it came in.
 *   action 909 slot 3 (AF_SLOT_MULTI): "this unit's attacks also battle the marked units". The attack-list hook of
 *                  dzbt11_e3.c (status 513, the author's Bravern EX33) only served vanguards named "Superbia"; it now also
 *                  serves the card noted in this slot this turn (approxfix_multibattle). BT16/006 Brawler, Big Bang Knuckle
 *                  Buster: its ACT chooses three of the opponent's rear-guards (action 501 = status 513) and marks itself; the
 *                  attack's own target is the fourth unit ("choose four of your opponent's units").
 *   filter 901     the candidate is a Legion mate (an attached unit of a D-Legion leader). BT17/009 Blaster Joker: the select
 *                  "choose one of your opponent's legion mates" (zone 0x2000e) then action 908 (noted: collected for the
 *                  drop zone, bt17.c) + the game's own action 264 = FightActUnattach NOW; the unattach hooks (unattach_hook,
 *                  unattach_dest_cb) send a noted mate to the drop zone instead of the soul.
 *   marker 0x111   trigger high half on any event: the event card is your opponent's, it left a FRONT-row RC (3 or 4; the
 *                  record's +0x10 or +0x12, as 0x110), and it is your turn; the circle is noted for the trigger's player.
 *   filter 902     the candidate is on the column of the noted RC (3 and 5, or 4 and 6) of the candidate's opponent.
 *                  BT16/045 Fighting Dracokid #1 (granted row), BT16/112 Haoka: "choose one of your opponent's rear-guards in
 *                  the same column as the RC that card was on".
 *
 * v10.6.143 (user 2026-11-12 "work on what is close but not exact", G-TD03/004 Full Bloom Dragon):
 *   zone low 0xE2  the same name as one of your units: vanguard, Legion mate, rear-guards on RC 2-6 (unit_at), each name
 *                  joined with OR through query_add_same_name_live (as 0xE0); no unit = match nothing (q+0x5FC).
 *
 * v10.6.142 (user 2026-11-12 "Engine fix anyway", BT13/048 Gadriel's end-of-turn return never ran in game):
 *   action 909 / condition 1069: a slot remembers EVERY card that marked it this turn (up to AF_NOTES), not only the last
 *                  one, so two copies marking the same slot both pass 1069. `card` stays the latest (slot 3 multi battle).
 *                  BT13/048 Puncture Celestial, Gadriel: #1 [CB1 & this unit into soul] marks slot 4 on itself (no more
 *                  action 65 on the card: its status-35 delayed row never fired); row #2 is an innate AUTO on event 35 in
 *                  the soul or the drop (header circles 7 / 9, where #1's cost or a later Soul Blast puts it) with
 *                  condition 1069 count 4. The end phase fires event 35 for both players through fire_event (0x1400d9f20)
 *                  and the trigger dispatcher's case for 35 is its default (always matches), so the row is reached.
 */

#define AF_ACTION_SLOT 909
#define AF_COND_FREE 1068
#define AF_COND_MINE 1069
#define AF_COND_BATTLE 1070
#define AF_SLOT_MULTI 3
#define AF_FILTER_MATE 901
#define AF_FILTER_COLUMN 902
#define AF_ZONE_VC_NAMES 0xE0
#define AF_ZONE_NOT_BATTLE 0xE1
#define AF_ZONE_UNIT_NAMES 0xE2
#define AF_SLOTS 8        /* 2026-12-06: back to 8 (as the author's); 8-31 only served removed code, no row uses a slot above 7 */
#define AF_NOTES 8
#define AF_CHECK_SITE 0x14011d3e5
#define AF_CHECK_PASS 0x14011d475
#define AF_CHECK_FAIL 0x14011daca

typedef uint8_t *(*AfListFn)(void *battle);
static AfListFn af_battle_list;
static struct { int32_t turn, used; void *card; int32_t n; void *cards[AF_NOTES]; } g_af_slot[2][AF_SLOTS];
static int g_af_battle_hooked, g_af_logs;
static struct { int32_t turn; uint16_t pos; } g_af_col[2];       /* marker 0x111: the front-row RC the card left, per trigger player */

static uint8_t *af_vg_live_real(uint16_t player)
{
    uint8_t *rec = vanguard_record(player);
    return rec ? (uint8_t *)LIVE(rec) : NULL;
}
static uint8_t *(*af_vg_live)(uint16_t player) = af_vg_live_real;
static uint8_t *(*af_mate_of)(uint8_t *leader) = dl_mate_of;
static uint8_t *af_rc_live_real(uint16_t player, uint16_t pos)
{
    uint8_t *rec = unit_at(player, pos);
    return rec ? (uint8_t *)LIVE(rec) : NULL;
}
static uint8_t *(*af_rc_live)(uint16_t player, uint16_t pos) = af_rc_live_real;

static void approxfix_fight_reset(void) { memset(g_af_slot, 0, sizeof g_af_slot); memset(g_af_col, 0, sizeof g_af_col); g_af_logs = 0; }

/* action 909 from eff_hook: `player` = the effect's player, `eff` the effect entry (+0x6C amount = slot) */
static void approxfix_mark(uint16_t player, const uint8_t *eff, uint8_t *targets)
{
    GUARDED("action 909", {
        uint8_t *g = game();
        int32_t slot = eff ? *(const int32_t *)(eff + 0x6C) : -1;
        int n = targets ? *(int32_t *)(targets + 0xC) : 0;
        void **d = targets ? *(void ***)(targets + 0x18) : NULL;
        if (g && player <= 1 && slot >= 0 && slot < AF_SLOTS) {
            int i;
            if (g_af_slot[player][slot].turn != TURN_NO(g)) g_af_slot[player][slot].n = 0;   /* a new turn: forget old notes */
            g_af_slot[player][slot].turn = TURN_NO(g);
            g_af_slot[player][slot].used = 1;
            g_af_slot[player][slot].card = n > 0 && d ? d[0] : NULL;
            for (i = 0; i < g_af_slot[player][slot].n && g_af_slot[player][slot].cards[i] != g_af_slot[player][slot].card; i++)
                ;
            if (g_af_slot[player][slot].card && i == g_af_slot[player][slot].n && i < AF_NOTES)
                g_af_slot[player][slot].cards[g_af_slot[player][slot].n++] = g_af_slot[player][slot].card;
            elog("action 909: player %u used turn slot %d in turn %d (card %p, %d noted)", player, slot, TURN_NO(g),
                 g_af_slot[player][slot].card, g_af_slot[player][slot].n);
        }
    })
}

/* conditions 1068 / 1069 from cond_hook (ctx = the ability card's record: +4 owner, +0xD0 live card) */
static uint8_t approxfix_condition(void *ctx, uint16_t kind, int count)
{
    uint8_t r = 0;
    GUARDED("condition 1068 / 1069", {
        uint8_t *g = game();
        uint16_t player = ctx ? *(uint16_t *)((uint8_t *)ctx + 4) : 2;
        if (g && player <= 1 && count >= 0 && count < AF_SLOTS) {
            int used = g_af_slot[player][count].used && g_af_slot[player][count].turn == TURN_NO(g);
            if (kind == AF_COND_BATTLE && count >= OB_SLOTS) r = 0;   /* oncebattle.c's own array */
            else if (kind == AF_COND_BATTLE)       /* oncebattle.c's slot: marked by action 904 in this very battle */
                r = (uint8_t)(g_ob_used[player][count].used && g_ob_used[player][count].turn == TURN_NO(g) &&
                              g_ob_used[player][count].battle == OB_BATTLE_NO(g));
            else if (kind == AF_COND_FREE) r = (uint8_t)!used;
            else if (used) {
                int i;
                for (i = 0; i < g_af_slot[player][count].n; i++)
                    if (g_af_slot[player][count].cards[i] && g_af_slot[player][count].cards[i] == LIVE((uint8_t *)ctx)) r = 1;
            }
        }
    })
    return r;
}

/* BT16/006 Knuckle Buster: the attacker (a live card) is the one noted in turn slot 3 this turn */
static int approxfix_multibattle(uint8_t *attacker)
{
    int r = 0;
    GUARDED("multi battle", {
        uint8_t *g = game();
        uint16_t p = attacker ? FC_PLAYER(attacker) : 2;
        r = g && p <= 1 && g_af_slot[p][AF_SLOT_MULTI].used && g_af_slot[p][AF_SLOT_MULTI].turn == TURN_NO(g) &&
            g_af_slot[p][AF_SLOT_MULTI].card == attacker;
    })
    return r;
}

/* filters 901 / 902 from recpair_hook / pairbuild_hook / criteval_hook (card = the live card) */
static uint8_t approxfix_filter(void *card, int32_t type, int32_t value)
{
    uint8_t r = 0;
    (void)value;
    GUARDED("filter 901 / 902", {
        uint8_t *c = (uint8_t *)card, *g = game();
        if (c && type == AF_FILTER_MATE) r = (uint8_t)(dl_active_mate(c) != 0);
        if (c && g && type == AF_FILTER_COLUMN) {
            uint16_t p = (uint16_t)(FC_PLAYER(c) & 1), pos = CARD_ZONE(c), q = g_af_col[1 - p].pos;
            r = (uint8_t)(g_af_col[1 - p].turn == TURN_NO(g) && (q == 3 || q == 4) && (pos == q || pos == q + 2));
        }
    })
    return r;
}

/* marker 0x111 from disp_hook, after the base event matched */
static uint8_t approxfix_marker_front(uint8_t *self, uint8_t *extra)
{
    uint8_t r = 0;
    GUARDED("marker 0x111", {
        uint8_t *g = game();
        uint16_t pos = 0;
        if (self && extra && g) {
            pos = e5_rc(POS(extra)) ? POS(extra) : e5_rc(PREV_POS(extra)) ? PREV_POS(extra) : 0;
            if ((pos == 3 || pos == 4) && OWNER(extra) != OWNER(self) && OWNER(self) <= 1 && TURN_PLAYER(g) == OWNER(self)) {
                g_af_col[OWNER(self)].turn = TURN_NO(g);
                g_af_col[OWNER(self)].pos = pos;
                r = 1;
            }
        }
    })
    return r;
}

/* zone low 0xE0 from zonehigh_hook (before the game's zone_low_qualifiers, which ignore 0xE0) */
static void approxfix_vc_names(uint16_t player, uint8_t *q)
{
    uint8_t *vg = player <= 1 ? af_vg_live(player) : NULL, *mate = vg ? af_mate_of(vg) : NULL;
    if (g_af_logs++ < 30) elog("zone low 0xE0: player %u vanguard %p mate %p", player, (void *)vg, (void *)mate);
    if (!vg || !ns_same_name) { q[0x5FC] = 1; return; }
    ns_same_name(q, vg, 1, 2);
    if (mate) ns_same_name(q, mate, 1, 2);
}

/* zone low 0xE2 from zonehigh_hook (v10.6.143): the same name as ONE OF your units - the vanguard, its Legion mate and the
 * rear-guards on RC 2-6, each name joined with OR (as 0xE0); no unit = match nothing. G-TD03/004 Full Bloom Dragon. */
static void approxfix_unit_names(uint16_t player, uint8_t *q)
{
    uint8_t *vg = player <= 1 ? af_vg_live(player) : NULL, *mate = vg ? af_mate_of(vg) : NULL, *u;
    uint16_t pos;
    int n = 0;
    if (!ns_same_name || player > 1) { q[0x5FC] = 1; return; }
    if (vg) { ns_same_name(q, vg, 1, 2); n++; }
    if (mate) { ns_same_name(q, mate, 1, 2); n++; }
    for (pos = 2; pos <= 6; pos++)
        if ((u = af_rc_live(player, pos)) != NULL) { ns_same_name(q, u, 1, 2); n++; }
    if (!n) q[0x5FC] = 1;
    if (g_af_logs++ < 30) elog("zone low 0xE2: player %u, %d unit names", player, n);
}

/* zone low 0xE1 from zonehigh_hook: the opponent's cards (q+0, as 0xE) that are not in the current battle */
static void approxfix_not_battle(uint16_t player, uint8_t *q)
{
    *(uint16_t *)q = (uint16_t)(player <= 1 ? 1 - player : player);
    q[0x60B] = g_af_battle_hooked ? 2 : 0;          /* without the hook: plain opponent's cards, never "in battle" */
}

static int af_in_list(uint8_t *list, void *card)
{
    uint8_t *recs = list ? *(uint8_t **)(list + 0x18) : NULL;
    int i, n = list ? *(int32_t *)(list + 0xC) : 0;
    for (i = 0; recs && card && i < n && i < 64; i++)
        if (LIVE(recs + (size_t)i * 0xB98) == card) return 1;
    return 0;
}

/* in the +0xBC8 list (attacked units; `all` = also the attacker at +8 and the boosters at +0xBA0) */
static int af_in_battle(void *card, int all)
{
    uint8_t *g = game(), *battle;
    if (!g || !card) return 0;
    battle = g + 0x6B0 + 0x60;
    if (af_battle_list && af_in_list(af_battle_list(battle), card)) return 1;
    return all && (*(void **)(battle + 8 + 0xD0) == card || af_in_list(battle + 0xBA0, card));
}

/* mid hook at 0x14011d3e5 (cmp byte [r13+0x60B], r15b; je; ...): r13 = query, r14 = the card tested */
static void af_battle_cb(Regs *r)
{
    uint8_t *q = (uint8_t *)r->r13;
    uint8_t flag = q ? q[0x60B] : 0;
    int pass = 1;
    GUARDED("query in-battle test", {
        if (flag) pass = flag == 1 ? af_in_battle((void *)r->r14, 0) : !af_in_battle((void *)r->r14, 1);
    })
    r->resume = (uint64_t)RVA(pass ? AF_CHECK_PASS : AF_CHECK_FAIL);
}

static void install_approxfix(void)
{
    /* cmp byte [r13+0x60B], r15b ; je 0x14011d475 ; mov rcx, [rip+0xadfff7] (g_game) */
    static const uint8_t site[] = {0x45, 0x38, 0xBD, 0x0B, 0x06, 0x00, 0x00, 0x0F, 0x84, 0x83, 0x00, 0x00, 0x00,
                                   0x48, 0x8B, 0x0D, 0xF7, 0xFF, 0xAD, 0x00};
    af_battle_list = (AfListFn)RVA(0x14014def0);
    g_af_battle_hooked = mid_hook("query in-battle test", RVA(AF_CHECK_SITE), site, sizeof site, af_battle_cb);
    elog("v10.6.137 approxfix: action 909, conditions 1068 / 1069, zone lows 0xE0 / 0xE1 / 0xE2 (in-battle hook %s)",
         g_af_battle_hooked ? "on" : "NOT hooked");
}

/* ---- self test -------------------------------------------------------------------------------------------- */
static uint8_t *t_af_vg, *t_af_mate, *t_af_list;
static uint8_t *t_af_vg_live(uint16_t player) { (void)player; return t_af_vg; }
static uint8_t *t_af_rc[7];
static uint8_t *t_af_rc_live(uint16_t player, uint16_t pos) { (void)player; return pos < 7 ? t_af_rc[pos] : NULL; }
static uint8_t *t_af_mate_of(uint8_t *leader) { return leader == t_af_vg ? t_af_mate : NULL; }
static uint8_t *t_af_battle(void *battle) { (void)battle; return t_af_list; }

static void self_test_approxfix(void)
{
    static uint8_t g[0x4000], ctx[REC_SIZE], ctx2[REC_SIZE], eff[0x80], targets[0x20], q[0x700], vg[0x40], mate[0x40],
        list[0x20], recs[2 * 0xB98], in_card[0x10], out_card[0x10];
    static void *tlist[1];
    uint8_t *tg0 = g_test_game;
    NsSameNameFn s0 = ns_same_name;
    AfListFn b0 = af_battle_list;
    int h0 = g_af_battle_hooked;
    Regs r;
    elog("self test: action 909 / conditions 1068 / 1069 / zone lows 0xE0 / 0xE1 / 0xE2 (approxfix.c)");
    memset(g, 0, sizeof g); memset(ctx, 0, sizeof ctx); memset(ctx2, 0, sizeof ctx2); memset(eff, 0, sizeof eff);
    memset(targets, 0, sizeof targets); memset(q, 0, sizeof q);
    g_test_game = g; approxfix_fight_reset();
    TURN_NO(g) = 5; *(uint16_t *)(ctx + 4) = 1; *(uint16_t *)(ctx2 + 4) = 1;
    LIVE(ctx) = in_card; LIVE(ctx2) = out_card;
    *(int32_t *)(eff + 0x6C) = 1; tlist[0] = in_card; *(int32_t *)(targets + 0xC) = 1; *(void ***)(targets + 0x18) = tlist;
    CHECK(approxfix_condition(ctx, AF_COND_FREE, 1) == 1 && approxfix_condition(ctx, AF_COND_MINE, 1) == 0,
          "1068 / 1069: slot 1 free and not mine before any use");
    approxfix_mark(1, eff, targets);
    CHECK(approxfix_condition(ctx, AF_COND_FREE, 1) == 0 && cond_hook(ctx, NULL, NULL, NULL, 1068, NULL, NULL, 1, 0) == 0,
          "1068: used this turn after action 909 (also through the condition hook)");
    CHECK(approxfix_condition(ctx2, AF_COND_FREE, 1) == 0, "1068: used for every card of that player (Nyx copies)");
    CHECK(approxfix_condition(ctx, AF_COND_MINE, 1) == 1 && cond_hook(ctx, NULL, NULL, NULL, 1069, NULL, NULL, 1, 0) == 1,
          "1069: used by this card (also through the condition hook)");
    CHECK(approxfix_condition(ctx2, AF_COND_MINE, 1) == 0, "1069: not by another copy (second Cruel Dragon)");
    tlist[0] = out_card; approxfix_mark(1, eff, targets); approxfix_mark(1, eff, targets);
    CHECK(approxfix_condition(ctx, AF_COND_MINE, 1) == 1 && approxfix_condition(ctx2, AF_COND_MINE, 1) == 1 &&
          g_af_slot[1][1].n == 2 && g_af_slot[1][1].card == out_card,
          "1069 (10.6.142): both copies that marked the slot pass (two Gadriels), each noted once, card = the latest");
    TURN_NO(g) = 6; approxfix_mark(1, eff, targets);
    CHECK(approxfix_condition(ctx, AF_COND_MINE, 1) == 0 && approxfix_condition(ctx2, AF_COND_MINE, 1) == 1,
          "1069 (10.6.142): a new turn forgets the earlier turn's cards");
    TURN_NO(g) = 5; approxfix_fight_reset(); tlist[0] = in_card; approxfix_mark(1, eff, targets);
    *(uint16_t *)(ctx + 4) = 0;
    CHECK(approxfix_condition(ctx, AF_COND_FREE, 1) == 1, "1068: the other player's slot is still free");
    *(uint16_t *)(ctx + 4) = 1;
    CHECK(approxfix_condition(ctx, AF_COND_FREE, 2) == 1, "1068: another slot is still free");
    TURN_NO(g) = 6;
    CHECK(approxfix_condition(ctx, AF_COND_FREE, 1) == 1 && approxfix_condition(ctx, AF_COND_MINE, 1) == 0,
          "1068 / 1069: free again in the next turn");
    TURN_NO(g) = 5; approxfix_fight_reset();
    CHECK(approxfix_condition(ctx, AF_COND_FREE, 1) == 1, "1068: free after the fight reset");
    *(int32_t *)(eff + 0x6C) = AF_SLOTS; approxfix_mark(1, eff, targets);
    CHECK(approxfix_condition(ctx, AF_COND_FREE, AF_SLOTS) == 0 && approxfix_condition(ctx, AF_COND_FREE, 1) == 1,
          "909 / 1068: slots outside 0-7 do nothing (8 = not free, as an invalid count)");

    af_vg_live = t_af_vg_live; af_mate_of = t_af_mate_of; ns_same_name = t_ns_same; t_ns_n = 0;
    t_af_vg = vg; t_af_mate = mate;
    approxfix_vc_names(0, q);
    CHECK(t_ns_n == 2 && t_ns_card == mate && t_ns_a == 1 && t_ns_b == 2 && q[0x5FC] == 0,
          "0xE0: Legion -> the vanguard's and the mate's names (joined with OR)");
    t_af_mate = NULL; t_ns_n = 0;
    approxfix_vc_names(0, q);
    CHECK(t_ns_n == 1 && t_ns_card == vg && q[0x5FC] == 0, "0xE0: no Legion -> the vanguard's name only (as 0x2E)");
    t_af_vg = NULL; t_ns_n = 0;
    approxfix_vc_names(0, q);
    CHECK(t_ns_n == 0 && q[0x5FC] == 1, "0xE0: no vanguard -> matches nothing");
    af_rc_live = t_af_rc_live; memset(t_af_rc, 0, sizeof t_af_rc); memset(q, 0, sizeof q);
    t_af_vg = vg; t_af_mate = mate; t_af_rc[3] = list; t_af_rc[6] = recs; t_ns_n = 0;
    approxfix_unit_names(0, q);
    CHECK(t_ns_n == 4 && t_ns_card == recs && t_ns_a == 1 && t_ns_b == 2 && q[0x5FC] == 0,
          "0xE2: vanguard, mate and two rear-guards -> four names (joined with OR)");
    t_af_vg = NULL; t_af_mate = NULL; t_ns_n = 0;
    approxfix_unit_names(0, q);
    CHECK(t_ns_n == 2 && q[0x5FC] == 0, "0xE2: rear-guards only -> their names");
    memset(t_af_rc, 0, sizeof t_af_rc); t_ns_n = 0;
    approxfix_unit_names(1, q);
    CHECK(t_ns_n == 0 && q[0x5FC] == 1, "0xE2: no units -> matches nothing");
    af_vg_live = af_vg_live_real; af_mate_of = dl_mate_of; af_rc_live = af_rc_live_real; ns_same_name = s0;

    memset(q, 0, sizeof q); g_af_battle_hooked = 1;
    approxfix_not_battle(0, q);
    CHECK(*(uint16_t *)q == 1 && q[0x60B] == 2, "0xE1: the opponent's cards, flag 2 (not in battle)");
    memset(list, 0, sizeof list); memset(recs, 0, sizeof recs);
    *(int32_t *)(list + 0xC) = 2; *(uint8_t **)(list + 0x18) = recs;
    LIVE(recs) = vg; LIVE(recs + 0xB98) = in_card;
    af_battle_list = t_af_battle; t_af_list = list;
    memset(&r, 0, sizeof r); r.r13 = (uint64_t)q; r.r14 = (uint64_t)in_card; af_battle_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(AF_CHECK_FAIL), "in-battle hook: flag 2 rejects an attacked unit (+0xBC8)");
    memset(&r, 0, sizeof r); r.r13 = (uint64_t)q; r.r14 = (uint64_t)out_card; af_battle_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(AF_CHECK_PASS), "in-battle hook: flag 2 passes a unit outside the battle");
    *(void **)(g + 0x6B0 + 0x60 + 8 + 0xD0) = mate;                        /* the attacker's record */
    memset(&r, 0, sizeof r); r.r13 = (uint64_t)q; r.r14 = (uint64_t)mate; af_battle_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(AF_CHECK_FAIL), "in-battle hook: flag 2 rejects the attacker (+8)");
    {
        static uint8_t brecs[0xB98];
        uint8_t *bl = g + 0x6B0 + 0x60 + 0xBA0;
        memset(brecs, 0, sizeof brecs); LIVE(brecs) = ctx2;
        *(int32_t *)(bl + 0xC) = 1; *(uint8_t **)(bl + 0x18) = brecs;
        memset(&r, 0, sizeof r); r.r13 = (uint64_t)q; r.r14 = (uint64_t)ctx2; af_battle_cb(&r);
        CHECK(r.resume == (uint64_t)RVA(AF_CHECK_FAIL), "in-battle hook: flag 2 rejects a booster (+0xBA0)");
        q[0x60B] = 1;
        memset(&r, 0, sizeof r); r.r13 = (uint64_t)q; r.r14 = (uint64_t)ctx2; af_battle_cb(&r);
        CHECK(r.resume == (uint64_t)RVA(AF_CHECK_FAIL), "in-battle hook: flag 1 (the game's) still reads only +0xBC8");
        q[0x60B] = 2; *(int32_t *)(bl + 0xC) = 0; *(void **)(g + 0x6B0 + 0x60 + 8 + 0xD0) = NULL;
    }
    q[0x60B] = 1;
    memset(&r, 0, sizeof r); r.r13 = (uint64_t)q; r.r14 = (uint64_t)in_card; af_battle_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(AF_CHECK_PASS), "in-battle hook: flag 1 (the game's 0x93) passes a unit in the battle");
    memset(&r, 0, sizeof r); r.r13 = (uint64_t)q; r.r14 = (uint64_t)out_card; af_battle_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(AF_CHECK_FAIL), "in-battle hook: flag 1 rejects a unit outside the battle");
    q[0x60B] = 0;
    memset(&r, 0, sizeof r); r.r13 = (uint64_t)q; r.r14 = (uint64_t)in_card; af_battle_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(AF_CHECK_PASS), "in-battle hook: no flag = no test (the game's je)");
    t_af_list = NULL; q[0x60B] = 2;
    memset(&r, 0, sizeof r); r.r13 = (uint64_t)q; r.r14 = (uint64_t)in_card; af_battle_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(AF_CHECK_PASS), "in-battle hook: no battle list -> nobody is in the battle");
    g_af_battle_hooked = 0; memset(q, 0, sizeof q);
    approxfix_not_battle(1, q);
    CHECK(*(uint16_t *)q == 0 && q[0x60B] == 0, "0xE1 without the hook: plain opponent's cards");
    af_battle_list = b0; g_af_battle_hooked = h0; g_test_game = tg0;

    /* v10.6.138: condition 1070, slot 3 multi battle, filter 902, marker 0x111 */
    {
        static uint8_t g2[0x4000], atk[0x80], rg[0x80], r2[REC_SIZE], ev[REC_SIZE], me[REC_SIZE];
        memset(g2, 0, sizeof g2); memset(atk, 0, sizeof atk); memset(rg, 0, sizeof rg);
        memset(r2, 0, sizeof r2); memset(ev, 0, sizeof ev); memset(me, 0, sizeof me);
        g_test_game = g2; approxfix_fight_reset(); oncebattle_fight_reset();
        TURN_NO(g2) = 7; OB_BATTLE_NO(g2) = 3; *(uint16_t *)(r2 + 4) = 0; *(uint16_t *)(r2 + 4) = 0;
        CHECK(approxfix_condition(r2, AF_COND_BATTLE, 2) == 0, "1070: slot 2 not marked before action 904");
        g_ob_used[0][2].turn = 7; g_ob_used[0][2].battle = 3; g_ob_used[0][2].used = 1;
        CHECK(approxfix_condition(r2, AF_COND_BATTLE, 2) == 1 && cond_hook(r2, NULL, NULL, NULL, 1070, NULL, NULL, 2, 0) == 1,
              "1070: marked in this battle (also through the condition hook)");
        OB_BATTLE_NO(g2) = 4;
        CHECK(approxfix_condition(r2, AF_COND_BATTLE, 2) == 0, "1070: not in the next battle (the grant only works in its own battle)");
        OB_BATTLE_NO(g2) = 3; TURN_NO(g2) = 8;
        CHECK(approxfix_condition(r2, AF_COND_BATTLE, 2) == 0, "1070: not in a later turn");
        CHECK(approxfix_condition(r2, AF_COND_BATTLE, 9) == 0, "1070: slots outside 0-7 are false");
        TURN_NO(g2) = 7;
        FC_PLAYER(atk) = 0;
        CHECK(approxfix_multibattle(atk) == 0, "multi battle: nothing noted");
        g_af_slot[0][AF_SLOT_MULTI].turn = 7; g_af_slot[0][AF_SLOT_MULTI].used = 1; g_af_slot[0][AF_SLOT_MULTI].card = atk;
        CHECK(approxfix_multibattle(atk) == 1 && approxfix_multibattle(rg) == 0, "multi battle: only the noted card, this turn");
        TURN_NO(g2) = 8;
        CHECK(approxfix_multibattle(atk) == 0, "multi battle: not next turn");
        TURN_NO(g2) = 7;
        /* marker 0x111: your turn, the opponent's card left front-left (3) of its owner's side */
        TURN_PLAYER(g2) = 0;
        OWNER(me) = 0; OWNER(ev) = 1; POS(ev) = 0xB; PREV_POS(ev) = 3;      /* now in the drop zone, left FL */
        CHECK(approxfix_marker_front(me, ev) == 1 && g_af_col[0].pos == 3 && g_af_col[0].turn == 7,
              "0x111: the opponent's front-left card left, your turn: matches and notes the circle");
        PREV_POS(ev) = 5;
        CHECK(approxfix_marker_front(me, ev) == 0, "0x111: a back-row circle does not match");
        PREV_POS(ev) = 4; OWNER(ev) = 0;
        CHECK(approxfix_marker_front(me, ev) == 0, "0x111: your own card does not match");
        OWNER(ev) = 1; TURN_PLAYER(g2) = 1;
        CHECK(approxfix_marker_front(me, ev) == 0, "0x111: not on your turn");
        TURN_PLAYER(g2) = 0; PREV_POS(ev) = 4;
        CHECK(approxfix_marker_front(me, ev) == 1 && g_af_col[0].pos == 4, "0x111: front-right noted");
        /* filter 902: the opponent's (player 1) cards in the noted column of player 0's trigger */
        FC_PLAYER(rg) = 1;
        CARD_ZONE(rg) = 4; CHECK(approxfix_filter(rg, AF_FILTER_COLUMN, 0) == 1, "902: the same circle (front-right)");
        CARD_ZONE(rg) = 6; CHECK(approxfix_filter(rg, AF_FILTER_COLUMN, 0) == 1, "902: the circle behind it (back-right)");
        CARD_ZONE(rg) = 5; CHECK(approxfix_filter(rg, AF_FILTER_COLUMN, 0) == 0, "902: the other column's back row");
        CARD_ZONE(rg) = 3; CHECK(approxfix_filter(rg, AF_FILTER_COLUMN, 0) == 0, "902: the other column's front row");
        CARD_ZONE(rg) = 1; CHECK(approxfix_filter(rg, AF_FILTER_COLUMN, 0) == 0, "902: the vanguard is not in a side column");
        TURN_NO(g2) = 9; CARD_ZONE(rg) = 4;
        CHECK(approxfix_filter(rg, AF_FILTER_COLUMN, 0) == 0, "902: a note from an earlier turn is stale");
        CHECK(approxfix_filter(NULL, AF_FILTER_COLUMN, 0) == 0 && approxfix_filter(rg, 999, 0) == 0, "901 / 902: no card / other type -> 0");
        g_test_game = tg0;
    }
}

/* v10.6.138 filter 901 on the shared D-Legion fixtures (called from the main self test) */
static void self_test_approxfix_mate(uint8_t *leader, uint8_t *mate, uint8_t *other)
{
    elog("self test: filter 901 (approxfix.c)");
    CHECK(approxfix_filter(mate, AF_FILTER_MATE, 0) == 1, "901: a D-Legion mate");
    CHECK(approxfix_filter(leader, AF_FILTER_MATE, 0) == 0, "901: not its leader");
    CHECK(approxfix_filter(other, AF_FILTER_MATE, 0) == 0, "901: not another unit");
}
