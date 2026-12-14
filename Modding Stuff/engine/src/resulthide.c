/* ---- v10.6.79 hide the result screen (#included by vgdd2_engine.c after roomsound.c) -------------------
 *
 * User (2026-11-10): "can we make an option to hide the result screen so we can still observe the board before
 * exiting?"
 *
 * fight::FightResultMgr (vtable 0x1407ffd78, 0x4640 B, made by fight_update at 0x1402d4e52) is the WIN / LOSE screen
 * with the Received Vanguard Point list. Its update (vf28 0x14018bb60, already detoured by replay.c rp_result_hook,
 * which now asks rh_frame first): +0x110 state, +0x114 next, +0x11C change flag; states 0-3 = logo, jingle, rank rate;
 * 4 = the VP list, waiting for button 0x1000 (decide: Z / Enter / the pad) or a click (layout button 0x69 of +0x148)
 * -> SE 0x1000035, state 5 ... 7 = task_kill. Its draw (vf31 0x14018b000) draws all of the screen: the full-screen
 * sheet, the bonus window (+0x3F98), the WIN / LOSE logo (AnimControl +0x45B8) and the layout (+0x148). Nothing
 * else on screen belongs to it: the board, the fight HUD and the cards keep drawing as the fight left them.
 *
 * Settled in state 4 (+0x11C == 0): the overlay button "HIDE RESULTS (V)" (bottom right) or the game's button 0x8000
 * (key V, a pad face button; the game's own button check 0x14028d190, so remapped keys follow) hides it:
 *  - the draw detour skips vf31 (the whole screen is gone, the board shows),
 *  - its update is skipped (the screen waits; nothing of it runs, so no press reaches it and it cannot leave),
 *  - the field cursor comes back (user's "Yes, add it" to browsing the cards): Fight state 4 switched off
 *    fight::FightUserCtrl (user_ctrl_set_active 0 at 0x1402d4d24), its cursor's "on" byte (+0x5908 +0x10, 0x1402d4a1e),
 *    the 3D cursor (anim ctrl g+0x180 -> anim_ctrl_cursor 0x14034a010: task flags[2] |= 4 via 0x1404ea790) and the field
 *    marker (anim_ctrl_field 0x14034a0f0 +0x2B20 = 0 via 0x14034d540), and closed the card detail view (vf39). Hiding
 *    does user_ctrl_reset 0x14015b810 (closes every select window, zeroes the old request copy +0x148 (0x57B8 B), state
 *    0 -> 9 -> 1 browse), +0x5958 = 1, cursor_set(slot 0, zone 1 = my VC), cursor on, 3D cursor and field marker on.
 *    replay.c's replay-browsing guards (rv_view_only: card menu, choices, card clicks, commit, decide are view only;
 *    zone lists open view-only; no option menu = no Final Turn / Concede) apply while rp_rh_browsing says so, and its
 *    state guard keeps the cursor on. Detail (cancel / C) zooms a card, decide opens a zone's list, as in a replay.
 * Hidden, the button ("SHOW RESULTS (V)") or V bring it back: user_ctrl_reset (closes lists / menus), cursor off,
 * controller off, 3D cursor + field marker off, detail view closed (vf39) = as Fight state 4 left it; that frame's
 * update is skipped as well, so the press never also leaves the screen. Without replay.c's browse guards (rv_hooked)
 * the screen still hides, view only, and decide / cancel / C also bring it back. Sounds: hide SE_COM_CANCEL, show
 * SE_COM_WINDOW_OPEN. Any other state, a new result screen, a replay rewind (rp_skip_result) = shown. The button and the
 * guards count only while the update ran within RH_ALIVE_MS (a fight torn down while hidden takes them along; the next
 * fight's controller is never touched for it).
 */

#define RH_SE_HIDE      0x1000032               /* common/SE_COM_CANCEL */
#define RH_SE_SHOW      0x1000051               /* common/SE_COM_WINDOW_OPEN */
#define RH_ALIVE_MS     300
#define RH_BTN_TOGGLE   0x8000                  /* keyboard V, a pad face button */
#define RH_BTN_TOGGLE2  0x4000                  /* keyboard C, the other pad face button (pads swap these two) */
#define RH_BTN_DECIDE   0x1000
#define RH_BTN_CANCEL   0x2000

