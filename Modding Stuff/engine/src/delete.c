/* ---- v10.6.95: Link Joker "delete" (delete.c, ours; BT16 vintage set, 2026-11-07) ---------------------------------
 * #included from vgdd2_engine.c after legion.c (uses game, TURN_NO, fire_event, rec_init, card_owner, CARD_ZONE, FC_ID,
 * OWNER, LIVE, GUARDED, CHECK, elog, g_test_game). NOT INSTALLED: written for vintage_bt16, which the user keeps out of the
 * game for now and checks in vgsim only (vgsim mirrors these numbers).
 *
 * BT16 Juxtapose Deletor, Zaele / Daunting Deletor, Oksizz / Squirm Deletor, Lourelou: "delete all of your opponent's
 * vanguards (the deleted unit is turned face down, its power becomes 0 and it loses all text; it turns face up at the end of
 * the owner's turn)". The game has the parts as statuses: the rows put 203 ChangeBasePower 0, 197 LostContAbility and 300
 * LostAutoAbility on the opponent's vanguards (0x2000e) with duration 4 (until the end of the opponent's next turn = the
 * owner's turn) in one step, then this module's action in the next step:
 *   action 905     the targets (the opponent's vanguards) are noted as deleted until the end of their owner's next turn
 *                  (the owner's turn number: this turn + 1 when the effect's player is the turn player), and event 909 is
 *                  fired to the effect's player with each deleted card's record.
 *   event 909      "when your opponent's vanguard is deleted" (BT16/050 Igor, BT16/120 Progue): the event card belongs to
 *                  the holder's opponent.
 *   condition 1065 "if your opponent has a deleted vanguard" (BT16/046, 048, 116, 124, 009 #1): a noted card of the
 *                  condition player's opponent is still on VC (zone 1) and its turn has not ended.
 * v10.6.110: a deleted vanguard's abilities (ACT too: Legion, CB ACTs) cannot be used. The game asks every ability
 *                  "can it be used now" through one function, ability vf 0x1400ac6d0(ability, context: +4 player,
 *                  +0xD0 live card, ...) (it runs the ACT-only check vf+0x78 and the costs-payable vf30 0x1400ac100);
 *                  it answers no while the context's card is a deleted vanguard.
 * v10.6.111 (user 2026-11-09: "when you delete a unit it's supposed to go face down as the rules say"): the deleted card
 *                  loses the game's face-up card flag (0x5C bit 0x2, the one the field draw pass 0x1403437f0 tests through
 *                  0x1401184e0 and a locked card lacks), set through the game's own flag setter (card_flag_hook, our
 *                  replacement of 0x1401198c0), and gets it back at the end of its owner's turn (event 70 of that player,
 *                  from the fire hook) - also when it has left VC by then (ridden over: the card in the soul).
 * v10.6.131 (user 2026-11-10: "it does not let you see what card it is ... it's public knowledge"): the game hides another
 *                  player's face-down card on VC from the card detail (card_visible_to 0x1401271e0: face down and zone 1 /
 *                  14 / 18 = not visible; a locked rear-guard is on RC, so it shows). A noted deleted card is always
 *                  visible there: only its text and power are lost, not its identity. View only (detail panel, lists).
 * v10.6.139 (official Q857 / Q880, 2026-11-12): deleting an already deleted vanguard does nothing: no new note, no event 909
 *                  (Peeling Deletor, Progue BT16/120 triggers once however often Oksizz's ACT is used).
 *                  The author's privhands.c already detours that function, so its hook asks delete_noted. */
#define DEL_FACE_UP 0x2

#define DEL_ACTION 905
#define DEL_EVENT 909
#define DEL_COND 1065
#define DEL_MAX 4

static struct { void *card; uint16_t owner; int32_t until; } g_del[DEL_MAX];

static void delete_fight_reset(void) { memset(g_del, 0, sizeof g_del); }

static void delete_face(void *card, int up)          /* v10.6.111: the game's face-up card flag, through its setter */
{
    card_flag_hook((uint8_t *)card, DEL_FACE_UP, (uint8_t)(up ? 1 : 0));
}

/* event 70 (end of turn) of `player` from the fire hook: that player's deleted vanguards turn face up again (and are
 * forgotten: their "until" turn is this one). */
