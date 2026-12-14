/* ---- v10.6.7 E2 (DZ-BT10 fan set): columns of other units, a circle chosen in advance ------------------
 * #included by vgdd2_engine.c after display.c. Values (all others of E2's range stay free):
 *   select place 31   "an RC in the same column as the triggering unit" (DZ-BT10/092 Lurid Squeak: "call this
 *                     card to an RC in the same column as your "Disher Rockhopper""). The place resolver
 *                     0x1400b8690(player, &place, circle set) is the select-places hook; its case 3 ("same
 *                     column as this unit") adds RC + criterion 8, which the per-circle check 0x140120060
 *                     evaluates against the circle set's card +8 (its live zone 0x140116890 and owner, then
 *                     the column table 0x140126260). Place 31 = place 3 with card +8 = the resolving ability's
 *                     triggering unit: the trigger records game+0x6B0+0xD80+0x1818 (+0xC count, +0x18 0xB98
 *                     records; copied there at resolve start by 0x14031c480, read by zone 0x2e = 0x1400bf430 ->
 *                     0x1400b2610 with the same-instance test 0x14011a090: record +0xC == live +0x60), first
 *                     one still the same instance and on an RC (live +0x20 = 2..6). None -> card +8 = NULL,
 *                     which criterion 8 rejects (no circle), as place 3 does for a unit that left.
 *   zone low 0xF2     "in the same column as the unit remembered in slot 0" (any row), zone low 0xF3 the same
 *                     but back row only (DZ-BT10/024 Kandalanu "choose one of your back row grade 3 cards in
 *                     the same column as that called unit"). Slot 0 = the game's own "remembered cards" list
 *                     written by action 174 (effect +0x6C = slot; effect dispatcher case 174 0x1402f59f3:
 *                     game+0x6B0+0x2588 = array of lists, +0x2590 count; each list +0xC count, +0x18 records
 *                     built from the LIVE card by card_ref_init 0x140119920; cleared at every ability
 *                     resolution start by 0x14014c350 -> 0x14014c2b0). Applied in the zone-high hook (the
 *                     game's zone-low switch 0x1400b5f50 ignores codes above 0xA4): the query's column
 *                     reference = that unit as it is NOW (q+0x650 live card, +0x658 its instance +0x60,
 *                     +0x65c its zone +0x20, as 0x14011b9c0 / qualifier 0x88 do), q+0x61f = same column
 *                     (query_flag_checks 0x14011d5df -> 0x140126260), 0xF3 also q+0x605 = back row
 *                     (0x14011d202 -> 0x140125fc0). Slot empty or the unit not on an RC -> q+0x5fc = match
 *                     nothing. Use: effects[0] action 174 amount 0 on 0x1b0000 BEFORE the call (the chosen
 *                     list 0x1b0000 drops a card once it moved: 0x14014cb50 with the instance test), the call
 *                     after it, then a later step selects zone 0x300F3.
 *   action 450        "remember the circle chosen in this ability on the targets": status 498 through the
 *                     generic status case (like 430 / 445), value (status +0x20) = the effect amount resolved
 *                     by per_x_amount 0x1402f6780 -> resolve_number; use amount 137.
 *   dynamic 137       position (2..6) of the circle chosen in this ability (a circle select, e.g. zone 14 "one of
 *                     your opponent's RC"), from game+0x6B0+0xD80 (cleared at resolution start, ability_store_clear
 *                     0x14014c350): the activation select step select_chosen_events 0x14031b000 copies the delivered
 *                     decision's circle list (result +0x30) into the circle list +0xBC0 (+0xC count, +0x18 u32
 *                     entries player | position << 16) for EVERY circle select (0x14031b3f3; on both machines and in
 *                     replays), and only for UI request kind 0x13 (select number mode 3, select_kind_setup
 *                     0x140311a50 case 2) also sets +0xC12 (+0xC10 = player) through 0x14014ccb0 (0x14031b602).
 *                     Mode 0x15 (Schenheit's / D-BT08/035's "choose one of your opponent's RC") is kind 0x1E: list
 *                     only. 137 = +0xC12, else the last list entry's position; 0 if none. v10.6.7-v10.6.71 read only
 *                     +0xC12, so for Schenheit it was always 0, status 498 held no circle and the attack hook added
 *                     nothing (tester replay 20261108-155551_CPU: RC 4 chosen at #89, attack #97 on the VC alone;
 *                     fixed v10.6.72).
 *   status 498        the opponent's RC this unit also battles when it attacks a vanguard (DZ-BT10/028 Schenheit
 *                     Rotovisor: "choose one of your opponent's RC, until end of turn, when this unit would attack
 *                     a vanguard, this unit battles your opponent's vanguard and all of the units on the chosen
 *                     RC"). Applied when the attack is committed: the attack decision commit 0x140144f40 builds
 *                     the think result with 0x140141060(result, attacker, BOOSTER, attacked list) on its normal
 *                     path (its only caller, 0x1401454fe). v10.6.59: the second argument is the booster (NULL =
 *                     no boost: think sub-state 2 0x140144d70 stores the kind-0xA "boost" answer there; replay GV
 *                     of rk8 = [attacker, booster | 255] + [attacked...]), NOT the attack target; v10.6.7 compared
 *                     it with the attacked list and so never added anything. The target is the attacked list
 *                     itself. The status-0x80 / 0x14 / 0x48 / 0xe0 paths
 *                     (AllBattleVCAndSelectRCUnit etc.) fill the same result by hand from the same list
 *                     rbx+0x30 (CardList: +0xC count, +0x10 capacity, +0x18 live cards), status 0x80 as [units
 *                     on the chosen RCs (fighter circle list 0x140133ab0(fighter, pos, 0))..., opponent's
 *                     vanguard]. Hook = FUNCTION START of 0x140141060 (16 bytes `48 89 5C 24 08 57 C7 41 10 09
 *                     00 00 00 48 8B FA`, position independent): if the attacker has an active status 498 and
 *                     the list is exactly [the opponent's vanguard] (= the attack target, on VC), the unit on
 *                     the opponent's RC at that position (if any, not already in the list, capacity left, and
 *                     not refused by the game's "cannot be attacked by" test 0x140118ca0(unit, attacker) = 1,
 *                     which the hand-built paths apply to every unit, 0x14014536b) is put in front, giving the
 *                     same [RC unit, VC] list as status 0x80 with that RC. Nothing
 *                     after the commit reads the status kind except the field visual (0x140352b80 via
 *                     0x14014df60, which also handles a multi-unit list of a normal attack): the battle uses
 *                     the list. So: the RC is chosen at placement, no prompt at the attack, and the unit can
 *                     still attack a rear-guard normally (then nothing is added).
 *   numbers 138, actions 451-453, status 499, places 32-35, zone lows 0xF4/0xF5, events 490-492, conditions
 *   1016-1018: reserved for E2, unused.
 * Everything runs under GUARDED; the hook is memcmp-checked at install (missing -> logged, the attack stays normal). */
