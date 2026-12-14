/* ---- v10.6.78: Foiling DD1 = Dear Days 1's foil look ---------------------------------------------------------------------
 * #included from vgdd2_engine.c after optrows.c (dd1_foil() = Options > FIGHT > Foiling is DD1).
 * User 2026-11-10: "Dear Days 2 foiling is a bit too bloated so I think of porting DD1 foiling over instead."
 *
 * Dear Days 2: a card is foil when its id has bit 31; kira_group 0x140276de0(&id) maps the master row's rarity (+0x40)
 * to a group 1-6 (Metallic / Prism / Lame / Diamond / Crystal / Aura). The glitter manager (*(0x140bfd268) + 0x30,
 * 0x148 bytes, init 0x140279790 once at start-up) renders one 512x512 target per group every frame (0x1402792a0 ->
 * 0x14027acd0: rainbow ramp kira_color_NN at a moving sweep offset +0xDC, angle 2.4, mixed by mask kira_mask_NN; groups
 * 5 / 6 an Effekseer sparkle instead) and cards composite their group's target: 3D CardModel binds it when the card
 * loads (0x140278b10(mgr, model, tex, 0, group - 1) -> card_front_kira) and sets blend_pow (0.2-1.2 by group, + an
 * additive 0.6 term) and degamma in vf28 0x140280e90; 2D draws go through 0x14027a890(mgr, ctx, state, kind, a5, a6,
 * group - 1) with blend_pow (0.4, 0.2, 0.6).
 * Dear Days 1: the same sweep, angle 2.8, ONE rainbow ramp (vg_kira_color), the mask = the card's nation emblem
 * (vg2_kira_mask_01-06, 11-15 for the dual nations 1+5, 1+2, 2+3, 3+4, 4+5; others 00 = none), blend_pow (0.4, 0.2), no
 * additive term, no degamma, no sparkle effect. Its shader maths is Dear Days 2's minus those extras, so the engine
 * draws it with Dear Days 2's own shaders:
 *   - dd1foil.py appends the 13 Dear Days 1 textures to shader/kira_tex.tpc (the game registers every page);
 *   - init detour: 12 more 512x512 glitter targets (the game's own call 0x1404682e0) and two copies of the manager
 *     (A = slots 0-5, B = slots 6-11) whose masks / ramp / targets are Dear Days 1's and whose effect slots are empty;
 *   - kira_group detour: with DD1 on, a foil card (group > 0, so the same cards stay foil) gets 0x41 + its nation slot;
 *     every caller only passes the value on (WindowCardCreate +0xD04 and 0x14019b40c end in the 2D draw too);
 *   - 3D setup / 2D begin detours: a group code 0x40 + s draws from copy A or B, target s % 6;
 *   - per-frame detour: after the game's targets, the two copies render with the game's sweep at angle 2.8 (mid hook
 *     0x14027ad63 while they render); 2D blend_pow (mid hook 0x14027a933) and 3D blend_pow / degamma (mid hooks
 *     0x140280f1e / 0x140280ee4, model +0x200 = loaded group code) become Dear Days 1's for those cards.
 * Pure picture: players, spectators and replays may each use either setting. A 3D card re-reads its code each frame
 * (SetCard 0x1402813c0, a different code reloads it), so a change shows on the next frames. Without the textures (no
 * dd1foil.py / package) the feature stays off and says so in the log. */

#define DFL_MGR_SIZE   0x148
#define DFL_SLOTS      12
#define DFL_CODE       0x41          /* kira_group value of DD1 slot 0; the draws get code - 1 = 0x40 + slot */