static void delete_turn_end(uint16_t player)
{
    int k;
    for (k = 0; k < DEL_MAX; k++)
        if (g_del[k].card && g_del[k].owner == (player & 1)) {
            delete_face(g_del[k].card, 1);
            elog("delete: card %u of player %u face up again (end of its owner's turn)", FC_ID(g_del[k].card), player & 1);
            g_del[k].card = NULL;
        }
}

/* the card is a deleted vanguard: noted, still on VC, its owner's turn not over */
static int delete_is_deleted(const void *card)
{
    uint8_t *g = game();
    int k;
    for (k = 0; card && g && k < DEL_MAX; k++)
        if (g_del[k].card == card && g_del[k].until >= TURN_NO(g) && CARD_ZONE(g_del[k].card) == 1) return 1;
    return 0;
}

typedef uint8_t (*AbUsableFn)(uint8_t *ab, uint8_t *ctx, void *a3, void *a4);
static AbUsableFn ab_usable_orig;
static uint8_t ab_usable_hook(uint8_t *ab, uint8_t *ctx, void *a3, void *a4)
{
    int deleted = 0;
    GUARDED("delete: ability usable", deleted = ctx && delete_is_deleted(LIVE(ctx)));
    return deleted ? 0 : ab_usable_orig(ab, ctx, a3, a4);
}

/* v10.6.131: the card is noted as deleted (asked by privhands.c's card_visible_to hook, the one detour of that function) */
static int delete_noted(const void *card)
{
    int k, noted = 0;
    for (k = 0; card && k < DEL_MAX; k++) noted |= g_del[k].card == card;
    return noted;
}

/* action 905 from eff_hook: `player` = the effect's player */
static void delete_effect(uint16_t player, uint8_t *targets)
{
    GUARDED("action 905", {
        uint8_t *g = game();
        int n = targets ? *(int32_t *)(targets + 0xC) : 0;
        void **d = targets ? *(void ***)(targets + 0x18) : NULL;
        int i, k;
        uint8_t rec[REC_SIZE];
        for (i = 0; d && g && i < n && i < DEL_MAX; i++) {
            uint16_t owner;
            if (!d[i]) continue;
            if (delete_is_deleted(d[i])) continue;                    /* Q857 / Q880: deleting a deleted unit does nothing (no event 909) */
            owner = card_owner(d[i]) & 1;
            for (k = 0; k < DEL_MAX && g_del[k].card && g_del[k].card != d[i]; k++) {}
            if (k == DEL_MAX) k = 0;
            g_del[k].card = d[i];
            g_del[k].owner = owner;
            g_del[k].until = TURN_NO(g) + (owner != (player & 1) ? 1 : 0);
            elog("delete: card %u of player %u deleted until the end of turn %d (action 905)", FC_ID(d[i]), owner, g_del[k].until);
            delete_face(d[i], 0);                                     /* v10.6.111: turned face down */
            if (fire_event && rec_init) {
                rec_init(rec, d[i]);
                fire_event(player & 1, DEL_EVENT, rec);
            }
        }
    })
}

/* condition 1065 from cond_hook: the context player's opponent has a deleted vanguard */
static uint8_t delete_condition(void *ctx)
{
    uint8_t r = 0;
    GUARDED("condition 1065", {
        uint8_t *g = game();
        uint16_t player = ctx ? *(uint16_t *)((uint8_t *)ctx + 4) : 2;
        int k;
        for (k = 0; g && player <= 1 && k < DEL_MAX && !r; k++)
            r = (uint8_t)(g_del[k].card && g_del[k].owner != player && g_del[k].until >= TURN_NO(g) &&
                          CARD_ZONE(g_del[k].card) == 1);
    })
    return r;
}

/* event 909 from disp_hook: the event card (a deleted vanguard) is the holder's opponent's */
static uint8_t delete_dispatch(uint8_t *self, uint8_t *extra)
{
    uint8_t r = 0;
    GUARDED("event 909 trigger", { r = (uint8_t)(self && extra && OWNER(self) <= 1 && OWNER(extra) <= 1 && OWNER(self) != OWNER(extra)); })
    return r;
}