#define E2_PLACE_TRIGGER_COLUMN  31
#define E2_ZONE_SLOT0_COLUMN     0xF2
#define E2_ZONE_SLOT0_COLUMN_BACK 0xF3
#define E2_ACT_REMEMBER_CIRCLE   450
#define E2_K_CHOSEN_RC           498
#define E2_NUM_CHOSEN_CIRCLE     137
#define E2_HIST(g)               ((g) + 0x6B0)
#define E2_CUR(g)                ((g) + 0x6B0 + 0xD80)   /* the resolving ability's own history */

typedef void (*AtkFillFn)(void *result, uint8_t *attacker, uint8_t *booster, uint8_t *list);
typedef void *(*FieldUnitFn)(void *fighter, uint16_t pos, int32_t index);   /* 0x140133ab0: card on a circle */
typedef uint8_t (*E2NoAttackFn)(void *unit, void *attacker);   /* 0x140118ca0: 1 = unit cannot be attacked by attacker */
static FieldUnitFn field_unit;
static AtkFillFn atkfill_orig;
static E2NoAttackFn e2_cannot_attack;
static int e2_logs;

static int e2_on_rc(uint8_t *live) { return live && CARD_ZONE(live) >= 2 && CARD_ZONE(live) <= 6; }

/* The resolving ability's triggering unit, still the same instance and on an RC (NULL if none). */
static uint8_t *e2_trigger_unit(void)
{
    uint8_t *g = game(), *cur, *recs;
    int i, n;
    if (!g) return NULL;
    cur = E2_CUR(g);
    n = *(int32_t *)(cur + 0x1818 + 0xC);
    recs = *(uint8_t **)(cur + 0x1818 + 0x18);
    if (n <= 0 || n > 0xB8 || !recs) return NULL;
    for (i = 0; i < n; i++) {
        uint8_t *rec = recs + (size_t)i * REC_SIZE, *live = (uint8_t *)LIVE(rec);
        if (live && *(uint32_t *)(rec + 0xC) == FC_VERSION(live) && e2_on_rc(live)) return live;
    }
    return NULL;
}

