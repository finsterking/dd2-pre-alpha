/* v10.6.90: faster fast-forward (replay seeks, live catch-up, self-play at speed = fast) and cheaper logic steps.
 *
 * Measured 2026-11-12 on a running self-play batch (v10.6.89, read-only sampling of the process): the game thread
 * ran ~1400 logic steps a second (0.72 ms each), ~160 steps per decision; drawing was 7 % of the time, real AI
 * thinking ~25 %, and 75 % went into steps in which the fight only waited or moved one act state. Two things here:
 *
 * 1. LOCKS (always on, every screen). The game's lock class (name[0x40], +0x40 handle from OpenMutexA, +0x48 handle
 *    from CreateMutexA; lock 0x1403a7ca0 = WaitForSingleObject(INFINITE), try 0x1403a7d00 = wait 0, unlock
 *    0x1403a7d70 = ReleaseMutex) is a kernel mutex: two system calls per lock / unlock pair even when nobody else
 *    wants it. The scene update asks a locked table once per node (0x1403aaf10), the allocator and the resource
 *    lists lock too: ZwWaitForSingleObject + ZwReleaseMutant were 20 % of the game thread. The three functions are
 *    replaced by a lock in user memory per lock object (keyed by its address; one word, waiters sleep with
 *    WaitOnAddress): recursive and owned by a thread like a mutex, an unlock by a thread that does not hold it does
 *    nothing (ReleaseMutex fails there too), a lock whose holder's thread has ended is taken over by a waiter (the
 *    kernel hands such a mutex on as "abandoned", which the game takes as success), and the constructor 0x1403a7bc0
 *    starts its entry afresh. The kernel handles stay as they are (the destructor closes
 *    them); nothing else waits on them (the other WaitForSingleObject sites are the event / thread classes).
 *    A lock whose address finds no room in the table keeps the kernel calls for good (never mixed for one object).
 *    Off with `locks = 0` in vgdd2_fast.ini (read once at start-up).
 *
 * 2. WAITS (only in a turbo frame: rp_turbo, replay.c). See the sections below.
 */

#define FF_INI "vgdd2_fast.ini"

typedef struct FfCfg {
    int locks;                                  /* user-memory locks (start-up only) */
    int effects;                                /* turbo: SkillActivate / Retreat do not wait for their particle effect */
    int motions;                                /* turbo: card slides end at once */
    int standup;                                /* turbo: the "Stand up" call does not wait for a sound channel */
    int hold;                                   /* turbo: a frame ends after this many steps held up by a loading object (0 = off) */
    int ending;                                 /* turbo: once a fighter has lost, frames end after 2 steps (the tear-down waits for drawn frames) */
    int particles;                              /* turbo: the particle manager is updated every Nth step with the summed time (1 = every step) */
    int frame_ms;                               /* length of a turbo frame's steps in ms (start-up only; 150 = replay.c's RP_TURBO_MS) */
} FfCfg;
#define FF_DEFAULTS {1, 1, 1, 1, 16, 1, 8, RP_TURBO_MS}
static FfCfg ff_cfg = FF_DEFAULTS;

/* ---- locks ---------------------------------------------------------------------------------------------------- */

#define FL_SLOTS 32768                          /* power of two; lock objects alive at once are a few hundred */
#define FL_SPINS 60                             /* tries before a waiter sleeps */
#define FL_POLL_MS 50                           /* a sleeping waiter looks up this often ... */
#define FL_DEAD_MS 250                          /* ... and after this long asks whether the holder's thread still lives */
typedef struct FlLock {
    void *volatile key;                         /* the game's lock object; never cleared once set */
    volatile LONG state;                        /* 0 free, 1 held, 2 held and someone may be sleeping on it */
    volatile LONG owner;                        /* thread id while held */
    int depth;                                  /* how often the owner holds it */
} FlLock;
typedef DWORD (*FlLockFn)(void *m);
typedef void (*FlCtorFn)(void *m, const char *name);
typedef BOOL (WINAPI *FlWaitFn)(volatile VOID *addr, PVOID compare, SIZE_T size, DWORD ms);
typedef VOID (WINAPI *FlWakeFn)(PVOID addr);

static FlLock *fl_tab;                          /* VirtualAlloc'd, zero = free slot */
static FlLockFn fl_lock_orig, fl_try_orig;      /* the kernel paths (table full) */
static FlCtorFn fl_ctor_orig;
static FlWaitFn fl_wait;                        /* WaitOnAddress (Windows 8+; without it the kernel locks stay) */
static FlWakeFn fl_wake, fl_wake_all;           /* WakeByAddressSingle / WakeByAddressAll */
static int g_fast_locks;                        /* the three functions are ours */
static volatile LONG fl_used, fl_full, fl_slept, fl_taken_over;

static FlLock *fl_find(void *m)
{
    size_t i = (size_t)(((uintptr_t)m >> 3) * 0x9E3779B97F4A7C15ull >> 49) & (FL_SLOTS - 1), n;
    for (n = 0; n < 64; n++, i = (i + 1) & (FL_SLOTS - 1)) {     /* a short probe: beyond it the kernel path, for good */
        void *k = fl_tab[i].key;
        if (k == m) return &fl_tab[i];
        if (!k) {
            k = InterlockedCompareExchangePointer((PVOID volatile *)&fl_tab[i].key, m, NULL);
            if (!k) { InterlockedIncrement(&fl_used); return &fl_tab[i]; }
            if (k == m) return &fl_tab[i];
        }
    }
    return NULL;
}

/* is that thread gone? (a kernel mutex whose holder died is handed to the next waiter as "abandoned", and the
   game's lock takes that as a normal success: e.g. worker threads killed at exit while the main thread cleans up) */
static int fl_thread_gone(DWORD tid)
{
    HANDLE h;
    DWORD r;
    if (!tid) return 0;
    h = OpenThread(SYNCHRONIZE, FALSE, tid);
    if (!h) return GetLastError() == ERROR_INVALID_PARAMETER;    /* no such thread */
    r = WaitForSingleObject(h, 0);
    CloseHandle(h);
    return r == WAIT_OBJECT_0;
}

/* the contended path: sleep on the state word until it is free (0 -> 2: ours, and the next unlock wakes a sleeper) */
static void fl_lock_slow(FlLock *l, DWORD me)
{
    ULONGLONG t0 = 0;
    LONG c, two = 2;
    int i;
    for (i = 0; i < FL_SPINS; i++) {
        if (l->state == 0 && InterlockedCompareExchange(&l->state, 1, 0) == 0) return;
        YieldProcessor();
    }
    InterlockedIncrement(&fl_slept);
    c = InterlockedCompareExchange(&l->state, 1, 0);
    while (c != 0) {
        if (c == 2 || InterlockedCompareExchange(&l->state, 2, 1) != 0) {
            fl_wait(&l->state, &two, sizeof two, FL_POLL_MS);
            if (l->state != 0) {
                ULONGLONG now = GetTickCount64();
                if (!t0) t0 = now;
                else if (now - t0 >= FL_DEAD_MS) {
                    LONG dead = l->owner;
                    t0 = now;
                    if (dead && (DWORD)dead != me && fl_thread_gone((DWORD)dead) &&
                        InterlockedCompareExchange(&l->owner, (LONG)me, dead) == dead) {
                        /* the holder's thread ended with the lock: it is ours now (one waiter wins the exchange) */
                        InterlockedExchange(&l->state, 2);
                        l->depth = 0;
                        if (InterlockedIncrement(&fl_taken_over) <= 5)
                            elog("fast locks: lock %p was held by thread %lu, which has ended: taken over", l->key, (unsigned long)dead);
                        return;
                    }
                }
            }
        }
        c = InterlockedCompareExchange(&l->state, 2, 0);
    }
}

/* replaces 0x1403a7ca0; the game ignores the result (it only logs a failed wait) */
static DWORD fl_lock(void *m)
{
    FlLock *l = g_fast_locks ? fl_find(m) : NULL;
    DWORD me;
    if (!l) { InterlockedIncrement(&fl_full); return fl_lock_orig(m); }
    me = GetCurrentThreadId();
    if ((DWORD)l->owner == me) { l->depth++; return 0; }
    if (InterlockedCompareExchange(&l->state, 1, 0) != 0) fl_lock_slow(l, me);
    l->owner = (LONG)me;
    l->depth = 1;
    return 0;
}

