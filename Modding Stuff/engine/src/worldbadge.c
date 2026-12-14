/* Stray Garden World badge (v10.6.24), included by vgdd2_engine.c.
 *
 * The field shows each player's World next to their side. The World badge pass 0x140350730 (field object in rdi,
 * draw context r12, ui/fight/fight_language sheet in r13 = 0x140154210(0x1400861f0(), 1)) does, for side 0
 * (fighter g_game+0x620, in rbx) and then side 1 (g_game+0x658):
 *   0x1401363a0(fighter, 1) Dark Night (status 0x12)        -> label sprite 0x37, emblem anim slot 2 (side 1: 3)
 *   else 0x1401363a0(fighter, 2) Abyssal Dark Night (0x13)  -> label sprite 0x38, emblem anim slot 4 (side 1: 5)
 *   else nothing.
 * The emblem is an animation of the AnimControl at field+0x2be8 (table 0x140bcd6a0, 10 slots; slots 2-5 = GTMA
 * nodes 465 MAID_FIGHT_LANGUAGE_ICON_DARKNIGHT / 475 ..._ABYSSALDARKNIGHT of the fight sheet: rings, glow and smoke
 * from sprites 401-410). Its position is a point beside the side's area (circle matrix 0x1403566d0 zone 0x11 +
 * (0.6, 0.15, -0.45), side 1 (-0.6, 0.15, 0.55)); the anim is drawn there (0x1402bd1a0), then the label with
 * field_badge_draw 0x140342540 (sheet r8 = r13, sprite r9 = r15 / side 1 esi) 0.01 above it. The anim slots are
 * started / stopped by the World state machine 0x140353450 (darkening slots 0/1 + the emblems) - it is not touched.
 *
 * Stray Garden (engine status 495 on the player card, v10.6.6) gets the same place: mid hooks at the "Abyssal?"
 * check of each side (0x1403507e7 / 0x140350a41, the je to "nothing") make a side with neither Dark Night world
 * but Stray Garden take the drawing path with
 *   anim slot 0x7FFF  (every AnimControl call there bound-checks the slot: no emblem, no darkening),
 *   sprite 666        (the user's Stray Garden circle, icons.json "world_badges", appended to the FIGHT sheet by
 *                      `modtool build-icons`, one image centred on the labels' centre),
 *   r13 = fight sheet (0x140154210(.., 0)); side 0's r13 is put back by a third mid hook at the start of side 1
 *                      (0x140350a0a, the stolen "mov rcx,[g_game]; add rcx,0x658" done by the callback); the
 *                      function restores r13 itself in its epilogue (saved at 0x140350764).
 * Dark Night / Abyssal Dark Night still win if a player has both. No sprite 666 (build-icons not run): no badge.
 * Display only: nothing here changes the fight.
 *
 * v10.6.37 (user: "Stray garden badge is still not appearing"): the drawing path fills the label's draw parameters
 * (x, y, scale x/y, rotation, opacity) from the CURRENT frame of anim slot 0 / 1 (0x1402bd3e0(ctl, side, &params, 0)
 * at 0x140350877 / 0x140350ad5). Slots 0/1 are the World appear / disappear animations (GTMA 0xe9 / 0xea) that the
 * World state machine plays only for Dark Night / Abyssal, so the Dark Night label fades in and out with them. For
 * Stray Garden the slot never plays and the badge took its idle (or faded-out) state. Two more mid hooks, at the
 * parameter setup of each side (0x14035084a / 0x140350aa5, before that call), do the setup themselves on the Stray
 * Garden path (r14 = WB_NO_ANIM) with the game's defaults (x 0, y 0, scale 1, rotation 0, opacity 1) and skip the
 * call; Dark Night / Abyssal run the game's own bytes. The slot's state is logged once per side for reference. */
