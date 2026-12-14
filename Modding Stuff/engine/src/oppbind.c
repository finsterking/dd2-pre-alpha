/* ---- v10.6.91: "during your turn, your opponent's card is put into his or her bind zone" (oppbind.c, ours) -------------
 * #included from vgdd2_engine.c after redirect.c (uses game, fire_event, other_player, dzbt11_bind_listener,
 * e11_trig_filter, g_e11_bind_ok, GUARDED, CHECK, elog, g_test_game).
 *
 * BT13/050 Stealth Dragon, Kokujyo #0: {AUTO}(RC) During your turn, when your opponent's card is placed in his or her bind
 * zone, if you have a <<Nubatama>> vanguard, this unit gets +2000 until end of turn. A CONT approximation until vintage_bt13
 * 0.1.13 (+2000 per bound card while they stay bound). The game's own bind events do not fit: 128 / 334 (this card), 254
 * (any card, by your card's effect: D-BT11/062), 382 / 445 / 450 (rear-guards: DZ-BT04/072 ...), the author's 541 / 542
 * (your card). So:
 *   event 900  fired from the DZ-BT11 E1 bind listener (dzbt11_e1.c: every card the bind act FightActBind 0x1400e44e0 bound
 *              in its state 3, costs included, after the game's and the author's own events) to the TURN player when the
 *              bound card is the other player's ("during your turn" is part of the event, as the author's 542 does).
 *              Dispatcher: the event card is the opponent's (owner differs) + the trigger filters on the event card
 *              (trigger_filter_apply 0x1400b2510 on a one-card list, as the author's 541). One trigger per bound card
 *              (CR 11.9.3).
 * Needs the DZ-BT11 E1 bind hook (g_e11_bind_ok): without it event 900 never fires. */

#define OB_EV_OPP_BOUND 900

static void (*ob_next_listener)(uint8_t *act, uint8_t *card, uint8_t *src);
static int g_ob_bind_on, g_ob_logs;

static void ob_bind_listener(uint8_t *act, uint8_t *card, uint8_t *src)
{
    GUARDED("event 900 (an opponent's card is bound)", {
        uint8_t *g = game();
        uint16_t owner = card ? OWNER(card) : 2;
        if (g && card && LIVE(card) && owner <= 1 && TURN_PLAYER(g) == other_player(owner)) {
            if (g_ob_logs++ < 40)
                elog("event 900: card %u of player %u bound during player %u's turn", FC_ID(LIVE(card)), owner,
                     TURN_PLAYER(g));
            fire_event(other_player(owner), OB_EV_OPP_BOUND, card);
        }
    })
    if (ob_next_listener) ob_next_listener(act, card, src);
}

/* From disp_hook for events 900-909. */
static uint8_t oppbind_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    uint8_t r = 0, one[0x20];
    (void)list;
    if (ev != OB_EV_OPP_BOUND || !g_ob_bind_on || !self || !trig || !extra) return 0;
    GUARDED("event 900 trigger", {
        r = (uint8_t)(OWNER(extra) <= 1 && OWNER(self) <= 1 && OWNER(extra) != OWNER(self));
        if (r) {
            memset(one, 0, sizeof one);
            *(int32_t *)(one + 0xC) = 1;
            *(uint8_t **)(one + 0x18) = extra;
            r = e11_trig_filter ? e11_trig_filter(one, trig + 0x14) : 0;
        }
    })
    return r;
}

static void oppbind_fight_reset(void) { g_ob_logs = 0; }

static void install_oppbind(void)
{
    if (!g_e11_bind_ok || !e11_trig_filter) {
        elog("v10.6.91 event 900: the DZ-BT11 E1 bind hook is off, event 900 OFF");
        return;
    }
    ob_next_listener = dzbt11_bind_listener;
    dzbt11_bind_listener = ob_bind_listener;
    g_ob_bind_on = 1;
    elog("v10.6.91 event 900 (during your turn, your opponent's card is bound): on");
}