/* replaces 0x1403a7d00: 1 = got it */
static DWORD fl_try(void *m)
{
    FlLock *l = g_fast_locks ? fl_find(m) : NULL;
    DWORD me;
    if (!l) return fl_try_orig(m);
    me = GetCurrentThreadId();
    if ((DWORD)l->owner == me) { l->depth++; return 1; }
    if (InterlockedCompareExchange(&l->state, 1, 0) != 0) return 0;
    l->owner = (LONG)me;
    l->depth = 1;
    return 1;
}

/* replaces 0x1403a7d70 (a tail jump to ReleaseMutex): TRUE = released one level */
static BOOL fl_unlock(void *m)
{
    FlLock *l = g_fast_locks ? fl_find(m) : NULL;
    if (!l) return ReleaseMutex(*(HANDLE *)((uint8_t *)m + 0x40));
    if ((DWORD)l->owner != GetCurrentThreadId()) return FALSE;  /* not the holder: ReleaseMutex fails the same way */
    if (--l->depth == 0) {
        l->owner = 0;
        if (InterlockedExchange(&l->state, 0) == 2) fl_wake((PVOID)&l->state);
    }
    return TRUE;
}

/* the constructor: a new lock object at an address the table already knows starts free */
static void fl_ctor(void *m, const char *name)
{
    FlLock *l = g_fast_locks ? fl_find(m) : NULL;
    if (l && (l->owner || l->depth)) {
        static LONG said;
        if (InterlockedIncrement(&said) <= 5) elog("fast locks: a lock object was rebuilt at %p while held (thread %lu): reset", m, (unsigned long)l->owner);
        l->owner = 0; l->depth = 0;
        InterlockedExchange(&l->state, 0);
        fl_wake_all((PVOID)&l->state);
    }
    fl_ctor_orig(m, name);
}

static void install_fast_locks(void)
{
    static const uint8_t lock_b[] = {0x48, 0x81, 0xEC, 0x48, 0x02, 0x00, 0x00, 0x48, 0x8B, 0x49, 0x40, 0xBA, 0xFF, 0xFF, 0xFF, 0xFF};
    static const uint8_t lock_c[] = {0xFF, 0x15, 0x0A, 0x24, 0x30, 0x00, 0x83, 0xF8, 0xFF};      /* call WaitForSingleObject; cmp eax,-1 */
    static const uint8_t try_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x81, 0xEC, 0x40, 0x02, 0x00, 0x00, 0x48, 0x8B, 0x49, 0x40};
    static const uint8_t try_c[] = {0x33, 0xD2, 0xFF, 0x15, 0xA7, 0x23, 0x30, 0x00};              /* xor edx,edx; call WaitForSingleObject */
    static const uint8_t unlock_b[] = {0x48, 0x8B, 0x49, 0x40, 0x48, 0xFF, 0x25, 0xD5, 0x23, 0x30, 0x00, 0xCC, 0xCC, 0xCC, 0xCC, 0xCC};
    static const uint8_t ctor_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x81, 0xEC, 0x40, 0x02, 0x00, 0x00, 0x48, 0x8B, 0xDA};
    static const uint8_t ctor_c[] = {0x48, 0x89, 0x47, 0x40};                                     /* 0x1403a7c4f: mov [rdi+0x40], rax (OpenMutexA) */
    HMODULE kb = GetModuleHandleA("kernelbase.dll");
    if (!ff_cfg.locks) { elog("fast locks: off (" FF_INI ")"); return; }
    fl_wait = kb ? (FlWaitFn)GetProcAddress(kb, "WaitOnAddress") : NULL;
    fl_wake = kb ? (FlWakeFn)GetProcAddress(kb, "WakeByAddressSingle") : NULL;
    fl_wake_all = kb ? (FlWakeFn)GetProcAddress(kb, "WakeByAddressAll") : NULL;
    if (!fl_wait || !fl_wake || !fl_wake_all) { elog("fast locks: NOT installed (this Windows has no WaitOnAddress)"); return; }
    if (memcmp(RVA(0x1403a7ca0), lock_b, sizeof lock_b) != 0 || memcmp(RVA(0x1403a7cb0), lock_c, sizeof lock_c) != 0 ||
        memcmp(RVA(0x1403a7d00), try_b, sizeof try_b) != 0 || memcmp(RVA(0x1403a7d11), try_c, sizeof try_c) != 0 ||
        memcmp(RVA(0x1403a7d70), unlock_b, sizeof unlock_b) != 0 || memcmp(RVA(0x1403a7bc0), ctor_b, sizeof ctor_b) != 0 ||
        memcmp(RVA(0x1403a7c4f), ctor_c, sizeof ctor_c) != 0) {
        elog("fast locks: NOT installed (the game's lock class is not as expected)");
        return;
    }
    fl_tab = (FlLock *)VirtualAlloc(NULL, sizeof(FlLock) * FL_SLOTS, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
    if (!fl_tab) { elog("fast locks: NOT installed (no memory)"); return; }
    /* all or nothing: one object must never be locked one way and unlocked the other. Until g_fast_locks is set
       every replacement takes the kernel path, so a hook that fails to go in leaves the game as it was; this runs
       at DLL load, before the game has made a lock. */
    fl_ctor_orig = (FlCtorFn)hook("fast locks: constructor", RVA(0x1403a7bc0), ctor_b, sizeof ctor_b, (void *)fl_ctor);
    if (!fl_ctor_orig) return;
    fl_try_orig = (FlLockFn)hook("fast locks: try", RVA(0x1403a7d00), try_b, sizeof try_b, (void *)fl_try);
    fl_lock_orig = (FlLockFn)hook("fast locks: lock", RVA(0x1403a7ca0), lock_b, sizeof lock_b, (void *)fl_lock);
    if (!fl_try_orig || !fl_lock_orig ||
        !hook("fast locks: unlock", RVA(0x1403a7d70), unlock_b, sizeof unlock_b, (void *)fl_unlock)) {
        elog("fast locks: NOT in use (a hook did not go in; the kernel paths stay)");
        return;
    }
    g_fast_locks = 1;
    elog("fast locks: the game's locks stay in user memory (no system call per lock)");
}

/* ---- waits in a turbo frame: animation acts ------------------------------------------------------------------- */

/* replay.c's anim act warp (rp_act_hook) re-runs every fight::FightAnimAct* update up to RP_WARP times a step, which
 * shortens acts that count their own updates. Two kinds of act wait on something else (measured: 16 % and 9 % of all
 * steps of a fast self-play fight):
 *  - a particle effect's lifetime (Effekseer, advanced once per logic step by the scene update):
 *      FightAnimActSkillActivate (vf37 0x140107ce0) state 2: update 0 starts effect 0xc7 / 0xc8 / 0xc9 in the card's
 *        effect slot 1, then waits until it has ended (0x14033fae0), stops the slot (0x140342790) and clears its
 *        running byte +0x258: ~67 steps each time an ability's cost is paid;
 *      FightAnimActRetreat (vf37 0x140106510) state 2: update 0 covers the card, then waits for the effect in slot 10
 *        (started by state 1) and clears +0x258: ~95 steps per retire.
 *    Here: once the act is in state 2 with no state change pending (+0x274) - so its update 0 has run - the slot is
 *    stopped (the game's own call) and +0x258 cleared; the next repeat of the update returns "done".
 *  - a card's slide (FightAnimCard +0x614 position / +0x618 length, floats, +1.0 per card update = once a step):
 *      FightAnimActAppend, DirectionChange, Remove, CallRearguard wait for card_settled (0x14033fa30).
 *    Here: card_motion_finish 0x1403427a0 (card, -1), the call the game itself makes in AppendBind (0x1400fec1c): it
 *    runs the motion to its end in one go. Only for a motion kind 0..30 whose table entry (0x140ab4620, 31 x 0x110
 *    bytes) has its step function (+0x88, with its copier +0x98): card_motion_finish calls it without a test
 *    (0x140342949), and kind 2 has none; kind -1 = no motion set.
 * Acts keep their layout: every offset used is proven by the instruction bytes checked in install_ff_acts(). */
typedef uint8_t *(*FfActCardFn)(uint8_t *act);
typedef void (*FfCardStopFn)(uint8_t *card, int slot);
typedef void (*FfCardFinishFn)(uint8_t *card, int kind);
static FfActCardFn ff_act_card;                 /* 0x1400f6ab0: the act's FightAnimCard (handle at +0x110) or NULL */
static FfCardStopFn ff_card_stop;               /* 0x140347250: stop the card's effect slot */
static FfCardFinishFn ff_card_finish;           /* 0x1403427a0 */
static int ff_fx_ok, ff_motion_ok;              /* layouts checked */
static int ff_n_fx, ff_n_motion;                /* this fight: effect waits ended, slides finished (for the log) */

