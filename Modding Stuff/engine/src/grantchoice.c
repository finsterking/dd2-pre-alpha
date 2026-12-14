/* ---- v10.6.119: "perform one of the following" of an ability a unit gets by being attached (StrongLeft) ----------------
 * #included by vgdd2_engine.c after dzbt12_e5.c.
 *
 * User report 2026-11-14 (tester replay 20261114-165807_CPU.vgr): Armed Arms, "StrongLeft" (DZ-BT12/051, printings FR22
 * 18422 / SECV04 18544) works from RC, but attached to Grand Arms, Silhouette its AUTO does nothing. In the replay the
 * vanguard attacks with StrongLeft + StrongRight attached (decision 139), the CB1 of StrongLeft #0 is paid (141) and the
 * choice is answered EMPTY (142: rk15 "0f 00 00 00 .. 0f 00"; a real choice answer is "0f 00 00 01 .. <option u32>"),
 * so neither "draw" nor "look at three" runs. StrongRight's AUTO did trigger on the vanguard (143/144: its step-1 CB1
 * was declined, no re-ask), so attach-granted AUTOs trigger; the choice is what breaks.
 *
 * The choice buttons come from fight_ability_select.tbb: FightTableAbility vf37 (table_choice_options 0x1400b0820)
 * looks the row up with choice_row_lookup 0x140153ec0(mgr, CARD ID, ability number ability+0x20, step), and without a
 * row the request gets no option and the select comes back empty. vf37 takes the card id from ability_card(ability, 0)
 * (0x1400abb50 -> vf4 -> ability+0x10), its cost twin vf34 (0x1400b05c0) from the card record it is given (+0xD0 live
 * card = the unit using the ability). The attach (FightActAttach state 2 0x1400e2420) gives the vanguard one status 142
 * per ability of the attached unit and the status handler (0x140113220 case 1) registers that ability's handle on the
 * vanguard, so which card the shared ability object names at +0x10 decides whether StrongLeft's rows are found.
 *
 * What this file does:
 *  1. mid hook at 0x1400b08a3 (vf37: the 4 argument moves + the call to choice_row_lookup, resumed at 0x1400b08b3): the
 *     same lookup; when it finds no row, again with the ability ROW's own card id and ability number (the row is copied
 *     to ability+0x48: +0 card id, +4 ability number), i.e. the attached card's own choice rows. A card's own ability
 *     finds its row the first time (row card id = its own id), so nothing changes for any other card.
 *  2. vtable slot 37 of FightTableAbility (0x140802758) wraps vf37 and logs every choice it builds while the log budget
 *     lasts: ability card, ability number, row card, the unit using it, step, request flag +0x282, options before/after
 *     (request +0x18). If the empty StrongLeft answer has another cause, this line says where to look.
 * Byte-checked at install (g_gc_ok / g_gc_wrap_ok; off + logged on a mismatch). Runs under GUARDED.
 *
 * v10.6.145 (user report 2026-11-17, Krysrain Cadenza DZ-BT11/016 printing SEC06: a fifth, EMPTY option under the four):
 *  3. vf37 and its cost twin vf34 (0x1400b05c0) read the row's labels as u16 from row +0x14 until a 0, for up to 15
 *     (`cmp ebp, 0xF` at 0x1400b0a5d / 0x1400b07ec), but a fight_ability_select row is 28 bytes with FOUR label slots.
 *     No real row uses all four (at most 3, so slot 4 is the 0 that ends the list); a fan row with four labels ran on
 *     into the NEXT row: its card id's low half (11517 after 11516) became a fifth label with no text, and its high half
 *     (0) ended the list. Both loop bounds are patched to 4 (imm8 0x0F -> 0x04; g_gc_bound_ok). The hard-coded
 *     D-BT11/009 / 015 reader (0x1400a1480) already stops at 3. */
