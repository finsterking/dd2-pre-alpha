/* ---- v10.6.60: "those retired cards" = every card retired together (DZ-BT10/027 Cardinal Noid, Excessivm) -------
 * #included by vgdd2_engine.c after bt12_e1.c. Numbers: filter type 140 (141-143 reserved, unused).
 *
 * The game fires event 415 ("your rear-guard is retired from RC") once PER retired unit: FightActRetreat
 * (vtable 0x1406f1968, update vf38 0x14033a030) moves its cards first (states 6/7: remove + append to the drop), then
 * state 8 (0x1403389e0) loops its records (act +0x158, count +0x14C, 0xB98 each) and calls fire_event(owner, 415,
 * record) at 0x140338d0b for each one. So an AUTO on 415 triggers once per unit, and its "those retired cards"
 * (select zone 0x2e0000 = the trigger records) is that single unit. Excessivm ({AUTO}{Drop}: "When your unit is
 * retired from RC during your battle phase, if you have a grade 3 or greater vanguard with "Orfist" in its card name,
 * [EB2 & bind this card], choose one of those retired cards, and put it into hand") triggered three times when Orfist
 * Masques called three Shadow Army tokens over a token, Polarxis Dragon and Opart (recording 20261106-151645_CPU.vgr,
 * decisions 155-159): the player resolved the token's copy, which had nothing to offer (a token stops existing), paid
 * EB2 + bind, and the two other copies could no longer pay. No menu ever showed.
 *
 *   filter type 140  value 1: the card was retired from RC in the SAME BATCH as the resolving ability's triggering
 *                    card; value 0: it was not. A batch = every 415 fired between two ability resolution starts
 *                    (0x14014c350, which clears the resolving ability's store; mid hook at its first instruction):
 *                    the units one effect, one cost or one rule check retires share it. Each 415 is noted (live
 *                    card, its version once in the drop, owner, batch) BEFORE the game's trigger checks run.
 *                    The triggering card = the resolving ability's trigger records (game+0x6B0+0xD80+0x1818, the
 *                    list zone 0x2e reads); while a 415 is being fired (AUTO trigger checks) or when none of those
 *                    records was retired, the newest batch. A card that moved since its retire (version changed)
 *                    or of another owner does not match. Tokens never reach the drop, so a drop select never
 *                    offers them. If the resolution hook could not be installed, value 1 matches only the
 *                    triggering cards themselves (what zone 0x2e gives).
 *                    Query pairs only (selects, conditions, effect targets: pair builder 0x1400b9060 -> criterion 140
 *                    -> query criteria 0x14011cb70), not trigger / history record pairs.
 * Use (Excessivm and its printings FR17 / SR18): select zone 0x60000 (your drop) filters 1 = (140, 1), and a step
 * condition kind 5 on the same selector (count 1) so the AUTO does not resolve (no cost asked) when only tokens were
 * retired. With several units retired at once the AUTO still triggers once per unit; the first copy resolved offers
 * every one of them, the others cannot pay "bind this card" any more. */
#define RB_FILTER      140
#define RB_EVENT       415
#define RB_MAX         64
#define RB_POS_DROP    11
#define RB_CUR_TRIG(g) ((g) + 0x6B0 + 0xD80 + 0x1818)   /* resolving ability's trigger records: +0xC count, +0x18 recs */

typedef struct RbEntry {
    uint8_t *live;      /* the retired FightCard */
    uint32_t batch;
    uint32_t ver;       /* its version when the event fired (already in the drop) */
    uint32_t seq;       /* order noted (newest = highest) */
    uint16_t owner;
    uint8_t in_drop;    /* it was in the drop when the event fired: ver is meaningful */
    uint8_t used;
} RbEntry;

static RbEntry g_rb[RB_MAX];
static uint32_t g_rb_batch = 1, g_rb_seq;
static int g_rb_firing;    /* > 0 while fire_event(415) runs (trigger checks) */
static int g_rb_ok;        /* the resolution-start hook is in */
static int g_rb_logs;

static void rb_fight_reset(void)
{
    memset(g_rb, 0, sizeof g_rb);
    g_rb_batch = 1; g_rb_seq = 0; g_rb_firing = 0; g_rb_logs = 0;
}

static void rb_resolution_start(void) { g_rb_batch++; }

static RbEntry *rb_find(const uint8_t *live)
{
    int i;
    if (!live) return NULL;
    for (i = 0; i < RB_MAX; i++)
        if (g_rb[i].used && g_rb[i].live == live) return &g_rb[i];
    return NULL;
}

static RbEntry *rb_newest(void)
{
    RbEntry *best = NULL;
    int i;
    for (i = 0; i < RB_MAX; i++)
        if (g_rb[i].used && (!best || g_rb[i].seq > best->seq)) best = &g_rb[i];
    return best;
}

