"""2026-11-22 (user: "when i stride well in legion the game just freezes"): engine log = 2154 alternating lines
"D-Legion mate .. is a heart: no call prompt" / "D-Legion mate .. kept". The exe's attached-card rule check (sub_1400d5290, a card
with the attached flag whose link is not a same-owner vanguard goes to an unattach list) sees the heart mate: its leader is a heart
now, not a vanguard. unattach_hook keeps the mate (no unlink, no move), so the check finds it again every frame: endless loop.
Fix: mid hook at 0x1400d54da (the "add to the unattach list" path, rbx = the card record, +0xD0 = live card): a Legion mate that is
a heart of the G unit (flag 0x8000) is skipped (resume 0x1400d54f5 = next link). Applied to any gunits.c given."""
import sys
from pathlib import Path

CB = '''/* 2026-11-22 (user: Stride onto a Legion froze the game; tools/addon/patch_legion_stride_loop_20261122.py): the exe's attached-card
 * rule check sub_1400d5290 lists every card with the attached flag whose link is not a same-owner vanguard for unattaching. A Legion
 * mate that is a heart of the G unit is linked to its leader, a heart now, so it was listed every frame and unattach_hook kept it:
 * an endless loop. At 0x1400d54da (rbx = the card record, +0xD0 = live card) such a mate goes to the next link (0x1400d54f5). */
static int gu_lg_check_logs;
static int gu_lg_check_skip(uint8_t *card)
{
    return card && (FC_FLAGS(card) & GU_HEART_FLAG) && dl_is_mate(card);
}
static void gu_lg_check_cb(Regs *r)
{
    GUARDED("Stride onto Legion rule check", {
        uint8_t *card = r->rbx ? *(uint8_t **)(r->rbx + 0xD0) : NULL;
        if (gu_lg_check_skip(card)) {
            r->resume = (uint64_t)RVA(0x1400d54f5);
            if (gu_lg_check_logs++ < 3) elog("Stride onto Legion: heart mate %u stays (attached-card rule check skipped)", FC_ID(card));
        }
    })
}

static void install_gunits(void)
'''
HOOK_ANCHOR = "    gunit_step_game = (GUnitStepFn)hook("
HOOK = '''    {   /* 2026-11-22: a Legion heart mate is not unattached by the rule check (gu_lg_check_cb) */
        static const uint8_t lc_bytes[] = {0x48, 0x8B, 0x93, 0xD0, 0x00, 0x00, 0x00, 0x8B, 0x45, 0xAB, 0xFF, 0xC0, 0x89, 0x45, 0xAB};
        mid_hook("Stride onto Legion: heart mate rule check", RVA(0x1400d54da), lc_bytes, sizeof lc_bytes, gu_lg_check_cb);
    }
'''
TEST_ANCHOR = "static void self_test_gunits(void)\n{\n"
TEST = TEST_ANCHOR + '''    {   /* 2026-11-22 Legion stride loop: only a heart flag on a non-mate is not skipped */
        static uint8_t c[0x200];
        memset(c, 0, sizeof c);
        FC_FLAGS(c) = GU_HEART_FLAG;
        CHECK(!gu_lg_check_skip(c) && !gu_lg_check_skip(NULL), "Legion stride loop: a heart that is no D-Legion mate is still checked");
    }
'''
for p in map(Path, sys.argv[1:]):
    c = p.read_text(encoding="utf-8")
    if "gu_lg_check_cb" in c:
        print(p, "already"); continue
    for old in ("static void install_gunits(void)\n", HOOK_ANCHOR, TEST_ANCHOR):
        if c.count(old) != 1: raise SystemExit(f"{p}: anchor {old[:40]!r} found {c.count(old)}x")
    c = c.replace("static void install_gunits(void)\n", CB).replace(HOOK_ANCHOR, HOOK + HOOK_ANCHOR).replace(TEST_ANCHOR, TEST)
    p.write_text(c, encoding="utf-8", newline="\n"); print(p, "patched")