#define FF_VT_SKILL    0x1407408f8
#define FF_VT_RETREAT  0x14073ea88
#define FF_VT_APPEND   0x14073bd28
#define FF_VT_DIRCHG   0x140732568
#define FF_VT_REMOVE   0x14073db68
#define FF_VT_CALLRG   0x140731628

static const uint8_t *ff_motion_tab;            /* 0x140ab4620 */
static void ff_finish_card(uint8_t *card)
{
    int32_t kind;
    const uint8_t *e;
    if (!card || card[0xCB]) return;
    kind = *(int32_t *)(card + 0x294);
    if (kind < 0 || kind > 30) return;
    e = ff_motion_tab + (size_t)kind * 0x110;
    if (!*(void *const *)(e + 0x88) || !*(void *const *)(e + 0x98)) return;
    if (!(*(float *)(card + 0x618) > *(float *)(card + 0x614))) return;
    ff_card_finish(card, -1);
    ff_n_motion++;
}

/* replay.c rp_act_hook, in a turbo frame, after an update of act `a` that left it alive (inside its __try) */
static void ff_act_after(uint8_t *a, const void *vt)
{
    if (ff_fx_ok && ff_cfg.effects && (vt == RVA(FF_VT_SKILL) || vt == RVA(FF_VT_RETREAT))) {
        if (*(int32_t *)(a + 0x268) == 2 && !a[0x274] && a[0x258]) {
            uint8_t *card = ff_act_card(a);
            if (card) ff_card_stop(card, vt == RVA(FF_VT_SKILL) ? 1 : 10);
            a[0x258] = 0;
            ff_n_fx++;
        }
        return;
    }
    if (ff_motion_ok && ff_cfg.motions &&
        (vt == RVA(FF_VT_APPEND) || vt == RVA(FF_VT_DIRCHG) || vt == RVA(FF_VT_REMOVE) || vt == RVA(FF_VT_CALLRG)))
        ff_finish_card(ff_act_card(a));
}

static void install_ff_acts(void)
{
    static const uint8_t card_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x83, 0xEC, 0x20, 0x48, 0x8B, 0xF9, 0x48, 0x8B, 0x89, 0x10, 0x01, 0x00, 0x00};
    static const uint8_t sk_a[] = {0x80, 0xBB, 0x74, 0x02, 0x00, 0x00, 0x00, 0x48, 0x8D, 0xB3, 0x6C, 0x02, 0x00, 0x00};   /* 0x140107cf7 */
    static const uint8_t sk_b[] = {0x44, 0x89, 0x83, 0x78, 0x02, 0x00, 0x00, 0x8B, 0x8B, 0x68, 0x02, 0x00, 0x00, 0x85, 0xC9};   /* 0x140107d34 */
    static const uint8_t sk_c[] = {0x48, 0x8B, 0xCF, 0xE8, 0x97, 0xA9, 0x23, 0x00, 0xC6, 0x83, 0x58, 0x02, 0x00, 0x00, 0x00};   /* 0x140107df1 */
    static const uint8_t stop1[] = {0xBA, 0x01, 0x00, 0x00, 0x00, 0xE9, 0xB6, 0x4A, 0x00, 0x00};                          /* 0x140342790 */
    static const uint8_t stop_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10, 0x57, 0x48, 0x83, 0xEC, 0x20, 0x48, 0x63, 0xF2};
    static const uint8_t rt_a[] = {0x80, 0xBB, 0x74, 0x02, 0x00, 0x00, 0x00};                                              /* 0x140106527 */
    static const uint8_t rt_b[] = {0x8B, 0x8B, 0x68, 0x02, 0x00, 0x00};                                                    /* 0x14010656e */
    static const uint8_t rt_c[] = {0xBA, 0x0A, 0x00, 0x00, 0x00, 0x48, 0x8B, 0xCF, 0xE8, 0x98, 0x94, 0x23, 0x00, 0x84, 0xC0, 0x0F, 0x84,
                                   0xC6, 0x00, 0x00, 0x00, 0xC6, 0x83, 0x58, 0x02, 0x00, 0x00, 0x00};                      /* 0x1401065cb */
    static const uint8_t settled[] = {0xF3, 0x0F, 0x10, 0x81, 0x18, 0x06, 0x00, 0x00, 0x0F, 0x2F, 0x81, 0x14, 0x06, 0x00, 0x00, 0x0F, 0x96, 0xC0, 0xC3};
    static const uint8_t fin_a[] = {0x48, 0x8B, 0xC4, 0x55, 0x53, 0x56, 0x57, 0x41, 0x54, 0x41, 0x56, 0x41, 0x57, 0x48, 0x8D, 0xA8, 0x98, 0xFD, 0xFF, 0xFF};
    static const uint8_t fin_b[] = {0xF3, 0x0F, 0x10, 0x81, 0x18, 0x06, 0x00, 0x00, 0x0F, 0x2F, 0x81, 0x14, 0x06, 0x00, 0x00, 0x0F, 0x86,
                                    0x4C, 0x02, 0x00, 0x00, 0x83, 0xFA, 0xFF, 0x75, 0x06, 0x8B};                           /* 0x1403427cb */
    static const uint8_t kind_b[] = {0x8B, 0x93, 0x94, 0x02, 0x00, 0x00, 0x83, 0xFA, 0xFF, 0x74, 0x79};                    /* 0x140347386 */
    static const uint8_t own_call[] = {0xBA, 0xFF, 0xFF, 0xFF, 0xFF, 0x48, 0x8B, 0xCD, 0xE8, 0x77, 0x3B, 0x24, 0x00};      /* 0x1400fec1c */
    static const uint8_t tab_b[] = {0x48, 0x69, 0xC3, 0x10, 0x01, 0x00, 0x00, 0x48, 0x8D, 0x0D, 0xE6, 0x9D, 0x9A, 0x00};   /* 0x14010a82c: entry 0x110, table */
    static const uint8_t fn_b[] = {0x48, 0x8B, 0x80, 0x98, 0x00, 0x00, 0x00, 0x48, 0x85, 0xC0, 0x74, 0x22};                /* 0x14010a8ad: copier +0x98 */
    static const uint8_t fn_c[] = {0x0F, 0x10, 0x87, 0x88, 0x00, 0x00, 0x00};                                              /* 0x14010a8c6: function +0x88 */
    int card_ok = memcmp(RVA(0x1400f6ab0), card_b, sizeof card_b) == 0;
    /* each class's vtable must hold the shared update (slot 28) and the vf37 read above (slot 37) */
    #define FF_VT_IS(vt, f37) (*(uint8_t **)(RVA(vt) + 28 * 8) == RVA(0x1400f6bb0) && *(uint8_t **)(RVA(vt) + 37 * 8) == RVA(f37))
    ff_act_card = (FfActCardFn)RVA(0x1400f6ab0);
    ff_card_stop = (FfCardStopFn)RVA(0x140347250);
    ff_card_finish = (FfCardFinishFn)RVA(0x1403427a0);
    ff_motion_tab = RVA(0x140ab4620);
    ff_fx_ok = card_ok && rp_act_orig && FF_VT_IS(FF_VT_SKILL, 0x140107ce0) && FF_VT_IS(FF_VT_RETREAT, 0x140106510) &&
               memcmp(RVA(0x140107cf7), sk_a, sizeof sk_a) == 0 && memcmp(RVA(0x140107d34), sk_b, sizeof sk_b) == 0 &&
               memcmp(RVA(0x140107df1), sk_c, sizeof sk_c) == 0 && memcmp(RVA(0x140342790), stop1, sizeof stop1) == 0 &&
               memcmp(RVA(0x140347250), stop_b, sizeof stop_b) == 0 && memcmp(RVA(0x140106527), rt_a, sizeof rt_a) == 0 &&
               memcmp(RVA(0x14010656e), rt_b, sizeof rt_b) == 0 && memcmp(RVA(0x1401065cb), rt_c, sizeof rt_c) == 0;
    ff_motion_ok = card_ok && rp_act_orig && FF_VT_IS(FF_VT_APPEND, 0x1401043d0) && FF_VT_IS(FF_VT_DIRCHG, 0x140100670) &&
                   FF_VT_IS(FF_VT_REMOVE, 0x140105b50) && FF_VT_IS(FF_VT_CALLRG, 0x1400ffec0) &&
                   memcmp(RVA(0x14033fa30), settled, sizeof settled) == 0 && memcmp(RVA(0x1403427a0), fin_a, sizeof fin_a) == 0 &&
                   memcmp(RVA(0x1403427cb), fin_b, sizeof fin_b) == 0 && memcmp(RVA(0x140347386), kind_b, sizeof kind_b) == 0 &&
                   memcmp(RVA(0x1400fec1c), own_call, sizeof own_call) == 0 && memcmp(RVA(0x14010a82c), tab_b, sizeof tab_b) == 0 &&
                   memcmp(RVA(0x14010a8ad), fn_b, sizeof fn_b) == 0 && memcmp(RVA(0x14010a8c6), fn_c, sizeof fn_c) == 0;
    #undef FF_VT_IS
    if (!ff_fx_ok) elog("fast forward: skill / retire acts not as expected: turbo waits for their effects as before");
    if (!ff_motion_ok) elog("fast forward: card motion not as expected: turbo waits for card slides as before");
}

