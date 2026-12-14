/* ---- v10.6.64: "the drive becomes N" as a set value, and the D-Legion drive step (Daicrawler D-PR/1441) ------------
 * #included by vgdd2_engine.c after deckname.c. No new numbers.
 *
 * Report (2026-11-01 .. 11-07, several players): Dimensional Robo, Daicrawler (D-PR/1441, 1442; {AUTO}{Soul} when your
 * vanguard stands by a card's ability: [bind this card], the drive of all of your vanguards becomes 1) does nothing in
 * live fights after Daiyusha's restand in a Daikaiser D-Legion: the re-attack makes no drive check. Every replay of
 * those fights (tester recordings 20261101-155456 / 20261104-095641) gives Daikaiser 2 -> 0 (Daiyusha: all of your
 * vanguards drive -2) -> 1 (Daicrawler) and one drive check, also with both fighters on the live AI thinker
 * (2026-11-07), so the live-only cause was never seen. This module makes the two places the drive can be lost
 * independent of timing and of the attack's bookkeeping, and logs what it does (vgdd2_engine.log, "v10.6.64"):
 *
 *  1. Action 188 ("the drive becomes N", status kind 6) is a delta the game works out when the effect resolves:
 *     status_amount_adjust 0x140302340 appends N - card_drive(target). A drive read at that moment that is not the
 *     drive the card ends up with (a change not yet appended, or one applied twice) leaves the card at a value other
 *     than N. Now every 188 target is noted (card + version, source card, N, the amount the game appended, turn) from
 *     the effect dispatcher, and card_drive 0x140116af0 (replaced: 17 bytes, trampoline) reads such a card as
 *         N + (the kind-6 statuses appended AFTER that 188 status)
 *     i.e. "becomes N" wins over everything before it and later changes still apply (as the official rules order
 *     them). Both sums come from the game's own status_sum 0x1401128a0 (the whole list minus the list up to and with
 *     the 188 entry), so its rules for decreases (statuses 0xb5 / 0x40) still apply. When the 188 status is gone (end
 *     of turn) or the card moved (version), the game's value is used. Card flag 0x400 (statuses ignored) too.
 *     Normally N + later == the game's own value; a difference is logged.
 *  2. The drive step 0x1400d2f10 (state 1: battle_attacker(battle, 1) must return the attacker and 0x140117fc0 must
 *     allow drive checks; state 2: card_drive(attacker) - checks done <= 0 ends it). For a D-Legion (CR 10.6.1.2.1:
 *     the legion drive checks with its leader's drive):
 *       - battle_attacker 0x14014df00 (replaced, 15 bytes) called from the drive step (0x1400d3069 state 1,
 *         0x1400d30b7 state 2, 0x1400d2cd3 its check 0x1400d2c90): if the game's answer is "none" while the battle's
 *         attacker record names a D-Legion leader (or its attached mate) still in D-Legion on the turn player's VC, that
 *         leader is the attacker;
 *       - can drive 0x140117fc0 (replaced, 16 bytes) called from the drive step (0x1400d307a): a D-Legion leader or
 *         mate on VC may drive check unless status 0x8c says it may not;
 *       - card_drive called from the drive step's count (0x1400d30fc): an attached mate counts with its leader's drive.
 *     Each D-Legion drive step count is logged once per check (attacker, its drive, checks done). */
#define LD_ACTION_BECOMES 188
#define LD_KIND_DRIVE     6
#define LD_ST_NO_DRIVE    0x8C
#define LD_FLAG_NO_STATUS 0x400
#define LD_MAX            16
#define LD_LOGS           80
#define LD_DONE(g)        (*(int32_t *)((g) + 0x6B0 + 0x60 + 0xC48))   /* drive_checks_done 0x14014e250 */
#define LD_REC_LIVE(b)    (*(uint8_t **)((uint8_t *)(b) + 8 + 0xD0))   /* the battle's attacker record -> live card */