typedef int (*DfKiraFn)(const uint32_t *id);
typedef uint64_t (*Df3dFn)(void *mgr, void *model, void *tex, void *r9, int idx);
typedef uint64_t (*Df2dFn)(void *mgr, void *ctx, void *state, int kind, void *a5, void *a6, int idx);
typedef uint64_t (*DfMgrCtxFn)(void *mgr, void *ctx);
typedef uint64_t (*DfInitFn)(void *mgr);
typedef void *(*DfTexFn)(const char *name, int flag);
typedef void *(*DfRtFn)(const char *name, int w, int h, const uint32_t *fmt, const uint32_t *flags, int a6, int a7,
                        int a8, int a9);
typedef void *(*DfInfoFn)(void *card_data, uint32_t id);

static DfKiraFn df_kira_orig;
static Df3dFn df_3d_orig;
static Df2dFn df_2d_orig;
static DfMgrCtxFn df_frame_orig;
static DfInitFn df_init_orig;
static __declspec(align(16)) uint8_t g_df_shadow[2][DFL_MGR_SIZE];
static void *g_df_rt[DFL_SLOTS];
static int g_df_hooked, g_df_ready, g_df_used, g_df_render, g_df_2d, g_df_frames;

/* DD1's emblem slot: 0 none, 1-6 nations 1-6, 7-11 = masks 11-15 (1+5, 1+2, 2+3, 3+4, 4+5); nations 7+ (vintage
 * clans 11-15 too) have no emblem in Dear Days 1 -> 0 */
static int df_slot_of(uint32_t n1, uint32_t n2)
{
    uint32_t a = n1 < n2 ? n1 : n2, b = n1 < n2 ? n2 : n1;
    if (n2 == 0 || n1 == n2) return n1 >= 1 && n1 <= 6 ? (int)n1 : 0;
    if (a == 1 && b == 5) return 7;
    if (a == 1 && b == 2) return 8;
    if (a == 2 && b == 3) return 9;
    if (a == 3 && b == 4) return 10;
    if (a == 4 && b == 5) return 11;
    return 0;
}

static int df_slot_of_id(uint32_t id)
{
    void *cd = *(void **)RVA(0x140bfd220);
    uint8_t *info, *row;
    if (!cd) return 0;
    info = (uint8_t *)((DfInfoFn)RVA(0x140049fd0))(cd, id & 0x7FFFFFFF);
    row = info ? *(uint8_t **)(info + 0x10) : NULL;
    return row ? df_slot_of(*(uint32_t *)(row + 0x1C), *(uint32_t *)(row + 0x20)) : 0;
}

/* group index the draws get (code - 1) -> our slot, or -1 */
static int df_slot_of_index(int idx)
{
    return idx >= DFL_CODE - 1 && idx < DFL_CODE - 1 + DFL_SLOTS ? idx - (DFL_CODE - 1) : -1;
}

static int df_kira_hook(const uint32_t *id)
{
    int g = df_kira_orig(id);
    if (g > 0 && g_df_ready && dd1_foil()) {
        int s = 0;
        g_df_used = 1;
        GUARDED("dd1 foil: slot", s = df_slot_of_id(*id));
        return DFL_CODE + s;
    }
    return g;
}

static uint64_t df_3d_hook(void *mgr, void *model, void *tex, void *r9, int idx)
{
    int s = df_slot_of_index(idx);
    if (s >= 0 && g_df_ready) return df_3d_orig(g_df_shadow[s / 6], model, tex, r9, s % 6);
    return df_3d_orig(mgr, model, tex, r9, idx);
}

static uint64_t df_2d_hook(void *mgr, void *ctx, void *state, int kind, void *a5, void *a6, int idx)
{
    int s = df_slot_of_index(idx);
    uint64_t r;
    if (s < 0 || !g_df_ready) return df_2d_orig(mgr, ctx, state, kind, a5, a6, idx);
    g_df_2d = 1;
    r = df_2d_orig(g_df_shadow[s / 6], ctx, state, kind, a5, a6, s % 6);
    g_df_2d = 0;
    return r;
}

