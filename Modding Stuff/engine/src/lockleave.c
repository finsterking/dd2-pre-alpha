/* ---- v10.6.144: a locked card that leaves the rear-guard circles is no longer locked (lockleave.c, ours) -------------
 * #included from vgdd2_engine.c after lockpick.c (uses RVA, GUARDED, CHECK, elog, hook, FC_FLAGS, FC_ID).
 *
 * User 2026-11-17 (vintage BT15/003 Liberator, Monarch Sanctuary Alfred, Gold Paladin G3): its ACT puts "all of your
 * rear-guards and locked cards on the top of your deck in any order, look at five cards from the top of your deck,
 * search for up to five cards with "Liberator" in its card name from among them, call them to separate (RC)". With
 * locked cards on the field the cards went to the deck, but the red lock rings stayed on the emptied circles and none
 * of the looked-at cards could be called (calling from the hand afterwards worked).
 *
 * Cause: the lock is card +0x5C bit 0x400 (set by FightActLock 0x1400eada6 and by move flag bit 15 in move_apply_flags
 * 0x14032c205 = FightActPutLock). Only two places clear it: FightActUnlock state 2 (0x1400eb0b6) and
 * FightActAppendReturn (0x1400e1c26); both also stop the card view's lock ring (effect slot 0x12 = view +0x808, played
 * by sub_140340d20 as effect 0xAA at the card's place; stopped by 0x140342750). Every other move keeps the bit. Alfred's
 * action 39 = FightActReturnDeck (RemoveCard, then AppendCard -> move_apply_flags -> zone_insert) put the cards into the
 * deck still "locked". A locked card has no name (card_base_names 0x140116200) and no shield, so the looked-at
 * Liberators failed the select's name filter (with every rear-guard locked, nothing at all could be called); drawn
 * later, such a card would be stuck in the hand the same way. The ring, left where the card had been, stayed too.
 * The circles themselves were fine: circle_kind_is 0x1401362e0 reads the lock from the cards still in the circle.
 *
 * Rule: a card that moves to another zone becomes a new card, and only a card on a rear-guard circle can be locked.
 * zone_insert 0x1401323c0 is where every card is put into a zone (AppendCard's move_apply_flags, AppendReturn, the
 * setup's handicap, replay.c / scenario.c moves) and is detoured: a card with bit 0x400 going anywhere but ePosition
 * 2..6 loses the bit and its view's lock ring (view_find 0x140349f50: no view is created) before the game inserts it.
 * Inserts onto rear-guard circles (FightActPutLock flags 0x8027, the scenario tool's locked rear-guards, a rear-guard
 * moved to another circle) are untouched. No animation: the card is already on its way out.
 * aibridge.c (v10.6.84, the fan AI's notebook) already detours zone_insert when the AI bridge installs: then its
 * ai_insert_hook calls lockleave_on_insert before the game's insert and no second detour is made (install_lockleave
 * runs after install_ai_bridge and reads the site's jump target). Otherwise lockleave.c detours it itself. */

#define LL_LOCKED 0x400u

typedef void (*LlInsertFn)(uint8_t *f, uint8_t *card, int32_t zone, uint8_t front, uint8_t flag);   /* 0x1401323c0 */
typedef void *(*LlAnimMgrFn)(void);                          /* 0x1400c51e0 anim_mgr */
typedef uint8_t *(*LlFindViewFn)(void *mgr, uint8_t *card);  /* 0x140349f50 view_find (NULL if the card has none) */
typedef void (*LlRingStopFn)(uint8_t *view);                 /* 0x140342750 = card_effect_stop(view, 0x12) */

static LlInsertFn ll_insert_orig;
static LlAnimMgrFn ll_anim_mgr;
static LlFindViewFn ll_find_view;
static LlRingStopFn ll_ring_stop;
static int g_ll_on;
static int g_ll_via_ai;        /* 1: aibridge.c's ai_insert_hook owns the zone_insert detour and calls lockleave_on_insert */
static int g_ll_logs;
static uint64_t ai_insert_hook(uint8_t *fighter, uint8_t *card, uint64_t zone, uint64_t front, uint64_t a5);   /* aibridge.c */

static void lockleave_fight_reset(void) { g_ll_logs = 0; }

static int ll_is_rc(int zone) { return zone >= 2 && zone <= 6; }

/* `card` is about to be put in ePosition `zone`: a locked card going anywhere but a rear-guard circle is unlocked and
   its lock ring stopped. 1 = it was unlocked. */