typedef struct LdNote {
    uint8_t *card;      /* the target of the 188 effect */
    uint8_t *src;       /* the status's source card (status +0) */
    uint32_t ver;       /* FC_VERSION(card) at resolution */
    int32_t n;          /* "becomes N" */
    int32_t amount;     /* what the game appended (N - its drive then) */
    int32_t turn;
    uint32_t seq;
} LdNote;

typedef int32_t (*LdDriveFn)(void *card);
typedef void *(*LdAttackerFn)(void *battle, uint8_t check);
typedef uint8_t (*LdCanDriveFn)(void *card);
typedef int32_t (*LdSumFn)(void *list, int32_t kind, uint8_t positive_only);

static LdNote g_ld[LD_MAX];
static int g_ld_used;                  /* notes held (fast path of the card_drive hook) */
static uint32_t g_ld_seq;
static int g_ld_logs;
static LdDriveFn g_ld_drive_orig;      /* trampoline of 0x140116af0 */
static LdAttackerFn g_ld_att_orig;     /* trampoline of 0x14014df00 */
static LdCanDriveFn g_ld_can_orig;     /* trampoline of 0x140117fc0 */
static LdSumFn g_ld_sum;               /* 0x1401128a0 */
static StatusHasFn g_ld_has;           /* 0x140112a30 */
static int g_ld_ok;

#define LD_LOG(...) do { if (g_ld_logs++ < LD_LOGS) elog(__VA_ARGS__); } while (0)

static void ld_fight_reset(void)
{
    memset(g_ld, 0, sizeof g_ld);
    g_ld_used = 0; g_ld_seq = 0; g_ld_logs = 0;
}

static uintptr_t ld_ret(void *ra) { return (uintptr_t)((uint8_t *)ra - g_base) + 0x140000000ull; }

/* ---- 1. "the drive becomes N" ----------------------------------------------------------------------------- */

static LdNote *ld_note_of(uint8_t *card)
{
    int i;
    LdNote *best = NULL;
    int32_t t = turn_no();
    for (i = 0; i < LD_MAX; i++)
        if (g_ld[i].card == card && g_ld[i].turn == t && g_ld[i].ver == FC_VERSION(card) &&
            (!best || g_ld[i].seq > best->seq))
            best = &g_ld[i];
    return best;
}

/* index of the note's 188 status in the card's list (the last match), or -1 */
static int ld_entry(uint8_t *card, const LdNote *nt)
{
    int i, n = FC_STATUS_N(card), at = -1;
    uint8_t *e = FC_STATUS(card);
    for (i = 0; e && i < n && i < 400; i++, e += STATUS_SIZE)
        if (e[0x38] && *(int32_t *)(e + 0x1C) == LD_KIND_DRIVE && *(uint8_t **)e == nt->src &&
            *(int32_t *)(e + 0x20) == nt->amount)
            at = i;
    return at;
}

/* The drive of a card a 188 effect set this turn: N + the drive statuses appended after it. */
static int32_t ld_adjust(uint8_t *card, int32_t game_value)
{
    LdNote *nt;
    uint8_t head[0x20];
    int at;
    int32_t all, upto, v;
    if (!card || (FC_FLAGS(card) & LD_FLAG_NO_STATUS) || !(nt = ld_note_of(card))) return game_value;
    at = ld_entry(card, nt);
    if (at < 0) return game_value;
    memcpy(head, card + 0x68, sizeof head);          /* the status list header: +0xC count, +0x18 entries */
    *(int32_t *)(head + 0xC) = at + 1;
    all = g_ld_sum(card + 0x68, LD_KIND_DRIVE, 0);
    upto = g_ld_sum(head, LD_KIND_DRIVE, 0);
    v = nt->n + (all - upto);
    if (v != game_value)
        LD_LOG("v10.6.64 drive becomes %d: card %u drive %d -> %d (the game appended %d, later changes %d)",
               nt->n, FC_ID(card), game_value, v, nt->amount, all - upto);
    return v;
}