/* Live card of the first card remembered in slot `slot` (action 174), or NULL. */
static uint8_t *e2_slot_card(int slot)
{
    uint8_t *g = game(), *h, **lists, *list;
    if (!g) return NULL;
    h = E2_HIST(g);
    if (slot < 0 || slot >= *(int32_t *)(h + 0x2590)) return NULL;
    lists = *(uint8_t ***)(h + 0x2588);
    list = lists ? lists[slot] : NULL;
    if (!list || *(int32_t *)(list + 0xC) <= 0 || !*(uint8_t **)(list + 0x18)) return NULL;
    return (uint8_t *)LIVE(*(uint8_t **)(list + 0x18));
}

/* Position of the attacker's active status 498 (the RC chosen when it was placed), 0 if none. */
static int e2_chosen_rc(uint8_t *card)
{
    int i, n;
    uint8_t *d;
    if (!card) return 0;
    n = *(int32_t *)(card + 0x74);
    d = *(uint8_t **)(card + 0x80);
    if (n <= 0 || n > 0x400 || !d) return 0;
    for (i = 0; i < n; i++, d += STATUS_SIZE)
        if (d[0x38] && *(int32_t *)(d + 0x1C) == E2_K_CHOSEN_RC) {
            int32_t pos = *(int32_t *)(d + 0x20);
            if (pos >= 2 && pos <= 6) return pos;
        }
    return 0;
}

/* select place 31 (place hook); places 32-35 are reserved and left to the game */
static int e2_place(uint16_t player, int16_t *place, uint8_t *cs, uint64_t *ret)
{
    int16_t p = 3;                                  /* the game's "same column as this unit" */
    uint8_t *unit = NULL;
    if (!place || *place != E2_PLACE_TRIGGER_COLUMN || !cs) return 0;
    GUARDED("place 31", unit = e2_trigger_unit());
    *(void **)(cs + 8) = unit;                      /* NULL: criterion 8 matches no circle */
    *ret = place_orig(player, &p, cs);
    if (e2_logs++ < 40) elog("place 31: triggering unit %u in zone %d", unit ? FC_ID(unit) : 0, unit ? CARD_ZONE(unit) : 0);
    return 1;
}

/* zone lows 0xF2/0xF3 (zone-high hook, after the game's zones) */
static void e2_zone_low(uint8_t *sel, uint8_t *q)
{
    uint16_t low = *(uint16_t *)sel;
    uint8_t *unit;
    if (low != E2_ZONE_SLOT0_COLUMN && low != E2_ZONE_SLOT0_COLUMN_BACK) return;
    unit = e2_slot_card(0);
    if (!e2_on_rc(unit)) {
        q[0x5FC] = 1;                               /* match nothing */
        return;
    }
    *(void **)(q + 0x650) = unit;
    *(uint32_t *)(q + 0x658) = FC_VERSION(unit);
    *(uint16_t *)(q + 0x65C) = CARD_ZONE(unit);
    q[0x61F] = 1;                                   /* same column as the reference */
    if (low == E2_ZONE_SLOT0_COLUMN_BACK) q[0x605] = 1;   /* back row */
}

/* Position of the circle chosen in the resolving ability: +0xC12 (request kind 0x13) or the last entry of the circle
 * list +0xBC0 (every other circle select, e.g. mode 0x15 = kind 0x1E); 0 if none. */
static int e2_chosen_circle(uint8_t *cur)
{
    int pos = *(uint16_t *)(cur + 0xC12), n = *(int32_t *)(cur + 0xBC0 + 0xC);
    const uint32_t *d = *(const uint32_t **)(cur + 0xBC0 + 0x18);
    if (!pos && n > 0 && n <= 0x40 && d) pos = (int)(d[n - 1] >> 16);
    return pos;
}

/* dynamic 137 (numbers hook) */
static int e2_number(void *ctx, int value)
{
    int r = 0;
    (void)ctx;
    GUARDED("number 137", {
        uint8_t *g = game();
        if (value == E2_NUM_CHOSEN_CIRCLE && g) r = e2_chosen_circle(E2_CUR(g));
    })
    if (value == E2_NUM_CHOSEN_CIRCLE && e2_logs++ < 40) elog("number 137: chosen circle position %d", r);
    return r;
}

/* status 498: add the unit on the chosen RC to a committed attack on the opponent's vanguard (0x140141060 hook).
 * The attack target is the attacked list itself ([target] for a normal attack); the fill's second argument is the
 * booster, so it is not used here (v10.6.59). */