typedef int (*RhInputFn)(int mask);             /* 0x14028d190: the game's button check (the result screen's own) */
typedef int (*RhSeFn)(int id, int restart, float volume, int bank);
typedef void (*RhDrawFn)(uint8_t *mgr, void *ctx);
typedef void (*RhCtrlFn)(uint8_t *ctrl);                                     /* user_ctrl_reset 0x14015b810 */
typedef uint8_t *(*RhObjFn)(uint8_t *obj);
typedef uint8_t *(*RhGetFn)(void);
typedef uint8_t (*RhFlagsFn)(uint8_t *task, int index, uint8_t clear, int bits); /* task flags +0xD0[index] 0x1404ea790 */
typedef void (*RhFieldFn)(uint8_t *field, uint8_t on);                        /* +0x2B20 0x14034d540 */
static struct {
    RhCtrlFn reset;
    RhObjFn anim_ctrl;                          /* 0x14016f500 (g): FightAnimCtrl (g+0x180 handle) or NULL */
    RhObjFn anim_cursor, anim_field;            /* 0x14034a010 / 0x14034a0f0 (anim ctrl) */
    RhGetFn ui;                                 /* fight_ui_get 0x1400cab80 */
    RhObjFn detail;                             /* fight_ui_card_detail 0x1401ac980 (ui) */
    RhFlagsFn flags;
    RhFieldFn field;
} rh_g;
static int rh_can_browse;                       /* replay.c's browse guards are in and the byte checks passed */
static volatile int rh_browsing;                /* the field cursor is on for the hidden results */
static uint8_t *rh_browse_ctrl;                 /* its controller */
static RhInputFn rh_input;
static RhSeFn rh_se;                            /* the game's SE player 0x140077370 */
static uint64_t (*rh_now)(void);
static RhDrawFn rh_draw_orig;
static int rh_hooked;
static uint8_t *volatile rh_mgr;                /* the result screen seen last */
static volatile int rh_hidden;                  /* hidden by the player */
static volatile int rh_ready;                   /* settled in state 4: the button shows */
static volatile uint64_t rh_tick;               /* its last update */
static volatile LONG rh_click_req;              /* the overlay button was clicked (window thread) */
static int rh_toggles;                          /* hides + shows (log + tests) */

static uint64_t rh_tick_now(void) { return GetTickCount64(); }

static int rh_alive(void) { return rh_hooked && rh_ready && rh_now() - rh_tick < RH_ALIVE_MS; }

/* replay.c's browse guards ask this (any thread) */
static int rh_browse_now(void) { return rh_browsing && rh_hidden && rh_alive(); }

/* game thread: the field cursor on (results hidden) or back as Fight state 4 left it; 1 = done */
static int rh_browse(int on)
{
    uint8_t *g = game(), *c, *ac, *o, *ui;
    if (!rh_can_browse || !g) return 0;
    c = rv_ctrl_get();
    if (!c || (!on && c != rh_browse_ctrl)) return 0;
    rh_g.reset(c);                              /* every select window closed, no old request, state 0 -> browse */
    if (on) {
        c[0x5958] = 1;
        rv_cursor_set(c + 0x5908, 0, 1, 0);     /* on my vanguard */
        c[RV_CURSOR_ON] = 1;
    } else {
        c[RV_CURSOR_ON] = 0;
        c[0x5958] = 0;
        ui = rh_g.ui();
        o = ui ? rh_g.detail(ui) : NULL;        /* a zoomed card closes (vf39 checks it is open) */
        if (o) (*(void (**)(uint8_t *))(*(uint8_t **)o + 0x138))(o);
    }
    ac = rh_g.anim_ctrl(g);
    if (ac) {
        o = rh_g.anim_cursor(ac);
        if (o) rh_g.flags(o, 2, (uint8_t)on, 4);   /* the 3D cursor: Fight state 4 set bit 4 of its flags[2] */
        o = rh_g.anim_field(ac);
        if (o) rh_g.field(o, (uint8_t)on);
    }
    rh_browse_ctrl = on ? c : NULL;
    return 1;
}