/* Effect dispatcher, action 188, before the game's status act runs: note every target with the amount it got. */
static void ld_note_effect(uint8_t *eff, uint8_t *targets, void *addl)
{
    int i, k, n = targets ? *(int32_t *)(targets + 0xC) : 0;
    uint8_t **d = targets ? *(uint8_t ***)(targets + 0x18) : NULL;
    uint8_t *recs = addl ? *(uint8_t **)((uint8_t *)addl + 0x18) : NULL;
    if (!eff || !d || !recs) return;
    for (i = 0; i < n && i < 16; i++) {
        uint8_t *card = d[i], *rec = recs + (size_t)i * STATUS_SIZE;
        LdNote *slot = NULL;
        if (!card || *(int32_t *)(rec + 0x1C) != LD_KIND_DRIVE) continue;
        for (k = 0; k < LD_MAX && !slot; k++) if (g_ld[k].card == card) slot = &g_ld[k];   /* one note per card */
        for (k = 0; k < LD_MAX && !slot; k++) if (!g_ld[k].card) slot = &g_ld[k];
        if (!slot) {                                                                       /* full: the oldest */
            slot = &g_ld[0];
            for (k = 1; k < LD_MAX; k++) if (g_ld[k].seq < slot->seq) slot = &g_ld[k];
        }
        slot->card = card;
        slot->src = *(uint8_t **)rec;
        slot->ver = FC_VERSION(card);
        slot->n = *(int32_t *)(eff + 0x6C);
        slot->amount = *(int32_t *)(rec + 0x20);
        slot->turn = turn_no();
        slot->seq = ++g_ld_seq;
        g_ld_used = 1;
        LD_LOG("v10.6.64 drive becomes %d: card %u (drive now %d), the game appends %d, source %u",
               slot->n, FC_ID(card), g_ld_drive_orig ? ld_adjust(card, g_ld_drive_orig(card)) : 0, slot->amount,
               slot->src ? FC_ID(slot->src) : 0);
    }
}

/* ---- 2. the D-Legion drive step ----------------------------------------------------------------------------- */

/* The leader of the D-Legion `c` belongs to (c itself or its partner), still in D-Legion on VC, or NULL. */
static uint8_t *ld_legion_leader(uint8_t *c)
{
    uint8_t *p;
    if (!c) return NULL;
    if (!(FC_FLAGS(c) & ATTACHED_FLAG)) return dl_mate_of(c) && CARD_ZONE(c) == 1 ? c : NULL;
    if (!dl_active_mate(c) || !(p = dl_partner(c))) return NULL;
    return CARD_ZONE(p) == 1 && dl_mate_of(p) == c ? p : NULL;
}

/* battle_attacker said "none" in the drive step: the record's D-Legion leader, if it is the turn player's. */
static uint8_t *ld_attacker_fallback(uint8_t *battle)
{
    uint8_t *g = game(), *leader;
    if (!g || !battle) return NULL;
    leader = ld_legion_leader(LD_REC_LIVE(battle));
    if (!leader || FC_PLAYER(leader) != TURN_PLAYER(g)) return NULL;
    LD_LOG("v10.6.64 D-Legion drive step: the game found no attacker, the legion leader %u attacks (drive %d)",
           FC_ID(leader), ((LdDriveFn)RVA(0x140116af0))(leader));
    return leader;
}

static int ld_is_step_attacker_site(uintptr_t ret)
{
    return ret == 0x1400d3069 || ret == 0x1400d30b7 || ret == 0x1400d2cd3;
}

static void *ld_attacker_hook(uint8_t *battle, uint8_t check)
{
    void *r = g_ld_att_orig(battle, check);
    if (r || !battle || !ld_is_step_attacker_site(ld_ret(_ReturnAddress()))) return r;
    GUARDED("D-Legion drive step attacker", r = ld_attacker_fallback(battle));
    return r;
}