#define GC_CHOICE_FN      0x1400b0820ull     /* table_choice_options (FightTableAbility vf37) */
#define GC_SLOT           0x140802758ull     /* vtbl_FightTableAbility 0x140802630 + 37 * 8 */
#define GC_LOOKUP_SITE    0x1400b08a3ull     /* mov r9d,esi; mov r8d,ebx; mov edx,edi; mov rcx,rax; call choice_row_lookup */
#define GC_LOOKUP_RESUME  0x1400b08b3ull     /* test rax, rax */
#define GC_LOOKUP_FN      0x140153ec0ull     /* choice_row_lookup(mgr, card id, ability, step) */
#define GC_AB_CARD        0x10               /* ability object: its card */
#define GC_AB_NUMBER      0x20               /* ability object: ability number vf37 uses */
#define GC_AB_ROW         0x48               /* ability object: copy of its ability-table row (+0 card id, +4 number) */
#define GC_REQ_FLAG       0x282
#define GC_REQ_OPTIONS    0x18
#define GC_LOG_MAX        400
#define GC_BOUND_VF37     0x1400b0a59ull     /* add r15, 2; cmp ebp, 0xF; jl (label loop of vf37) */
#define GC_BOUND_VF34     0x1400b07e8ull     /* the same in table_cost_choice_options (vf34) */
#define GC_BOUND_IMM      6                  /* offset of the imm8 0x0F in those bytes */
#define GC_LABEL_SLOTS    4                  /* label slots in a fight_ability_select row */

typedef uint8_t *(*GcLookupFn)(void *mgr, uint32_t card, int32_t ability, int32_t step);
typedef uint64_t (*GcChoiceFn)(void *ab, uint64_t a2, void *a3, uint64_t a4, uint64_t a5, uint8_t *req);

static GcLookupFn g_gc_lookup;
static GcChoiceFn g_gc_choice_orig;
static int g_gc_ok, g_gc_wrap_ok, g_gc_logs;
static int g_gc_miss_logs, g_gc_diag_logs;   /* v10.6.185 diagnostics */
#define GC_GATE_FN        0x1400ac060ull     /* vf37 entry gate: ability handle +8 still in the fight's ability pool */
static int g_gc_bound_ok;                    /* v10.6.145: both label loops stop after 4 labels */

/* v10.6.145: `cmp ebp, 0xF` -> `cmp ebp, 4` after `add r15, 2` at `at`; 1 = patched (or already) */
static int gc_bound_patch(uint8_t *at)
{
    static const uint8_t old_b[] = {0x49, 0x83, 0xC7, 0x02, 0x83, 0xFD, 0x0F, 0x0F, 0x8C};
    DWORD prot;
    if (memcmp(at, old_b, GC_BOUND_IMM) != 0 || memcmp(at + GC_BOUND_IMM + 1, old_b + GC_BOUND_IMM + 1, 2) != 0) return 0;
    if (at[GC_BOUND_IMM] == GC_LABEL_SLOTS) return 1;
    if (at[GC_BOUND_IMM] != 0x0F || !VirtualProtect(at + GC_BOUND_IMM, 1, PAGE_EXECUTE_READWRITE, &prot)) return 0;
    at[GC_BOUND_IMM] = GC_LABEL_SLOTS;
    VirtualProtect(at + GC_BOUND_IMM, 1, prot, &prot);
    FlushInstructionCache(GetCurrentProcess(), at, sizeof old_b);
    return 1;
}

static uint32_t gc_row_card(uint8_t *ab) { return *(uint32_t *)(ab + GC_AB_ROW) & 0x7FFFFFFFu; }
static int32_t gc_row_number(uint8_t *ab) { return *(int32_t *)(ab + GC_AB_ROW + 4); }

/* the lookup vf37 makes, then the row's own card if that found nothing */
static uint8_t *gc_lookup(void *mgr, uint32_t card, int32_t number, int32_t step, uint8_t *ab)
{
    uint8_t *row = g_gc_lookup(mgr, card, number, step);
    uint32_t rc;
    int32_t rn;
    if (row || !ab) return row;
    rc = gc_row_card(ab);
    rn = gc_row_number(ab);
    if (rc && (rc != card || rn != number)) {
        row = g_gc_lookup(mgr, rc, rn, step);
        if (g_gc_logs++ < GC_LOG_MAX)
            elog("granted choice: no choice row for card %u ability #%d step %d -> the ability's own card %u #%d: %s",
                 card, number, step, rc, rn, row ? "found" : "none either");
    }
    return row;
}