#define WB_SPRITE       666
#define WB_NO_ANIM      0x7FFF
#define WB_P0_SITE      0x1403507e7      /* mov edx,2; mov rcx,rbx; call 0x1401363a0; test al,al; je 0x140350a0a */
#define WB_P0_ADN       0x1403507fc      /* mov ecx,4; mov r15d,0x38; mov r14d,ecx (Abyssal, side 0) */
#define WB_P0_NONE_TARGET 0x140350a0a    /* nothing for side 0: side 1 begins (= WB_P1_START, its mid hook runs) */
#define WB_P0_DRAW      0x14035080a      /* lea rax,[rdi+0x1688]: the drawing (needs cx = 4, r14d slot, r15d sprite) */
#define WB_P1_START     0x140350a0a      /* mov rcx,[g_game]; add rcx,0x658 (side 1 begins) */
#define WB_P1_START_RET 0x140350a18      /* call fighter_of */
#define WB_P1_SITE      0x140350a41      /* mov edx,2; mov rcx,rbx; call 0x1401363a0; test al,al; je 0x140350c68 */
#define WB_P1_ADN       0x140350a56      /* mov esi,0x38; mov r14d,5 (Abyssal, side 1) */
#define WB_P1_DRAW      0x140350a61      /* lea rax,[rdi+0x27c8]: the drawing (r14d slot, esi sprite) */
#define WB_P1_NONE      0x140350c68      /* nothing for side 1: the epilogue */
/* v10.6.37: the label's draw parameters (rbp-0x60, 0x20 bytes) */
#define WB_P0_PARAMS    0x14035084a      /* lea rbx,[rdi+0x2be8]; mov rcx,rbx; mov [rbp-0x50],0; xor r9d,r9d; mov qword [rbp-0x4c],1.0f */
#define WB_P0_PARAMS_RET 0x14035087c     /* after call 0x1402bd3e0 (slot 0's frame -> the parameters) */
#define WB_P1_PARAMS    0x140350aa5      /* the same five instructions for side 1 */
#define WB_P1_PARAMS_RET 0x140350ada     /* after call 0x1402bd3e0 (slot 1) */
#define WB_PARAMS_LEN   28
#define WB_PARAMS_DEFAULT 0x1406abbd0    /* {0, 0, 1.0, 1.0} = x, y, scale x, scale y (movdqa xmm0 before the site) */
#define WB_ANIM_STATE   0x1402bd3e0      /* (ctl, slot, float out[7], 0): the slot's current frame */

typedef uint8_t (*WorldFn)(void *fighter, int kind);
typedef void *(*FightResFn)(void);
typedef uint8_t *(*FightSheetFn)(void *res, int index);
static WorldFn wb_world;                 /* 0x1401363a0: fighter's World is Dark Night (1) / Abyssal (2) */
static FightResFn wb_res;                /* 0x1400861f0 */
static FightSheetFn wb_sheet;            /* 0x140154210: fight UI sheet 0 = ui/fight/fight, 1 = fight_language */
static int (*wb_sg_fn)(uint8_t *fighter);
typedef void (*AnimStateFn)(void *ctl, int slot, float *out, uint8_t raw);
static AnimStateFn wb_anim_state;        /* 0x1402bd3e0 */
static uint64_t g_wb_saved_r13;
static int g_wb_restore, g_wb_hooked, g_wb_logs, g_wb_missing_logged, g_wb_params_hooked, g_wb_state_logged[2];

static int wb_has_sg(uint8_t *fighter)
{
    uint8_t *pc = fighter ? PLAYER_CARD(fighter) : NULL;
    return pc && status_has(pc + 0x68, K_STRAY_GARDEN, NULL, 1);
}

/* the fight sheet when it has sprite 666, else NULL (logged once) */
static uint8_t *wb_fight_sheet(void)
{
    void *res = wb_res();
    uint8_t *sheet = res ? wb_sheet(res, 0) : NULL;
    const uint8_t *gtsh = sheet && *(uint8_t **)(sheet + 0x20) ? *(const uint8_t *const *)(sheet + 0x18) : NULL;
    if (gtsh && memcmp(gtsh, "GTSH", 4) == 0 && *(const uint32_t *)(gtsh + 0xC) > WB_SPRITE) return sheet;
    if (!g_wb_missing_logged) {
        g_wb_missing_logged = 1;
        elog("World badge: the fight sheet has no sprite %d (run modtool build-icons); Stray Garden badge skipped", WB_SPRITE);
    }
    return NULL;
}