/* the drive step's "may drive check" said no: a D-Legion unit on VC may, unless status 0x8c */
static uint8_t ld_can_drive_fallback(uint8_t *card)
{
    uint8_t *leader = ld_legion_leader(card);
    if (!leader || g_ld_has(leader + 0x68, LD_ST_NO_DRIVE, NULL, 1) || g_ld_has(card + 0x68, LD_ST_NO_DRIVE, NULL, 1))
        return 0;
    LD_LOG("v10.6.64 D-Legion drive step: card %u was not allowed to drive check, the legion (leader %u) is", FC_ID(card),
           FC_ID(leader));
    return 1;
}

static uint8_t ld_can_drive_hook(uint8_t *card)
{
    uint8_t r = g_ld_can_orig(card);
    if (r || !card || ld_ret(_ReturnAddress()) != 0x1400d307a) return r;
    GUARDED("D-Legion may drive check", r = ld_can_drive_fallback(card));
    return r;
}

/* the drive step's count: an attached mate counts with its leader's drive; every D-Legion count is logged */
static int32_t ld_step_drive(uint8_t *card, int32_t d)
{
    uint8_t *g = game(), *leader = ld_legion_leader(card);
    if (!leader) return d;
    if (leader != card) d = ((LdDriveFn)RVA(0x140116af0))(leader);
    LD_LOG("v10.6.64 D-Legion drive step: attacker %u%s, drive %d, checks done %d", FC_ID(card),
           leader != card ? " (mate: the leader's drive)" : "", d, g ? LD_DONE(g) : -1);
    return d;
}

static int32_t ld_drive_hook(uint8_t *card)
{
    int32_t d = g_ld_drive_orig(card);
    uintptr_t ret = ld_ret(_ReturnAddress());
    if (!card) return d;
    if (g_ld_used) GUARDED("drive becomes N", d = ld_adjust(card, d));
    if (ret == 0x1400d30fc) GUARDED("D-Legion drive count", d = ld_step_drive(card, d));
    return d;
}

static void install_legion_drive(void)
{
    static const uint8_t drive_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x18, 0x57, 0x48, 0x83, 0xec, 0x20, 0x8b, 0x41, 0x5c,
                                          0x48, 0x8d, 0x59, 0x68};                               /* 0x140116af0 */
    static const uint8_t att_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x57, 0x48, 0x83, 0xec, 0x20, 0x48, 0x8b, 0xd9,
                                        0x84, 0xd2};                                             /* 0x14014df00 */
    static const uint8_t can_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x10, 0x57, 0x48, 0x83, 0xec, 0x20, 0x48, 0x8b, 0xd9,
                                        0x41, 0xb1, 0x01};                                       /* 0x140117fc0 */
    /* the drive step's call sites the hooks look for */
    static const uint8_t s1[] = {0xe8, 0x97, 0xae, 0x07, 0x00, 0x48, 0x85, 0xc0};                 /* 0x1400d3064 */
    static const uint8_t s2[] = {0xe8, 0x49, 0xae, 0x07, 0x00, 0x48, 0x8b, 0xe8};                 /* 0x1400d30b2 */
    static const uint8_t s3[] = {0xe8, 0x46, 0x4f, 0x04, 0x00, 0x84, 0xc0};                       /* 0x1400d3075 */
    static const uint8_t s4[] = {0xe8, 0xf4, 0x39, 0x04, 0x00, 0x2b, 0xc3};                       /* 0x1400d30f7 */
    static const uint8_t s5[] = {0xe8, 0x2d, 0xb2, 0x07, 0x00, 0x4c, 0x8b, 0xf0};                 /* 0x1400d2cce */
    g_ld_sum = (LdSumFn)RVA(0x1401128a0);
    g_ld_has = (StatusHasFn)RVA(0x140112a30);
    if (memcmp(RVA(0x1400d3064), s1, sizeof s1) != 0 || memcmp(RVA(0x1400d30b2), s2, sizeof s2) != 0 ||
        memcmp(RVA(0x1400d3075), s3, sizeof s3) != 0 || memcmp(RVA(0x1400d30f7), s4, sizeof s4) != 0 ||
        memcmp(RVA(0x1400d2cce), s5, sizeof s5) != 0) {
        elog("v10.6.64 D-Legion drive: unexpected bytes in the drive step 0x1400d2f10, NOT installed");
        return;
    }
    g_ld_drive_orig = (LdDriveFn)hook("card drive (drive becomes N, D-Legion)", RVA(0x140116af0), drive_bytes,
                                      sizeof drive_bytes, (void *)ld_drive_hook);
    g_ld_att_orig = (LdAttackerFn)hook("battle attacker (D-Legion drive step)", RVA(0x14014df00), att_bytes,
                                       sizeof att_bytes, (void *)ld_attacker_hook);
    g_ld_can_orig = (LdCanDriveFn)hook("may drive check (D-Legion drive step)", RVA(0x140117fc0), can_bytes,
                                       sizeof can_bytes, (void *)ld_can_drive_hook);
    g_ld_ok = g_ld_drive_orig && g_ld_att_orig && g_ld_can_orig;
}

