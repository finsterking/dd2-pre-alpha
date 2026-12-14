/* ---- v10.6.28: "your opponent looks at up to N cards from the top of his or her deck" ------------------------------
 * #included from vgdd2_engine.c after introskip.c; called from eff_hook (the effect dispatcher detour).
 *
 * Effect action 9 (look) with target zone 0x19 (top of a deck, target_number = N) queues a FightActLook
 * (0x1402fc2d0 -> vtable 0x140804760). The dispatcher 0x1402f5140(x, a, b, ...) passes `a` (the ability's player)
 * as the act's player: that player confirms the look (think request 0x12) and the history record is theirs.
 * Every real look reads the player's own deck (target 0x190001). BT11/060 Seal Dragon, Corduroy and BT11/068
 * Seal Dragon, Terrycloth (vintage fan set) need the OPPONENT to look at THEIR top four: target 0x19000E (zone low
 * 0xE = the opponent's, the game's own qualifier 0x1400b7594 -> query player = opponent) picks the right cards, and
 * this rule makes the opponent the one who looks. Then the cards sit in the opponent's look zone (query zone 0x2D
 * matches a card in its OWNER's zone 0x22), so the following select with chooser 257 ("your opponent may choose",
 * real D-LBT04/002#2, EB03/007#2) finds them, the call (action 4) puts the chosen unit on the opponent's field
 * (as DZ-BT03/067's opponent-chosen call), and action 12 on target 14 (the opponent; FightActShuffle takes the
 * target's player) shuffles the opponent's deck.
 * Only the exact target 0x19000E is changed (no real card uses it); everything else goes to the game unchanged. */

#define OPP_LOOK_TARGET 0x19000Eu

static int g_opp_look_logged;

/* the ability's player for this effect: the opponent for a look at the top of the opponent's deck */
static uint16_t opp_look_player(const uint8_t *eff, uint16_t a)
{
    if (!eff || *(const int16_t *)(eff + 0x68) != 9 || *(const uint32_t *)(eff + 0x40) != OPP_LOOK_TARGET)
        return a;
    if (g_opp_look_logged < 20) {
        g_opp_look_logged++;
        elog("v10.6.28 look: player %u looks at the top of their own deck (card %u's effect)",
             (unsigned)(a != 1 ? 1 : 0), *(const uint32_t *)eff);
    }
    return (uint16_t)(a != 1 ? 1 : 0);     /* the game's own opponent rule (0x140126e60) */
}

static uint16_t t_ol_a;
static void *t_ol_eff_orig(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *tg, void *ad)
{
    (void)x; (void)b; (void)c; (void)row; (void)eff; (void)tg; (void)ad;
    t_ol_a = a;
    return (void *)7;
}

static void self_test_opp_look(void)
{
    uint8_t eff[0x8C];
    EffFn e0 = eff_orig;
    int logged = g_opp_look_logged;
    eff_orig = t_ol_eff_orig;
    memset(eff, 0, sizeof eff);
    *(int16_t *)(eff + 0x68) = 9;
    *(uint32_t *)(eff + 0x40) = OPP_LOOK_TARGET;
    t_ol_a = 99;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)7 && t_ol_a == 1,
          "look at the opponent's deck top: player 0's effect is looked at by player 1");
    t_ol_a = 99;
    CHECK(eff_hook(NULL, 1, 0, NULL, NULL, eff, NULL, NULL) == (void *)7 && t_ol_a == 0,
          "look at the opponent's deck top: player 1's effect is looked at by player 0");
    *(uint32_t *)(eff + 0x40) = 0x190001u;             /* every real look */
    t_ol_a = 99;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)7 && t_ol_a == 0,
          "look at your own deck top (0x190001): player unchanged");
    *(uint32_t *)(eff + 0x40) = OPP_LOOK_TARGET;
    *(int16_t *)(eff + 0x68) = 49;                      /* bind the opponent's top card: not a look */
    t_ol_a = 99;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)7 && t_ol_a == 0,
          "other actions on 0x19000E: player unchanged");
    g_opp_look_logged = logged;
    eff_orig = e0;
}