/* 0x14027a933: blend_pow of a 2D foil draw (0.4, 0.2, 0.6) -> Dear Days 1's (0.4, 0.2, 0) */
static void df_2d_pow_cb(Regs *r)
{
    if (!g_df_2d) return;
    *(uint32_t *)(r->rbp - 0x58) = 0x3ECCCCCD;
    *(uint32_t *)(r->rbp - 0x54) = 0x3E4CCCCD;
    *(uint32_t *)(r->rbp - 0x50) = 0;
    r->resume = (uint64_t)RVA(0x14027a948);
}

static int df_model_dd1(const Regs *r)
{
    return df_slot_of_index(*(int32_t *)(r->rsi + 0x200) - 1) >= 0;
}

/* 0x140280f1e (after 0x140279590 wrote the group's CardRare_blend_pow at rsp+0x30) */
static void df_3d_pow_cb(Regs *r)
{
    if (!df_model_dd1(r)) return;
    *(uint32_t *)(r->rsp + 0x30) = 0x3ECCCCCD;
    *(uint32_t *)(r->rsp + 0x34) = 0x3E4CCCCD;
    *(uint64_t *)(r->rsp + 0x38) = 0;
}

/* 0x140280ee4: CardRare_EnableDegamma value (1 at rsp+0x50) -> 0 */
static void df_3d_degamma_cb(Regs *r)
{
    if (df_model_dd1(r)) *(uint32_t *)(r->rsp + 0x50) = 0;
}

/* 0x14027ad63 in the glitter render: angle 2.4 (rsp+0x44) -> 2.8 while our copies render */
static void df_angle_cb(Regs *r)
{
    if (!g_df_render) return;
    *(uint32_t *)(r->rsp + 0x44) = 0x40333333;
    *(uint32_t *)(r->rsp + 0x58) = 0x3EB10000;
    r->resume = (uint64_t)RVA(0x14027ad73);
}

static uint64_t df_frame_hook(void *mgr, void *ctx)
{
    uint64_t ret = df_frame_orig(mgr, ctx);
    if (g_df_ready && (g_df_used || dd1_foil())) {
        int k;
        for (k = 0; k < 2; k++) {
            memcpy(g_df_shadow[k] + 0xDC, (uint8_t *)mgr + 0xDC, 8);      /* sweep offset + its timer */
            g_df_render = 1;
            GUARDED("dd1 foil: render", ((DfMgrCtxFn)RVA(0x14027acd0))(g_df_shadow[k], ctx));
            g_df_render = 0;
        }
        g_df_frames++;
    }
    return ret;
}

static void df_build(uint8_t *mgr)
{
    static const uint32_t fmt = 0x18438192, flags = 0x40;
    static const int mask_of_slot[DFL_SLOTS] = {0, 1, 2, 3, 4, 5, 6, 11, 12, 13, 14, 15};
    DfTexFn tex = (DfTexFn)RVA(0x1403dec70);
    void *masks[DFL_SLOTS], *ramp;
    char name[64];
    int i, k;
    ramp = tex("vg_kira_color", 1);
    for (i = 0; i < DFL_SLOTS; i++) {
        sprintf_s(name, sizeof name, "vg2_kira_mask_%02d", mask_of_slot[i]);
        masks[i] = tex(name, 0);
    }
    for (i = 0; i < DFL_SLOTS && masks[i]; i++) {}
    if (!ramp || i < DFL_SLOTS || !*(void **)(mgr + 0x30) || !*(void **)(mgr + 0x40)) {
        elog("v10.6.78 Foiling DD1: Dear Days 1's foil textures are not in shader/kira_tex.tpc (%s), Foiling DD1 off",
             !ramp ? "no vg_kira_color" : i < DFL_SLOTS ? "a mask is missing" : "no glitter material");
        return;
    }
    for (i = 0; i < DFL_SLOTS; i++) {
        sprintf_s(name, sizeof name, "CardGlitterRtDD1[%d]", i);
        g_df_rt[i] = ((DfRtFn)RVA(0x1404682e0))(name, 0x200, 0x200, &fmt, &flags, 1, 0, 0, 0);
        if (!g_df_rt[i]) {
            elog("v10.6.78 Foiling DD1: could not create glitter target %d, Foiling DD1 off", i);
            return;
        }
    }
    for (k = 0; k < 2; k++) {
        uint8_t *m = g_df_shadow[k];
        memcpy(m, mgr, DFL_MGR_SIZE);
        for (i = 0; i < 6; i++) {
            *(void **)(m + 0x48 + i * 8) = masks[k * 6 + i];
            *(void **)(m + 0x78 + i * 8) = ramp;
            *(void **)(m + 0xA8 + i * 8) = g_df_rt[k * 6 + i];
        }
        memset(m + 0xE8, 0, DFL_MGR_SIZE - 0xE8);       /* no sparkle effects: the plain glitter material */
    }
    g_df_ready = 1;
    elog("v10.6.78 Foiling DD1: ready (13 Dear Days 1 textures, 12 glitter targets), now %s", dd1_foil() ? "DD1" : "DD2");
}