/* ---- self test ------------------------------------------------------------------------------------------------ */
static int32_t t_ld_base = 2;
static int32_t t_ld_sum(void *list, int32_t kind, uint8_t positive_only)
{
    int i, n = *(int32_t *)((uint8_t *)list + 0xC);
    uint8_t *e = *(uint8_t **)((uint8_t *)list + 0x18);
    int32_t s = 0;
    for (i = 0; e && i < n; i++, e += STATUS_SIZE)
        if (e[0x38] && *(int32_t *)(e + 0x1C) == kind && (!positive_only || *(int32_t *)(e + 0x20) >= 0))
            s += *(int32_t *)(e + 0x20);
    return s;
}
static int32_t t_ld_drive(void *card)
{
    return (FC_FLAGS(card) & LD_FLAG_NO_STATUS) ? 1 : t_ld_base + t_ld_sum((uint8_t *)card + 0x68, LD_KIND_DRIVE, 0);
}
static int32_t t_ld_no8c;
static uint8_t t_ld_has(void *list, int32_t kind, void *card, uint8_t filtered)
{ (void)list; (void)card; (void)filtered; return kind == LD_ST_NO_DRIVE && t_ld_no8c; }

static void t_ld_status(uint8_t *e, void *src, int32_t kind, int32_t amount, int32_t end)
{
    memset(e, 0, STATUS_SIZE);
    *(void **)e = src; *(int32_t *)(e + 0x1C) = kind; *(int32_t *)(e + 0x20) = amount; *(int32_t *)(e + 0x14) = end;
    e[0x38] = 1;
}