/* At a side's "Abyssal Dark Night?" check (Dark Night already said no). The stolen bytes call 0x1401363a0 and
 * branch, so the callback always sets resume: Abyssal -> the game's own path; Stray Garden -> the drawing with
 * our sprite; else the "nothing" target. */
static void wb_side(Regs *r, int side)
{
    uint8_t *f = (uint8_t *)r->rbx, *sheet;
    r->resume = (uint64_t)RVA(side ? WB_P1_NONE : WB_P0_NONE_TARGET);
    if (wb_world(f, 2)) {
        r->rax = 1;
        r->resume = (uint64_t)RVA(side ? WB_P1_ADN : WB_P0_ADN);
        return;
    }
    r->rax = 0;
    if (!wb_sg_fn(f) || !(sheet = wb_fight_sheet())) return;
    if (side == 0) {
        g_wb_saved_r13 = r->r13;
        g_wb_restore = 1;
        r->r15 = WB_SPRITE;
        r->rcx = 4;                          /* word [rsp+0x20] = cx at the drawing (4 like both Dark Nights) */
    } else {
        r->rsi = WB_SPRITE;
    }
    r->r13 = (uint64_t)sheet;                /* field_badge_draw's sheet (mov r8, r13) */
    r->r14 = WB_NO_ANIM;                     /* no Dark Night emblem animation */
    r->resume = (uint64_t)RVA(side ? WB_P1_DRAW : WB_P0_DRAW);
    if (g_wb_logs < 3) {
        g_wb_logs++;
        elog("World badge: side %d World is Stray Garden, badge drawn (fight sheet sprite %d)", side, WB_SPRITE);
    }
}

static void wb_p0_cb(Regs *r) { GUARDED("World badge (side 0)", wb_side(r, 0)) }
static void wb_p1_cb(Regs *r) { GUARDED("World badge (side 1)", wb_side(r, 1)) }

/* v10.6.37: the label's draw parameter setup. Dark Night / Abyssal (r14 = their emblem slot): the game's own bytes.
 * Stray Garden (r14 = WB_NO_ANIM, set by wb_side): the same setup with fixed values and no copy of anim slot 0/1's
 * frame (which never plays for Stray Garden), then on after the call. Registers as after the game's call: rbx/rcx =
 * the AnimControl, rdx = slot, r8 = the parameters, r9 = 0 (the code after it reads none but rbx). */
static void wb_params(Regs *r, int side)
{
    uint8_t *p;
    if ((uint32_t)r->r14 != WB_NO_ANIM) return;
    r->resume = (uint64_t)RVA(side ? WB_P1_PARAMS_RET : WB_P0_PARAMS_RET);
    r->rbx = r->rdi + 0x2be8;
    r->rcx = r->rbx;
    r->rdx = (uint64_t)side;
    r->r9 = 0;
    p = (uint8_t *)r->rbp - 0x60;
    r->r8 = (uint64_t)p;
    memcpy(p, RVA(WB_PARAMS_DEFAULT), 16);       /* x 0, y 0, scale 1, 1 */
    *(uint32_t *)(p + 0x10) = 0;                 /* rotation 0 */
    *(uint32_t *)(p + 0x14) = 0x3F800000;        /* opacity 1.0 */
    *(uint32_t *)(p + 0x18) = 0;
    *(uint32_t *)(p + 0x1C) = 0xFFFFFFFF;
    if (!g_wb_state_logged[side & 1]) {         /* what the slot would have given (the cause of the missing badge) */
        float s[8] = {0, 0, 1, 1, 0, 1, 0, 0};
        g_wb_state_logged[side & 1] = 1;
        wb_anim_state((void *)r->rbx, side, s, 0);
        elog("World badge: side %d Stray Garden drawn at scale 1, opacity 1 (anim slot %d frame, not used: "
             "pos %.0f,%.0f scale %.3f,%.3f rotation %.1f opacity %.3f)", side, side, s[0], s[1], s[2], s[3], s[4], s[5]);
    }
}