/* ---- waits in a turbo frame: after every logic step ------------------------------------------------------------ */

/* "Stand up, Vanguard!" (measured: 945-2100 steps once per fight, 6 % of all steps). FightActPhaseStandupVanguard
 * state 0 (0x1400e0660) waits for fight::FightStandUpUI (FightUI +0x350, getter 0x1400e0550; its state lives at
 * +0x170, pending byte +0x17c, frames +0x180). UI state 1 (0x1401933e0) starts the call's layouts and both
 * fighters' voice lines (handles at +0x19c / +0x1a0; the second can be written as late as frame 3) and leaves when
 * neither handle is playing (0x1400772d0: channel table 0x14d319bd0, a handle above 49 is "not playing") and the
 * layouts are done. With the voice option off (as in every turbo frame) the voice player 0x14016c400 returns
 * handle 0, not -1, so the UI listens to sound channel 0: whatever sound effect got that channel, in real time.
 * Here: from frame 3 on, both handles are set to -1 ("not playing"); the layouts still run their length.
 * Only while no animation is busy: the act turns the vanguards face up in an update where the flip is over and
 * leaves state 0 as soon as the UI is idle, so the UI must not get ahead of the flip. */
typedef uint8_t *(*FfGetFn)(void);
typedef uint8_t (*FfBusyFn)(uint8_t *ctrl, uint8_t acts);
static FfGetFn ff_standup_ui;                   /* 0x1400e0550 */
static FfGetFn ff_anim_ctrl;                    /* 0x1400c51e0 (anim_mgr): FightAnimCtrl or NULL */
static FfBusyFn ff_anim_busy;                   /* 0x14034aa60 */
static int ff_standup_ok;
static int ff_n_standup;
static int ff_n_steps;                          /* this fight: logic steps run in turbo frames */

/* The object manager's start hold (measured: the energy charge of every ride phase stood still for 231-716 steps =
 * 216-348 ms, 13 % of all steps; shorter ones under Rest / Boost). node_update 0x14050d0d0 clears manager +0x89e2
 * every step; start processing 0x1405104e0 sets it while a freshly started object is not loaded yet (its vf5; one
 * load step vf13 per step), and then the update pass is skipped for EVERY object (0x140510041): the steps run empty.
 * A new card model (an energy token's first FightAnimCard: model, face texture, sleeve) only finishes loading over
 * the next two DRAWN frames, and a turbo frame draws once per RP_TURBO_MS of steps. So: after `hold` held steps in a
 * row the frame's steps end (as when its time is up) and the game draws; nothing is written to the game. The flag
 * itself must stay: clearing it would start acts on models that are not there yet.
 * manager = *(*(0x14d32b010) + 0x40) (fw_step_update 0x14050a4da: `mov rcx,[rbx+0x40]; call node_update`). */
static uint8_t **ff_fw_ptr;                     /* 0x14d32b010: the framework object */
static int ff_hold_ok;
static int ff_hold_run;                         /* held steps in a row */
static int ff_n_hold, ff_n_held;                /* this fight: frames ended early, held steps seen */

/* The fight's end (v10.6.92; measured on v10.6.91: 950-1150 steps = 1.2-1.4 s per fight with no logic act alive).
 * Once a fighter has lost (fighter +0x99e0, set_lost 0x140136720) PhaseCheckTiming kills every act within a few
 * steps and the Fight task waits for the FightSequence to be gone; killed objects are deleted only after some
 * PRESENTED frames, and a turbo frame presents once per 150 ms. So from the lost flag on, a turbo frame ends after
 * 2 steps: the game draws at its normal pace and the tear-down takes ~10 short frames instead of ~9 long ones. */
static int ff_end_run;                          /* steps of this frame run with a lost flag set */
static int ff_n_end;                            /* this fight: frames ended early for it */

/* The particle manager (v10.6.92; Effekseer::ManagerImplemented, vtable 0x1409ed600; 13 % of the game thread in a
 * fast self-play fight). EffectInterface vf3 0x14049bad0 calls Update(dt) = vf85 0x140660000 once per logic step
 * (0x14049bf49 `call [rax+0x2a8]`); that builds an UpdateParameter {DeltaFrame = dt, UpdateInterval = 0, SyncUpdate
 * = 1} for vf84, i.e. ONE pass over every live instance whatever dt is. In a turbo frame nothing of it is seen
 * until the frame's last step, so vtable slot 85 points at a wrapper that passes on only every `particles`-th call
 * of a turbo frame, with the summed dt: effects live as long as before (in steps), at 1 / N of the cost. Outside
 * turbo frames every call goes through (plus what a turbo frame left over). The interface's own per-step work
 * (object lists, per-object timers, the renderer's clock) is untouched. */
typedef void (*FfEfkUpdateFn)(void *mgr, float dt);
static FfEfkUpdateFn ff_efk_orig;               /* 0x140660000 */
static struct FfEfk { void *mgr; float acc; int n; } ff_efk[4];
static int ff_efk_ok;
static int ff_n_efk;                            /* this fight: particle updates left out */

static void ff_efk_update(void *mgr, float dt)
{
    struct FfEfk *e = NULL;
    int i, every = ff_cfg.particles;
    for (i = 0; i < 4 && !e; i++) {
        if (ff_efk[i].mgr == mgr) e = &ff_efk[i];
        else if (!ff_efk[i].mgr) { ff_efk[i].mgr = mgr; e = &ff_efk[i]; }
    }
    if (!e) { ff_efk_orig(mgr, dt); return; }   /* a fifth manager: never seen, never throttled */
    if (rp_turbo && every > 1) {
        e->acc += dt;
        if (++e->n < every) { ff_n_efk++; return; }
        dt = e->acc;
    } else if (e->n) dt += e->acc;              /* the first call after turbo frames: what they left over */
    e->acc = 0.0f; e->n = 0;
    ff_efk_orig(mgr, dt);
}
static LONGLONG ff_t0;                          /* QPC at the fight's first turbo step */

/* has a fighter of the running fight lost? (self test: ff_lost_fn) */
static int (*ff_lost_fn)(void);
static int ff_lost_any(void)
{
    uint8_t *g, *f;
    int k;
    if (ff_lost_fn) return ff_lost_fn();
    g = game();
    if (!g) return 0;
    for (k = 0; k < 2; k++) {
        f = rp_fighter(g, k);
        if (f && f[0x99E0]) return 1;
    }
    return 0;
}

/* replay.c rp_step_cb, in a turbo frame, after each logic step (inside its __try); 1 = end this frame's steps now */
static int ff_step_after(void)
{
    if (!ff_n_steps++) ff_t0 = rp_qpc();
    if (ff_standup_ok && ff_cfg.standup) {
        uint8_t *ui = ff_standup_ui();
        if (ui && *(int32_t *)(ui + 0x170) == 1 && !ui[0x17C] && *(int32_t *)(ui + 0x180) >= 3 &&
            (*(int32_t *)(ui + 0x19C) != -1 || *(int32_t *)(ui + 0x1A0) != -1)) {
            uint8_t *ctrl = ff_anim_ctrl();
            if (ctrl && !ff_anim_busy(ctrl, 1)) {
                *(int32_t *)(ui + 0x19C) = -1;
                *(int32_t *)(ui + 0x1A0) = -1;
                ff_n_standup++;
            }
        }
    }
    if (ff_hold_ok && ff_cfg.hold > 0) {
        uint8_t *fw = *ff_fw_ptr, *mgr = fw ? *(uint8_t **)(fw + 0x40) : NULL;
        if (mgr && mgr[0x89E2]) {
            ff_n_held++;
            if (++ff_hold_run >= ff_cfg.hold) { ff_hold_run = 0; ff_n_hold++; return 1; }
        } else ff_hold_run = 0;
    }
    if (ff_cfg.ending && ff_lost_any()) {
        if (++ff_end_run >= 2) { ff_end_run = 0; ff_n_end++; return 1; }
    } else ff_end_run = 0;
    return 0;
}