static void self_test_legion_drive(void)
{
    static uint8_t g[0x4000], leader[0x100], mate[0x100], daiyusha_src[0x100], crawler[0x100], other[0x100];
    static uint8_t st[6 * STATUS_SIZE], mst[3 * STATUS_SIZE], eff[0x90], targets[0x20], addl[0x20], recs[2 * STATUS_SIZE];
    static uint8_t battle[0x100], *tl[2], *links[1];
    uint8_t *saved_game = g_test_game;
    LdDriveFn d0 = g_ld_drive_orig; LdSumFn s0 = g_ld_sum; StatusHasFn h0 = g_ld_has;
    int l0 = g_ld_logs;
    elog("self test: drive becomes N, D-Legion drive step (v10.6.64)");
    CHECK(g_ld_ok && RVA(0x140116af0)[0] == 0xFF && RVA(0x14014df00)[0] == 0xFF && RVA(0x140117fc0)[0] == 0xFF,
          "card drive 0x140116af0, battle attacker 0x14014df00, may drive check 0x140117fc0 hooked");
    if (!g_ld_ok) return;   /* the tests below call card_drive through its patched site */
    memset(g, 0, sizeof g); memset(leader, 0, sizeof leader); memset(mate, 0, sizeof mate);
    memset(daiyusha_src, 0, sizeof daiyusha_src); memset(crawler, 0, sizeof crawler); memset(other, 0, sizeof other);
    g_test_game = g; TURN_NO(g) = 6; TURN_PLAYER(g) = 0;
    g_ld_drive_orig = t_ld_drive; g_ld_sum = t_ld_sum; g_ld_has = t_ld_has; t_ld_no8c = 0;
    ld_fight_reset();
    *(uint32_t *)(leader + 0x18) = 8808; *(uint32_t *)(mate + 0x18) = 6818; *(uint32_t *)(crawler + 0x18) = 13697;
    *(uint32_t *)(daiyusha_src + 0x18) = 6818; *(uint32_t *)(other + 0x18) = 7000;
    /* a D-Legion: leader with the marked 141 of the mate, the mate attached and linked */
    CARD_ZONE(leader) = 1; CARD_ZONE(mate) = 1; FC_PLAYER(leader) = 0; FC_PLAYER(mate) = 0;
    FC_FLAGS(mate) = ATTACHED_FLAG; links[0] = leader; FC_LINKS_N(mate) = 1; FC_LINKS(mate) = links;
    FC_LINKS_N(leader) = 1;
    FC_VERSION(leader) = 3; FC_VERSION(mate) = 2;
    t_ld_status(st, mate, 141, 0, DL_END);
    t_ld_status(st + STATUS_SIZE, mate, LD_KIND_DRIVE, -2, 4);           /* Daiyusha: all of your vanguards -2 */
    FC_STATUS(leader) = st; FC_STATUS_N(leader) = 2;
    t_ld_status(mst, mate, LD_KIND_DRIVE, -2, 4);
    FC_STATUS(mate) = mst; FC_STATUS_N(mate) = 1;
    CHECK(ld_legion_leader(leader) == leader && ld_legion_leader(mate) == leader && ld_legion_leader(other) == NULL,
          "legion leader: the leader itself, the mate's partner, nobody for another card");

    /* Daicrawler resolves: 188 amount 1 to both, the game appends 1 - drive = +1 */
    tl[0] = leader; tl[1] = mate; *(int32_t *)(targets + 0xC) = 2; *(uint8_t ***)(targets + 0x18) = tl;
    *(int16_t *)(eff + 0x68) = LD_ACTION_BECOMES; *(int32_t *)(eff + 0x6C) = 1;
    t_ld_status(recs, crawler, LD_KIND_DRIVE, 1, 4); t_ld_status(recs + STATUS_SIZE, crawler, LD_KIND_DRIVE, 1, 4);
    *(uint8_t **)(addl + 0x18) = recs;
    ld_note_effect(eff, targets, addl);
    CHECK(g_ld_used && ld_note_of(leader) && ld_note_of(mate) && ld_note_of(leader)->n == 1 &&
          ld_note_of(leader)->amount == 1 && ld_note_of(leader)->src == crawler, "188: both targets noted with N and amount");
    t_ld_status(st + 2 * STATUS_SIZE, crawler, LD_KIND_DRIVE, 1, 4); FC_STATUS_N(leader) = 3;
    CHECK(ld_drive_hook(leader) == 1, "normal case: 2 - 2 + 1 = 1, same as the game");
    /* the game appended a stale amount (the -2 was not counted at resolution): 2 - 2 - 1 = -1 -> 1 */
    *(int32_t *)(st + 2 * STATUS_SIZE + 0x20) = -1; ld_note_of(leader)->amount = -1;
    CHECK(t_ld_drive(leader) == -1 && ld_drive_hook(leader) == 1, "stale amount at resolution: the drive is still 1");
    /* a change after it still applies */
    t_ld_status(st + 3 * STATUS_SIZE, other, LD_KIND_DRIVE, 1, 4); FC_STATUS_N(leader) = 4;
    CHECK(ld_drive_hook(leader) == 2, "a later +1: 1 + 1 = 2");
    st[3 * STATUS_SIZE + 0x38] = 0;
    CHECK(ld_drive_hook(leader) == 1, "an inactive later status is not counted");
    FC_STATUS_N(leader) = 3;
    /* not this turn / moved / statuses ignored / status gone: the game's value */
    TURN_NO(g) = 7;
    CHECK(ld_drive_hook(leader) == -1, "next turn: the game's value");
    TURN_NO(g) = 6; FC_VERSION(leader) = 4;
    CHECK(ld_drive_hook(leader) == -1, "card moved (version): the game's value");
    FC_VERSION(leader) = 3; FC_FLAGS(leader) = LD_FLAG_NO_STATUS;
    CHECK(ld_drive_hook(leader) == 1 && t_ld_drive(leader) == 1, "flag 0x400 (statuses ignored): the game's value");
    FC_FLAGS(leader) = 0; FC_STATUS_N(leader) = 2;
    CHECK(ld_drive_hook(leader) == 0, "the 188 status ended: the game's value (2 - 2)");
    FC_STATUS_N(leader) = 3;
    CHECK(ld_drive_hook(other) == t_ld_base, "a card without a note: the game's value");
    /* a second 188 on the same card replaces the note */
    *(int32_t *)(eff + 0x6C) = 3; tl[0] = leader; *(int32_t *)(targets + 0xC) = 1;
    t_ld_status(recs, other, LD_KIND_DRIVE, 2, 4);
    ld_note_effect(eff, targets, addl);
    t_ld_status(st + 3 * STATUS_SIZE, other, LD_KIND_DRIVE, 2, 4); FC_STATUS_N(leader) = 4;
    CHECK(ld_note_of(leader)->n == 3 && ld_drive_hook(leader) == 3, "a later \"becomes 3\" wins");
    FC_STATUS_N(leader) = 3; *(int32_t *)(eff + 0x6C) = 1;
    ld_fight_reset();
    CHECK(!g_ld_used && !ld_note_of(leader) && ld_drive_hook(leader) == -1, "fight reset: no notes, the game's value");

    /* drive step: the attacker the game did not find, may drive check, the mate's count */
    LD_REC_LIVE(battle) = leader;
    CHECK(ld_attacker_fallback(battle) == leader, "no attacker found: the D-Legion leader on VC attacks");
    LD_REC_LIVE(battle) = mate;
    CHECK(ld_attacker_fallback(battle) == leader, "record names the mate: its leader");
    TURN_PLAYER(g) = 1;
    CHECK(ld_attacker_fallback(battle) == NULL, "not the turn player's legion: none");
    TURN_PLAYER(g) = 0; LD_REC_LIVE(battle) = other;
    CHECK(ld_attacker_fallback(battle) == NULL, "another card: none");
    CARD_ZONE(leader) = 3; LD_REC_LIVE(battle) = leader;
    CHECK(ld_attacker_fallback(battle) == NULL, "leader no longer on VC: none");
    CARD_ZONE(leader) = 1;
    CHECK(ld_can_drive_fallback(leader) == 1 && ld_can_drive_fallback(mate) == 1 && ld_can_drive_fallback(other) == 0,
          "may drive check: leader and mate yes, another card no");
    t_ld_no8c = 1;
    CHECK(ld_can_drive_fallback(leader) == 0, "status 0x8c: no drive check");
    t_ld_no8c = 0;
    CHECK(ld_step_drive(mate, 5) == t_ld_drive(leader) && ld_step_drive(leader, 5) == 5 && ld_step_drive(other, 5) == 5,
          "drive count: the mate uses the leader's drive; leader and others unchanged");
    FC_FLAGS(mate) = 0;
    CHECK(ld_legion_leader(mate) == NULL, "a detached mate is not in the legion");

    ld_fight_reset();
    g_ld_drive_orig = d0; g_ld_sum = s0; g_ld_has = h0; g_ld_logs = l0;
    g_test_game = saved_game;
}