static void rh_browse_end(void)
{
    int ok = 0;
    if (!rh_browsing) return;
    GUARDED("result screen browse off", ok = rh_browse(0));
    rh_browsing = 0;
    rh_browse_ctrl = NULL;
    if (!ok) elog("result screen: the cursor was not switched off (the fight's controller is gone)");
}

static void rh_set(int hide)
{
    int h = -1, ok = 0;
    if (!hide) rh_browse_end();
    rh_hidden = hide;
    rh_toggles++;
    if (hide && rh_can_browse) { GUARDED("result screen browse on", ok = rh_browse(1)); rh_browsing = ok; }
    GUARDED("result screen sound", h = rh_se(hide ? RH_SE_HIDE : RH_SE_SHOW, 1, 1.0f, 0));
    (void)h;
    elog("result screen: %s", !hide ? "shown again" : rh_browsing ? "hidden, the cursor browses the board" : "hidden (board view)");
}

/* game thread; the cursor goes off only while its fight is surely still there (the update ran just now) */
static void rh_forget(void)
{
    if (rh_browsing && rh_alive()) rh_browse_end();
    rh_browsing = 0; rh_browse_ctrl = NULL;
    rh_ready = 0; rh_hidden = 0; InterlockedExchange(&rh_click_req, 0);
}

/* game thread, before the result screen's update; 1 = skip the game's update this frame */
static int rh_frame(uint8_t *mgr)
{
    int toggle;
    if (!rh_hooked || !mgr) return 0;
    if (rh_ready && rh_now() - rh_tick >= RH_ALIVE_MS) {   /* a screen gone while hidden: drop it, touch nothing */
        rh_browsing = 0; rh_browse_ctrl = NULL; rh_ready = 0; rh_hidden = 0;
    }
    if (mgr != rh_mgr) { rh_forget(); rh_mgr = mgr; }
    rh_tick = rh_now();
    if (*(int32_t *)(mgr + 0x110) != 4 || mgr[0x11C]) { rh_forget(); return 0; }
    rh_ready = 1;
    toggle = InterlockedExchange(&rh_click_req, 0) != 0;
    if (!toggle) toggle = rh_input(RH_BTN_TOGGLE) != 0 || (!rh_can_browse && rh_input(RH_BTN_TOGGLE2) != 0);
    if (rh_hidden) {
        /* browsing: decide / cancel / C belong to the cursor (zone lists, Detail); view only: they show the results */
        if (toggle || (!rh_browsing && (rh_input(RH_BTN_DECIDE) != 0 || rh_input(RH_BTN_CANCEL) != 0 ||
                                        rh_input(RH_BTN_TOGGLE2) != 0)))
            rh_set(0);
        return 1;                               /* hidden, or the press that shows it again: the screen waits */
    }
    if (toggle) { rh_set(1); return 1; }
    return 0;
}

/* replay.c: a rewind closes the result screen at once (state 7 forced), never hidden; also install / tests */
static void rh_reset(void) { rh_forget(); rh_mgr = NULL; }

/* fight::FightResultMgr vf31 (0x14018b000) detour */
static void rh_draw_hook(uint8_t *mgr, void *ctx)
{
    int skip = 0;
    GUARDED("result screen hide", skip = rh_hidden && mgr == rh_mgr && rh_alive());
    if (!skip) rh_draw_orig(mgr, ctx);
}

/* ---- overlay (replay.c's renderer and click handling; window / draw thread) ---------------------------- */

static int rh_overlay_visible(void) { return rh_alive(); }

static void rh_overlay_draw(float mx, float my)
{
    const char *label = rh_hidden ? "SHOW RESULTS  (V)" : "HIDE RESULTS  (V)";
    float th = 28, x1 = 1868, y0 = 1012, y1 = 1060, x0 = x1 - df_text_w(label, th) - 56;
    rp_button(RP_HIT_RESULT, x0, y0, x1, y1, label, th, 1, 0, mx, my);
}

static void rh_overlay_click(void) { if (rh_alive()) InterlockedExchange(&rh_click_req, 1); }