/* replay.c rp_fight_end_cb: one line per fight that ran turbo frames, so a batch's log shows what was cut */
static void ff_fight_end(void)
{
    if (ff_n_steps) {
        LARGE_INTEGER f;
        double sec = QueryPerformanceFrequency(&f) && f.QuadPart ? (double)(rp_qpc() - ff_t0) / (double)f.QuadPart : 0.0;
        elog("fast forward: %d turbo steps in %.1f s (%.0f a second); ended %d effect waits, %d card slides, %d stand-up waits; "
             "%d steps held by loading, %d frames ended early for it, %d for the fight's end; %d particle updates left out",
             ff_n_steps, sec, sec > 0.0 ? ff_n_steps / sec : 0.0, ff_n_fx, ff_n_motion, ff_n_standup, ff_n_held, ff_n_hold, ff_n_end, ff_n_efk);
    }
    ff_n_steps = ff_n_fx = ff_n_motion = ff_n_standup = ff_n_hold = ff_n_held = ff_hold_run = ff_n_end = ff_end_run = ff_n_efk = 0;
}

static void install_ff_steps(void)
{
    static const uint8_t get_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x83, 0xEC, 0x20, 0x48, 0x8B, 0x3D, 0x8F, 0xCE, 0xB1};   /* 0x1400e0550 */
    static const uint8_t get_c[] = {0x48, 0x8B, 0x8B, 0x50, 0x03, 0x00, 0x00};                    /* 0x1400e05d6: FightUI +0x350 */
    static const uint8_t idle_b[] = {0x83, 0xB9, 0x70, 0x01, 0x00, 0x00, 0x00, 0x75, 0x0C, 0x80, 0xB9, 0xAC, 0x01, 0x00, 0x00, 0x00,
                                     0x75, 0x03, 0xB0, 0x01, 0xC3, 0x32, 0xC0, 0xC3};             /* 0x140192c80: state +0x170 */
    static const uint8_t hnd_b[] = {0x48, 0x8D, 0xB5, 0x9C, 0x01, 0x00, 0x00};                    /* 0x1401934c3: lea rsi,[rbp+0x19c] */
    static const uint8_t fr_b[] = {0x83, 0xBD, 0x80, 0x01, 0x00, 0x00, 0x03};                     /* 0x14019353d: cmp [rbp+0x180],3 */
    static const uint8_t test_b[] = {0x8B, 0x0E, 0xE8, 0x09, 0x3D, 0xEE, 0xFF};                   /* 0x1401935c0: mov ecx,[rsi]; call playing */
    static const uint8_t exit_b[] = {0xC7, 0x85, 0x74, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xC6, 0x85, 0x7C, 0x01, 0x00, 0x00, 0x01};   /* 0x1401935fc */
    static const uint8_t play_b[] = {0x83, 0xF9, 0x31, 0x77, 0x15, 0x48, 0x63, 0xC1};             /* 0x1403bd950: handle > 49 -> 0 */
    static const uint8_t mgr_b[] = {0x40, 0x57, 0x48, 0x83, 0xEC, 0x20, 0x48, 0x8B, 0x3D, 0x03, 0x82, 0xB3, 0x00};   /* 0x1400c51e0 */
    static const uint8_t busy_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18};   /* 0x14034aa60 */
    ff_standup_ui = (FfGetFn)RVA(0x1400e0550);
    ff_anim_ctrl = (FfGetFn)RVA(0x1400c51e0);
    ff_anim_busy = (FfBusyFn)RVA(0x14034aa60);
    ff_standup_ok = rp_step_hooked && memcmp(RVA(0x1400e0550), get_b, sizeof get_b) == 0 && memcmp(RVA(0x1400e05d6), get_c, sizeof get_c) == 0 &&
                    memcmp(RVA(0x140192c80), idle_b, sizeof idle_b) == 0 && memcmp(RVA(0x1401934c3), hnd_b, sizeof hnd_b) == 0 &&
                    memcmp(RVA(0x14019353d), fr_b, sizeof fr_b) == 0 && memcmp(RVA(0x1401935c0), test_b, sizeof test_b) == 0 &&
                    memcmp(RVA(0x1401935fc), exit_b, sizeof exit_b) == 0 && memcmp(RVA(0x1403bd950), play_b, sizeof play_b) == 0 &&
                    memcmp(RVA(0x1400c51e0), mgr_b, sizeof mgr_b) == 0 && memcmp(RVA(0x14034aa60), busy_b, sizeof busy_b) == 0;
    if (!ff_standup_ok) elog("fast forward: Stand Up screen not as expected: turbo waits for its sound as before");
    {
        static const uint8_t clr_b[] = {0xC6, 0x81, 0xE2, 0x89, 0x00, 0x00, 0x00};                  /* 0x14050d0e2: node_update clears it */
        static const uint8_t set_b[] = {0xC6, 0x86, 0xE2, 0x89, 0x00, 0x00, 0x01};                  /* 0x1405107b9: start processing sets it */
        static const uint8_t skip_b[] = {0x40, 0x38, 0xB7, 0xE2, 0x89, 0x00, 0x00, 0x75, 0x70};     /* 0x140510041: set -> no update pass */
        static const uint8_t mgr_c[] = {0x48, 0x8B, 0x4B, 0x40, 0xE8, 0xED, 0x2B, 0x00, 0x00};      /* 0x14050a4da: manager = fw +0x40 */
        static const uint8_t fw_b[] = {0x48, 0x8B, 0x05, 0x13, 0x34, 0x23, 0x0D, 0x48, 0x8B, 0x48, 0x48};   /* 0x1400f7bf6: fw = [0x14d32b010] */
        ff_fw_ptr = (uint8_t **)RVA(0x14d32b010);
        ff_hold_ok = rp_step_hooked && memcmp(RVA(0x14050d0e2), clr_b, sizeof clr_b) == 0 && memcmp(RVA(0x1405107b9), set_b, sizeof set_b) == 0 &&
                     memcmp(RVA(0x140510041), skip_b, sizeof skip_b) == 0 && memcmp(RVA(0x14050a4da), mgr_c, sizeof mgr_c) == 0 &&
                     memcmp(RVA(0x1400f7bf6), fw_b, sizeof fw_b) == 0;
        if (!ff_hold_ok) elog("fast forward: object manager not as expected: turbo frames sit out loading holds as before");
    }
    {   /* v10.6.92: the particle manager's Update, through its vtable slot */
        static const uint8_t upd_b[] = {0x48, 0x83, 0xEC, 0x38, 0x48, 0x8B, 0x01, 0x48, 0x8D, 0x54, 0x24, 0x20, 0xF3, 0x0F, 0x11, 0x4C, 0x24, 0x20,
                                        0xC6, 0x44, 0x24, 0x28, 0x01, 0xC7, 0x44, 0x24, 0x24, 0x00, 0x00, 0x00, 0x00, 0xFF, 0x90, 0xA0, 0x02, 0x00, 0x00,
                                        0x48, 0x83, 0xC4, 0x38, 0xC3};                              /* 0x140660000, whole */
        static const uint8_t call_b[] = {0x49, 0x8B, 0x4F, 0x40, 0x0F, 0x28, 0xCE, 0x48, 0x8B, 0x01, 0xFF, 0x90, 0xA8, 0x02, 0x00, 0x00};   /* 0x14049bf3f */
        void **slot = (void **)(RVA(0x1409ed600) + 0x2A8);
        DWORD old;
        if (rp_step_hooked && memcmp(RVA(0x140660000), upd_b, sizeof upd_b) == 0 && memcmp(RVA(0x14049bf3f), call_b, sizeof call_b) == 0 &&
            *slot == (void *)RVA(0x140660000) && VirtualProtect(slot, sizeof *slot, PAGE_READWRITE, &old)) {
            ff_efk_orig = (FfEfkUpdateFn)RVA(0x140660000);
            *slot = (void *)ff_efk_update;
            VirtualProtect(slot, sizeof *slot, old, &old);
            ff_efk_ok = 1;
        } else elog("fast forward: particle manager not as expected: it is updated every step as before");
    }
    if (rp_turbo_budget && ff_cfg.frame_ms != RP_TURBO_MS) {
        LARGE_INTEGER f;
        if (QueryPerformanceFrequency(&f)) {
            rp_turbo_budget = f.QuadPart * ff_cfg.frame_ms / 1000;
            elog("fast forward: a turbo frame's steps run %d ms (" FF_INI ")", ff_cfg.frame_ms);
        }
    }
}