static void wb_p0_params_cb(Regs *r) { GUARDED("World badge parameters (side 0)", wb_params(r, 0)) }
static void wb_p1_params_cb(Regs *r) { GUARDED("World badge parameters (side 1)", wb_params(r, 1)) }

/* the parameter setup sites and what follows them up to the slot-frame call (checked before installing) */
static int wb_params_layout_ok(void)
{
    static const uint8_t setup[WB_PARAMS_LEN] = {
        0x48, 0x8D, 0x9F, 0xE8, 0x2B, 0x00, 0x00,                   /* lea rbx,[rdi+0x2be8] */
        0x48, 0x8B, 0xCB,                                           /* mov rcx,rbx */
        0xC7, 0x45, 0xB0, 0x00, 0x00, 0x00, 0x00,                   /* mov dword [rbp-0x50],0 */
        0x45, 0x33, 0xC9,                                           /* xor r9d,r9d */
        0x48, 0xC7, 0x45, 0xB4, 0x00, 0x00, 0x80, 0x3F};            /* mov qword [rbp-0x4c],0x3f800000 */
    static const uint8_t tail0[] = {0x4C, 0x8D, 0x45, 0xA0, 0xC7, 0x45, 0xBC, 0xFF, 0xFF, 0xFF, 0xFF,
                                    0x33, 0xD2, 0x0F, 0x11, 0x45, 0xA0, 0xE8};
    static const uint8_t tail1[] = {0x4C, 0x8D, 0x45, 0xA0, 0xC7, 0x45, 0xBC, 0xFF, 0xFF, 0xFF, 0xFF,
                                    0xBA, 0x01, 0x00, 0x00, 0x00, 0x0F, 0x11, 0x45, 0xA0, 0xE8};
    const uint8_t *s0 = RVA(WB_P0_PARAMS), *s1 = RVA(WB_P1_PARAMS);
    const uint8_t *r0 = RVA(WB_P0_PARAMS_RET), *r1 = RVA(WB_P1_PARAMS_RET);
    if (memcmp(s0, setup, sizeof setup) || memcmp(s1, setup, sizeof setup)) return 0;
    if (memcmp(s0 + WB_PARAMS_LEN, tail0, sizeof tail0) || s0 + WB_PARAMS_LEN + sizeof tail0 + 4 != r0) return 0;
    if (memcmp(s1 + WB_PARAMS_LEN, tail1, sizeof tail1) || s1 + WB_PARAMS_LEN + sizeof tail1 + 4 != r1) return 0;
    if (r0 + *(const int32_t *)(r0 - 4) != RVA(WB_ANIM_STATE) || r1 + *(const int32_t *)(r1 - 4) != RVA(WB_ANIM_STATE)) return 0;
    /* movdqa xmm0,[rip+x] just before each site loads the defaults */
    if (s0[-8] != 0x66 || s0[-7] != 0x0F || s0[-6] != 0x6F || s0[-5] != 0x05 || s0 + *(const int32_t *)(s0 - 4) != RVA(WB_PARAMS_DEFAULT)) return 0;
    if (s1[-8] != 0x66 || s1[-7] != 0x0F || s1[-6] != 0x6F || s1[-5] != 0x05 || s1 + *(const int32_t *)(s1 - 4) != RVA(WB_PARAMS_DEFAULT)) return 0;
    return 1;
}

/* side 1 begins: put side 0's language sheet back, then the stolen "mov rcx,[g_game]; add rcx,0x658" */
static void wb_p1_start_cb(Regs *r)
{
    if (g_wb_restore) {
        r->r13 = g_wb_saved_r13;
        g_wb_restore = 0;
    }
    r->rcx = *(uint64_t *)RVA(0x140bfd3f0) + 0x658;
    r->resume = (uint64_t)RVA(WB_P1_START_RET);
}