static uint64_t df_init_hook(void *mgr)
{
    uint64_t r = df_init_orig(mgr);
    if (g_df_hooked && !g_df_ready) GUARDED("dd1 foil: init", df_build((uint8_t *)mgr));
    return r;
}

static void install_dd1_foil(void)
{
    static const uint8_t kira_b[14] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x83, 0xEC, 0x20, 0x8B, 0x19, 0x8B, 0xC3};
    static const uint8_t d3_b[15] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x20};
    static const uint8_t d2_b[17] = {0x48, 0x8B, 0xC4, 0x55, 0x41, 0x54, 0x41, 0x56, 0x41, 0x57, 0x48, 0x8B, 0xEC,
                                     0x48, 0x83, 0xEC, 0x78};
    static const uint8_t pow2_b[21] = {0xC7, 0x45, 0xA8, 0xCD, 0xCC, 0xCC, 0x3E, 0xC7, 0x45, 0xAC, 0xCD, 0xCC, 0x4C, 0x3E,
                                       0xC7, 0x45, 0xB0, 0x9A, 0x99, 0x19, 0x3F};
    static const uint8_t pow3_b[15] = {0x48, 0x8B, 0x07, 0x4C, 0x8D, 0x44, 0x24, 0x30, 0x48, 0x8B, 0x96, 0x28, 0x02, 0x00, 0x00};
    static const uint8_t degam_b[15] = {0x89, 0x6C, 0x24, 0x28, 0x48, 0x8B, 0xCF, 0xC7, 0x44, 0x24, 0x20, 0xFF, 0xFF, 0xFF, 0xFF};
    static const uint8_t angle_b[16] = {0xC7, 0x44, 0x24, 0x44, 0x9A, 0x99, 0x19, 0x40, 0xC7, 0x44, 0x24, 0x58,
                                        0x00, 0x00, 0xB1, 0x3E};
    static const uint8_t frame_b[16] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x83, 0xEC, 0x20, 0x48, 0x8B, 0xDA,
                                        0x48, 0x8B, 0xF9};
    static const uint8_t init_b[14] = {0x48, 0x89, 0x5C, 0x24, 0x18, 0x48, 0x89, 0x74, 0x24, 0x20, 0x55, 0x57, 0x41, 0x54};
    /* helpers the engine calls: card_data_info, texture lookup, render target create, glitter render */
    static const uint8_t degam_ctx[8] = {0xC7, 0x44, 0x24, 0x50, 0x01, 0x00, 0x00, 0x00};       /* 0x140280edc */
    static const uint8_t pow3_ctx[5] = {0xE8, 0x72, 0x86, 0xFF, 0xFF};                           /* 0x140280f19 */
    struct { uint8_t *site; const uint8_t *b; size_t n; } chk[] = {
        {RVA(0x140276de0), kira_b, sizeof kira_b}, {RVA(0x140278b10), d3_b, sizeof d3_b},
        {RVA(0x14027a890), d2_b, sizeof d2_b}, {RVA(0x14027a933), pow2_b, sizeof pow2_b},
        {RVA(0x140280f1e), pow3_b, sizeof pow3_b}, {RVA(0x140280ee4), degam_b, sizeof degam_b},
        {RVA(0x14027ad63), angle_b, sizeof angle_b}, {RVA(0x1402792a0), frame_b, sizeof frame_b},
        {RVA(0x140279790), init_b, sizeof init_b}, {RVA(0x140280edc), degam_ctx, sizeof degam_ctx},
        {RVA(0x140280f19), pow3_ctx, sizeof pow3_ctx},
    };
    size_t i;
    for (i = 0; i < sizeof chk / sizeof chk[0]; i++)
        if (memcmp(chk[i].site, chk[i].b, chk[i].n) != 0) {
            elog("v10.6.78 Foiling DD1: unexpected bytes at %p, NOT installed", (void *)chk[i].site);
            return;
        }
    /* the mid hooks only act for our codes / while our copies render, so they go in first */
    if (!mid_hook("dd1 foil: 2D blend_pow", RVA(0x14027a933), pow2_b, sizeof pow2_b, df_2d_pow_cb) ||
        !mid_hook("dd1 foil: 3D blend_pow", RVA(0x140280f1e), pow3_b, sizeof pow3_b, df_3d_pow_cb) ||
        !mid_hook("dd1 foil: 3D degamma", RVA(0x140280ee4), degam_b, sizeof degam_b, df_3d_degamma_cb) ||
        !mid_hook("dd1 foil: angle", RVA(0x14027ad63), angle_b, sizeof angle_b, df_angle_cb))
        return;
    df_3d_orig = (Df3dFn)hook("dd1 foil: 3D card", RVA(0x140278b10), d3_b, sizeof d3_b, (void *)df_3d_hook);
    df_2d_orig = (Df2dFn)hook("dd1 foil: 2D card", RVA(0x14027a890), d2_b, sizeof d2_b, (void *)df_2d_hook);
    df_frame_orig = (DfMgrCtxFn)hook("dd1 foil: per frame", RVA(0x1402792a0), frame_b, sizeof frame_b, (void *)df_frame_hook);
    df_init_orig = (DfInitFn)hook("dd1 foil: init", RVA(0x140279790), init_b, sizeof init_b, (void *)df_init_hook);
    if (!df_3d_orig || !df_2d_orig || !df_frame_orig || !df_init_orig) {
        elog("v10.6.78 Foiling DD1: a hook failed, Foiling DD1 stays off");
        return;
    }
    /* kira_group last: only it hands out our codes, and only once the init made the copies (g_df_ready) */
    df_kira_orig = (DfKiraFn)hook("dd1 foil: kira group", RVA(0x140276de0), kira_b, sizeof kira_b, (void *)df_kira_hook);
    g_df_hooked = df_kira_orig != NULL;
    elog("v10.6.78 Foiling DD1: %s (textures and targets are made at the glitter init)", g_df_hooked ? "hooked" : "NOT installed");
}