/* Note one retired unit (fire_event 415, record = the card's record). Called before the game's trigger checks. */
static void rb_note(uint16_t owner, uint8_t *rec)
{
    uint8_t *live = rec ? (uint8_t *)LIVE(rec) : NULL;
    RbEntry *e;
    int i;
    if (!live) return;
    e = rb_find(live);
    if (!e) {
        for (i = 0; i < RB_MAX && !e; i++)
            if (!g_rb[i].used) e = &g_rb[i];
        if (!e) {                                   /* full: reuse the oldest */
            e = &g_rb[0];
            for (i = 1; i < RB_MAX; i++)
                if (g_rb[i].seq < e->seq) e = &g_rb[i];
        }
    }
    e->live = live;
    e->batch = g_rb_batch;
    e->ver = FC_VERSION(live);
    e->in_drop = CARD_ZONE(live) == RB_POS_DROP;
    e->owner = owner;
    e->seq = ++g_rb_seq;
    e->used = 1;
    if (g_rb_logs < 40) {
        g_rb_logs++;
        elog("retire batch %u: card %u (player %u)%s", e->batch, FC_ID(live), owner, e->in_drop ? "" : " not in the drop yet");
    }
}

static void rb_fire_begin(uint16_t owner, uint8_t *rec) { rb_note(owner, rec); g_rb_firing++; }
static void rb_fire_end(void) { if (g_rb_firing > 0) g_rb_firing--; }

/* The batch of the resolving ability's triggering card (newest batch while 415 is being fired or as a fallback). */
static RbEntry *rb_trigger_entry(void)
{
    uint8_t *g = game(), *trig, *recs;
    int i, n;
    if (g_rb_firing || !g) return rb_newest();
    trig = RB_CUR_TRIG(g);
    n = *(int32_t *)(trig + 0xC);
    recs = *(uint8_t **)(trig + 0x18);
    if (n > 0 && n <= 0xB8 && recs)
        for (i = 0; i < n; i++) {
            RbEntry *e = rb_find((uint8_t *)LIVE(recs + (size_t)i * REC_SIZE));
            if (e) return e;
        }
    return rb_newest();
}

/* Without the batch boundaries: is the card one of the resolving ability's triggering cards (zone 0x2e)? */
static int rb_is_trigger_card(const uint8_t *card)
{
    uint8_t *g = game(), *trig, *recs;
    int i, n;
    if (!g || !card) return 0;
    trig = RB_CUR_TRIG(g);
    n = *(int32_t *)(trig + 0xC);
    recs = *(uint8_t **)(trig + 0x18);
    if (n <= 0 || n > 0xB8 || !recs) return 0;
    for (i = 0; i < n; i++)
        if ((uint8_t *)LIVE(recs + (size_t)i * REC_SIZE) == card) return 1;
    return 0;
}

/* Criterion 140 on a live card. */
static uint8_t rb_match(uint8_t *card, int32_t value)
{
    int in = 0;
    if (card) {
        if (!g_rb_ok) {
            in = rb_is_trigger_card(card);
        } else {
            RbEntry *t = rb_trigger_entry(), *e = rb_find(card);
            in = t && e && e->batch == t->batch && e->owner == t->owner &&
                 (!e->in_drop || e->ver == FC_VERSION(card));
        }
    }
    return (uint8_t)(value ? in : !in);
}

/* 0x14014c350(store) also clears other stores; only the resolving ability's own (game+0x6B0+0xD80) starts a batch,
   as diagstore.c reads it. */
static void rb_resolution_cb(Regs *r)
{
    uint8_t *g = game();
    if (g && (uint8_t *)r->rcx == g + 0x6B0 + 0xD80) rb_resolution_start();
}

static void install_retirebatch(void)
{
#ifdef VG_DIAG_STORE
    g_rb_ok = 1;   /* diagstore.c hooks 0x14014c350 itself and calls rb_resolution_start() */
#else
    static const uint8_t start_bytes[] = {0x40, 0x53, 0x41, 0x56, 0x41, 0x57, 0x48, 0x83, 0xec, 0x20,
                                          0x48, 0x8b, 0xd9, 0x48, 0x89, 0x6c, 0x24, 0x40};   /* 0x14014c350 */
    g_rb_ok = mid_hook("resolution start (retire batch, filter 140)", RVA(0x14014c350), start_bytes,
                       sizeof start_bytes, rb_resolution_cb);
#endif
    if (!g_rb_ok) elog("retire batch: resolution start hook missing, filter 140 matches only the triggering cards");
    else elog("retire batch: filter 140 on (event 415 batches)");
}