static void install_world_badge(void)
{
    /* both sides: mov edx,2; mov rcx,rbx; call 0x1401363a0; test al,al; je <nothing> */
    static const uint8_t p0_bytes[] = {0xBA, 0x02, 0x00, 0x00, 0x00, 0x48, 0x8B, 0xCB, 0xE8, 0xAC, 0x5B, 0xDE, 0xFF,
                                       0x84, 0xC0, 0x0F, 0x84, 0x0E, 0x02, 0x00, 0x00};
    static const uint8_t p1_bytes[] = {0xBA, 0x02, 0x00, 0x00, 0x00, 0x48, 0x8B, 0xCB, 0xE8, 0x52, 0x59, 0xDE, 0xFF,
                                       0x84, 0xC0, 0x0F, 0x84, 0x12, 0x02, 0x00, 0x00};
    /* side 1 start: mov rcx,[rip+0x8ac9df] (g_game); add rcx,0x658 */
    static const uint8_t start_bytes[] = {0x48, 0x8B, 0x0D, 0xDF, 0xC9, 0x8A, 0x00, 0x48, 0x81, 0xC1, 0x58, 0x06, 0x00, 0x00};
    /* what the resume targets and the label draws must look like (r13 -> r8, sprite r15d / esi -> r9d) */
    static const struct { uint64_t at; uint8_t n, b[8]; } around[] = {
        {WB_P0_ADN,  5, {0xB9, 0x04, 0x00, 0x00, 0x00}},              /* mov ecx,4 */
        {WB_P0_DRAW, 7, {0x48, 0x8D, 0x87, 0x88, 0x16, 0x00, 0x00}},  /* lea rax,[rdi+0x1688] */
        {WB_P1_START_RET, 1, {0xE8}},
        {WB_P1_ADN,  5, {0xBE, 0x38, 0x00, 0x00, 0x00}},              /* mov esi,0x38 */
        {WB_P1_DRAW, 7, {0x48, 0x8D, 0x87, 0xC8, 0x27, 0x00, 0x00}},  /* lea rax,[rdi+0x27c8] */
        {WB_P1_NONE, 8, {0x4C, 0x8B, 0xB4, 0x24, 0x58, 0x01, 0x00, 0x00}},
        {0x1403509dc, 3, {0x45, 0x8B, 0xCF}},                         /* mov r9d,r15d */
        {0x1403509e7, 3, {0x4D, 0x8B, 0xC5}},                         /* mov r8,r13 */
        {0x140350c3a, 3, {0x44, 0x8B, 0xCE}},                         /* mov r9d,esi */
        {0x140350c45, 3, {0x4D, 0x8B, 0xC5}},                         /* mov r8,r13 */
        {0x140350764, 8, {0x4C, 0x89, 0xAC, 0x24, 0x90, 0x01, 0x00, 0x00}},   /* mov [rsp+0x190],r13 (saved) */
    };
    size_t i;
    wb_world = (WorldFn)RVA(0x1401363a0);
    wb_res = (FightResFn)RVA(0x1400861f0);
    wb_sheet = (FightSheetFn)RVA(0x140154210);
    wb_anim_state = (AnimStateFn)RVA(WB_ANIM_STATE);
    wb_sg_fn = wb_has_sg;
    if (!g_world_layout_ok) {
        elog("World badge: the game's World code is not the known layout, NOT installed");
        return;
    }
    for (i = 0; i < sizeof around / sizeof around[0]; i++)
        if (memcmp(RVA(around[i].at), around[i].b, around[i].n) != 0) {
            elog("World badge: unexpected bytes at %p in the World badge pass, NOT installed", (void *)RVA(around[i].at));
            return;
        }
    if (memcmp(RVA(WB_P0_SITE), p0_bytes, sizeof p0_bytes) != 0 || memcmp(RVA(WB_P1_SITE), p1_bytes, sizeof p1_bytes) != 0 ||
        memcmp(RVA(WB_P1_START), start_bytes, sizeof start_bytes) != 0) {
        elog("World badge: unexpected bytes in the World badge pass, NOT installed");
        return;
    }
    /* v10.6.37 parameter setup first (without it the badge is drawn with anim slot 0/1's idle frame, as v10.6.24) */
    if (!wb_params_layout_ok())
        elog("World badge: unexpected bytes at the label parameter setup, Stray Garden keeps anim slot 0/1's frame");
    else if (mid_hook("World badge parameters side 0", RVA(WB_P0_PARAMS), RVA(WB_P0_PARAMS), WB_PARAMS_LEN, wb_p0_params_cb) &&
             mid_hook("World badge parameters side 1", RVA(WB_P1_PARAMS), RVA(WB_P1_PARAMS), WB_PARAMS_LEN, wb_p1_params_cb))
        g_wb_params_hooked = 1;
    /* side 1's start first: once side 0 can swap r13, it must always be put back */
    if (!mid_hook("World badge side 1 start", RVA(WB_P1_START), start_bytes, sizeof start_bytes, wb_p1_start_cb)) return;
    if (!mid_hook("World badge side 1", RVA(WB_P1_SITE), p1_bytes, sizeof p1_bytes, wb_p1_cb)) return;
    if (!mid_hook("World badge side 0", RVA(WB_P0_SITE), p0_bytes, sizeof p0_bytes, wb_p0_cb)) return;
    g_wb_hooked = 1;
    elog("World badge: on (Stray Garden shows fight sheet sprite %d where Dark Night's label goes)", WB_SPRITE);
}