static void self_test_dd1_foil(void)
{
    Regs r;
    uint8_t stack[0x100], model[0x210];
    int i, ok;
    elog("v10.6.78 Foiling DD1:");
    CHECK(g_df_hooked && df_3d_orig && df_2d_orig && df_frame_orig && df_init_orig, "nine hooks installed");
    CHECK(!g_df_ready, "nothing ready before the game's glitter init (no codes handed out)");
    CHECK(df_slot_of(1, 0) == 1 && df_slot_of(6, 0) == 6 && df_slot_of(0, 0) == 0 && df_slot_of(7, 0) == 0 &&
          df_slot_of(11, 0) == 0 && df_slot_of(15, 0) == 0, "nation emblems 1-6, none for 0 / 7+ / vintage 11-15");
    CHECK(df_slot_of(1, 5) == 7 && df_slot_of(5, 1) == 7 && df_slot_of(2, 1) == 8 && df_slot_of(3, 2) == 9 &&
          df_slot_of(4, 3) == 10 && df_slot_of(5, 4) == 11 && df_slot_of(1, 3) == 0 && df_slot_of(2, 2) == 2,
          "dual nations -> masks 11-15 in either order, other pairs none");
    ok = 1;
    for (i = 0; i < DFL_SLOTS; i++) ok &= df_slot_of_index(DFL_CODE + i - 1) == i;
    CHECK(ok && df_slot_of_index(0) == -1 && df_slot_of_index(5) == -1 && df_slot_of_index(-1) == -1 &&
          df_slot_of_index(DFL_CODE - 1 + DFL_SLOTS) == -1, "draw index 0x40-0x4B = our slots, the game's 0-5 / -1 not");
    /* mid hooks with fake frames */
    memset(&r, 0, sizeof r); memset(stack, 0, sizeof stack);
    r.rbp = (uint64_t)(stack + 0x80);
    *(uint32_t *)(stack + 0x80 - 0x50) = 0x3F19999A;
    df_2d_pow_cb(&r);
    CHECK(r.resume == 0 && *(uint32_t *)(stack + 0x80 - 0x50) == 0x3F19999A, "2D blend_pow: the game's own draws untouched");
    g_df_2d = 1;
    df_2d_pow_cb(&r);
    g_df_2d = 0;
    CHECK(r.resume == (uint64_t)RVA(0x14027a948) && *(uint32_t *)(stack + 0x80 - 0x58) == 0x3ECCCCCD &&
          *(uint32_t *)(stack + 0x80 - 0x54) == 0x3E4CCCCD && *(uint32_t *)(stack + 0x80 - 0x50) == 0,
          "2D blend_pow of a DD1 draw: (0.4, 0.2, 0), stolen stores skipped");
    memset(&r, 0, sizeof r); memset(stack, 0, sizeof stack); memset(model, 0, sizeof model);
    r.rsp = (uint64_t)stack; r.rsi = (uint64_t)model;
    *(int32_t *)(model + 0x200) = 6;                    /* a DD2 Aura card */
    *(uint32_t *)(stack + 0x30) = 0x3F99999A; *(uint32_t *)(stack + 0x50) = 1;
    df_3d_pow_cb(&r); df_3d_degamma_cb(&r);
    CHECK(*(uint32_t *)(stack + 0x30) == 0x3F99999A && *(uint32_t *)(stack + 0x50) == 1, "3D: a Dear Days 2 card untouched");
    *(int32_t *)(model + 0x200) = DFL_CODE + 3;
    *(uint64_t *)(stack + 0x38) = 0x3F19999A;
    df_3d_pow_cb(&r); df_3d_degamma_cb(&r);
    CHECK(*(uint32_t *)(stack + 0x30) == 0x3ECCCCCD && *(uint32_t *)(stack + 0x34) == 0x3E4CCCCD &&
          *(uint64_t *)(stack + 0x38) == 0 && *(uint32_t *)(stack + 0x50) == 0, "3D DD1 card: blend_pow (0.4, 0.2, 0, 0), degamma 0");
    memset(&r, 0, sizeof r); memset(stack, 0, sizeof stack);
    r.rsp = (uint64_t)stack;
    df_angle_cb(&r);
    CHECK(r.resume == 0, "angle: the game's own render untouched");
    g_df_render = 1;
    df_angle_cb(&r);
    g_df_render = 0;
    CHECK(r.resume == (uint64_t)RVA(0x14027ad73) && *(uint32_t *)(stack + 0x44) == 0x40333333 &&
          *(uint32_t *)(stack + 0x58) == 0x3EB10000, "angle while our copies render: 2.8 (+ the pivot store)");
}
