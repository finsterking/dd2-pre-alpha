/* ---- v10.6.45: Refresh Rate option 30 / 60 / 90 / 120 ------------------------------------------------------------------
 * #included from vgdd2_engine.c after introskip.c (needs replay.c's rp_online_ticks for its self test).
 *
 * The Options screen's Refresh Rate (item 15, table/option/option.tbb type 8) keeps the frame rate itself in the
 * settings byte g_options+0xF (0x140cfb760; saved in SV_000 at body+0x6861F): 30, or 60 (0 in a new save = 60).
 * The screen works with a choice index:
 *   choice count   input handler 0x140238220, switch on the item: item 15 -> "mov dl, 2" at 0x1402382c8
 *   index of value 0x140238590(item) case 15: byte == 30 ? 0 : 1
 *   value of index 0x140239230(item, index) case 15: byte = table 0x1407c30a8[index] (u32 {30, 60})
 *   shown text     0x140238780(index) = the same table, printed with "%d" by the item drawer 0x140234160 (type 8)
 * The table is followed by other data, so the engine takes the three functions over for item 15 instead of growing
 * it: count 4 (one checked byte), choices {30, 60, 90, 120}. Every change runs settings_apply 0x140083a00 at once;
 * draw_fps_cb (vgdd2_engine.c) then draws at 90 / 120 and asks for the same game logic rate (g_logic_want), which
 * rp_online_ticks (replay.c) applies on the next frame, so 90 = 1.5x and 120 = 2x as fast, like scene_setting did.
 * Online the logic stays at 60 (v10.6.22), except online fights: up to 90 (v10.6.48, onlinefps.c). 30 and 60 keep the old meaning (30 draws at 30; 60 = scene_setting's
 * rates, 60 / 60 unless modtool set-fps changed them). The game without the engine reads 90 / 120 as 60.
 * Other items go to the game's own functions (trampolines). */

#define FO_ITEM        15
#define FO_COUNT_SITE  0x1402382c8          /* mov dl, 2 ; jmp +2 (choice count of item 15) */
#define FO_COUNT2_SITE 0x14023851f          /* v10.6.55: mov dl, 2 ; movzx eax, dl (choice count 0x1402384c0, item 15:
                                               the row's arrows, 0x140236610; it hid the right arrow from 60 up) */
#define FO_GET_SITE    0x140238590          /* uint8 option_index(int item) */
#define FO_SET_SITE    0x140239230          /* option_set(int item, int index) */
#define FO_VALUE_SITE  0x140238780          /* int refresh_value(int index), 14 bytes, no .pdata */
#define FO_OPTIONS     0x140cfb760          /* g_options (options_get 0x1402d11d0 = lea rax, [rip+0xa2a589]) */

static const int g_fo_rates[] = {30, 60, 90, 120};
#define FO_CHOICES ((int)(sizeof g_fo_rates / sizeof g_fo_rates[0]))

typedef uint8_t (*FoGetFn)(int item);
typedef uint64_t (*FoSetFn)(int item, int index);
static FoGetFn fo_get_orig;
static FoSetFn fo_set_orig;
static int g_fo_count_patched, g_fo_count2_patched, g_fo_value_hooked;

static int fo_index_of(uint8_t rate)
{
    int i;
    for (i = 0; i < FO_CHOICES; i++)
        if (g_fo_rates[i] == rate) return i;
    return 1;                                  /* 0 (new save) or anything else: 60, as the game shows it */
}

static int32_t fo_value_of(int index)
{
    return g_fo_rates[index < 0 ? 0 : index >= FO_CHOICES ? FO_CHOICES - 1 : index];
}

static uint8_t *fo_options(void) { return RVA(FO_OPTIONS); }

static uint8_t fo_get_hook(int item)
{
    if (item == FO_ITEM) {
        uint8_t r = 1;
        GUARDED("refresh option get", r = (uint8_t)fo_index_of(fo_options()[0xF]));
        return r;
    }
    if (or_is_item(item)) return or_get(item);      /* v10.6.78 Foiling / Fight Music (optrows.c) */
    return fo_get_orig(item);
}

static uint64_t fo_set_hook(int item, int index)
{
    if (item == FO_ITEM) {
        GUARDED("refresh option set", fo_options()[0xF] = (uint8_t)fo_value_of(index));
        return 0;
    }
    if (or_is_item(item)) {                         /* v10.6.78 Foiling / Fight Music (optrows.c) */
        or_set(item, index);
        return 0;
    }
    return fo_set_orig(item, index);
}

static int32_t fo_value_hook(int index)
{
    return fo_value_of(index);
}

