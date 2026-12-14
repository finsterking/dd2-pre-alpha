/* ---- Kaleb's Customs (private DLC, ours 2026-12-10): X-Access, GS-TD01/018 + GS-TD02/018 -----------------------------------
 * #included by vgdd2_engine.c before cardfilter.c, only when make_addon_engine runs with VGDD2_ADDON_KALEB=1.
 *
 * Kaleb's rule: [X-Access] (both vanguards grade 3+) -Stride Step- [discard 1] call this card to a front row RC from face down;
 * at the end of the turn, or when it leaves the field, it returns to your G zone face up. It uses up the Stride (one G unit with
 * power per Stride step) and it is NOT a Stride (no "when your G unit Strides").
 * The X-Access paragraph is a kind-8 row (the Stride row DZ-BT06/005#0 with [discard 1]), so the Stride step offers it with the
 * Stride units and pays its cost (FightStrideStep 0x1400de080: state 2 asks, 3 the pick, 4 the cost, 5 builds FightActStride
 * with +0x1A0 = the pick, 6 a check timing). Here (gunit_step_hook, gunits.c, before the game's update): when state 5 is about
 * to start (pending +0x114 = 5, flag +0x11C) with 27918 / 27938 picked, the pending state becomes 6: no FightActStride (no VC,
 * no heart, no 186 / 300, no history 69, no Unstride). The card turns face up (card_set_face_up 0x1401196e0) and gets event
 * 2798 (fire_event, a fresh record); state 6's check timing resolves its hidden row #2 (call this card to a front row RC,
 * schedule #3: end of turn, gc1.c action 1946 into the G zone face up). Leaving the field: the exe's card_valid_in_zone
 * 0x1401181e0 sends a G unit off a circle home (the G zone) face up.
 *   event 2798  to the X-Access card (subj_this_card).
 *   event 2799  "your G unit is placed on your circles during your Stride Step": fire_hook re-fires the game's 186 (your G unit
 *               strides; FightActStride state 3, same record, so the heart hears it as it hears 186) and the 2 (placed on RC)
 *               of an X-Access card, to the unit's owner, both only while game+0x33E0 == 3 (ride phase = ride + Stride step;
 *               a Stride by an effect in the main phase does not count). Player-wide match, as gc1.c's 1951-1953.
 *   Generation Break (Kaleb 2026-12-10: X-Access units on RC count): gc1.c's gc1_gb_hook (the game's GB count 0x140169670 =
 *               VC G unit + face-up kind-4 cards in the G zone) also subtracts kaleb_xaccess_gb = the X-Access units (27918 /
 *               27938) on that fighter's RC (field positions 2-6, field_count 0x140133f30 / field_rec 0x140133de0, as
 *               markers.c). Back in the G zone face up they count as G units there anyway.
 * shortcut: the card turns face up before its call; with both front row RCs locked the call finds no circle and it stays in
 * the G zone FACE UP. shortcut: gc1.c's out-of-game / bind-zone detours may keep a bound / removed X-Access unit there
 * instead of sending it home. Not seen in game: a G zone card called to RC by action 4, the heart hearing 2799.
 * vgsim: engine.py KALEB_XACCESS / KX_EV_* (KALEB_XACCESS_MARK). */
#define KX_EV_ACCESS  2798
#define KX_EV_PLACED  2799
typedef void (*KxCardFn)(void *card);
typedef void (*KxFireFn)(uint16_t player, uint16_t ev, uint8_t *rec);
typedef int (*KxPhaseFn)(void);
static KxCardFn kx_face_up;                 /* card_set_face_up 0x1401196e0 (install); NULL in the self test */
static KxFireFn kx_fire;                    /* NULL = fire_event; the self test swaps in a fake */
static KxPhaseFn kx_phase;                  /* NULL = game+0x33E0; the self test swaps in a fake */

static int kx_is_xaccess(uint32_t id) { id &= 0x7FFFFFFFu; return id == 27918u || id == 27938u; }