static int ll_leave(uint8_t *card, int zone)
{
    uint8_t *view = NULL;
    void *mgr;
    if (!card || !(FC_FLAGS(card) & LL_LOCKED) || ll_is_rc(zone)) return 0;
    FC_FLAGS(card) &= ~LL_LOCKED;
    mgr = ll_anim_mgr ? ll_anim_mgr() : NULL;
    if (mgr && ll_find_view) view = ll_find_view(mgr, card);
    if (view && ll_ring_stop) ll_ring_stop(view);
    if (g_ll_logs++ < 40)
        elog("lock leave: card %u put in zone %d while locked -> unlocked%s", FC_ID(card), zone,
             view ? (ll_ring_stop ? ", lock ring stopped" : ", lock ring NOT stopped (no stop function)") : " (no view)");
    return 1;
}

static void ll_insert_hook(uint8_t *f, uint8_t *card, int32_t zone, uint8_t front, uint8_t flag)
{
    GUARDED("lock leave", ll_leave(card, (int16_t)zone));
    ll_insert_orig(f, card, zone, front, flag);
}

/* from aibridge.c ai_insert_hook, before the game's zone_insert */
static void lockleave_on_insert(uint8_t *card, int zone)
{
    if (g_ll_via_ai) GUARDED("lock leave", ll_leave(card, zone));
}

/* 0x140342750: mov edx, 0x12 ; jmp card_effect_stop 0x140347250 */
static const uint8_t ll_stop_bytes[] = {0xBA, 0x12, 0x00, 0x00, 0x00, 0xE9, 0xF6, 0x4A, 0x00, 0x00};

static void install_lockleave(void)
{
    /* zone_insert: mov [rsp+8],rbx; mov [rsp+0x10],rbp; mov [rsp+0x18],rsi (15 bytes; then push rdi) */
    static const uint8_t ins_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10,
                                        0x48, 0x89, 0x74, 0x24, 0x18};
    /* view_find: mov [rsp+0x10],rbx; push rsi; sub rsp,0x20; mov rbx,rdx; mov rsi,rcx */
    static const uint8_t find_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x10, 0x56, 0x48, 0x83, 0xEC, 0x20, 0x48, 0x8B, 0xDA};
    ll_anim_mgr = (LlAnimMgrFn)RVA(0x1400c51e0);
    ll_find_view = memcmp(RVA(0x140349f50), find_bytes, sizeof find_bytes) == 0 ? (LlFindViewFn)RVA(0x140349f50) : NULL;
    ll_ring_stop = memcmp(RVA(0x140342750), ll_stop_bytes, sizeof ll_stop_bytes) == 0 ? (LlRingStopFn)RVA(0x140342750) : NULL;
    {   /* aibridge.c's detour already there: jmp [rip+0] ; dq ai_insert_hook */
        uint8_t *site = RVA(0x1401323c0);
        g_ll_via_ai = site[0] == 0xFF && site[1] == 0x25 && *(uint32_t *)(site + 2) == 0 &&
                      *(uint64_t *)(site + 6) == (uint64_t)ai_insert_hook;
    }
    if (!g_ll_via_ai)
        ll_insert_orig = (LlInsertFn)hook("zone insert (a locked card leaving the circles is unlocked)", RVA(0x1401323c0),
                                          ins_bytes, sizeof ins_bytes, (void *)ll_insert_hook);
    g_ll_on = g_ll_via_ai || ll_insert_orig != NULL;
    elog("v10.6.144 lock leave: %s%s%s%s", g_ll_on ? "on" : "OFF (zone_insert 0x1401323c0 differs)",
         g_ll_via_ai ? " (through the AI notebook's zone_insert detour)" : "",
         g_ll_on && !ll_find_view ? ", view_find differs: lock rings stay" : "",
         g_ll_on && !ll_ring_stop ? ", ring stop 0x140342750 differs: lock rings stay" : "");
}

/* ---- self test -------------------------------------------------------------------------------------------- */
static uint8_t t_ll_view[0x900];
static int t_ll_stops, t_ll_finds;
static uint8_t *t_ll_find_result;
static void *t_ll_mgr(void) { return (void *)t_ll_view; }
static uint8_t *t_ll_find(void *mgr, uint8_t *card) { (void)mgr; (void)card; t_ll_finds++; return t_ll_find_result; }
static void t_ll_stop(uint8_t *view) { if (view == t_ll_view) t_ll_stops++; }