/* ---- settings ------------------------------------------------------------------------------------------------- */

static void ff_parse(const char *text, FfCfg *c)
{
    const char *p = text;
    while (*p) {
        char key[32], val[32];
        size_t k = 0, v = 0;
        while (*p == ' ' || *p == '\t' || *p == '\r' || *p == '\n') p++;
        if (*p == ';' || *p == '#' || *p == '[') { while (*p && *p != '\n') p++; continue; }
        while (*p && *p != '=' && *p != '\n' && *p != ' ' && *p != '\t' && k + 1 < sizeof key) key[k++] = SF_LOWER(*p), p++;
        key[k] = 0;
        while (*p == ' ' || *p == '\t') p++;
        if (*p != '=') { while (*p && *p != '\n') p++; continue; }
        p++;
        while (*p == ' ' || *p == '\t') p++;
        while (*p && *p != '\n' && *p != '\r' && *p != ' ' && *p != '\t' && *p != ';' && *p != '#' && v + 1 < sizeof val)
            val[v++] = SF_LOWER(*p), p++;
        val[v] = 0;
        while (*p && *p != '\n') p++;
        if (!k || !v) continue;
        if (strcmp(key, "locks") == 0) c->locks = atoi(val) != 0;
        else if (strcmp(key, "effects") == 0) c->effects = atoi(val) != 0;
        else if (strcmp(key, "motions") == 0) c->motions = atoi(val) != 0;
        else if (strcmp(key, "standup") == 0) c->standup = atoi(val) != 0;
        else if (strcmp(key, "ending") == 0) c->ending = atoi(val) != 0;
        else if (strcmp(key, "particles") == 0) { c->particles = atoi(val); if (c->particles < 1) c->particles = 1; if (c->particles > 60) c->particles = 60; }
        else if (strcmp(key, "frame_ms") == 0) { c->frame_ms = atoi(val); if (c->frame_ms < 30) c->frame_ms = 30; if (c->frame_ms > 1000) c->frame_ms = 1000; }
        else if (strcmp(key, "hold") == 0) { c->hold = atoi(val); if (c->hold < 0) c->hold = 0; if (c->hold > 0 && c->hold < 2) c->hold = 2; }
    }
}

static char ff_dir[MAX_PATH];                   /* self test: where the ini is */
static int ff_read_ini(FfCfg *c)
{
    char path[MAX_PATH], buf[2048];
    FILE *f = NULL;
    size_t n;
    if (ff_dir[0]) _snprintf_s(path, sizeof path, _TRUNCATE, "%s%s", ff_dir, FF_INI);
    else ai_path(path, sizeof path, FF_INI);
    if (!path[0] || fopen_s(&f, path, "rb") != 0 || !f) return 0;
    n = fread(buf, 1, sizeof buf - 1, f);
    fclose(f);
    buf[n] = 0;
    ff_parse(buf, c);
    return 1;
}

/* ---- install -------------------------------------------------------------------------------------------------- */

static void install_fastfwd(void)
{
    ff_read_ini(&ff_cfg);
    install_fast_locks();
    install_ff_acts();
    install_ff_steps();
}

/* ---- self test ------------------------------------------------------------------------------------------------ */

static uint8_t t_fl_obj[2][0x50];
static int t_fl_ctor_calls;
static void t_fl_ctor(void *m, const char *name) { (void)m; (void)name; t_fl_ctor_calls++; }
static volatile LONG t_fl_in, t_fl_clash, t_fl_rounds;
static DWORD WINAPI t_fl_thread(LPVOID arg)
{
    int i;
    (void)arg;
    for (i = 0; i < 20000; i++) {
        fl_lock(t_fl_obj[0]);
        fl_lock(t_fl_obj[0]);                   /* recursive */
        if (InterlockedIncrement(&t_fl_in) != 1) InterlockedIncrement(&t_fl_clash);
        InterlockedDecrement(&t_fl_in);
        fl_unlock(t_fl_obj[0]);
        fl_unlock(t_fl_obj[0]);
        InterlockedIncrement(&t_fl_rounds);
    }
    return 0;
}
static DWORD WINAPI t_fl_try_thread(LPVOID arg) { return fl_try(arg) ? (fl_unlock(arg), 1u) : 0u; }
static DWORD WINAPI t_fl_die_thread(LPVOID arg) { fl_lock(arg); return 7; }       /* ends holding the lock */
static volatile LONG t_fl_got;
static DWORD WINAPI t_fl_wait_thread(LPVOID arg) { fl_lock(arg); InterlockedIncrement(&t_fl_got); fl_unlock(arg); return 0; }
static DWORD WINAPI t_fl_unlock_thread(LPVOID arg) { return (DWORD)fl_unlock(arg); }

static uint8_t t_ff_act[0x300], t_ff_card[0x700], t_ff_ui[0x200], t_ff_fw[0x80], t_ff_mgr[0x8A00], t_ff_tab[31 * 0x110];
static uint8_t *t_ff_fw_p;
static int t_ff_lost, t_ff_efk_calls;
static float t_ff_efk_dt;
static int t_ff_lost_fn(void) { return t_ff_lost; }
static void t_ff_efk_orig(void *mgr, float dt) { (void)mgr; t_ff_efk_calls++; t_ff_efk_dt = dt; }
static int t_ff_card_on, t_ff_stops, t_ff_stop_slot, t_ff_finishes, t_ff_busy;
static uint8_t *t_ff_act_card(uint8_t *a) { (void)a; return t_ff_card_on ? t_ff_card : NULL; }
static void t_ff_card_stop(uint8_t *c, int slot) { (void)c; t_ff_stops++; t_ff_stop_slot = slot; }
static void t_ff_card_finish(uint8_t *c, int kind) { (void)kind; t_ff_finishes++; *(float *)(c + 0x614) = *(float *)(c + 0x618); }
static uint8_t *t_ff_ui_get(void) { return t_ff_ui; }
static uint8_t *t_ff_ctrl_get(void) { return t_ff_card; }
static uint8_t t_ff_busy_fn(uint8_t *c, uint8_t acts) { (void)c; (void)acts; return (uint8_t)t_ff_busy; }