typedef int32_t (*KxFieldCountFn)(void *fighter, uint16_t pos);
typedef uint8_t *(*KxFieldRecFn)(void *fighter, uint16_t pos, int32_t i);
static KxFieldCountFn kx_field_count;       /* 0x140133f30 (install); the self test swaps in a fake */
static KxFieldRecFn kx_field_rec;           /* 0x140133de0 */

/* the X-Access units on `fighter`'s RC (gc1_gb_hook: they count for Generation Break) */
static int kaleb_xaccess_gb(void *fighter)
{
    int n = 0, i, c;
    uint16_t pos;
    if (!fighter || !kx_field_count || !kx_field_rec) return 0;
    for (pos = 2; pos <= 6; pos++) {
        c = kx_field_count(fighter, pos);
        for (i = 0; i < c && i < 4; i++) {
            uint8_t *rec = kx_field_rec(fighter, pos, i), *live = rec ? (uint8_t *)LIVE(rec) : NULL;
            if (live && kx_is_xaccess(FC_ID(live))) n++;
        }
    }
    return n;
}

static void kx_send(uint16_t player, uint16_t ev, uint8_t *rec) { (kx_fire ? kx_fire : fire_event)(player, ev, rec); }

static int kx_phase_now(void)
{
    uint8_t *g;
    if (kx_phase) return kx_phase();
    g = game();
    return g ? PHASE(g) : 0;
}

/* gunit_step_hook, before the game's FightStrideStep update. 1 = X-Access taken over this tick. */
static int kaleb_xaccess_step(uint8_t *step)
{
    uint8_t *card;
    uint8_t rec[0xBA0];
    if (!step || !step[0x11c] || *(int32_t *)(step + 0x114) != 5) return 0;
    card = *(uint8_t **)(step + 0x1a0);
    if (!card || !kx_is_xaccess(FC_ID(card))) return 0;
    *(int32_t *)(step + 0x114) = 6;                                  /* state 5 (FightActStride) skipped */
    if (kx_face_up) kx_face_up(card);
    if (kx_fire) { memset(rec, 0, sizeof rec); *(void **)(rec + 0xD0) = card; }
    else rec_init(rec, card);
    kx_send(*(uint16_t *)(step + 0x194), KX_EV_ACCESS, rec);
    elog("kaleb: X-Access of card %u (player %u): no Stride act, event 2798", FC_ID(card), *(uint16_t *)(step + 0x194));
    return 1;
}

/* fire_hook, after the game's event: 186 (a Stride) / 2 of an X-Access card, in the ride phase -> 2799 with the same record */
static void kaleb_xaccess_event(uint16_t player, uint16_t ev, uint8_t *rec)
{
    uint8_t *live = rec ? (uint8_t *)LIVE(rec) : NULL;
    (void)player;
    if (!live || (ev != 186 && ev != 2)) return;
    if (ev == 2 && !kx_is_xaccess(FC_ID(live))) return;
    if (kx_phase_now() != 3) return;
    kx_send(FC_PLAYER(live), KX_EV_PLACED, rec);
}

static uint16_t kx_t_player, kx_t_ev;
static void *kx_t_live;
static int kx_t_calls, kx_t_phase;
static void kx_t_fire(uint16_t player, uint16_t ev, uint8_t *rec)
{
    kx_t_player = player; kx_t_ev = ev; kx_t_live = rec ? LIVE(rec) : NULL; kx_t_calls++;
}
static int kx_t_phase_fn(void) { return kx_t_phase; }
static uint8_t kx_t_gb_rec[3][0xD8], kx_t_gb_live[3][0x20];
static int32_t kx_t_fcount(void *f, uint16_t pos) { (void)f; return pos == 3 || pos == 5 ? 1 : 0; }
static uint8_t *kx_t_frec(void *f, uint16_t pos, int32_t i) { (void)f; (void)i; return kx_t_gb_rec[pos == 3 ? 0 : 1]; }