static void install_fps_option(void)
{
    static const uint8_t count_bytes[4] = {0xB2, 0x02, 0xEB, 0x02};                     /* mov dl, 2 ; jmp +2 */
    static const uint8_t get_bytes[15] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x83, 0xEC, 0x20,
                                          0x48, 0x63, 0xF9, 0x32, 0xDB};
    static const uint8_t set_bytes[15] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10,
                                          0x57, 0x48, 0x83, 0xEC, 0x20};
    static const uint8_t value_bytes[14] = {0x48, 0x63, 0xC1, 0x48, 0x8D, 0x0D, 0x1E, 0xA9, 0x58, 0x00,
                                            0x8B, 0x04, 0x81, 0xC3};
    static const uint8_t options_get[8] = {0x48, 0x8D, 0x05, 0x89, 0xA5, 0xA2, 0x00, 0xC3};
    static const uint8_t case15_get[8] = {0xE8, 0x03, 0xB0, 0xE4, 0xFF, 0x3C, 0x1E, 0x0F};   /* 0x1402386d8 */
    static const uint8_t case15_set[8] = {0x0F, 0xB6, 0x94, 0x98, 0xA8, 0x30, 0x7C, 0x00};  /* 0x140239494 */
    uint8_t *count = RVA(FO_COUNT_SITE);
    DWORD old;
    if (memcmp(RVA(0x1402d11d0), options_get, sizeof options_get) != 0 ||
        memcmp(RVA(0x1402386d8), case15_get, sizeof case15_get) != 0 ||
        memcmp(RVA(0x140239494), case15_set, sizeof case15_set) != 0 ||
        memcmp(count, count_bytes, sizeof count_bytes) != 0) {
        elog("v10.6.45 Refresh Rate 90 / 120: unexpected bytes in the options screen, NOT installed (30 / 60 only)");
        return;
    }
    fo_get_orig = (FoGetFn)hook("refresh option index", RVA(FO_GET_SITE), get_bytes, sizeof get_bytes, (void *)fo_get_hook);
    fo_set_orig = (FoSetFn)hook("refresh option set", RVA(FO_SET_SITE), set_bytes, sizeof set_bytes, (void *)fo_set_hook);
    if (!fo_get_orig || !fo_set_orig) return;
    g_fo_value_hooked = hook("refresh option value", RVA(FO_VALUE_SITE), value_bytes, sizeof value_bytes,
                             (void *)fo_value_hook) != NULL;
    if (VirtualProtect(count, 2, PAGE_EXECUTE_READWRITE, &old)) {
        count[1] = (uint8_t)FO_CHOICES;
        VirtualProtect(count, 2, old, &old);
        FlushInstructionCache(GetCurrentProcess(), count, 2);
        g_fo_count_patched = 1;
    }
    {   /* v10.6.55: the screen's second count of item 15 (row arrows) */
        static const uint8_t count2_bytes[5] = {0xB2, 0x02, 0x0F, 0xB6, 0xC2};      /* mov dl, 2 ; movzx eax, dl */
        uint8_t *count2 = RVA(FO_COUNT2_SITE);
        if (memcmp(count2, count2_bytes, sizeof count2_bytes) == 0 && VirtualProtect(count2, 2, PAGE_EXECUTE_READWRITE, &old)) {
            count2[1] = (uint8_t)FO_CHOICES;
            VirtualProtect(count2, 2, old, &old);
            FlushInstructionCache(GetCurrentProcess(), count2, 2);
            g_fo_count2_patched = 1;
        }
    }
    elog("v10.6.45 Refresh Rate option: 30 / 60 / 90 / 120 (%s)%s",
         g_fo_count_patched && g_fo_value_hooked ? "ok" : "PARTLY",
         g_fo_count2_patched ? "" : " - v10.6.55 arrow count NOT patched (unexpected bytes): no right arrow from 60 up");
}