/* mid hook 0x1400b08a3: rax = fight_res (mgr), edi = card id, ebx = ability number, esi = step, r14 = ability */
static void gc_lookup_cb(Regs *r)
{
    uint8_t *row = NULL;
    GUARDED("granted choice lookup",
        row = gc_lookup((void *)r->rax, (uint32_t)r->rdi, (int32_t)r->rbx, (int32_t)r->rsi, (uint8_t *)r->r14);
    );
    if (!row && (uint32_t)r->rdi >= 8721 && g_gc_miss_logs < 40) {   /* v10.6.185 diagnostic: Buddyfight choices got no buttons */
        g_gc_miss_logs++;
        {   /* v10.6.190: how many rows the game's choice table has (the served override has 392, the archive 138) */
            uint8_t *ctl = (uint8_t *)r->rax + 0x1A8, *last = NULL;
            int32_t n = -1;
            __try {
                n = ((int32_t (*)(void *, int32_t))RVA(0x1402bba10))(ctl, 0);
                if (n > 0) last = ((uint8_t *(*)(void *, int32_t, int32_t))RVA(0x1402bb870))(ctl, 0, n - 1);
            } __except (EXCEPTION_EXECUTE_HANDLER) { n = -2; }
            elog("granted choice: lookup MISS card %u ability %d step %d (mod card); the game's choice table has %d rows, last row card %u",
                 (uint32_t)r->rdi, (int32_t)r->rbx, (int32_t)r->rsi, n, last ? *(uint32_t *)last : 0);
            __try {   /* the five language slots' row counts (tbbctl_count indexes them by options_get's language) and a mod label */
                const wchar_t *lab = ((const wchar_t *(*)(void *, int32_t, int32_t))RVA(0x1401541a0))((void *)r->rax, 3, 151);
                elog("granted choice: slot rows %d %d %d %d %d; label 151 (D-PR/9003) %s", *(int32_t *)(ctl + 0xCC),
                     *(int32_t *)(ctl + 0x28 + 0xCC), *(int32_t *)(ctl + 0x50 + 0xCC), *(int32_t *)(ctl + 0x78 + 0xCC),
                     *(int32_t *)(ctl + 0xA0 + 0xCC), lab && lab[0] ? "has text" : "EMPTY");
            } __except (EXCEPTION_EXECUTE_HANDLER) { elog("granted choice: slot read faulted"); }
        }
    }
    r->rax = (uint64_t)row;
    r->resume = (uint64_t)RVA(GC_LOOKUP_RESUME);
}