static void e2_add_chosen_rc(uint8_t *attacker, uint8_t *list)
{
    uint8_t *g = game(), *f, *unit, *vc, **d;
    int pos, n, cap;
    uint16_t opp;
    if (!g || !attacker || !list) return;
    pos = e2_chosen_rc(attacker);
    if (!pos) return;
    n = *(int32_t *)(list + 0xC);
    cap = *(int32_t *)(list + 0x10);
    d = *(uint8_t ***)(list + 0x18);
    vc = (n == 1 && d) ? d[0] : NULL;
    if (!vc || !card_on_vc(vc)) {                   /* only "attacks a vanguard": a rear-guard attack stays normal */
        if (e2_logs++ < 40) elog("status 498: card %u attacks %d unit(s), not a vanguard alone: RC %d not added", FC_ID(attacker), n, pos);
        return;
    }
    opp = card_owner(vc);
    if (opp > 1 || opp == card_owner(attacker)) return;
    f = (uint8_t *)fighter_of(g + (opp + 0x1C) * 0x38);
    unit = f ? (uint8_t *)field_unit(f, (uint16_t)pos, 0) : NULL;
    if (!unit || unit == vc) {
        if (e2_logs++ < 40) elog("status 498: card %u attacks the vanguard, the opponent's RC %d is empty", FC_ID(attacker), pos);
        return;
    }
    if (!e2_cannot_attack || e2_cannot_attack(unit, attacker)) {   /* as the game's own multi-target paths filter */
        if (e2_logs++ < 40) elog("status 498: card %u cannot attack card %u on the opponent's RC %d", FC_ID(attacker), FC_ID(unit), pos);
        return;
    }
    if (cap < 2) { if (e2_logs++ < 40) elog("status 498: attacked list full (capacity %d), RC %d not added", cap, pos); return; }
    d[1] = vc;                                      /* [unit on the chosen RC, vanguard], as status 0x80 builds it */
    d[0] = unit;
    *(int32_t *)(list + 0xC) = 2;
    if (e2_logs++ < 40) elog("status 498: card %u also battles card %u on the opponent's RC %d", FC_ID(attacker), FC_ID(unit), pos);
}

static void atkfill_hook(void *result, uint8_t *attacker, uint8_t *booster, uint8_t *list)
{
    GUARDED("status 498 chosen RC", e2_add_chosen_rc(attacker, list));
    GUARDED("DZ-BT11 E3 Superbia battles", bt11e3_attack_list(attacker, booster, list));   /* DZ-BT11 E3 */
    atkfill_orig(result, attacker, booster, list);
}

static void install_dzbt10_e2(void)
{
    static const uint8_t fill_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0xC7, 0x41, 0x10, 0x09, 0x00, 0x00, 0x00,
                                         0x48, 0x8B, 0xFA};
    static const uint8_t caller_bytes[] = {0x4C, 0x8D, 0x4B, 0x30, 0x4D, 0x8B, 0xC4, 0x49, 0x8B, 0xD5, 0x48, 0x8B, 0xC8,
                                           0xE8};
    static const uint8_t noatk_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x18, 0x57, 0x48, 0x83, 0xec, 0x20, 0x48, 0x8b, 0xfa,
                                          0x48, 0x8b, 0xd9};                                      /* 0x140118ca0 */
    field_unit = (FieldUnitFn)RVA(0x140133ab0);
    if (memcmp(RVA(0x140118ca0), noatk_bytes, sizeof noatk_bytes) == 0) e2_cannot_attack = (E2NoAttackFn)RVA(0x140118ca0);
    else elog("E2: unexpected bytes at 0x140118ca0 (cannot be attacked by), status 498 adds no unit");
    /* the only caller: lea r9,[rbx+0x30]; mov r8,r12; mov rdx,r13; mov rcx,rax; call 0x140141060 */
    if (memcmp(RVA(0x1401454f1), caller_bytes, sizeof caller_bytes) != 0) {
        elog("E2: unexpected bytes at the attack commit 0x1401454f1, status 498 hook NOT installed");
        return;
    }
    atkfill_orig = (AtkFillFn)hook("attack result fill (status 498)", RVA(0x140141060), fill_bytes, sizeof fill_bytes,
                                   (void *)atkfill_hook);
}

