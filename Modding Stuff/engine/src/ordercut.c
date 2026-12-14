/* ---- v10.6.138: "reduce the next [CB] cost you pay when you would play X" also for normal orders ------------------
 * #included from vgdd2_engine.c after dzbt10_fixes.c.
 *
 * Report (user 2026-11-16, replay 20261116-150236_CPU.vgr): Knight of Sustenance, Aiden DZ-BT12/013 (+ FFR13 / SR26)
 * "reduce the next {CB} cost you pay when you would play "Soul Rinsing Spring of Dragons" by 1" did nothing: Aiden was
 * called with a grade 3 Leuhan vanguard, EB3 paid, the Spring searched, then the Spring was played and its CB1 still
 * asked for a card.
 *
 * Aiden's step 2 is the game's own action 402 (status 226, replace filter 1 = card id), copied from SaLVaGe 7-IV
 * DZ-BT07/078 -> "Armor Supply Vehicle, Preciosa" DZ-BT01/108, which is a SET order. The game takes status 226 off a
 * CB cost (type 1) in two places, both only for a play-order ability (FightTableAbility vf28 == 4) AND only when
 * sub_140118df0(card, 3) = card_unit_kind_is(card, 2) && card +4 == 3, i.e. the played card is an order of sub-kind 3
 * = set order (record filter 5 = 3, collab_mk.c cmk_is_set_order):
 *   cost_req_amount 0x1402dd960 at 0x1402dda80 (the amount the cost asks for)
 *   cost_reduction_use 0x140322a90 at 0x140322cda (uses the status up once the cost is paid)
 * Soul Rinsing Spring of Dragons D-SS11/076 (12308) is a normal order (sub-kind 1), so the cut never applied.
 *
 * Patch, both sites: `mov edx, 3; mov rcx, r14; call 0x140118df0; test al, al` -> `mov edx, 2; ...; call
 * card_unit_kind_is 0x140117ee0` = "the played card is an order" (normal, blitz or set order). The status must still
 * name the played card (sub_140112a30 with the card), and only five rows use action 402 (SaLVaGe x2 -> 6199,
 * Aiden x3 -> 12308; scanned 2026-11-16), so Preciosa works as before and nothing else changes. The set-order-only
 * status 118 ("set orders cost nothing") gates at 0x1402ddb05 / 0x140322b47 are not touched. */

#define OC_IS_ORDER_SUB   0x140118df0   /* (card, sub): card_unit_kind_is(card, 2) && card +4 == sub */
#define OC_IS_KIND        0x140117ee0   /* card_unit_kind_is (card, kind): 1 unit, 2 order, ... */

static const uintptr_t g_oc_sites[2] = {0x1402dda80, 0x140322cda};
static int g_oc_patched;   /* sites patched (of 2) */

typedef uint8_t (*OcKindFn)(void *card, int kind);

static int oc_call_to(const uint8_t *p, uintptr_t target)   /* call rel32 at p -> target */
{
    return p[0] == 0xE8 && p + 5 + *(const int32_t *)(p + 1) == RVA(target);
}

/* 0 = the game's bytes, 1 = already patched, -1 = something else */
static int oc_site_state(const uint8_t *p)
{
    static const uint8_t mid[] = {0x00, 0x00, 0x00, 0x49, 0x8B, 0xCE};   /* ...imm32 rest; mov rcx, r14 */
    if (p[0] != 0xBA || memcmp(p + 2, mid, sizeof mid) != 0 || p[13] != 0x84 || p[14] != 0xC0) return -1;
    if (p[1] == 3 && oc_call_to(p + 8, OC_IS_ORDER_SUB)) return 0;
    if (p[1] == 2 && oc_call_to(p + 8, OC_IS_KIND)) return 1;
    return -1;
}

static void install_ordercut(void)
{
    int i, state[2];
    DWORD old;
    for (i = 0; i < 2; i++) {
        state[i] = oc_site_state(RVA(g_oc_sites[i]));
        if (state[i] < 0) {
            elog("v10.6.138 order cost cut: unexpected bytes at %p, NOT changed (action 402 stays set orders only)",
                 (void *)RVA(g_oc_sites[i]));
            return;
        }
    }
    for (i = 0; i < 2; i++) {
        uint8_t *p = RVA(g_oc_sites[i]);
        if (state[i] == 0) {
            if (!VirtualProtect(p, 13, PAGE_EXECUTE_READWRITE, &old)) {
                elog("v10.6.138 order cost cut: VirtualProtect failed at %p", (void *)p);
                continue;
            }
            p[1] = 2;
            *(int32_t *)(p + 9) = (int32_t)(RVA(OC_IS_KIND) - (p + 13));
            VirtualProtect(p, 13, old, &old);
            FlushInstructionCache(GetCurrentProcess(), p, 13);
        }
        if (oc_site_state(p) == 1) g_oc_patched++;
    }
    elog("v10.6.138 order cost cut: action 402 (status 226, 'reduce the next CB when you would play X') %s",
         g_oc_patched == 2 ? "on for every order (was set orders only)" : "PARTLY patched");
}

static void self_test_ordercut(void)
{
    uint8_t *card = (uint8_t *)calloc(1, 0x400);
    OcKindFn is_kind = (OcKindFn)RVA(OC_IS_KIND), is_sub = (OcKindFn)RVA(OC_IS_ORDER_SUB);
    elog("v10.6.138 order cost cut:");
    CHECK(g_oc_patched == 2 && oc_site_state(RVA(0x1402dda80)) == 1 && oc_site_state(RVA(0x140322cda)) == 1,
          "both status 226 gates (cost_req_amount, cost_reduction_use) ask card_unit_kind_is(card, 2)");
    if (!card) return;
    *(int32_t *)card = 2;          /* order */
    *(int32_t *)(card + 4) = 1;    /* normal order (Soul Rinsing Spring of Dragons) */
    CHECK(is_kind(card, 2) == 1, "normal order -> the cut applies now");
    CHECK(is_sub(card, 3) == 0, "normal order: the game's own set-order test still says no (status 118 gates unchanged)");
    *(int32_t *)(card + 4) = 3;    /* set order (Armor Supply Vehicle, Preciosa) */
    CHECK(is_kind(card, 2) == 1 && is_sub(card, 3) == 1, "set order -> the cut applies as before");
    *(int32_t *)card = 1;          /* unit */
    *(int32_t *)(card + 4) = 0;
    CHECK(is_kind(card, 2) == 0, "unit -> no cut");
    free(card);
}
