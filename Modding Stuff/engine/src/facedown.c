/* ---- v10.6.87: a card put on RC, not called (facedown.c, ours) -------------------------------------------------------
 * #included from vgdd2_engine.c after winaction.c (uses game, TURN_NO, LIVE, FC_ID, GUARDED, CHECK, elog, g_test_game).
 *
 * BT15/031 Star-vader, Cold Death Dragon #0: "your opponent chooses one of his or her RC, and put the top card of his or her
 * deck into that RC face down as a locked card". Built from the game's own pieces as D-SS09/001 "your opponent calls that
 * card to RC": action 174 remembers the opponent's top card (target 0x19000E, 1 card), a select on the remembered list
 * (0x3F0000) with chooser 1 lets the OPPONENT choose, action 4 puts it on the RC the opponent picks, and action 242 locks
 * "the units this ability called" (0x1F0000). A call fires placement events (placed on RC, from the deck, "another of your
 * units is placed" ...); a card put face down is not called, so:
 *   action 902   the targets (put it right before the action 4, on the same 0x1B0000 list) are noted; their next RC
 *                placement this turn skips the game's RC-placed events (0x140315350, markers.c rcplaced_hook) once, so no
 *                AUTO sees it arrive. The lock that follows (action 242) fires its events as usual (event 590 included). */

#define FACEDOWN_ACTION 902
#define FACEDOWN_MAX 4

static void *g_fd_card[FACEDOWN_MAX];
static int32_t g_fd_turn[FACEDOWN_MAX];

static void facedown_fight_reset(void)
{
    memset(g_fd_card, 0, sizeof g_fd_card);
}

/* action 902 from eff_hook */
static void facedown_effect(uint8_t *targets)
{
    GUARDED("action 902", {
        uint8_t *g = game();
        int n = targets ? *(int32_t *)(targets + 0xC) : 0;
        void **d = targets ? *(void ***)(targets + 0x18) : NULL;
        int i, k;
        for (i = 0; d && i < n && i < 8; i++) {
            if (!d[i]) continue;
            for (k = 0; k < FACEDOWN_MAX && g_fd_card[k] && g_fd_card[k] != d[i]; k++) {}
            if (k == FACEDOWN_MAX) k = 0;
            g_fd_card[k] = d[i];
            g_fd_turn[k] = g ? TURN_NO(g) : 0;
            elog("put face down: card %u will be put on RC without placement events (action 902)", FC_ID(d[i]));
        }
    })
}

/* From rcplaced_hook before the game's code: 1 = this placement fires no placement events (the note is used up). */
static int facedown_take(uint8_t *rec)
{
    uint8_t *g = game();
    void *live = rec ? LIVE(rec) : NULL;
    int k;
    if (!live) return 0;
    for (k = 0; k < FACEDOWN_MAX; k++) {
        if (g_fd_card[k] != live) continue;
        g_fd_card[k] = NULL;
        if (g && g_fd_turn[k] != TURN_NO(g)) return 0;   /* an old note: an ordinary placement */
        elog("put face down: card %u placed on RC %u, its placement events are not fired", FC_ID(live), POS(rec));
        return 1;
    }
    return 0;
}

/* ---- self test -------------------------------------------------------------------------------------------- */

static void self_test_facedown(void)
{
    static uint8_t g[0x4000], tl[0x20], live[0x100], other[0x100], rec[REC_SIZE];
    static void *d[2];
    uint8_t *tg0 = g_test_game;
    elog("face down self test");
    memset(g, 0, sizeof g); memset(rec, 0, sizeof rec); g_test_game = g; TURN_NO(g) = 5;
    facedown_fight_reset();
    d[0] = live; *(int32_t *)(tl + 0xC) = 1; *(void ***)(tl + 0x18) = d;
    facedown_effect(tl);
    LIVE(rec) = other; POS(rec) = 3;
    CHECK(facedown_take(rec) == 0, "902: another card's placement fires its events");
    LIVE(rec) = live;
    CHECK(facedown_take(rec) == 1, "902: the noted card's RC placement skips the placement events");
    CHECK(facedown_take(rec) == 0, "902: only once");
    facedown_effect(tl); TURN_NO(g) = 6;
    CHECK(facedown_take(rec) == 0, "902: a note from an earlier turn is not used");
    facedown_fight_reset(); g_test_game = tg0;
}