/* ---- self test ------------------------------------------------------------------------------------- */
static int t_e2_place_seen;
static void *t_e2_cs_card;
static uint64_t t_e2_place_orig(uint16_t pl, int16_t *place, uint8_t *cs)
{
    (void)pl; t_e2_place_seen = *place; t_e2_cs_card = *(void **)(cs + 8); return 7;
}
static uint64_t t_e2_zh_orig(uint16_t player, void *ctx, void *a3, uint8_t *sel, uint8_t *q)
{
    (void)player; (void)ctx; (void)a3; (void)sel; (void)q; return 4;
}
static uint8_t *t_e2_fighters[2], *t_e2_rc_unit[2][8];
static int t_e2_fill_calls, t_e2_fill_n;
static uint8_t *t_e2_fill_list0;
static void *t_e2_fighter(void *slot)
{
    ptrdiff_t i = ((uint8_t *)slot - g_test_game) / 0x38 - 0x1C;
    return (i == 0 || i == 1) ? t_e2_fighters[i] : NULL;
}
static void *t_e2_field_unit(void *fighter, uint16_t pos, int32_t index)
{
    int side = fighter == t_e2_fighters[1];
    return (index == 0 && pos < 8) ? t_e2_rc_unit[side][pos] : NULL;
}
static uint16_t t_e2_owner(void *card) { return FC_PLAYER(card); }
static uint8_t *t_e2_fill_booster, *t_e2_protected;
static void t_e2_fill_orig(void *result, uint8_t *attacker, uint8_t *booster, uint8_t *list)
{
    (void)result; (void)attacker;
    t_e2_fill_calls++; t_e2_fill_n = *(int32_t *)(list + 0xC); t_e2_fill_list0 = (*(uint8_t ***)(list + 0x18))[0];
    t_e2_fill_booster = booster;
}
static uint8_t t_e2_cannot_attack(void *unit, void *attacker) { (void)attacker; return unit == t_e2_protected; }
static void *t_e2_eff_orig(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *tg, void *ad)
{
    (void)x; (void)a; (void)b; (void)c; (void)row; (void)eff; (void)tg; (void)ad; return (void *)1;
}
static void *t_e2_status_apply(void *x, uint16_t a, void *tg, void *rec) { (void)x; (void)a; (void)tg; (void)rec; return (void *)2; }