static uint64_t gc_choice_wrap(void *ab, uint64_t a2, void *a3, uint64_t a4, uint64_t a5, uint8_t *req)
{
    int before = -1, after = -1;
    uint64_t rv;
    __try { if (req) before = *(int32_t *)(req + GC_REQ_OPTIONS); } __except (EXCEPTION_EXECUTE_HANDLER) { before = -2; }
    if (req && req[GC_REQ_FLAG] && ab && g_gc_diag_logs < 40) {   /* v10.6.185 diagnostic: vf37's early gate 0x1400ac060 (handle in the pool) */
        uint8_t ok = 0;
        __try { ok = ((uint8_t (*)(void *))RVA(GC_GATE_FN))(ab); } __except (EXCEPTION_EXECUTE_HANDLER) { ok = 0xFF; }
        g_gc_diag_logs++;
        elog("granted choice: request for card %u #%d: handle %llx, pool gate %u", *(uint8_t **)((uint8_t *)ab + GC_AB_CARD) ?
             FC_ID(*(uint8_t **)((uint8_t *)ab + GC_AB_CARD)) : 0, *(int32_t *)((uint8_t *)ab + GC_AB_NUMBER),
             (unsigned long long)*(uint64_t *)((uint8_t *)ab + 8), ok);
    }
    rv = g_gc_choice_orig(ab, a2, a3, a4, a5, req);
    if (g_gc_logs >= GC_LOG_MAX) return rv;
    __try {
        uint8_t *a = (uint8_t *)ab, *card = a ? *(uint8_t **)(a + GC_AB_CARD) : NULL;
        uint8_t *hold = a3 ? (uint8_t *)LIVE((uint8_t *)a3) : NULL;
        if (req) after = *(int32_t *)(req + GC_REQ_OPTIONS);
        g_gc_logs++;
        elog("granted choice: options for card %u #%d (row %u #%d) used by %u, step %d select %d, request %p flag %u: %d -> %d",
             card ? FC_ID(card) : 0, a ? *(int32_t *)(a + GC_AB_NUMBER) : -1, a ? gc_row_card(a) : 0, a ? gc_row_number(a) : -1,
             hold ? FC_ID(hold) : 0, (int32_t)a4, (int32_t)a5, (void *)req, req ? req[GC_REQ_FLAG] : 0, before, after);
    } __except (EXCEPTION_EXECUTE_HANDLER) { }
    return rv;
}

static void install_grantchoice(void)
{
    static const uint8_t site[] = {0x44, 0x8B, 0xCE, 0x44, 0x8B, 0xC3, 0x8B, 0xD7, 0x48, 0x8B, 0xC8, 0xE8};   /* + rel32 */
    static const uint8_t head[] = {0x66, 0x89, 0x54, 0x24, 0x10, 0x56, 0x41, 0x54, 0x41, 0x55, 0x41, 0x56};   /* vf37 entry */
    static const uint8_t res[]  = {0x48, 0x85, 0xC0, 0x0F, 0x84};                                         /* test rax,rax; je */
    static const uint8_t look[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10};             /* lookup entry */
    uint8_t *s = RVA(GC_LOOKUP_SITE);
    void **slot = (void **)RVA(GC_SLOT);
    DWORD old;
    g_gc_lookup = (GcLookupFn)RVA(GC_LOOKUP_FN);
    g_gc_ok = memcmp(s, site, sizeof site) == 0 && s + 16 + *(int32_t *)(s + 12) == RVA(GC_LOOKUP_FN) &&
              memcmp(RVA(GC_LOOKUP_RESUME), res, sizeof res) == 0 && memcmp(RVA(GC_LOOKUP_FN), look, sizeof look) == 0 &&
              memcmp(RVA(GC_CHOICE_FN), head, sizeof head) == 0;
    if (g_gc_ok) {
        uint8_t expect[16];
        memcpy(expect, s, 16);
        g_gc_ok = mid_hook("choice row lookup (v10.6.119 granted choice)", s, expect, 16, gc_lookup_cb);
    }
    if (*slot == (void *)RVA(GC_CHOICE_FN) && VirtualProtect(slot, sizeof *slot, PAGE_READWRITE, &old)) {
        g_gc_choice_orig = (GcChoiceFn)RVA(GC_CHOICE_FN);
        *slot = (void *)gc_choice_wrap;
        VirtualProtect(slot, sizeof *slot, old, &old);
        g_gc_wrap_ok = 1;
    }
    elog("v10.6.119 granted choice: own-row fallback %s, choice log %s", g_gc_ok ? "on" : "OFF (game code differs)",
         g_gc_wrap_ok ? "on" : "OFF");
    g_gc_bound_ok = gc_bound_patch(RVA(GC_BOUND_VF37)) && gc_bound_patch(RVA(GC_BOUND_VF34));
    elog("v10.6.145 choice labels: at most %d per row (vf37 / vf34 stop at the row's end) %s", GC_LABEL_SLOTS,
         g_gc_bound_ok ? "on" : "OFF (game code differs: a four-label row shows a fifth, empty option)");
}