/* ---- self test ------------------------------------------------------------------------------------------------ */
static void self_test_retirebatch(void)
{
    static uint8_t g[0x4000], live[5][0x100], recs[2 * REC_SIZE], rec[REC_SIZE];
    uint8_t *saved_game = g_test_game;
    int saved_ok = g_rb_ok;
    int i;
    elog("self test: retire batches, filter 140 (v10.6.60)");
    memset(g, 0, sizeof g); memset(live, 0, sizeof live); memset(recs, 0, sizeof recs); memset(rec, 0, sizeof rec);
    g_test_game = g;
    g_rb_ok = 1;
    rb_fight_reset();
    for (i = 0; i < 5; i++) {
        *(uint32_t *)(live[i] + 0x18) = 1000 + (uint32_t)i;
        CARD_ZONE(live[i]) = RB_POS_DROP;
        FC_VERSION(live[i]) = 5;
    }
    CARD_ZONE(live[0]) = 21;                                    /* the token went back to the token zone */
    /* batch A: token (0), Polarxis (1), Opart (2) retired by one effect */
    rb_resolution_start();
    LIVE(rec) = live[0]; rb_fire_begin(0, rec);
    CHECK(rb_match(live[0], 1) == 1, "while 415 fires: the card itself is in the newest batch");
    CHECK(rb_match(live[1], 1) == 0, "while 415 fires: a card not retired yet is not");
    rb_fire_end();
    LIVE(rec) = live[1]; rb_fire_begin(0, rec); rb_fire_end();
    LIVE(rec) = live[2]; rb_fire_begin(0, rec); rb_fire_end();
    /* the AUTO of the token's copy resolves: trigger records = [token] */
    rb_resolution_start();
    LIVE(recs) = live[0];
    *(int32_t *)(RB_CUR_TRIG(g) + 0xC) = 1; *(uint8_t **)(RB_CUR_TRIG(g) + 0x18) = recs;
    CHECK(rb_match(live[1], 1) == 1 && rb_match(live[2], 1) == 1,
          "token's copy resolving: Polarxis and Opart (same batch) match");
    CHECK(rb_match(live[3], 1) == 0 && rb_match(live[3], 0) == 1, "a card never retired: value 1 no, value 0 yes");
    /* batch B later: card 3 retired alone */
    LIVE(rec) = live[3]; rb_fire_begin(0, rec); rb_fire_end();
    CHECK(rb_match(live[1], 1) == 1 && rb_match(live[3], 1) == 0,
          "trigger records still name batch A: card 3 (batch B) does not match");
    LIVE(recs) = live[3];
    CHECK(rb_match(live[3], 1) == 1 && rb_match(live[1], 1) == 0, "triggered by card 3: only batch B");
    /* no triggering card noted: newest batch */
    LIVE(recs) = live[4];
    CHECK(rb_match(live[3], 1) == 1 && rb_match(live[2], 1) == 0, "trigger records not retired: the newest batch");
    /* moved since: version changed */
    LIVE(recs) = live[0];
    FC_VERSION(live[1]) = 6;
    CHECK(rb_match(live[1], 1) == 0 && rb_match(live[2], 1) == 1, "a card that left the drop since does not match");
    FC_VERSION(live[1]) = 5;
    /* other owner in the same batch */
    rb_resolution_start();
    LIVE(rec) = live[4]; rb_fire_begin(1, rec); rb_fire_end();
    LIVE(rec) = live[2]; rb_fire_begin(0, rec); rb_fire_end();
    LIVE(recs) = live[2];
    CHECK(rb_match(live[2], 1) == 1 && rb_match(live[4], 1) == 0, "same batch, other owner: no");
    /* no hook: only the triggering cards */
    g_rb_ok = 0;
    CHECK(rb_match(live[2], 1) == 1 && rb_match(live[4], 1) == 0, "no resolution hook: the triggering card only");
    g_rb_ok = 1;
    /* table full: the oldest note is reused */
    rb_fight_reset();
    for (i = 0; i < RB_MAX + 3; i++) {
        static uint8_t many[RB_MAX + 3][0x100];
        LIVE(rec) = many[i]; rb_fire_begin(0, rec); rb_fire_end();
    }
    CHECK(g_rb_seq == RB_MAX + 3 && rb_newest() && rb_newest()->seq == RB_MAX + 3, "full table keeps the newest notes");
    CHECK(rb_match(NULL, 1) == 0, "no card: no match");
    {
        int32_t crit[3] = {RB_FILTER, 0, 1};
        rb_fight_reset();
        rb_resolution_start();
        LIVE(rec) = live[1]; rb_fire_begin(0, rec); rb_fire_end();
        LIVE(recs) = live[1]; *(int32_t *)(RB_CUR_TRIG(g) + 0xC) = 1;
        CHECK(criteval_hook(NULL, live[1], crit) == 1, "query criteria: criterion 140 goes to the retire batches");
    }
    rb_fight_reset();
    g_rb_ok = saved_ok;
    g_test_game = saved_game;
    CHECK(rb_find(live[1]) == NULL, "fight reset clears the notes");
}