static void install_result_hide(void)
{
    static const uint8_t draw_bytes[] = {0x48, 0x8B, 0xC4, 0x48, 0x89, 0x58, 0x10, 0x48, 0x89, 0x70, 0x18, 0x48, 0x89, 0x78,
                                         0x20, 0x55};
    static const uint8_t input_bytes[] = {0x40, 0x57, 0x48, 0x83, 0xEC, 0x20, 0x80, 0x3D};
    static const uint8_t se_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18,
                                       0x57, 0x41, 0x56, 0x41, 0x57};
    /* browsing undoes the game's fight-end code: check it is the code this file knows */
    static const uint8_t end_cursor[] = {0x48, 0x8B, 0xCE, 0xE8};                     /* 0x1402d4da9 mov rcx, rsi; call anim_ctrl_cursor */
    static const uint8_t end_flags[] = {0x41, 0xB9, 0x04, 0x00, 0x00, 0x00, 0x45, 0x33, 0xC0, 0xBA, 0x02, 0x00, 0x00, 0x00};  /* 0x1402d4db1 */
    static const uint8_t end_active[] = {0x33, 0xD2, 0x48, 0x8B, 0xC8, 0xE8};         /* 0x1402d4d1f xor edx, edx; mov rcx, rax; call */
    static const uint8_t reset_bytes[] = {0x40, 0x56, 0x48, 0x83, 0xEC, 0x20, 0x48, 0x89, 0x5C, 0x24, 0x30, 0x48, 0x8B, 0xF1};
    static const uint8_t flags_bytes[] = {0x48, 0x63, 0xC2, 0x4C, 0x8D, 0x14, 0x81, 0x41, 0x8B, 0x92, 0xD0, 0x00, 0x00, 0x00};
    static const uint8_t field_bytes[] = {0x88, 0x91, 0x20, 0x2B, 0x00, 0x00, 0xC3};
    static const uint8_t getter_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x83, 0xEC, 0x20, 0x48, 0x8B, 0xF9, 0x48, 0x8B, 0x89};
    rh_input = (RhInputFn)RVA(0x14028d190);
    rh_se = (RhSeFn)RVA(0x140077370);
    rh_now = rh_tick_now;
    rh_reset();
    if (!rp_controls || !rp_overlay) { elog("result screen hide: needs the replay result hook and overlay, NOT installed"); return; }
    if (memcmp(RVA(0x14028d190), input_bytes, sizeof input_bytes) != 0 ||
        memcmp(RVA(0x140077370), se_bytes, sizeof se_bytes) != 0) {
        elog("result screen hide: the button check / sound player is not where expected, NOT installed");
        return;
    }
    rh_draw_orig = (RhDrawFn)hook("result screen draw", RVA(0x14018b000), draw_bytes, sizeof draw_bytes, (void *)rh_draw_hook);
    if (!rh_draw_orig) return;
    rh_g.reset = (RhCtrlFn)RVA(0x14015b810);
    rh_g.anim_ctrl = (RhObjFn)RVA(0x14016f500);
    rh_g.anim_cursor = (RhObjFn)RVA(0x14034a010);
    rh_g.anim_field = (RhObjFn)RVA(0x14034a0f0);
    rh_g.ui = (RhGetFn)RVA(0x1400cab80);
    rh_g.detail = (RhObjFn)RVA(0x1401ac980);
    rh_g.flags = (RhFlagsFn)RVA(0x1404ea790);
    rh_g.field = (RhFieldFn)RVA(0x14034d540);
    rh_can_browse = rv_hooked && rv_ctrl_get && rv_cursor_set &&
                    memcmp(RVA(0x1402d4da9), end_cursor, sizeof end_cursor) == 0 &&
                    memcmp(RVA(0x1402d4db1), end_flags, sizeof end_flags) == 0 &&
                    memcmp(RVA(0x1402d4d1f), end_active, sizeof end_active) == 0 &&
                    memcmp(RVA(0x14015b810), reset_bytes, sizeof reset_bytes) == 0 &&
                    memcmp(RVA(0x1404ea790), flags_bytes, sizeof flags_bytes) == 0 &&
                    memcmp(RVA(0x14034d540), field_bytes, sizeof field_bytes) == 0 &&
                    memcmp(RVA(0x14034a010), getter_bytes, sizeof getter_bytes) == 0 &&
                    memcmp(RVA(0x14034a0f0), getter_bytes, sizeof getter_bytes) == 0 &&
                    memcmp(RVA(0x1401ac980), getter_bytes, sizeof getter_bytes) == 0;
    if (!rh_can_browse) elog("result screen hide: no card browsing while hidden (replay browse guards missing or unexpected bytes)");
    rp_rh_frame = rh_frame;
    rp_rh_reset = rh_reset;
    rp_rh_visible = rh_overlay_visible;
    rp_rh_draw = rh_overlay_draw;
    rp_rh_click = rh_overlay_click;
    rp_rh_browsing = rh_browse_now;
    rh_hooked = 1;
    elog("result screen hide: installed (HIDE RESULTS button / V on the Vanguard Point list%s)",
         rh_can_browse ? "; the cursor browses the board while hidden" : "");
}

