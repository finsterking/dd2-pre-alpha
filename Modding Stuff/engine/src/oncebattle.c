/* ---- v10.6.91: "this ability cannot be used for the rest of that battle" (oncebattle.c, ours) ------------------------
 * #included from vgdd2_engine.c after oppbind.c (uses game, TURN_NO, GUARDED, CHECK, elog, g_test_game).
 * THIS REPO: merged in v10.6.95 (GitHub PR 4 by Tristen, reviewed 2026-11-13). The other version labels in this file are
 * the contributor's own engine numbers, not this repo's.
 *
 * BT14/004 + S04 Sunlight Goddess, Yatagarasu #1: "During the battle that this unit was attacked, when your <<Genesis>>
 * guardian is put into the drop zone, put that card into your soul. This ability cannot be used for the rest of that
 * battle." The game has the 1/Turn flag (ability flags & 1) but nothing per battle. Yatagarasu's CONT #1 gives its Genesis
 * guardians hidden row #3 (event 47 "put into the drop zone from GC", as retail D-BT13/061 / DZ-BT06/048); every
 * guardian holds its own copy of that row, so the limit cannot sit on one ability object. It is kept per player and slot:
 *   action 904     amount N (slot 0-7): the effect's player used slot N in the current battle = turn number (game
 *                  +0x33DC) and battle number (hist +0xD78 = game+0x6B0+0xD78, the game's own counter for condition kind
 *                  11, DZ-BT11 E3's B3_BATTLE_NO). Like every engine action it needs a target that exists (0x230000
 *                  this card, before the effect that moves it).
 *   condition 1063 count N: slot N of the condition's player (context +4) was NOT used in the current battle.
 * Slot 1 = Yatagarasu (one vanguard per player). Several guardians retired at once trigger once each; the first
 * resolution marks the slot, the others find it used ("put one card into the soul"). Cleared at every fight setup. */

#define OB_ACTION_MARK 904
#define OB_COND_FREE 1063
#define OB_SLOTS 8
#define OB_BATTLE_NO(g) (*(int32_t *)((g) + 0x6B0 + 0xD78))

static struct { int32_t turn, battle, used; } g_ob_used[2][OB_SLOTS];

static void oncebattle_fight_reset(void) { memset(g_ob_used, 0, sizeof g_ob_used); }

/* action 904 from eff_hook: `player` = the effect's player, `eff` the effect entry (+0x6C amount = slot) */
static void oncebattle_mark(uint16_t player, const uint8_t *eff)
{
    GUARDED("action 904", {
        uint8_t *g = game();
        int32_t slot = eff ? *(const int32_t *)(eff + 0x6C) : -1;
        if (g && player <= 1 && slot >= 0 && slot < OB_SLOTS) {
            g_ob_used[player][slot].turn = TURN_NO(g);
            g_ob_used[player][slot].battle = OB_BATTLE_NO(g);
            g_ob_used[player][slot].used = 1;
            elog("action 904: player %u used slot %d in turn %d battle %d", player, slot, TURN_NO(g), OB_BATTLE_NO(g));
        }
    })
}

/* condition 1063 from cond_hook: true while slot `count` of the context's player is free in the current battle */
static uint8_t oncebattle_condition(void *ctx, int count)
{
    uint8_t r = 0;
    GUARDED("condition 1063", {
        uint8_t *g = game();
        uint16_t player = ctx ? *(uint16_t *)((uint8_t *)ctx + 4) : 2;
        if (g && player <= 1 && count >= 0 && count < OB_SLOTS) {
            r = (uint8_t)!(g_ob_used[player][count].used && g_ob_used[player][count].turn == TURN_NO(g) &&
                           g_ob_used[player][count].battle == OB_BATTLE_NO(g));
        }
    })
    return r;
}

/* ---- self test -------------------------------------------------------------------------------------------- */
static void self_test_oncebattle(void)
{
    static uint8_t g[0x4000], ctx[0x40], eff[0x80];
    uint8_t *tg0 = g_test_game;
    elog("self test: condition 1063 / action 904 (oncebattle.c)");
    memset(g, 0, sizeof g); memset(ctx, 0, sizeof ctx); memset(eff, 0, sizeof eff);
    g_test_game = g; oncebattle_fight_reset();
    TURN_NO(g) = 4; OB_BATTLE_NO(g) = 2; *(uint16_t *)(ctx + 4) = 1; *(int32_t *)(eff + 0x6C) = 1;
    CHECK(oncebattle_condition(ctx, 1) == 1, "1063: slot 1 free before any use");
    oncebattle_mark(1, eff);
    CHECK(oncebattle_condition(ctx, 1) == 0 && cond_hook(ctx, NULL, NULL, NULL, 1063, NULL, NULL, 1, 0) == 0,
          "1063: used in this battle after action 904 (also through the condition hook)");
    *(uint16_t *)(ctx + 4) = 0;
    CHECK(oncebattle_condition(ctx, 1) == 1, "1063: the other player's slot is still free");
    *(uint16_t *)(ctx + 4) = 1;
    CHECK(oncebattle_condition(ctx, 2) == 1, "1063: another slot is still free");
    OB_BATTLE_NO(g) = 3;
    CHECK(oncebattle_condition(ctx, 1) == 1, "1063: free again in the next battle");
    OB_BATTLE_NO(g) = 2; TURN_NO(g) = 6;
    CHECK(oncebattle_condition(ctx, 1) == 1, "1063: free again in a later turn with the same battle number");
    TURN_NO(g) = 4; oncebattle_fight_reset();
    CHECK(oncebattle_condition(ctx, 1) == 1, "1063: free after the fight reset");
    *(int32_t *)(eff + 0x6C) = 9; oncebattle_mark(1, eff);
    CHECK(oncebattle_condition(ctx, 9) == 0 && oncebattle_condition(ctx, 1) == 1, "904 / 1063: slots outside 0-7 do nothing");
    g_test_game = tg0;
}
