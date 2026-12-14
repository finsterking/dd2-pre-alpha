/* ---- v10.6.26: skip the start-up logos -------------------------------------------------------------------------------
 * #included from vgdd2_engine.c after dzbt10_fixes.c.
 *
 * The logos at start-up (Bushiroad Games, FuRyu, ..., the warning and the autosave notice) are one task, LogoMgr
 * (vtable 0x1408320c8, created by the scene enter 0x140359ec0). Its update, vf28 0x140359ef0, is a state machine at
 * +0x110 (next state +0x114, change flag +0x11c):
 *   0  load ui/logo/Logo.gtx + table/logo/logo.mbb
 *   1  wait for the loads, set up the layout, fade in instantly (0x140288750), -> 2
 *   2  5 pages (+0x12c): each shown 60-120 frames (button 0x1000 skips after 60); after the 5th an instant
 *      fade-out (0x1402888b0(0, 1)), -> 3
 *   3  fade_out_done 0x140288870 -> node_kill(+0xe8)
 * When the task dies, its vf17 0x140359e80 picks the next scene the game's own way (first-time settings when none
 * are saved, otherwise the title). Loading save data etc. happens in the Boot scene before this, so the logos are
 * display only.
 *
 * Patch: state 1's ending (24 bytes at 0x14035a179, after "mov [rdi+0x128], ebp") goes straight to state 2's
 * ending: instead of
 *     call 0x140288740 ; mov ecx, eax ; xor edx, edx ; call 0x140288750   (fade in)
 *     mov dword [rdi+0x114], 2
 * it does
 *     xor ecx, ecx ; mov edx, 1 ; call 0x1402888b0                           (instant fade-out, as after page 5)
 *     mov dword [rdi+0x114], 3 ; nop2
 * The jmp to 0x14035a00e (change flag) that follows is unchanged. The screen stays black from Boot to the title. */

#define INTRO_SITE        0x14035a179
#define INTRO_FADE_OUT    0x1402888b0
#define INTRO_FADE_IN     0x140288750
#define INTRO_FADE_COLOR  0x140288740

static int g_intro_skip;   /* 1 = patched */

static const uint8_t g_intro_orig[24] = {
    0xE8, 0xC2, 0xE5, 0xF2, 0xFF,                               /* call 0x140288740 (fade colour)  */
    0x8B, 0xC8,                                                 /* mov ecx, eax                    */
    0x33, 0xD2,                                                 /* xor edx, edx                    */
    0xE8, 0xC9, 0xE5, 0xF2, 0xFF,                               /* call 0x140288750 (fade in)      */
    0xC7, 0x87, 0x14, 0x01, 0x00, 0x00, 0x02, 0x00, 0x00, 0x00, /* mov dword [rdi+0x114], 2        */
};

static void intro_new_bytes(uint8_t out[24])
{
    int32_t rel = (int32_t)((int64_t)INTRO_FADE_OUT - (int64_t)(INTRO_SITE + 12));
    static const uint8_t head[7] = {0x33, 0xC9,                          /* xor ecx, ecx */
                                    0xBA, 0x01, 0x00, 0x00, 0x00};       /* mov edx, 1   */
    static const uint8_t tail[12] = {0xC7, 0x87, 0x14, 0x01, 0x00, 0x00, 0x03, 0x00, 0x00, 0x00, /* state 3 */
                                     0x66, 0x90};                                                /* nop     */
    memcpy(out, head, 7);
    out[7] = 0xE8;                                                       /* call 0x1402888b0 (fade out) */
    memcpy(out + 8, &rel, 4);
    memcpy(out + 12, tail, 12);
}

/* The rest of the state machine the patch relies on. */
static int intro_layout_ok(void)
{
    static const uint8_t before[6] = {0x89, 0xAF, 0x28, 0x01, 0x00, 0x00};        /* 0x14035a173 mov [rdi+0x128], ebp */
    static const uint8_t after[5] = {0xE9, 0x78, 0xFE, 0xFF, 0xFF};                /* 0x14035a191 jmp 0x14035a00e      */
    static const uint8_t page5[17] = {0x33, 0xC9,                                  /* 0x140359ffd xor ecx, ecx         */
                                      0xE8, 0xAC, 0xE8, 0xF2, 0xFF,                /* call 0x1402888b0                 */
                                      0xC7, 0x87, 0x14, 0x01, 0x00, 0x00, 0x03, 0x00, 0x00, 0x00};
    static const uint8_t state3[5] = {0xE8, 0xFE, 0xE8, 0xF2, 0xFF};               /* 0x140359f6d call fade_out_done   */
    return memcmp(RVA(0x14035a173), before, sizeof before) == 0 &&
           memcmp(RVA(0x14035a191), after, sizeof after) == 0 &&
           memcmp(RVA(0x140359ffd), page5, sizeof page5) == 0 &&
           memcmp(RVA(0x140359f6d), state3, sizeof state3) == 0;
}

static void install_intro_skip(void)
{
    uint8_t want[24];
    uint8_t *p = RVA(INTRO_SITE);
    DWORD old;
    intro_new_bytes(want);
    if (memcmp(p, want, sizeof want) == 0 && intro_layout_ok()) {
        g_intro_skip = 1;
        elog("v10.6.26 start-up logos: already skipped");
        return;
    }
    if (memcmp(p, g_intro_orig, sizeof g_intro_orig) != 0 || !intro_layout_ok()) {
        elog("v10.6.26 start-up logos: unexpected bytes in LogoMgr 0x140359ef0, NOT changed (logos play)");
        return;
    }
    if (!VirtualProtect(p, sizeof want, PAGE_EXECUTE_READWRITE, &old)) {
        elog("v10.6.26 start-up logos: VirtualProtect failed, NOT changed");
        return;
    }
    memcpy(p, want, sizeof want);
    VirtualProtect(p, sizeof want, old, &old);
    FlushInstructionCache(GetCurrentProcess(), p, sizeof want);
    g_intro_skip = 1;
    elog("v10.6.26 start-up logos: skipped (LogoMgr loads, then fades out and ends)");
}

static void self_test_intro_skip(void)
{
    const uint8_t *p = RVA(INTRO_SITE);
    int32_t rel;
    elog("v10.6.26 start-up logos:");
    CHECK(g_intro_skip, "LogoMgr state 1 patched");
    CHECK(intro_layout_ok(), "LogoMgr layout around the patch unchanged");
    CHECK(p[0] == 0x33 && p[1] == 0xC9 && p[2] == 0xBA && *(const uint32_t *)(p + 3) == 1,
          "fade-out arguments (colour 0, 1 frame) like after page 5");
    memcpy(&rel, p + 8, 4);
    CHECK(p[7] == 0xE8 && (uint8_t *)(p + 12) + rel == RVA(INTRO_FADE_OUT), "call reaches the fade-out 0x1402888b0");
    CHECK(*(const uint16_t *)(p + 12) == 0x87C7 && *(const uint32_t *)(p + 14) == 0x114 &&
          *(const uint32_t *)(p + 18) == 3, "next state = 3 (wait for the fade, end the task)");
    CHECK(p[22] == 0x66 && p[23] == 0x90 && p[24] == 0xE9, "nop, then the game's own jmp to the change flag");
    /* the replaced calls still exist where they were (nothing else moved) */
    CHECK(RVA(INTRO_FADE_IN)[0] == 0x48 && RVA(INTRO_FADE_COLOR)[0] == 0x8B, "fade in / fade colour functions in place");
}