/* ---- self test ---------------------------------------------------------------------------------------- */

static uint64_t t_rh_clock;
static int t_rh_pressed, t_rh_ids[16], t_rh_n, t_rh_draws, t_rh_updates;
static int t_rh_input(int mask) { return (t_rh_pressed & mask) != 0; }
static uint64_t t_rh_now(void) { return t_rh_clock; }
static int t_rh_se(int id, int restart, float volume, int bank)
{
    if (t_rh_n < 16) t_rh_ids[t_rh_n] = restart == 1 && volume == 1.0f && bank == 0 ? id : -1;
    t_rh_n++;
    return 3;
}
static void t_rh_draw(uint8_t *mgr, void *ctx) { (void)mgr; (void)ctx; t_rh_draws++; }
static void t_rh_result_orig(uint8_t *mgr) { (void)mgr; t_rh_updates++; }

/* browsing fakes: the controller, the anim ctrl's 3D cursor / field marker, the card detail view */
static uint8_t t_rh_ctrl[0xF150], t_rh_game[0x3448], t_rh_ui[0x300], t_rh_ac[0x40], t_rh_cur[0x100], t_rh_fld[0x40];
static uint8_t t_rh_detail[0x40];
static void *t_rh_dvt[0x30];
static int t_rh_resets, t_rh_vf39, t_rh_cursor_n, t_rh_cur_slot, t_rh_cur_zone, t_rh_flag_idx, t_rh_flag_clear, t_rh_flag_bits;
static int t_rh_field_on = -1;
static uint8_t *t_rh_ctrl_get(void) { return t_rh_ctrl; }
static void t_rh_cursor(void *cursor, uint16_t slot, uint16_t zone, int32_t index)
{
    if (cursor == t_rh_ctrl + 0x5908 && index == 0) { t_rh_cur_slot = slot; t_rh_cur_zone = zone; }
    t_rh_cursor_n++;
}
static void t_rh_reset_fn(uint8_t *c) { if (c == t_rh_ctrl) t_rh_resets++; }
static uint8_t *t_rh_anim_ctrl(uint8_t *g) { return g == t_rh_game ? t_rh_ac : NULL; }
static uint8_t *t_rh_anim_cursor(uint8_t *ac) { return ac == t_rh_ac ? t_rh_cur : NULL; }
static uint8_t *t_rh_anim_field(uint8_t *ac) { return ac == t_rh_ac ? t_rh_fld : NULL; }
static uint8_t *t_rh_ui_get(void) { return t_rh_ui; }
static uint8_t *t_rh_detail_of(uint8_t *ui) { return ui == t_rh_ui ? t_rh_detail : NULL; }
static uint8_t t_rh_flags(uint8_t *task, int index, uint8_t clear, int bits)
{
    if (task == t_rh_cur) { t_rh_flag_idx = index; t_rh_flag_clear = clear; t_rh_flag_bits = bits; }
    return 0;
}
static void t_rh_field(uint8_t *field, uint8_t on) { if (field == t_rh_fld) t_rh_field_on = on; }
static void t_rh_detail_close(uint8_t *d) { if (d == t_rh_detail) t_rh_vf39++; }