static void self_test_dzbt10_e2(void)
{
    static uint8_t g[0x4000], unit[0x100], other[0x100], called[0x100], recs[2 * REC_SIZE], slot0[0x20], slotrec[REC_SIZE],
        cs[0x40], q[0x700], sel[0x30], eff[0x90], st[2 * STATUS_SIZE], f0[0x40], f1[0x40], vc1[0x100], rg1[0x100],
        list[0x20], result[0x40];
    static uint8_t *slots[2], *data[4];
    PlaceFn pl0 = place_orig; ZoneHighFn zh0 = zonehigh_orig; EffFn e0 = eff_orig; StatusApplyFn sa0 = status_apply;
    FighterFn fo0 = fighter_of; FieldUnitFn fu0 = field_unit; OwnerFn ow0 = card_owner; AtkFillFn af0 = atkfill_orig;
    E2NoAttackFn na0 = e2_cannot_attack;
    uint8_t *cur = E2_CUR(g), *h = E2_HIST(g);
    int16_t place;

    CHECK(atkfill_orig && RVA(0x140141060)[0] == 0xFF && field_unit == (FieldUnitFn)RVA(0x140133ab0),
          "E2: attack result fill 0x140141060 hooked (its only caller 0x1401454f1 matches)");
    CHECK(e2_cannot_attack == (E2NoAttackFn)RVA(0x140118ca0), "E2: 'cannot be attacked by' test 0x140118ca0 verified");
    place_orig = t_e2_place_orig; zonehigh_orig = t_e2_zh_orig; eff_orig = t_e2_eff_orig; status_apply = t_e2_status_apply;
    memset(g, 0, sizeof g);
    g_test_game = g;

    /* place 31: the triggering unit's column (record list +0x1818 of the resolving ability's history) */
    memset(unit, 0, sizeof unit); memset(other, 0, sizeof other); memset(recs, 0, sizeof recs);
    CARD_ZONE(unit) = 3; FC_VERSION(unit) = 7; *(uint32_t *)(unit + 0x18) = 8883;
    CARD_ZONE(other) = 11; FC_VERSION(other) = 2;
    LIVE(recs) = other; *(uint32_t *)(recs + 0xC) = 2;                       /* a drop card: not on an RC */
    LIVE(recs + REC_SIZE) = unit; *(uint32_t *)(recs + REC_SIZE + 0xC) = 7;
    *(int32_t *)(cur + 0x1818 + 0xC) = 2; *(uint8_t **)(cur + 0x1818 + 0x18) = recs;
    memset(cs, 0, sizeof cs); *(void **)(cs + 8) = other;
    place = 31;
    CHECK(place_hook(0, &place, cs) == 7 && t_e2_place_seen == 3 && t_e2_cs_card == unit && *(void **)(cs + 8) == unit,
          "place 31 = place 3 (same column) for the triggering unit on an RC");
    *(uint32_t *)(recs + REC_SIZE + 0xC) = 6;                                /* it moved since (new instance) */
    CHECK(place_hook(0, &place, cs) == 7 && t_e2_place_seen == 3 && t_e2_cs_card == NULL,
          "place 31: a triggering unit that moved -> no reference card (no circle)");
    *(uint32_t *)(recs + REC_SIZE + 0xC) = 7; CARD_ZONE(unit) = 11;
    CHECK(place_hook(0, &place, cs) == 7 && t_e2_cs_card == NULL, "place 31: triggering unit no longer on an RC -> no circle");
    CARD_ZONE(unit) = 3;
    *(int32_t *)(cur + 0x1818 + 0xC) = 0;
    CHECK(place_hook(0, &place, cs) == 7 && t_e2_cs_card == NULL, "place 31: no triggering card -> no circle");
    place = 32;
    CHECK(place_hook(0, &place, cs) == 7 && t_e2_place_seen == 32, "place 32 (reserved) is left to the game");
    place = 3;
    CHECK(place_hook(0, &place, cs) == 7 && t_e2_place_seen == 3, "place 3 still the game's");

    /* zone low 0xF3: slot 0 (action 174) unit's column, back row */
    memset(called, 0, sizeof called); memset(slotrec, 0, sizeof slotrec); memset(slot0, 0, sizeof slot0);
    CARD_ZONE(called) = 4; FC_VERSION(called) = 9;
    LIVE(slotrec) = called; POS(slotrec) = 9;                                /* remembered while in hand */
    *(int32_t *)(slot0 + 0xC) = 1; *(uint8_t **)(slot0 + 0x18) = slotrec;
    slots[0] = slot0; slots[1] = NULL;
    *(uint8_t ***)(h + 0x2588) = slots; *(int32_t *)(h + 0x2590) = 2;
    memset(sel, 0, sizeof sel); memset(q, 0, sizeof q);
    *(uint16_t *)sel = 0xF3; *(uint16_t *)(sel + 2) = 3;
    CHECK(zonehigh_hook(0, NULL, NULL, sel, q) == 4 && *(void **)(q + 0x650) == called && *(uint32_t *)(q + 0x658) == 9 &&
          *(uint16_t *)(q + 0x65C) == 4 && q[0x61F] == 1 && q[0x605] == 1 && q[0x5FC] == 0,
          "zone 0x300F3: RC zones + same column as the remembered unit where it is now + back row");
    memset(q, 0, sizeof q); *(uint16_t *)sel = 0xF2;
    CHECK(zonehigh_hook(0, NULL, NULL, sel, q) == 4 && *(void **)(q + 0x650) == called && q[0x61F] == 1 && q[0x605] == 0,
          "zone low 0xF2: same column, any row");
    memset(q, 0, sizeof q); *(uint16_t *)sel = 0xF3; CARD_ZONE(called) = 9;
    CHECK(zonehigh_hook(0, NULL, NULL, sel, q) == 4 && q[0x5FC] == 1 && q[0x61F] == 0,
          "zone low 0xF3: remembered card not on an RC (nothing was called) -> match nothing");
    memset(q, 0, sizeof q); CARD_ZONE(called) = 4; *(int32_t *)(slot0 + 0xC) = 0;
    CHECK(zonehigh_hook(0, NULL, NULL, sel, q) == 4 && q[0x5FC] == 1, "zone low 0xF3: slot 0 empty -> match nothing");
    memset(q, 0, sizeof q); *(int32_t *)(h + 0x2590) = 0; *(int32_t *)(slot0 + 0xC) = 1;
    CHECK(zonehigh_hook(0, NULL, NULL, sel, q) == 4 && q[0x5FC] == 1, "zone low 0xF3: no slots -> match nothing");
    memset(q, 0, sizeof q); *(uint16_t *)sel = 0x08;
    CHECK(zonehigh_hook(0, NULL, NULL, sel, q) == 4 && q[0x5FC] == 0 && q[0x61F] == 0 && *(void **)(q + 0x650) == NULL,
          "zone low 8 untouched (the game's qualifier)");

    /* action 450 -> status 498 (generic status case), amount 137 = the chosen circle */
    memset(eff, 0, sizeof eff);
    *(int16_t *)(eff + 0x68) = 450;
    CHECK(status_of_effect(eff) == E2_K_CHOSEN_RC && eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)2,
          "action 450 -> status 498 through the generic status case");
    *(int16_t *)(eff + 0x68) = 451;
    CHECK(status_of_effect(eff) == -1 && eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)1,
          "action 451 (reserved): no status, the game's dispatcher");
    *(uint16_t *)(cur + 0xC10) = 1; *(uint16_t *)(cur + 0xC12) = 5;
    CHECK(resolve_hook(NULL, 137, NULL, NULL) == 5, "number 137 = position of the circle chosen in this ability (kind 0x13: +0xC12)");
    *(uint16_t *)(cur + 0xC12) = 0;
    CHECK(resolve_hook(NULL, 137, NULL, NULL) == 0, "number 137 = 0 when no circle was chosen");
    {   /* v10.6.72: select mode 0x15 (kind 0x1E, Schenheit) stores the choice in the circle list +0xBC0 instead */
        static uint32_t circles[2];
        circles[0] = 1u | (3u << 16); circles[1] = 1u | (4u << 16);      /* opponent (player 1) RC 3, then RC 4 */
        *(int32_t *)(cur + 0xBC0 + 0xC) = 1; *(uint32_t **)(cur + 0xBC0 + 0x18) = circles;
        CHECK(resolve_hook(NULL, 137, NULL, NULL) == 3, "number 137 = position from the circle list (kind 0x1E, replay 20261108-155551 #89)");
        *(int32_t *)(cur + 0xBC0 + 0xC) = 2;
        CHECK(resolve_hook(NULL, 137, NULL, NULL) == 4, "number 137 = the LAST circle of the list");
        *(uint16_t *)(cur + 0xC12) = 6;
        CHECK(resolve_hook(NULL, 137, NULL, NULL) == 6, "number 137: +0xC12 (kind 0x13) wins when set");
        *(uint16_t *)(cur + 0xC12) = 0; *(int32_t *)(cur + 0xBC0 + 0xC) = 0;
        CHECK(resolve_hook(NULL, 137, NULL, NULL) == 0, "number 137 = 0 with an empty circle list");
        *(int32_t *)(cur + 0xBC0 + 0xC) = 1; *(uint32_t **)(cur + 0xBC0 + 0x18) = NULL;
        CHECK(resolve_hook(NULL, 137, NULL, NULL) == 0, "number 137 = 0 when the list has no storage");
        *(int32_t *)(cur + 0xBC0 + 0xC) = 0;
    }

    /* status 498: a committed attack on the opponent's vanguard also battles the unit on the chosen RC */
    fighter_of = t_e2_fighter; field_unit = t_e2_field_unit; card_owner = t_e2_owner; atkfill_orig = t_e2_fill_orig;
    t_e2_fighters[0] = f0; t_e2_fighters[1] = f1;
    memset(t_e2_rc_unit, 0, sizeof t_e2_rc_unit);
    memset(st, 0, sizeof st); memset(unit, 0, sizeof unit); memset(vc1, 0, sizeof vc1); memset(rg1, 0, sizeof rg1);
    FC_PLAYER(unit) = 0; CARD_ZONE(unit) = 3;
    FC_PLAYER(vc1) = 1; CARD_ZONE(vc1) = 1;
    FC_PLAYER(rg1) = 1; CARD_ZONE(rg1) = 4; *(uint32_t *)(rg1 + 0x18) = 777;
    t_e2_rc_unit[1][4] = rg1;
    *(int32_t *)(st + 0x1C) = E2_K_CHOSEN_RC; st[0x38] = 0; *(int32_t *)(st + 0x20) = 6;        /* inactive entry */
    *(int32_t *)(st + STATUS_SIZE + 0x1C) = E2_K_CHOSEN_RC; st[STATUS_SIZE + 0x38] = 1; *(int32_t *)(st + STATUS_SIZE + 0x20) = 4;
    *(int32_t *)(unit + 0x74) = 2; *(uint8_t **)(unit + 0x80) = st;
