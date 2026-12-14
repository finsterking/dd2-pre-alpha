/* ---- v10.6.149: "you get an additional turn" (extraturn.c, ours) ----------------------------------------------------
 * #included from vgdd2_engine.c after winaction.c (uses RVA, GUARDED, CHECK, elog).
 *
 * G-TD01/001 Mystery-flare Dragon #2: [CB4] when this unit's attack hits a vanguard, reveal the top four; four or more
 * different grades -> you get an additional turn. Text only until 10.6.149 (schedule B2; the Super mod's row showed the shape).
 *   action 910   the effect's player gets an additional turn. The game already has one: retail DZ-BT05/005 Liael=Odium's
 *                hardcoded ability (fight::FightAbility_DZ_BT05_005_03 vf39 0x140090f50, state 0 = r9d 0 and 5th argument 0)
 *                pushes a TURN_DATA {player = word at arg2 +4, turn + 1, ...} onto the FightMgr turn queue g+0x33F8 / +0x3400
 *                (skipped when full: +0x3414 count == +0x341C). The turn change 0x1400d9fe0 pops it instead of handing the
 *                turn to the other player. We call that function, so the turn handover is the game's own.
 *                Give the effect a target that always exists (0x210000 this unit) so it runs. */

#define EXTRA_TURN_ACTION 910

typedef void (*ExtraTurnPushFn)(void *self, void *rec, void *unused, int state, int sub, void *unused2);
static ExtraTurnPushFn extra_turn_push;

/* action 910 from eff_hook: `player` = the effect's player; returns 1 when the turn was queued */
static int extra_turn_effect(uint16_t player)
{
    int done = 0;
    GUARDED("action 910", {
        uint16_t rec[4] = {0, 0, (uint16_t)(player & 1), 0};   /* +4: the player (what the retail ability reads) */
        if (extra_turn_push) {
            extra_turn_push(NULL, rec, NULL, 0, 0, NULL);
            elog("additional turn: player %u gets one (action 910)", player & 1);
            done = 1;
        } else {
            elog("additional turn: retail push missing, action 910 did nothing");
        }
    })
    return done;
}

static void install_extraturn(void)
{
    static const uint8_t push_bytes[] = {0x4C, 0x8B, 0xDC, 0x48, 0x81, 0xEC, 0x98, 0x00, 0x00, 0x00, 0x4C, 0x8B, 0xD2,
                                         0x45, 0x85, 0xC9};                                          /* 0x140090f50 */
    if (memcmp(RVA(0x140090f50), push_bytes, sizeof push_bytes) != 0) {
        elog("v10.6.149 extra turn: unexpected bytes at 0x140090f50 (Liael=Odium push), action 910 OFF");
        return;
    }
    extra_turn_push = (ExtraTurnPushFn)RVA(0x140090f50);
    elog("v10.6.149 extra turn: action 910 on");
}

/* ---- self test -------------------------------------------------------------------------------------------- */

static int t_et_calls, t_et_player, t_et_state, t_et_sub;
static void t_et_push(void *self, void *rec, void *unused, int state, int sub, void *unused2)
{
    (void)self; (void)unused; (void)unused2;
    t_et_calls++; t_et_player = *(uint16_t *)((uint8_t *)rec + 4); t_et_state = state; t_et_sub = sub;
}

static void self_test_extraturn(void)
{
    ExtraTurnPushFn f0 = extra_turn_push;
    elog("extra turn self test");
    CHECK(f0 != NULL, "action 910: the retail push 0x140090f50 has the expected bytes");
    extra_turn_push = t_et_push; t_et_calls = 0;
    CHECK(extra_turn_effect(1) == 1 && t_et_calls == 1 && t_et_player == 1 && t_et_state == 0 && t_et_sub == 0,
          "action 910 by player 1: one push, player word 1 at +4, state 0, 5th argument 0");
    CHECK(extra_turn_effect(0) == 1 && t_et_calls == 2 && t_et_player == 0, "action 910 by player 0: player word 0");
    extra_turn_push = NULL;
    CHECK(extra_turn_effect(0) == 0, "no push function: nothing happens");
    extra_turn_push = f0;
}