static void self_test_ff_waits(void)
{
    FfActCardFn card0 = ff_act_card;
    FfCardStopFn stop0 = ff_card_stop;
    FfCardFinishFn fin0 = ff_card_finish;
    FfGetFn ui0 = ff_standup_ui, ctrl0 = ff_anim_ctrl;
    FfBusyFn busy0 = ff_anim_busy;
    FfCfg cfg0 = ff_cfg, on = FF_DEFAULTS;
    uint8_t *a = t_ff_act, *c = t_ff_card, *ui = t_ff_ui;
    uint8_t **fw0 = ff_fw_ptr;
    const uint8_t *tab0 = ff_motion_tab;
    int i, cut = 0;
    CHECK(ff_fx_ok && ff_motion_ok && ff_standup_ok && ff_hold_ok,
          "fast forward: skill / retire acts, card motion, the Stand Up screen and the object manager are laid out as expected");
    {   /* the exe's own motion table: every kind but 2 has its step function */
        int bad = 0;
        for (i = 0; i < 31; i++) {
            const uint8_t *e = ff_motion_tab + i * 0x110;
            int32_t dur = *(const int32_t *)(e + 0x10C);
            if (dur != 7 && dur != 9 && dur != 10 && dur != 20) bad++;
            if ((i == 2) != (*(void *const *)(e + 0x88) == NULL)) bad++;
        }
        CHECK(bad == 0, "fast forward: the motion table: 31 kinds of 7 / 9 / 10 / 20 updates, only kind 2 without a step function");
    }
    memset(t_ff_tab, 0, sizeof t_ff_tab); memset(t_ff_fw, 0, sizeof t_ff_fw); memset(t_ff_mgr, 0, sizeof t_ff_mgr);
    for (i = 0; i < 31; i++) if (i != 2) { *(void **)(t_ff_tab + i * 0x110 + 0x88) = (void *)t_ff_tab; *(void **)(t_ff_tab + i * 0x110 + 0x98) = (void *)t_ff_tab; }
    ff_motion_tab = t_ff_tab;
    *(uint8_t **)(t_ff_fw + 0x40) = t_ff_mgr; t_ff_fw_p = t_ff_fw; ff_fw_ptr = &t_ff_fw_p;
    ff_cfg = on;
    ff_act_card = t_ff_act_card; ff_card_stop = t_ff_card_stop; ff_card_finish = t_ff_card_finish;
    ff_standup_ui = t_ff_ui_get; ff_anim_ctrl = t_ff_ctrl_get; ff_anim_busy = t_ff_busy_fn;
    memset(a, 0, sizeof t_ff_act); memset(c, 0, sizeof t_ff_card); memset(ui, 0, sizeof t_ff_ui);
    t_ff_card_on = 1; t_ff_stops = t_ff_finishes = 0;
    ff_n_steps = ff_n_fx = ff_n_motion = ff_n_standup = 0;
    ff_lost_fn = t_ff_lost_fn; t_ff_lost = 0;   /* the fight-end cut has its own checks below */
    /* effect waits */
    a[0x258] = 1; *(int32_t *)(a + 0x268) = 1;
    ff_act_after(a, RVA(FF_VT_SKILL));
    CHECK(a[0x258] == 1 && t_ff_stops == 0, "fast forward: skill act: states before 2 are left alone");
    *(int32_t *)(a + 0x268) = 2; a[0x274] = 1;
    ff_act_after(a, RVA(FF_VT_SKILL));
    CHECK(a[0x258] == 1 && t_ff_stops == 0, "fast forward: skill act: not while its change to state 2 is pending (update 0 has not run)");
    a[0x274] = 0;
    ff_act_after(a, RVA(FF_VT_SKILL));
    CHECK(a[0x258] == 0 && t_ff_stops == 1 && t_ff_stop_slot == 1, "fast forward: skill act in state 2: effect slot 1 stopped, the act ends");
    ff_act_after(a, RVA(FF_VT_SKILL));
    CHECK(t_ff_stops == 1, "fast forward: ... once");
    a[0x258] = 1;
    ff_act_after(a, RVA(FF_VT_RETREAT));
    CHECK(a[0x258] == 0 && t_ff_stops == 2 && t_ff_stop_slot == 10, "fast forward: retire act in state 2: effect slot 10 stopped, the act ends");
    a[0x258] = 1; t_ff_card_on = 0;
    ff_act_after(a, RVA(FF_VT_RETREAT));
    CHECK(a[0x258] == 0 && t_ff_stops == 2, "fast forward: ... without a card nothing is stopped, the act still ends");
    a[0x258] = 1; ff_cfg.effects = 0;
    ff_act_after(a, RVA(FF_VT_SKILL));
    CHECK(a[0x258] == 1, "fast forward: effects = 0 in the ini: left alone");
    ff_cfg.effects = 1;
    ff_act_after(a, RVA(0x14073f9b8));
    CHECK(a[0x258] == 1 && t_ff_finishes == 0, "fast forward: other acts (RideVanguard) are left alone");
    /* card slides */
    t_ff_card_on = 1;
    *(int32_t *)(c + 0x294) = 3; *(float *)(c + 0x614) = 2.0f; *(float *)(c + 0x618) = 12.0f;
    ff_act_after(a, RVA(FF_VT_APPEND));
    CHECK(t_ff_finishes == 1 && *(float *)(c + 0x614) == 12.0f, "fast forward: Append: the card's slide is run to its end");
    ff_act_after(a, RVA(FF_VT_REMOVE));
    CHECK(t_ff_finishes == 1, "fast forward: a settled card is left alone");
    *(float *)(c + 0x614) = 0.0f; *(int32_t *)(c + 0x294) = -1;
    ff_act_after(a, RVA(FF_VT_DIRCHG));
    *(int32_t *)(c + 0x294) = 2;
    ff_act_after(a, RVA(FF_VT_DIRCHG));
    *(int32_t *)(c + 0x294) = 31;
    ff_act_after(a, RVA(FF_VT_DIRCHG));
    *(int32_t *)(c + 0x294) = 5; c[0xCB] = 1;
    ff_act_after(a, RVA(FF_VT_DIRCHG));
    c[0xCB] = 0;
    CHECK(t_ff_finishes == 1, "fast forward: no motion set (kind -1), a kind without a step function (2), a kind off the table, a dead card: left alone");
    *(int32_t *)(c + 0x294) = 0; t_ff_card_on = 0;
    ff_act_after(a, RVA(FF_VT_CALLRG));
    t_ff_card_on = 1; ff_cfg.motions = 0;
    ff_act_after(a, RVA(FF_VT_CALLRG));
    CHECK(t_ff_finishes == 1, "fast forward: no card, or motions = 0 in the ini: left alone");
    ff_cfg.motions = 1;
    ff_act_after(a, RVA(FF_VT_CALLRG));
    CHECK(t_ff_finishes == 2, "fast forward: DirectionChange / Remove / CallRearguard too");
    /* Stand Up */
    *(int32_t *)(ui + 0x170) = 1; *(int32_t *)(ui + 0x180) = 2; t_ff_busy = 0;
    ff_step_after();
    CHECK(*(int32_t *)(ui + 0x19C) == 0 && *(int32_t *)(ui + 0x1A0) == 0, "fast forward: Stand Up: not before frame 3 (a voice handle may still be written)");
    *(int32_t *)(ui + 0x180) = 3; t_ff_busy = 1;
    ff_step_after();
    CHECK(*(int32_t *)(ui + 0x19C) == 0, "fast forward: Stand Up: not while an animation is busy (the vanguards' flip)");
    t_ff_busy = 0; ui[0x17C] = 1;
    ff_step_after();
    CHECK(*(int32_t *)(ui + 0x19C) == 0, "fast forward: Stand Up: not while a state change is pending");
    ui[0x17C] = 0;
    ff_step_after();
    CHECK(*(int32_t *)(ui + 0x19C) == -1 && *(int32_t *)(ui + 0x1A0) == -1 && ff_n_standup > 0,
          "fast forward: Stand Up: both voice handles read 'not playing' (no wait for sound channel 0)");
    *(int32_t *)(ui + 0x19C) = 5; *(int32_t *)(ui + 0x170) = 2;
    ff_step_after();
    CHECK(*(int32_t *)(ui + 0x19C) == 5, "fast forward: Stand Up: only in its state 1");
    /* loading hold */
    ff_cfg.hold = 4; t_ff_mgr[0x89E2] = 1;
    for (i = 0; i < 3; i++) cut += ff_step_after();
    CHECK(cut == 0 && ff_hold_run == 3, "fast forward: loading hold: the first held steps run on");
    t_ff_mgr[0x89E2] = 0; cut += ff_step_after(); t_ff_mgr[0x89E2] = 1;
    for (i = 0; i < 3; i++) cut += ff_step_after();
    CHECK(cut == 0 && ff_hold_run == 3, "fast forward: loading hold: a step that was not held starts the count again");
    cut += ff_step_after();
    CHECK(cut == 1 && ff_hold_run == 0 && ff_n_hold == 1 && ff_n_held == 7, "fast forward: loading hold: after `hold` held steps in a row the frame ends (the game draws)");
    ff_cfg.hold = 0;
    for (i = 0; i < 8; i++) cut += ff_step_after();
    CHECK(cut == 1, "fast forward: hold = 0 in the ini: frames sit the hold out as before");
    t_ff_fw_p = NULL; ff_cfg.hold = 1;
    CHECK(ff_step_after() == 0, "fast forward: loading hold: no framework object, no cut");
    ff_fw_ptr = fw0; ff_motion_tab = tab0;
    {   /* the fight's end */
        ff_lost_fn = t_ff_lost_fn; t_ff_lost = 0; ff_cfg.hold = 0; cut = 0; ff_n_end = 0; ff_end_run = 0;
        for (i = 0; i < 4; i++) cut += ff_step_after();
        CHECK(cut == 0, "fast forward: fight end: nobody has lost, frames run their length");
        t_ff_lost = 1;
        cut += ff_step_after();
        CHECK(cut == 0 && ff_end_run == 1, "fast forward: fight end: a fighter has lost: one more step ...");
        cut += ff_step_after();
        CHECK(cut == 1 && ff_n_end == 1 && ff_end_run == 0, "fast forward: fight end: ... then the frame ends (the tear-down waits for drawn frames)");
        ff_cfg.ending = 0;
        for (i = 0; i < 4; i++) cut += ff_step_after();
        CHECK(cut == 1, "fast forward: ending = 0 in the ini: as before");
        ff_cfg.ending = 1; ff_lost_fn = NULL;
    }
    {   /* the particle manager's update */
        FfEfkUpdateFn orig0 = ff_efk_orig;
        int turbo0 = rp_turbo;
        void *m1 = t_ff_fw, *m2 = t_ff_mgr;
        CHECK(ff_efk_ok && *(void **)(RVA(0x1409ed600) + 0x2A8) == (void *)ff_efk_update && orig0 == (FfEfkUpdateFn)RVA(0x140660000),
              "fast forward: particles: the manager's Update (vtable slot 85) goes through the wrapper");
        ff_efk_orig = t_ff_efk_orig; memset(ff_efk, 0, sizeof ff_efk);
        ff_cfg.particles = 4; t_ff_efk_calls = 0; ff_n_efk = 0;
        rp_turbo = 0;
        ff_efk_update(m1, 1.0f);
        CHECK(t_ff_efk_calls == 1 && t_ff_efk_dt == 1.0f, "fast forward: particles: outside a turbo frame every update goes through");
        rp_turbo = 1;
        for (i = 0; i < 3; i++) ff_efk_update(m1, 1.0f);
        CHECK(t_ff_efk_calls == 1 && ff_n_efk == 3, "fast forward: particles: in a turbo frame three of four updates are left out ...");
        ff_efk_update(m1, 1.0f);
        CHECK(t_ff_efk_calls == 2 && t_ff_efk_dt == 4.0f, "fast forward: particles: ... and the fourth carries the time of all four");
        ff_efk_update(m1, 1.0f); ff_efk_update(m1, 0.5f);
        ff_efk_update(m2, 1.0f);
        rp_turbo = 0;
        ff_efk_update(m1, 1.0f);
        CHECK(t_ff_efk_calls == 3 && t_ff_efk_dt == 2.5f, "fast forward: particles: the first update after turbo frames carries what they left over");
        ff_efk_update(m2, 1.0f);
        CHECK(t_ff_efk_calls == 4 && t_ff_efk_dt == 2.0f, "fast forward: particles: each manager has its own count");
        rp_turbo = 1; ff_cfg.particles = 1;
        ff_efk_update(m1, 1.0f);
        CHECK(t_ff_efk_calls == 5 && t_ff_efk_dt == 1.0f, "fast forward: particles = 1 in the ini: every step as before");
        ff_efk_orig = orig0; rp_turbo = turbo0; memset(ff_efk, 0, sizeof ff_efk);
    }
    ff_act_card = card0; ff_card_stop = stop0; ff_card_finish = fin0;
    ff_standup_ui = ui0; ff_anim_ctrl = ctrl0; ff_anim_busy = busy0;
    ff_cfg = cfg0;
    CHECK(ff_n_steps == 5 + 8 + 8 + 1 + 10, "fast forward: turbo steps are counted");
    ff_fight_end();
    CHECK(ff_n_steps == 0 && ff_n_fx == 0 && ff_n_motion == 0 && ff_n_standup == 0 && ff_n_hold == 0, "fast forward: the fight's end writes its line and starts the counts again");
}