static void self_test_lockleave(void)
{
    static uint8_t card[0x100];
    static const uint8_t clear_bytes[] = {0x81, 0x61, 0x5C, 0xFF, 0xFB, 0xFF, 0xFF, 0xC3};   /* and [rcx+0x5c],~0x400; ret */
    static const uint8_t set_bytes[] = {0x81, 0x49, 0x5C, 0x00, 0x04, 0x00, 0x00, 0xC3};     /* or [rcx+0x5c],0x400; ret */
    LlAnimMgrFn m0 = ll_anim_mgr;
    LlFindViewFn f0 = ll_find_view;
    LlRingStopFn s0 = ll_ring_stop;
    elog("self test: a locked card leaving the rear-guard circles is unlocked (lockleave.c)");
    CHECK(g_ll_on && (g_ll_via_ai || ll_insert_orig != NULL), "zone_insert 0x1401323c0 detoured (own detour or aibridge.c's)");
    CHECK(!g_ll_via_ai || (RVA(0x1401323c0)[0] == 0xFF && *(uint64_t *)(RVA(0x1401323c0) + 6) == (uint64_t)ai_insert_hook),
          "through aibridge.c: the site still jumps to ai_insert_hook");
    CHECK(ll_find_view != NULL && ll_ring_stop != NULL, "view_find 0x140349f50 and the lock ring stop 0x140342750 found");
    CHECK(memcmp(RVA(0x140119800), clear_bytes, sizeof clear_bytes) == 0 &&
          memcmp(RVA(0x140119750), set_bytes, sizeof set_bytes) == 0,
          "card +0x5C bit 0x400 is the lock (0x140119750 sets it, 0x140119800 clears it)");
    CHECK(RVA(0x1400eb0b6)[0] == 0xE8 && RVA(0x1400e1c26)[0] == 0xE8 && RVA(0x1400e1c52)[0] == 0xE8 &&
          RVA(0x1400e1c26) + 5 + *(int32_t *)(RVA(0x1400e1c26) + 1) == RVA(0x140119800) &&
          RVA(0x1400e1c52) + 5 + *(int32_t *)(RVA(0x1400e1c52) + 1) == RVA(0x140342750),
          "the game's own unlocks: AppendReturn clears the bit and stops the ring the same way");

    ll_anim_mgr = t_ll_mgr; ll_find_view = t_ll_find; ll_ring_stop = t_ll_stop;
    t_ll_find_result = t_ll_view; t_ll_stops = t_ll_finds = 0;
    memset(card, 0, sizeof card);
    FC_FLAGS(card) = LL_LOCKED | 0x1;
    CHECK(ll_leave(card, 8) == 1 && FC_FLAGS(card) == 0x1 && t_ll_stops == 1,
          "locked card put in the deck (8): bit 0x400 cleared, other bits kept, lock ring stopped");
    FC_FLAGS(card) = LL_LOCKED | 0x3;
    CHECK(ll_leave(card, 11) == 1 && FC_FLAGS(card) == 0x3 && t_ll_stops == 2, "locked card put in the drop (11): unlocked");
    FC_FLAGS(card) = LL_LOCKED;
    CHECK(ll_leave(card, 9) == 1 && ll_leave(card, 9) == 0 && t_ll_stops == 3, "hand (9): unlocked once, then nothing to do");
    FC_FLAGS(card) = LL_LOCKED | 0x1;
    CHECK(ll_leave(card, 2) == 0 && ll_leave(card, 6) == 0 && FC_FLAGS(card) == (LL_LOCKED | 0x1) && t_ll_stops == 3,
          "rear-guard circles 2..6 (PutLock, scenario tool): stays locked, no ring stopped");
    CHECK(ll_leave(card, 1) == 1 && FC_FLAGS(card) == 0x1, "any other zone (vanguard circle 1): unlocked");
    FC_FLAGS(card) = 0x2;
    t_ll_finds = 0;
    CHECK(ll_leave(card, 8) == 0 && FC_FLAGS(card) == 0x2 && t_ll_finds == 0 && t_ll_stops == 4,
          "a card that is not locked: untouched, no view looked up");
    FC_FLAGS(card) = LL_LOCKED;
    t_ll_find_result = NULL;
    CHECK(ll_leave(card, 8) == 1 && FC_FLAGS(card) == 0 && t_ll_stops == 4, "no view: unlocked, nothing to stop");
    CHECK(ll_leave(NULL, 8) == 0, "no card: nothing");
    ll_anim_mgr = m0; ll_find_view = f0; ll_ring_stop = s0;
    lockleave_fight_reset();
}