/* ---- self test -------------------------------------------------------------------------------------------- */
static int t_ob_fire_n, t_ob_next_n;
static uint16_t t_ob_fire_player, t_ob_fire_ev;
static uint8_t *t_ob_fire_card;
static uint8_t t_ob_filter_r;
static void t_ob_fire(uint16_t player, uint16_t ev, uint8_t *card)
{
    t_ob_fire_n++; t_ob_fire_player = player; t_ob_fire_ev = ev; t_ob_fire_card = card;
}
static void t_ob_next(uint8_t *act, uint8_t *card, uint8_t *src) { (void)act; (void)card; (void)src; t_ob_next_n++; }
static uint8_t t_ob_filter(void *list, uint8_t *filters)
{
    (void)filters;
    return (uint8_t)(t_ob_filter_r && list && *(int32_t *)((uint8_t *)list + 0xC) == 1);
}

static void self_test_oppbind(void)
{
    static uint8_t g[0x4000], rec[REC_SIZE], self[REC_SIZE], trig[0x40], live[0x100];
    FireFn fe0 = fire_event;
    E11TrigFilterFn tf0 = e11_trig_filter;
    void (*nl0)(uint8_t *, uint8_t *, uint8_t *) = ob_next_listener;
    int on0 = g_ob_bind_on;
    uint8_t *tg0 = g_test_game;
    elog("self test: event 900 (oppbind.c)");
    memset(g, 0, sizeof g); memset(rec, 0, sizeof rec); memset(self, 0, sizeof self); memset(trig, 0, sizeof trig);
    g_test_game = g; fire_event = t_ob_fire; e11_trig_filter = t_ob_filter; ob_next_listener = t_ob_next; g_ob_bind_on = 1;
    LIVE(rec) = live; OWNER(rec) = 1; TURN_PLAYER(g) = 0; t_ob_fire_n = 0; t_ob_next_n = 0;
    ob_bind_listener(NULL, rec, NULL);
    CHECK(t_ob_fire_n == 1 && t_ob_fire_player == 0 && t_ob_fire_ev == 900 && t_ob_fire_card == rec && t_ob_next_n == 1,
          "900: player 1's card bound in player 0's turn -> fired to player 0, the next listener still runs");
    TURN_PLAYER(g) = 1; t_ob_fire_n = 0;
    ob_bind_listener(NULL, rec, NULL);
    CHECK(t_ob_fire_n == 0 && t_ob_next_n == 2, "900: a card bound in its owner's own turn -> nothing");
    TURN_PLAYER(g) = 0; LIVE(rec) = NULL; t_ob_fire_n = 0;
    ob_bind_listener(NULL, rec, NULL);
    CHECK(t_ob_fire_n == 0, "900: no live card -> nothing");
    OWNER(self) = 0; OWNER(rec) = 1; t_ob_filter_r = 1;
    CHECK(oppbind_dispatch(self, trig, 900, rec, NULL) == 1 && disp_hook(self, trig, 900, rec, NULL) == 1,
          "900: the event card is the opponent's -> matches (also through the dispatcher hook)");
    OWNER(rec) = 0;
    CHECK(oppbind_dispatch(self, trig, 900, rec, NULL) == 0, "900: the event card is your own -> no");
    OWNER(rec) = 1; t_ob_filter_r = 0;
    CHECK(oppbind_dispatch(self, trig, 900, rec, NULL) == 0, "900: the trigger filters reject the event card -> no");
    t_ob_filter_r = 1;
    CHECK(oppbind_dispatch(self, trig, 901, rec, NULL) == 0 && disp_hook(self, trig, 904, rec, NULL) == 0,
          "901-904: reserved, never match (905-907 otherev.c, 908 legion.c, 909 delete.c since v10.6.92 / v10.6.95)");
    fire_event = fe0; e11_trig_filter = tf0; ob_next_listener = nl0; g_ob_bind_on = on0; g_test_game = tg0;
}