/* one frame: the result update (through replay.c's hook), then its draw */
static void t_rh_frame(uint8_t *mgr, int pressed)
{
    t_rh_pressed = pressed;
    t_rh_clock += 16;
    rp_result_hook(mgr);
    rh_draw_hook(mgr, NULL);
    t_rh_pressed = 0;
}

static void self_test_result_hide(void)
{
    RhInputFn in0 = rh_input;
    RhSeFn se0 = rh_se;
    uint64_t (*now0)(void) = rh_now;
    RhDrawFn draw0 = rh_draw_orig;
    void (*ro)(uint8_t *) = rp_result_orig;
    RvGetFn get0 = rv_ctrl_get;
    RvCursorSetFn cur0 = rv_cursor_set;
    int skip0 = rp_skip_result, browse0 = rh_can_browse, u, d, n;
    uint8_t *gs = g_test_game;
    uint8_t *mgr = (uint8_t *)calloc(1, 0x4640), *mgr2 = (uint8_t *)calloc(1, 0x4640), *mgr3 = (uint8_t *)calloc(1, 0x4640);
    elog("result screen hide self test");
    CHECK(rh_hooked && rp_rh_frame == rh_frame && rp_rh_draw == rh_overlay_draw && rh_draw_orig != NULL &&
          rp_rh_browsing == rh_browse_now, "result hide: installed (draw 0x14018b000 detoured, replay result hook + overlay wired)");
    CHECK(rh_can_browse && rh_g.reset == (RhCtrlFn)RVA(0x14015b810),
          "result hide: card browsing on (replay browse guards in, the fight-end code and helpers as expected)");
    if (!mgr || !mgr2 || !mgr3 || !rh_hooked) { free(mgr); free(mgr2); free(mgr3); return; }
    rh_input = t_rh_input; rh_se = t_rh_se; rh_now = t_rh_now; rh_draw_orig = t_rh_draw; rp_result_orig = t_rh_result_orig;
    rp_skip_result = 0;
    t_rh_clock = 5000000; t_rh_n = 0; t_rh_draws = 0; t_rh_updates = 0;
    rh_can_browse = 0;                          /* first: view only (no browse guards) */
    rh_reset();

    *(int32_t *)(mgr + 0x110) = 1;              /* the WIN logo: V does nothing */
    t_rh_frame(mgr, RH_BTN_TOGGLE);
    CHECK(!rh_hidden && t_rh_updates == 1 && t_rh_draws == 1 && !rh_overlay_visible(),
          "result hide: before the VP list nothing hides and no button shows");
    *(int32_t *)(mgr + 0x110) = 4; mgr[0x11C] = 1; /* entering state 4 */
    t_rh_frame(mgr, RH_BTN_TOGGLE);
    CHECK(!rh_hidden && t_rh_updates == 2 && !rh_overlay_visible(), "result hide: not while the screen changes state");
    mgr[0x11C] = 0;
    t_rh_frame(mgr, 0);
    CHECK(rh_overlay_visible() && !rh_hidden && t_rh_updates == 3 && t_rh_draws == 3,
          "result hide: on the VP list the button shows; the screen runs and draws");

    t_rh_frame(mgr, RH_BTN_TOGGLE);
    CHECK(rh_hidden && !rh_browsing && t_rh_updates == 3 && t_rh_draws == 3 && t_rh_n == 1 && t_rh_ids[0] == RH_SE_HIDE,
          "result hide: V hides it (no update, no draw that frame, SE_COM_CANCEL)");
    for (u = 0; u < 30; u++) t_rh_frame(mgr, 0);
    CHECK(rh_hidden && t_rh_updates == 3 && t_rh_draws == 3 && rh_overlay_visible(),
          "result hide: hidden = the screen waits and draws nothing; the SHOW button stays");

    t_rh_frame(mgr, RH_BTN_DECIDE);
    CHECK(!rh_hidden && t_rh_updates == 3 && t_rh_draws == 4 && t_rh_n == 2 && t_rh_ids[1] == RH_SE_SHOW,
          "result hide (view only): decide while hidden shows it again and does NOT leave (SE_COM_WINDOW_OPEN)");
    t_rh_frame(mgr, 0);
    CHECK(!rh_hidden && t_rh_updates == 4 && t_rh_draws == 5, "result hide: shown = the screen runs again");

    t_rh_frame(mgr, RH_BTN_TOGGLE2);
    CHECK(rh_hidden, "result hide (view only): C / the other pad face button hides it too");
    t_rh_frame(mgr, RH_BTN_CANCEL);
    CHECK(!rh_hidden && t_rh_updates == 4, "result hide (view only): cancel while hidden shows it again");

    rh_overlay_click();
    t_rh_frame(mgr, 0);
    CHECK(rh_hidden && t_rh_n == 5, "result hide: a click on the button hides it");
    rh_overlay_click();
    t_rh_frame(mgr, 0);
    CHECK(!rh_hidden && t_rh_updates == 4, "result hide: a click on SHOW RESULTS shows it");

    t_rh_frame(mgr, RH_BTN_TOGGLE);             /* hidden, then the screen goes away in state 4 */
    d = t_rh_draws;
    t_rh_clock += RH_ALIVE_MS + 100;
    CHECK(!rh_overlay_visible(), "result hide: a screen killed in state 4 takes its button along");
    rh_overlay_click();
    CHECK(rh_click_req == 0, "result hide: no click is taken without the screen");
    *(int32_t *)(mgr2 + 0x110) = 0;             /* the next fight's result screen */
    t_rh_frame(mgr2, 0);
    CHECK(!rh_hidden && rh_mgr == mgr2 && t_rh_draws == d + 1, "result hide: a new result screen starts shown");

    *(int32_t *)(mgr2 + 0x110) = 4;
    t_rh_frame(mgr2, RH_BTN_TOGGLE);
    CHECK(rh_hidden, "result hide: hidden on the new screen");
    rp_skip_result = 1;                         /* a replay rewind closes the result screen */
    u = t_rh_updates;
    t_rh_frame(mgr2, 0);
    CHECK(!rh_hidden && t_rh_updates == u + 1 && *(int32_t *)(mgr2 + 0x114) == 7,
          "result hide: a replay rewind shows and closes it as before");
    rp_skip_result = 0;

    *(int32_t *)(mgr2 + 0x110) = 5; mgr2[0x11C] = 0;
    t_rh_frame(mgr2, RH_BTN_TOGGLE);
    CHECK(!rh_hidden && !rh_overlay_visible(), "result hide: after the VP list (state 5) nothing hides");

    /* ---- browsing the board while hidden ---- */
    {
        RhCtrlFn reset0 = rh_g.reset;
        RhObjFn ac0 = rh_g.anim_ctrl, acur0 = rh_g.anim_cursor, afld0 = rh_g.anim_field, det0 = rh_g.detail;
        RhGetFn ui0 = rh_g.ui;
        RhFlagsFn fl0 = rh_g.flags;
        RhFieldFn fd0 = rh_g.field;
        memset(t_rh_ctrl, 0, sizeof t_rh_ctrl); memset(t_rh_game, 0, sizeof t_rh_game);
        t_rh_dvt[0x138 / 8] = (void *)t_rh_detail_close;
        *(void ***)t_rh_detail = t_rh_dvt;
        t_rh_resets = t_rh_vf39 = t_rh_cursor_n = 0; t_rh_cur_slot = t_rh_cur_zone = -1;
        t_rh_flag_idx = t_rh_flag_clear = t_rh_flag_bits = -1; t_rh_field_on = -1;
        rh_g.reset = t_rh_reset_fn; rh_g.anim_ctrl = t_rh_anim_ctrl; rh_g.anim_cursor = t_rh_anim_cursor;
        rh_g.anim_field = t_rh_anim_field; rh_g.ui = t_rh_ui_get; rh_g.detail = t_rh_detail_of;
        rh_g.flags = t_rh_flags; rh_g.field = t_rh_field;
        rv_ctrl_get = t_rh_ctrl_get; rv_cursor_set = t_rh_cursor;
        g_test_game = t_rh_game;
        rh_can_browse = 1;
        rh_reset();

        *(int32_t *)(mgr3 + 0x110) = 4;
        t_rh_frame(mgr3, 0);
        CHECK(!rh_browsing && !rv_view_only() && t_rh_resets == 0 && t_rh_ctrl[0x5958] == 0,
              "result browse: nothing touched while the results show");
        t_rh_frame(mgr3, RH_BTN_TOGGLE);
        CHECK(rh_hidden && rh_browsing && t_rh_resets == 1 && t_rh_ctrl[0x5958] == 1 && t_rh_ctrl[RV_CURSOR_ON] == 1 &&
              t_rh_cur_slot == 0 && t_rh_cur_zone == 1,
              "result browse: V -> controller reset (old request gone), on, cursor on my vanguard and on");
        CHECK(t_rh_flag_idx == 2 && t_rh_flag_clear == 1 && t_rh_flag_bits == 4 && t_rh_field_on == 1,
              "result browse: the 3D cursor (flags[2] bit 4 cleared) and the field marker come back");
        CHECK(rv_view_only() && rv_option_allowed() == 0,
              "result browse: replay's view-only guards apply, no option menu (Final Turn / Concede)");
        u = t_rh_updates; n = t_rh_n;
        t_rh_frame(mgr3, RH_BTN_DECIDE);
        t_rh_frame(mgr3, RH_BTN_CANCEL);
        t_rh_frame(mgr3, RH_BTN_TOGGLE2);
        CHECK(rh_hidden && rh_browsing && t_rh_updates == u && t_rh_n == n && t_rh_resets == 1,
              "result browse: decide / cancel / C belong to the cursor (results stay hidden, the screen waits)");
        CHECK(rv_result_browse(), "result browse: replay.c's state guard sees it (keeps the cursor on)");

        t_rh_frame(mgr3, RH_BTN_TOGGLE);
        CHECK(!rh_hidden && !rh_browsing && !rv_view_only() && t_rh_resets == 2 && t_rh_ctrl[0x5958] == 0 &&
              t_rh_ctrl[RV_CURSOR_ON] == 0 && t_rh_vf39 == 1 && t_rh_updates == u,
              "result browse: V again -> lists closed (reset), cursor and controller off, zoom closed; that update skipped");
        CHECK(t_rh_flag_clear == 0 && t_rh_flag_bits == 4 && t_rh_field_on == 0,
              "result browse: 3D cursor and field marker off again, as the fight's end left them");
        rh_overlay_click();
        t_rh_frame(mgr3, 0);
        CHECK(rh_hidden && rh_browsing && t_rh_resets == 3, "result browse: the HIDE RESULTS button browses too");
        rp_skip_result = 1;                     /* a replay rewind while browsing */
        t_rh_frame(mgr3, 0);
        CHECK(!rh_hidden && !rh_browsing && t_rh_resets == 4 && t_rh_ctrl[0x5958] == 0,
              "result browse: a replay rewind switches the cursor off first");
        rp_skip_result = 0;

        *(int32_t *)(mgr3 + 0x110) = 4; mgr3[0x11C] = 0;
        t_rh_frame(mgr3, 0);
        t_rh_frame(mgr3, RH_BTN_TOGGLE);
        n = t_rh_resets;
        t_rh_clock += RH_ALIVE_MS + 100;        /* the fight torn down while browsing */
        CHECK(!rv_view_only() && !rh_overlay_visible(), "result browse: a fight gone while hidden takes the guards along");
        *(int32_t *)(mgr2 + 0x110) = 0;         /* the next fight's result screen */
        t_rh_frame(mgr2, 0);
        CHECK(!rh_browsing && !rh_hidden && t_rh_resets == n, "result browse: ... and the next fight's controller is not touched");

        t_rh_ctrl[0x5958] = 0;
        rh_g.reset = reset0; rh_g.anim_ctrl = ac0; rh_g.anim_cursor = acur0; rh_g.anim_field = afld0;
        rh_g.ui = ui0; rh_g.detail = det0; rh_g.flags = fl0; rh_g.field = fd0;
    }

    rh_input = in0; rh_se = se0; rh_now = now0; rh_draw_orig = draw0; rp_result_orig = ro; rp_skip_result = skip0;
    rv_ctrl_get = get0; rv_cursor_set = cur0; g_test_game = gs;
    rh_can_browse = 0;
    rh_reset();
    rh_can_browse = browse0;
    rh_toggles = 0;
    free(mgr); free(mgr2); free(mgr3);
}
