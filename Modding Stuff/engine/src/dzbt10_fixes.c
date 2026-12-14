/* ---- v10.6.8: fixes found by testers after DZ-BT10.1.0 ---------------------------------------------------------------
 * #included from vgdd2_engine.c after dzbt10_e2.c.
 *
 * Cost zone 0x5E (your RC + drop) can be chosen from.
 *   cost_req_flags 0x1402dea80 sets the cost request's byte +0x28E when the cost selector's zone HIGH half is in the
 *   game's "all cards in these zones" family, tested by sub_1400b4cd0 (zone 0xC..0x88 -> byte table 0x1400b4d08 ->
 *   0 = "yes" (return 1), 1 = "no"). With +0x28E set the cost UI fixes the selection (the click handler 0x140162a20
 *   and 0x140162150 skip the normal pick/unpick path): an amount-1 cost is paid with the first candidate, which is
 *   what DZ-BT10/010 Liael=Draconis showed ("[EB4 & bind a normal unit from RC or drop]" picked the leftmost
 *   rear-guard, no choice). 0x5E (zones 3 RC + 7 drop) is the only zone high meaning RC + drop and belongs to that
 *   family because its one real use is an EFFECT target ("all of your opponent's rear-guards and cards in drop",
 *   DZ-BT03/067 #1). sub_1400b4cd0 has exactly one caller (cost_req_flags 0x1402dec11), so effect targets never go
 *   through it, and no real cost uses 0x5E: clearing its table byte only makes the 0x5E COST a normal "choose N"
 *   cost, like 0x14 (RC + soul, DZ-BT06/017 Rorowa's [COST], not in the family).
 *   Patch: byte 0x1400b4d5a (= 0x1400b4d08 + 0x5E - 0xC) 00 -> 01, after checking the function's first 12 bytes,
 *   its jump table (index 0 -> 0x1400b4cf9 "mov al, 1", index 1 -> 0x1400b4cfc "xor al, al") and the byte itself. */

#define FIX_ZONE_RC_DROP   0x5E
#define FIX_FLAG_FN        0x1400b4cd0
#define FIX_FLAG_INDEX     0x1400b4d08
#define FIX_FLAG_JUMPS     0x1400b4d00

static int g_fix_zone5e;   /* 1 = patched */

typedef uint8_t (*ZoneFlagFn)(const void *selector);

static int fix_zone5e_layout_ok(void)
{
    static const uint8_t fn_bytes[] = {0x0F, 0xBF, 0x41, 0x02,               /* movsx eax, word ptr [rcx+2] */
                                       0x83, 0xC0, 0xF4,                     /* add eax, -0xC               */
                                       0x83, 0xF8, 0x7C,                     /* cmp eax, 0x7C               */
                                       0x77, 0x20};                          /* ja 0x1400b4cfc              */
    const uint32_t *jumps = (const uint32_t *)RVA(FIX_FLAG_JUMPS);
    return memcmp(RVA(FIX_FLAG_FN), fn_bytes, sizeof fn_bytes) == 0 &&
           jumps[0] == 0x1400b4cf9u - 0x140000000u && jumps[1] == 0x1400b4cfcu - 0x140000000u &&
           RVA(0x1400b4cf9)[0] == 0xB0 && RVA(0x1400b4cf9)[1] == 0x01 &&    /* mov al, 1 */
           RVA(0x1400b4cfc)[0] == 0x32 && RVA(0x1400b4cfc)[1] == 0xC0;      /* xor al, al */
}

static void install_dzbt10_fixes(void)
{
    uint8_t *b = RVA(FIX_FLAG_INDEX) + (FIX_ZONE_RC_DROP - 0xC);
    DWORD old;
    if (*b == 1 && fix_zone5e_layout_ok()) {
        g_fix_zone5e = 1;
        elog("v10.6.8 cost zone 0x5E: already choosable");
        return;
    }
    if (!fix_zone5e_layout_ok() || *b != 0) {
        elog("v10.6.8 cost zone 0x5E: unexpected bytes at 0x1400b4cd0/0x1400b4d5a, NOT changed");
        return;
    }
    if (!VirtualProtect(b, 1, PAGE_EXECUTE_READWRITE, &old)) {
        elog("v10.6.8 cost zone 0x5E: VirtualProtect failed, NOT changed");
        return;
    }
    *b = 1;
    VirtualProtect(b, 1, old, &old);
    FlushInstructionCache(GetCurrentProcess(), b, 1);
    g_fix_zone5e = 1;
    elog("v10.6.8 cost zone 0x5E (RC + drop): choosable as a cost");
}

static void self_test_dzbt10_fixes(void)
{
    uint8_t sel[0x30];
    ZoneFlagFn flag = (ZoneFlagFn)RVA(FIX_FLAG_FN);
    elog("v10.6.8 fixes:");
    CHECK(g_fix_zone5e && RVA(FIX_FLAG_INDEX)[FIX_ZONE_RC_DROP - 0xC] == 1, "cost zone 0x5E patched");
    memset(sel, 0, sizeof sel);
    *(uint32_t *)sel = 0x5E0001;
    CHECK(flag(sel) == 0, "zone 0x5E -> not an 'all cards' cost (choose)");
    *(uint32_t *)sel = 0x5C0001;
    CHECK(flag(sel) == 1, "zone 0x5C still an 'all cards' cost");
    *(uint32_t *)sel = 0xE0001;
    CHECK(flag(sel) == 1, "zone 0xE (all rear-guards) still an 'all cards' cost");
    *(uint32_t *)sel = 0x140001;
    CHECK(flag(sel) == 0, "zone 0x14 (RC + soul) unchanged");
    *(uint32_t *)sel = 0x30001;
    CHECK(flag(sel) == 0, "zone 0x3 (RC) unchanged");
}