/* ---- self test -------------------------------------------------------------------------------------------- */

static int t_wb_adn, t_wb_sg, t_wb_world_kind;
static uint8_t *t_wb_world_fighter;
static uint8_t t_wb_sheet[0x30], t_wb_gtsh[0x20], t_wb_recs[16];
static uint8_t t_wb_world(void *f, int kind) { t_wb_world_fighter = (uint8_t *)f; t_wb_world_kind = kind; return (uint8_t)t_wb_adn; }
static int t_wb_has_sg(uint8_t *f) { (void)f; return t_wb_sg; }
static void *t_wb_res(void) { return (void *)t_wb_recs; }
static uint8_t *t_wb_sheet_get(void *res, int index) { return res == (void *)t_wb_recs && index == 0 ? t_wb_sheet : NULL; }
static int t_wb_state_calls, t_wb_state_slot;
static void *t_wb_state_ctl;
static void t_wb_anim_state(void *ctl, int slot, float *out, uint8_t raw)
{
    (void)raw;
    t_wb_state_calls++; t_wb_state_ctl = ctl; t_wb_state_slot = slot;
    out[2] = out[3] = 0; out[5] = 0;     /* an idle slot: scale 0, opacity 0 */
}

static void self_test_world_badge(void)
{
    WorldFn w0 = wb_world;
    FightResFn r0 = wb_res;
    FightSheetFn s0 = wb_sheet;
    int (*sg0)(uint8_t *) = wb_sg_fn;
    AnimStateFn a0 = wb_anim_state;
    static uint8_t fighter[0x10];
    Regs r;

    CHECK(g_wb_hooked && RVA(WB_P0_SITE)[0] == 0xFF && RVA(WB_P1_SITE)[0] == 0xFF && RVA(WB_P1_START)[0] == 0xFF,
          "World badge: 3 mid hooks installed in the World badge pass 0x140350730");
    wb_world = t_wb_world; wb_res = t_wb_res; wb_sheet = t_wb_sheet_get; wb_sg_fn = t_wb_has_sg;
    memcpy(t_wb_gtsh, "GTSH", 4);
    *(uint32_t *)(t_wb_gtsh + 0xC) = WB_SPRITE + 1;
    *(uint8_t **)(t_wb_sheet + 0x18) = t_wb_gtsh;
    *(uint8_t **)(t_wb_sheet + 0x20) = t_wb_recs;

    /* side 0, Abyssal Dark Night: the game's own path */
    memset(&r, 0, sizeof r);
    r.rbx = (uint64_t)fighter; r.r13 = 0x1300; r.r14 = 2; r.r15 = 0x37; r.rcx = 4;
    t_wb_adn = 1; t_wb_sg = 1; g_wb_restore = 0;
    wb_p0_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(WB_P0_ADN) && r.rax == 1 && t_wb_world_fighter == fighter && t_wb_world_kind == 2 &&
          r.r13 == 0x1300 && r.r15 == 0x37 && !g_wb_restore,
          "World badge: side 0 Abyssal (+ Stray Garden) -> the game's Abyssal path, nothing swapped");
    /* side 0, neither */
    t_wb_adn = 0; t_wb_sg = 0;
    wb_p0_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(WB_P0_NONE_TARGET) && r.r13 == 0x1300 && !g_wb_restore,
          "World badge: side 0 no World -> nothing drawn");
    /* side 0, Stray Garden */
    t_wb_sg = 1; r.rcx = 0x99;
    wb_p0_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(WB_P0_DRAW) && r.r13 == (uint64_t)t_wb_sheet && r.r15 == WB_SPRITE &&
          r.r14 == WB_NO_ANIM && r.rcx == 4 && g_wb_restore && g_wb_saved_r13 == 0x1300,
          "World badge: side 0 Stray Garden -> drawing path, fight sheet sprite 666, no emblem anim, cx 4");
    /* side 1 starts: r13 back, stolen mov/add done */
    r.resume = 0;
    wb_p1_start_cb(&r);
    CHECK(r.r13 == 0x1300 && !g_wb_restore && r.rcx == *(uint64_t *)RVA(0x140bfd3f0) + 0x658 &&
          r.resume == (uint64_t)RVA(WB_P1_START_RET),
          "World badge: side 1 start puts the language sheet back, rcx = g_game + 0x658");
    r.r13 = 0x4444;
    wb_p1_start_cb(&r);
    CHECK(r.r13 == 0x4444, "World badge: side 1 start without a swap leaves r13 alone");
    /* side 1 */
    memset(&r, 0, sizeof r);
    r.rbx = (uint64_t)fighter; r.r13 = 0x1300; r.r14 = 3; r.rsi = 0x37; r.r15 = 0x5555;
    t_wb_adn = 1;
    wb_p1_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(WB_P1_ADN) && r.r13 == 0x1300 && r.rsi == 0x37,
          "World badge: side 1 Abyssal -> the game's path");
    t_wb_adn = 0; t_wb_sg = 0;
    wb_p1_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(WB_P1_NONE), "World badge: side 1 no World -> nothing drawn");
    t_wb_sg = 1;
    wb_p1_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(WB_P1_DRAW) && r.r13 == (uint64_t)t_wb_sheet && r.rsi == WB_SPRITE &&
          r.r14 == WB_NO_ANIM && r.r15 == 0x5555 && !g_wb_restore,
          "World badge: side 1 Stray Garden -> drawing path, sprite 666 in esi, r13 not saved (epilogue restores it)");
    /* a fight sheet without sprite 666: no badge */
    *(uint32_t *)(t_wb_gtsh + 0xC) = WB_SPRITE;
    r.r13 = 0x1300; r.rsi = 0x37;
    wb_p1_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(WB_P1_NONE) && r.r13 == 0x1300 && r.rsi == 0x37,
          "World badge: fight sheet without sprite 666 -> no badge, nothing swapped");
    r.r13 = 0x1300; r.r15 = 0x37;
    wb_p0_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(WB_P0_NONE_TARGET) && !g_wb_restore && r.r15 == 0x37,
          "World badge: side 0 likewise");
    /* the real status check reads the player card's status list */
    CHECK(sg0 == wb_has_sg && !wb_has_sg(NULL), "World badge: no fighter -> no Stray Garden");

    /* v10.6.37: the label's draw parameters */
    CHECK(g_wb_params_hooked && RVA(WB_P0_PARAMS)[0] == 0xFF && RVA(WB_P1_PARAMS)[0] == 0xFF && (uint8_t *)a0 == RVA(WB_ANIM_STATE),
          "World badge v10.6.37: parameter setup hooked on both sides (0x14035084a / 0x140350aa5)");
    wb_anim_state = t_wb_anim_state;
    {
        static uint8_t frame[0x80], want[0x20];
        int side;
        memcpy(want, RVA(WB_PARAMS_DEFAULT), 16);
        *(uint32_t *)(want + 0x14) = 0x3F800000;
        *(uint32_t *)(want + 0x1C) = 0xFFFFFFFF;
        CHECK(((float *)want)[0] == 0 && ((float *)want)[1] == 0 && ((float *)want)[2] == 1.0f && ((float *)want)[3] == 1.0f,
              "World badge v10.6.37: the game's default parameters are x 0, y 0, scale 1, 1");
        for (side = 0; side < 2; side++) {
            /* Dark Night (emblem slot 2 / 3): the game's own bytes, nothing touched */
            memset(frame, 0xAA, sizeof frame);
            memset(&r, 0, sizeof r);
            r.rbp = (uint64_t)(frame + 0x70); r.rdi = 0x100000; r.r14 = 2 + side; r.rbx = 0x77;
            t_wb_state_calls = 0;
            if (side) wb_p1_params_cb(&r); else wb_p0_params_cb(&r);
            CHECK(r.resume == 0 && r.rbx == 0x77 && r.r8 == 0 && frame[0x10] == 0xAA && frame[0x2F] == 0xAA && !t_wb_state_calls,
                  side ? "World badge v10.6.37: side 1 Dark Night -> the game's parameter setup" :
                         "World badge v10.6.37: side 0 Dark Night -> the game's parameter setup");
            /* Stray Garden: fixed parameters, the slot's frame not used, resume after the call */
            r.r14 = WB_NO_ANIM; r.rdx = 0x55; r.r9 = 0x66;
            g_wb_state_logged[side] = 0;
            if (side) wb_p1_params_cb(&r); else wb_p0_params_cb(&r);
            CHECK(r.resume == (uint64_t)RVA(side ? WB_P1_PARAMS_RET : WB_P0_PARAMS_RET) && r.rbx == 0x100000 + 0x2be8 &&
                  r.rcx == r.rbx && r.rdx == (uint64_t)side && r.r9 == 0 && r.r8 == (uint64_t)(frame + 0x10) &&
                  memcmp(frame + 0x10, want, sizeof want) == 0 && frame[0x0F] == 0xAA && frame[0x30] == 0xAA,
                  side ? "World badge v10.6.37: side 1 Stray Garden -> scale 1, opacity 1, resume 0x140350ada" :
                         "World badge v10.6.37: side 0 Stray Garden -> scale 1, opacity 1, resume 0x14035087c");
            CHECK(t_wb_state_calls == 1 && t_wb_state_ctl == (void *)(0x100000 + 0x2be8) && t_wb_state_slot == side &&
                  memcmp(frame + 0x10, want, sizeof want) == 0,
                  "World badge v10.6.37: the slot's frame is read once for the log only (into a copy)");
            t_wb_state_calls = 0;
            if (side) wb_p1_params_cb(&r); else wb_p0_params_cb(&r);
            CHECK(t_wb_state_calls == 0, "World badge v10.6.37: logged once per side");
        }
    }

    wb_world = w0; wb_res = r0; wb_sheet = s0; wb_sg_fn = sg0; wb_anim_state = a0;
    g_wb_restore = 0; g_wb_logs = 0; g_wb_missing_logged = 0; g_wb_state_logged[0] = g_wb_state_logged[1] = 0;
}