#define T_E2_LIST(n, cap, a0, a1) do { memset(list, 0, sizeof list); data[0] = (a0); data[1] = (a1);         *(int32_t *)(list + 0xC) = (n); *(int32_t *)(list + 0x10) = (cap); *(uint8_t ***)(list + 0x18) = data; t_e2_fill_calls = 0; } while (0)
    /* the fill's 2nd argument is the BOOSTER (NULL = no boost), as 0x1401454fe passes it: v10.6.7 took it for the
       target and so never added the RC (replay 20261105-220542_CPU #101: rk8 [Schenheit, none] + [VC] only) */
    e2_cannot_attack = t_e2_cannot_attack; t_e2_protected = NULL;
    memset(other, 0, sizeof other); FC_PLAYER(other) = 0; CARD_ZONE(other) = 6;             /* a booster behind it */
    T_E2_LIST(1, 4, vc1, NULL);
    atkfill_hook(result, unit, NULL, list);
    CHECK(t_e2_fill_calls == 1 && t_e2_fill_n == 2 && data[0] == rg1 && data[1] == vc1 && t_e2_fill_list0 == rg1 &&
          t_e2_fill_booster == NULL,
          "status 498: unboosted attack on the vanguard battles [the unit on the chosen RC, the vanguard] (status 0x80's order)");
    T_E2_LIST(1, 4, vc1, NULL);
    atkfill_hook(result, unit, other, list);
    CHECK(t_e2_fill_calls == 1 && t_e2_fill_n == 2 && data[0] == rg1 && data[1] == vc1 && t_e2_fill_booster == other,
          "status 498: boosted attack on the vanguard -> same list, the booster passed on unchanged");
    T_E2_LIST(1, 4, rg1, NULL);
    atkfill_hook(result, unit, NULL, list);
    CHECK(t_e2_fill_calls == 1 && t_e2_fill_n == 1 && data[0] == rg1, "status 498: an attack on a rear-guard stays a normal attack");
    T_E2_LIST(1, 4, rg1, NULL);
    atkfill_hook(result, unit, other, list);
    CHECK(t_e2_fill_calls == 1 && t_e2_fill_n == 1 && data[0] == rg1, "status 498: a boosted attack on a rear-guard stays normal");
    t_e2_protected = rg1;
    T_E2_LIST(1, 4, vc1, NULL);
    atkfill_hook(result, unit, NULL, list);
    CHECK(t_e2_fill_calls == 1 && t_e2_fill_n == 1 && data[0] == vc1,
          "status 498: the unit on the chosen RC cannot be attacked (0x140118ca0 = 1) -> only the vanguard");
    t_e2_protected = NULL;
    t_e2_rc_unit[1][4] = NULL;
    T_E2_LIST(1, 4, vc1, NULL);
    atkfill_hook(result, unit, NULL, list);
    CHECK(t_e2_fill_calls == 1 && t_e2_fill_n == 1 && data[0] == vc1, "status 498: the chosen RC is empty -> only the vanguard");
    t_e2_rc_unit[1][4] = rg1;
    T_E2_LIST(1, 1, vc1, NULL);
    atkfill_hook(result, unit, NULL, list);
    CHECK(t_e2_fill_calls == 1 && t_e2_fill_n == 1 && data[0] == vc1, "status 498: no list capacity -> unchanged");
    T_E2_LIST(2, 4, rg1, vc1);
    atkfill_hook(result, unit, NULL, list);
    CHECK(t_e2_fill_calls == 1 && t_e2_fill_n == 2 && data[0] == rg1 && data[1] == vc1, "status 498: a list of two is left alone");
    T_E2_LIST(0, 4, NULL, NULL);
    data[0] = NULL;
    atkfill_hook(result, unit, NULL, list);
    CHECK(t_e2_fill_calls == 1 && t_e2_fill_n == 0, "status 498: an empty attacked list is left alone");
    data[0] = vc1;
    FC_PLAYER(vc1) = 0;
    T_E2_LIST(1, 4, vc1, NULL);
    atkfill_hook(result, unit, NULL, list);
    CHECK(t_e2_fill_n == 1, "status 498: not the opponent's vanguard -> unchanged");
    FC_PLAYER(vc1) = 1;
    e2_cannot_attack = NULL;
    T_E2_LIST(1, 4, vc1, NULL);
    atkfill_hook(result, unit, NULL, list);
    CHECK(t_e2_fill_n == 1, "status 498: 0x140118ca0 not verified at install -> nothing added");
    e2_cannot_attack = t_e2_cannot_attack;
    st[STATUS_SIZE + 0x38] = 0;
    T_E2_LIST(1, 4, vc1, NULL);
    atkfill_hook(result, unit, NULL, list);
    CHECK(t_e2_fill_calls == 1 && t_e2_fill_n == 1, "no active status 498 (any other attacker) -> unchanged, the game's fill runs");
#undef T_E2_LIST

    g_test_game = NULL;
    place_orig = pl0; zonehigh_orig = zh0; eff_orig = e0; status_apply = sa0;
    fighter_of = fo0; field_unit = fu0; card_owner = ow0; atkfill_orig = af0; e2_cannot_attack = na0;
    memset(unit, 0, sizeof unit);
    CHECK(((ResolveFn)RVA(0x1403175e0))(unit, 138, NULL, NULL) == 138, "number 138 (reserved) through the trampoline unchanged");
}