static void self_test_kaleb_xaccess(void)
{
    static uint8_t step[0x200], card[0x40], rec[0xD8];
    kx_fire = kx_t_fire; kx_phase = kx_t_phase_fn;
    memset(step, 0, sizeof step); memset(card, 0, sizeof card);
    *(uint32_t *)(card + 0x18) = 27918u; *(uint16_t *)(card + 0xC) = 1;
    step[0x11c] = 1; *(int32_t *)(step + 0x114) = 5; *(uint8_t **)(step + 0x1a0) = card; *(uint16_t *)(step + 0x194) = 1;
    kx_t_calls = 0;
    CHECK(kaleb_xaccess_step(step) == 1 && *(int32_t *)(step + 0x114) == 6 && kx_t_calls == 1 && kx_t_ev == KX_EV_ACCESS &&
          kx_t_live == card && kx_t_player == 1, "kaleb: X-Access skips the Stride act (event 2798 to the card)");
    *(int32_t *)(step + 0x114) = 5; *(uint32_t *)(card + 0x18) = 27917u;              /* GS-TD01/017: a real Stride */
    CHECK(kaleb_xaccess_step(step) == 0 && *(int32_t *)(step + 0x114) == 5 && kx_t_calls == 1, "kaleb: a Stride unit keeps state 5");
    *(uint32_t *)(card + 0x18) = 27938u; step[0x11c] = 0;                           /* no pending state: nothing */
    CHECK(kaleb_xaccess_step(step) == 0 && kx_t_calls == 1, "kaleb: X-Access only when state 5 starts");
    memset(rec, 0, sizeof rec); *(void **)(rec + 0xD0) = card;
    kx_t_phase = 3; kx_t_calls = 0;
    kaleb_xaccess_event(0, 2, rec);                                                 /* 27938 placed on RC in the Stride step */
    CHECK(kx_t_calls == 1 && kx_t_ev == KX_EV_PLACED && kx_t_player == 1, "kaleb: X-Access placed in the Stride step -> 2799");
    *(uint32_t *)(card + 0x18) = 27911u;
    kaleb_xaccess_event(0, 2, rec);                                                 /* another unit placed on RC: no */
    kaleb_xaccess_event(0, 186, rec);                                               /* a Stride: yes */
    kx_t_phase = 4;
    kaleb_xaccess_event(0, 186, rec);                                               /* a Stride by an effect, main phase: no */
    CHECK(kx_t_calls == 2, "kaleb: 2799 on a Stride in the Stride step only, not on other RC placements");
    kx_fire = NULL; kx_phase = NULL;
    {   /* Generation Break: RC 3 holds an X-Access unit, RC 5 a normal unit */
        KxFieldCountFn c0 = kx_field_count; KxFieldRecFn r0 = kx_field_rec;
        static uint8_t fighter[8];
        *(uint32_t *)(kx_t_gb_live[0] + 0x18) = 27938u; *(void **)(kx_t_gb_rec[0] + 0xD0) = kx_t_gb_live[0];
        *(uint32_t *)(kx_t_gb_live[1] + 0x18) = 27911u; *(void **)(kx_t_gb_rec[1] + 0xD0) = kx_t_gb_live[1];
        kx_field_count = kx_t_fcount; kx_field_rec = kx_t_frec;
        CHECK(kaleb_xaccess_gb(fighter) == 1 && kaleb_xaccess_gb(NULL) == 0, "kaleb: X-Access units on RC count for Generation Break");
        kx_field_count = c0; kx_field_rec = r0;
    }
}

static void install_kaleb_xaccess(void)
{
    kx_face_up = (KxCardFn)RVA(0x1401196e0);
    kx_field_count = (KxFieldCountFn)RVA(0x140133f30);
    kx_field_rec = (KxFieldRecFn)RVA(0x140133de0);
}