static void self_test_fps_option(void)
{
    uint8_t *opt = fo_options(), saved = opt[0xF];
    elog("v10.6.45 Refresh Rate option:");
    CHECK(fo_get_orig && fo_set_orig && g_fo_value_hooked && g_fo_count_patched, "hooks installed, count patched");
    CHECK(RVA(FO_COUNT_SITE)[0] == 0xB2 && RVA(FO_COUNT_SITE)[1] == 4 && RVA(FO_COUNT_SITE)[2] == 0xEB,
          "item 15 has 4 choices (mov dl, 4)");
    CHECK(g_fo_count2_patched && RVA(FO_COUNT2_SITE)[0] == 0xB2 && RVA(FO_COUNT2_SITE)[1] == 4 &&
          ((uint8_t (*)(int))RVA(0x1402384c0))(FO_ITEM) == 4 && ((uint8_t (*)(int))RVA(0x1402384c0))(17) == 4 &&
          ((uint8_t (*)(int))RVA(0x1402384c0))(3) == 3, "v10.6.55: the arrows' count of item 15 is 4 too (items 3 / 17 unchanged)");
    CHECK(fo_index_of(30) == 0 && fo_index_of(60) == 1 && fo_index_of(90) == 2 && fo_index_of(120) == 3 &&
          fo_index_of(0) == 1 && fo_index_of(144) == 1, "value -> choice: 30 60 90 120, new save / other = 60");
    CHECK(fo_value_of(0) == 30 && fo_value_of(3) == 120 && fo_value_of(7) == 120 && fo_value_of(-1) == 30,
          "choice -> value, clamped");
    /* through the game's own entry points (hooked) */
    ((FoSetFn)RVA(FO_SET_SITE))(FO_ITEM, 2);
    CHECK(opt[0xF] == 90 && ((FoGetFn)RVA(FO_GET_SITE))(FO_ITEM) == 2, "set choice 2 -> byte 90 -> choice 2");
    ((FoSetFn)RVA(FO_SET_SITE))(FO_ITEM, 3);
    CHECK(opt[0xF] == 120 && ((FoGetFn)RVA(FO_GET_SITE))(FO_ITEM) == 3, "set choice 3 -> byte 120 -> choice 3");
    ((FoSetFn)RVA(FO_SET_SITE))(FO_ITEM, 0);
    CHECK(opt[0xF] == 30 && ((FoGetFn)RVA(FO_GET_SITE))(FO_ITEM) == 0, "set choice 0 -> byte 30");
    CHECK(((int32_t (*)(int))RVA(FO_VALUE_SITE))(2) == 90 && ((int32_t (*)(int))RVA(FO_VALUE_SITE))(1) == 60,
          "shown text: choice 2 prints 90, choice 1 prints 60");
    {   /* another item still goes to the game: item 4 = byte +4 (getter 0x140083650) */
        uint8_t b4 = opt[4];
        opt[4] = 7;
        CHECK(((FoGetFn)RVA(FO_GET_SITE))(4) == 7, "item 4 index through the trampoline");
        ((FoSetFn)RVA(FO_SET_SITE))(4, 1);
        CHECK(opt[4] == 1, "item 4 set through the trampoline");
        ((FoSetFn)RVA(FO_SET_SITE))(4, 3);
        CHECK(opt[4] == 2, "... the game's own setter still caps it (0x140083880: max 2)");
        opt[4] = b4;
    }
    opt[0xF] = saved;
    /* settings_apply: draw rate and logic rate follow the option */
    CHECK(draw_fps_choice(90, 60.0f) == 90 && draw_fps_choice(120, 60.0f) == 120 && draw_fps_choice(90, 120.0f) == 90 &&
          draw_fps_choice(60, 60.0f) == 60 && draw_fps_choice(30, 60.0f) == 30, "draw rate: 90 / 120 as chosen");
    {
        uint8_t settings[0x10] = {0}, app[0x200];
        uint8_t **pcl = (uint8_t **)RVA(0x140bfd240), *cl0 = *pcl, fake_cl[16];
        float *fps = (float *)(app + 0x16C), cfg0 = g_logic_cfg, want0 = g_logic_want, held0 = rp_fps_saved;
        float drawcfg0 = g_cfg_draw_fps;
        Regs regs;
        memset(&regs, 0, sizeof regs);
        memset(app, 0, sizeof app);
        regs.r14 = (uint64_t)settings;
        g_cfg_draw_fps = 60.0f; g_logic_cfg = 0.0f; g_logic_want = 0.0f; rp_fps_saved = 0.0f;
        *pcl = NULL; g_test_game = NULL;
        *fps = 60.0f;                                   /* scene_setting's rate */
        settings[0xF] = 90;
        draw_fps_cb(&regs);
        CHECK(regs.rax == 90 && g_logic_want == 90.0f, "option 90: draws at 90, asks for logic 90");
        rp_online_ticks(app);
        CHECK(*fps == 90.0f && g_logic_want == 0.0f && g_logic_cfg == 60.0f, "offline: logic 90 on the next frame");
        *pcl = fake_cl;
        rp_online_ticks(app);
        CHECK(*fps == 60.0f && rp_fps_saved == 90.0f, "online: held at 60");
        settings[0xF] = 120;
        draw_fps_cb(&regs);
        rp_online_ticks(app);
        CHECK(*fps == 60.0f && rp_fps_saved == 120.0f, "option 120 while online: still 60, 120 afterwards");
        *pcl = NULL;
        rp_online_ticks(app);
        CHECK(*fps == 120.0f && rp_fps_saved == 0.0f, "offline again: 120");
        settings[0xF] = 60;
        draw_fps_cb(&regs);
        rp_online_ticks(app);
        CHECK(regs.rax == 60 && *fps == 60.0f, "option 60: back to scene_setting's 60 / 60");
        settings[0xF] = 30;
        draw_fps_cb(&regs);
        rp_online_ticks(app);
        CHECK(regs.rax == 30 && *fps == 60.0f, "option 30: draws at 30, logic 60");
        *pcl = fake_cl;
        settings[0xF] = 90;
        draw_fps_cb(&regs);
        rp_online_ticks(app);
        CHECK(*fps == 60.0f && rp_fps_saved == 90.0f, "option 90 chosen while online: held at 60");
        *pcl = NULL;
        rp_online_ticks(app);
        CHECK(*fps == 90.0f && rp_fps_saved == 0.0f, "... 90 once offline");
        *pcl = cl0; g_logic_cfg = cfg0; g_logic_want = want0; rp_fps_saved = held0; g_cfg_draw_fps = drawcfg0;
    }
}