static void self_test_fastfwd(void)
{
    FfCfg c = FF_DEFAULTS;
    elog("fast forward self test");
    ff_parse("; comment\r\nLocks = 0 ; off\nbogus = 3\nhold = 1\nmotions=0\nparticles = 99\nframe_ms = 5\n", &c);
    CHECK(c.locks == 0 && c.effects == 1 && c.motions == 0 && c.standup == 1 && c.hold == 2 && c.ending == 1 && c.particles == 60 && c.frame_ms == 30,
          "fast forward: the ini is read (comments, upper case, unknown keys; hold is at least 2)");
    self_test_ff_waits();
    CHECK(g_fast_locks && RVA(0x1403a7ca0)[0] == 0xFF && RVA(0x1403a7d00)[0] == 0xFF && RVA(0x1403a7d70)[0] == 0xFF &&
          RVA(0x1403a7bc0)[0] == 0xFF, "fast locks: lock / try / unlock / constructor are ours");
    if (g_fast_locks) {
        HANDLE th[4];
        DWORD code = 99;
        FlLock *l = NULL;
        int i;
        memset(t_fl_obj, 0, sizeof t_fl_obj);
        CHECK(fl_lock(t_fl_obj[0]) == 0 && (l = fl_find(t_fl_obj[0])) != NULL && (DWORD)l->owner == GetCurrentThreadId() && l->depth == 1,
              "fast locks: a lock is held by its thread");
        CHECK(fl_try(t_fl_obj[0]) == 1 && l->depth == 2 && fl_unlock(t_fl_obj[0]) && l->depth == 1, "fast locks: recursive like a mutex");
        th[0] = CreateThread(NULL, 0, t_fl_try_thread, t_fl_obj[0], 0, NULL);
        WaitForSingleObject(th[0], 5000); GetExitCodeThread(th[0], &code); CloseHandle(th[0]);
        CHECK(code == 0, "fast locks: another thread's try fails while it is held");
        th[0] = CreateThread(NULL, 0, t_fl_unlock_thread, t_fl_obj[0], 0, NULL);
        WaitForSingleObject(th[0], 5000); GetExitCodeThread(th[0], &code); CloseHandle(th[0]);
        CHECK(code == 0 && (DWORD)l->owner == GetCurrentThreadId() && l->depth == 1, "fast locks: an unlock by a thread that does not hold it does nothing");
        CHECK(fl_unlock(t_fl_obj[0]) && l->owner == 0 && l->depth == 0 && fl_unlock(t_fl_obj[0]) == FALSE, "fast locks: released; a second unlock fails");
        th[0] = CreateThread(NULL, 0, t_fl_try_thread, t_fl_obj[0], 0, NULL);
        WaitForSingleObject(th[0], 5000); GetExitCodeThread(th[0], &code); CloseHandle(th[0]);
        CHECK(code == 1, "fast locks: ... and then another thread gets it");
        t_fl_in = t_fl_clash = t_fl_rounds = 0;
        for (i = 0; i < 4; i++) th[i] = CreateThread(NULL, 0, t_fl_thread, NULL, 0, NULL);
        WaitForMultipleObjects(4, th, TRUE, 20000);
        for (i = 0; i < 4; i++) CloseHandle(th[i]);
        CHECK(t_fl_rounds == 80000 && t_fl_clash == 0, "fast locks: four threads, 80000 rounds, never two inside");
        {   /* a sleeping waiter is woken by the unlock */
            ULONGLONG t0;
            fl_lock(t_fl_obj[0]);
            t_fl_got = 0;
            th[0] = CreateThread(NULL, 0, t_fl_wait_thread, t_fl_obj[0], 0, NULL);
            Sleep(30);
            CHECK(t_fl_got == 0 && l->state == 2, "fast locks: a waiter sleeps on a held lock");
            t0 = GetTickCount64();
            fl_unlock(t_fl_obj[0]);
            WaitForSingleObject(th[0], 5000); CloseHandle(th[0]);
            CHECK(t_fl_got == 1 && GetTickCount64() - t0 < FL_POLL_MS + 200 && l->owner == 0 && l->state == 0,
                  "fast locks: ... and gets it when it is released");
        }
        {   /* a thread that ends holding the lock: the next one takes it over (a kernel mutex is handed on too) */
            LONG over0 = fl_taken_over;
            th[0] = CreateThread(NULL, 0, t_fl_die_thread, t_fl_obj[0], 0, NULL);
            WaitForSingleObject(th[0], 5000); CloseHandle(th[0]);
            CHECK(l->owner != 0 && l->state != 0 && fl_try(t_fl_obj[0]) == 0, "fast locks: a thread ended holding a lock: it stays held at first");
            fl_lock(t_fl_obj[0]);
            CHECK((DWORD)l->owner == GetCurrentThreadId() && l->depth == 1 && fl_taken_over == over0 + 1,
                  "fast locks: ... a waiter finds the holder gone and takes the lock over");
            CHECK(fl_unlock(t_fl_obj[0]) && l->owner == 0 && l->state == 0 && fl_try(t_fl_obj[0]) == 1 && fl_unlock(t_fl_obj[0]),
                  "fast locks: ... and it works as before afterwards");
        }
        fl_lock(t_fl_obj[1]);
        CHECK(fl_find(t_fl_obj[1]) != l && fl_find(t_fl_obj[1])->depth == 1, "fast locks: one entry per lock object");
        {   /* a lock object built again at the same address starts free (the constructor's reset; its own code is
               not run here: it would make real mutex handles) */
            FlCtorFn orig = fl_ctor_orig;
            fl_ctor_orig = t_fl_ctor;
            fl_ctor(t_fl_obj[1], "test");
            fl_ctor_orig = orig;
            CHECK(t_fl_ctor_calls == 1 && fl_find(t_fl_obj[1])->owner == 0 && fl_find(t_fl_obj[1])->depth == 0 && fl_try(t_fl_obj[1]) == 1,
                  "fast locks: a rebuilt lock object starts free");
            fl_unlock(t_fl_obj[1]);
        }
    }
}
