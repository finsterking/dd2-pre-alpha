/* Extra always-loaded voice groups (v10.6.148), included by vgdd2_engine.c.
 *
 * Fan fighters' voice rows live in voice groups the game keeps loaded all the time. The game loads those at
 * 0x1400775c0: one call of the group loader 0x1403bdc40(&key) per group, key 0x2000000 | group (16 groups: 0-3,
 * 85, 88, 91, 94, 97, 100, 103, 105, 107, 110, 113, 115), then 0x1403bd8f0() whose result goes to [0x140bff1d4].
 * A group holds at most 1024 rows and a fighter needs 167, so those 16 run out after about 56 fan fighters. This
 * replaces that function with the same calls plus groups 116-127, which only our tables add (make_custom_fighter.py
 * appends a group when the always-loaded ones are full). The loader answers 0 for a group the table does not have,
 * so absent groups cost nothing. Loaded groups sit in a static array of 96 slots of 0x210008 bytes (0x140d198c8,
 * count [0x14d319bc8]); 28 always-loaded ones leave the rest for what scenes load. */

#define VG_FIRST 116
#define VG_LAST  127

typedef int32_t (*VgLoadFn)(uint64_t *key);
typedef int32_t (*VgFinishFn)(void);
static const uint8_t g_vg_retail[] = {0, 2, 1, 3, 0x55, 0x58, 0x5b, 0x5e, 0x61, 0x64, 0x67, 0x69, 0x6b, 0x6e, 0x71, 0x73};
static int g_vg_hooked, g_vg_extra;

static int32_t always_voice_hook(void)
{
    VgLoadFn load = (VgLoadFn)RVA(0x1403bdc40);
    int32_t done = 0;
    size_t i;
    int g, extra = 0;
    uint64_t key;
    for (i = 0; i < sizeof g_vg_retail; i++) {
        key = 0x2000000u | g_vg_retail[i];
        load(&key);
    }
    GUARDED("extra voice groups", {
        for (g = VG_FIRST; g <= VG_LAST; g++) {
            key = 0x2000000u | (uint32_t)g;
            if (load(&key)) extra++;
        }
    })
    done = ((VgFinishFn)RVA(0x1403bd8f0))();
    *(int32_t *)RVA(0x140bff1d4) = done;
    if (extra != g_vg_extra) {
        g_vg_extra = extra;
        elog("voice groups: %d extra always-loaded group(s) (%d-%d)", extra, VG_FIRST, VG_LAST);
    }
    return done;
}

static void install_voice_groups(void)
{
    /* start: mov [rsp+0x10],rbx ; push rbp ; mov rbp,rsp ; sub rsp,0x20 ; lea rcx,[rbp+0x10] (position independent) */
    static const uint8_t head[] = {0x48, 0x89, 0x5c, 0x24, 0x10, 0x55, 0x48, 0x8b, 0xec, 0x48, 0x83, 0xec, 0x20, 0x48, 0x8d, 0x4d, 0x10};
    /* end: call 0x1403bd8f0 ; mov rbx,[rsp+0x38] ; mov [0x140bff1d4],eax ; add rsp,0x20 ; pop rbp ; ret */
    static const uint8_t tail[] = {0xe8, 0x0e, 0x62, 0x34, 0x00, 0x48, 0x8b, 0x5c, 0x24, 0x38, 0x89, 0x05, 0xe7, 0x7a, 0xb8, 0x00,
                                   0x48, 0x83, 0xc4, 0x20, 0x5d, 0xc3};
    const uint8_t *calls = RVA(0x1400775c0);
    size_t i;
    if (memcmp(RVA(0x1400776dd), tail, sizeof tail) != 0) {
        elog("voice groups: unexpected bytes at 0x1400776dd, NOT installed");
        return;
    }
    for (i = 0; i < sizeof g_vg_retail; i++) {      /* each "mov qword [rbp+0x10], 0x20000NN" holds the group we repeat */
        const uint8_t *imm = calls + 0x15 + 0x11 * i;
        if (*(const uint32_t *)imm != (0x2000000u | g_vg_retail[i])) {
            elog("voice groups: group %u of the game's list is not %u, NOT installed", (unsigned)i, g_vg_retail[i]);
            return;
        }
    }
    g_vg_hooked = hook("always-loaded voice groups", RVA(0x1400775c0), head, sizeof head, (void *)always_voice_hook) != NULL;
}

static void selftest_voice_groups(void)
{
    CHECK(g_vg_hooked && RVA(0x1400775c0)[0] == 0xFF, "voice groups: the always-loaded list is ours (16 retail + 116-127)");
}