static void install_delete(void)
{
    static const uint8_t usable_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x6c, 0x24, 0x10, 0x48, 0x89, 0x74,
                                           0x24, 0x18};
    ab_usable_orig = (AbUsableFn)hook("ability usable (delete)", RVA(0x1400ac6d0), usable_bytes, sizeof usable_bytes,
                                      (void *)ab_usable_hook);
    elog("v10.6.95 delete: action 905, condition 1065, event 909 on; v10.6.110 deleted vanguards' abilities %s",
         ab_usable_orig ? "unusable" : "NOT blocked (hook failed)");
}

/* ---- self test -------------------------------------------------------------------------------------------- */

static int dl_t_fires, dl_t_player, dl_t_ev;
static void dl_t_fire(uint16_t p, uint16_t ev, uint8_t *card) { (void)card; dl_t_fires++; dl_t_player = p; dl_t_ev = ev; }
static uint16_t dl_t_owner1(void *card) { (void)card; return 1; }
static void *dl_t_rec_init(uint8_t *dst, void *live) { (void)live; memset(dst, 0, 0x40); return dst; }

static void self_test_delete(void)
{
    static uint8_t g[0x4000], tl[0x20], vg[0x100], ctx[REC_SIZE], self[REC_SIZE], extra[REC_SIZE];
    static void *d[1];
    uint8_t *tg0 = g_test_game;
    FireFn fe0 = fire_event;
    OwnerFn ow0 = card_owner;
    RecInitFn ri0 = rec_init;
    elog("delete self test");
    memset(g, 0, sizeof g); memset(vg, 0, sizeof vg); memset(ctx, 0, sizeof ctx);
    g_test_game = g; TURN_NO(g) = 7; fire_event = dl_t_fire; card_owner = dl_t_owner1; rec_init = dl_t_rec_init; dl_t_fires = 0;
    delete_fight_reset();
    CARD_ZONE(vg) = 1;
    d[0] = vg; *(int32_t *)(tl + 0xC) = 1; *(void ***)(tl + 0x18) = d;
    OWNER(ctx) = 0;
    CHECK(delete_condition(ctx) == 0, "1065: nothing deleted -> false");
    FC_FLAGS(vg) = DEL_FACE_UP;
    delete_effect(0, tl);
    CHECK((FC_FLAGS(vg) & DEL_FACE_UP) == 0, "v10.6.111: the deleted vanguard is face down");
    CHECK(delete_noted(vg) == 1 && delete_noted(ctx) == 0, "v10.6.131: the face-down deleted vanguard can be looked at");
    CHECK(dl_t_fires == 1 && dl_t_player == 0 && dl_t_ev == DEL_EVENT, "905: event 909 to the deleting player");
    CHECK(delete_condition(ctx) == 1, "1065: the opponent's vanguard is deleted");
    delete_effect(0, tl);
    CHECK(dl_t_fires == 1, "Q857 / Q880: a second delete of the same card fires no second event 909");
    OWNER(ctx) = 1;
    CHECK(delete_condition(ctx) == 0, "1065: not for the deleted card's owner");
    OWNER(ctx) = 0; TURN_NO(g) = 8;
    CHECK(delete_condition(ctx) == 1, "1065: still deleted in the owner's turn");
    CHECK(delete_is_deleted(vg) == 1 && delete_is_deleted(ctx) == 0, "v10.6.110: the deleted vanguard's abilities are blocked");
    TURN_NO(g) = 9;
    CHECK(delete_condition(ctx) == 0, "1065: face up again after the owner's turn");
    CHECK(delete_is_deleted(vg) == 0, "v10.6.110: abilities usable again after the owner's turn");
    TURN_NO(g) = 8; CARD_ZONE(vg) = 0x10;
    CHECK(delete_condition(ctx) == 0, "1065: a card that left VC is not deleted");
    delete_turn_end(0);
    CHECK((FC_FLAGS(vg) & DEL_FACE_UP) == 0, "v10.6.111: the deleting player's end of turn changes nothing");
    delete_turn_end(1);
    CHECK((FC_FLAGS(vg) & DEL_FACE_UP) != 0 && g_del[0].card == NULL, "v10.6.111: face up again at the end of the owner's turn");
    OWNER(self) = 0; OWNER(extra) = 1;
    CHECK(delete_dispatch(self, extra) == 1 && delete_dispatch(extra, extra) == 0, "909: only the opponent's deleted card");
    delete_fight_reset(); fire_event = fe0; card_owner = ow0; rec_init = ri0; g_test_game = tg0;
}