/* ---- self test ------------------------------------------------------------------------------------------------ */
static uint32_t t_gc_last_card;
static int32_t t_gc_last_number;
static uint8_t t_gc_row[0x1C];
static uint8_t *t_gc_lookup(void *mgr, uint32_t card, int32_t ability, int32_t step)
{
    (void)mgr;
    t_gc_last_card = card; t_gc_last_number = ability;
    return card == 18544 && ability == 0 && step == 0 ? t_gc_row : NULL;   /* StrongLeft SECV04 #0 step 0 has a row */
}

static void self_test_grantchoice(void)
{
    static uint8_t ab[0x200], card[0x100];
    GcLookupFn saved = g_gc_lookup;
    Regs r;
    elog("self test: granted choice (v10.6.119, StrongLeft attached to the vanguard)");
    memset(ab, 0, sizeof ab); memset(card, 0, sizeof card);
    g_gc_lookup = t_gc_lookup;
    *(uint8_t **)(ab + GC_AB_CARD) = card;
    *(uint32_t *)(ab + GC_AB_ROW) = 18544; *(int32_t *)(ab + GC_AB_ROW + 4) = 0;
    /* the card asks for its own row: found at once, no second lookup */
    memset(&r, 0, sizeof r);
    r.rax = 0x1234; r.rdi = 18544; r.rbx = 0; r.rsi = 0; r.r14 = (uint64_t)ab;
    gc_lookup_cb(&r);
    CHECK(r.rax == (uint64_t)t_gc_row && r.resume == (uint64_t)RVA(GC_LOOKUP_RESUME) && t_gc_last_card == 18544,
          "own ability: the game's lookup, row found, resumed at the test");
    /* the lookup by the vanguard's id (Grand Arms SECV02 18542) finds nothing: the ability row's card is asked */
    memset(&r, 0, sizeof r);
    r.rax = 0x1234; r.rdi = 18542; r.rbx = 0; r.rsi = 0; r.r14 = (uint64_t)ab;
    gc_lookup_cb(&r);
    CHECK(r.rax == (uint64_t)t_gc_row && t_gc_last_card == 18544 && t_gc_last_number == 0,
          "lookup by another card finds nothing: the ability row's own card id + number find StrongLeft's row");
    /* another step: nothing either way */
    memset(&r, 0, sizeof r);
    r.rax = 0x1234; r.rdi = 18542; r.rbx = 0; r.rsi = 1; r.r14 = (uint64_t)ab;
    gc_lookup_cb(&r);
    CHECK(r.rax == 0 && r.resume == (uint64_t)RVA(GC_LOOKUP_RESUME), "no row for that step on either card: NULL (no options)");
    /* no ability object: only the game's lookup */
    memset(&r, 0, sizeof r);
    r.rax = 0x1234; r.rdi = 18542; r.rbx = 0; r.rsi = 0; r.r14 = 0;
    gc_lookup_cb(&r);
    CHECK(r.rax == 0, "no ability object: the game's lookup only");
    g_gc_lookup = saved;
    if (g_base) CHECK(g_gc_ok && RVA(GC_LOOKUP_SITE)[0] == 0xFF && g_gc_wrap_ok && *(void **)RVA(GC_SLOT) == (void *)gc_choice_wrap,
                      "v10.6.119: choice row lookup hook (0x1400b08a3) and FightTableAbility vf37 wrapper installed");
    if (g_base) CHECK(g_gc_bound_ok && RVA(GC_BOUND_VF37)[GC_BOUND_IMM] == GC_LABEL_SLOTS && RVA(GC_BOUND_VF34)[GC_BOUND_IMM] == GC_LABEL_SLOTS &&
                      RVA(GC_BOUND_VF37)[GC_BOUND_IMM - 2] == 0x83 && RVA(GC_BOUND_VF34)[GC_BOUND_IMM + 1] == 0x0F,
                      "v10.6.145: vf37 / vf34 read at most 4 labels (cmp ebp, 4 at 0x1400b0a5d / 0x1400b07ec): no fifth option from the next row");
}
