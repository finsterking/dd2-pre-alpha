/* ---- full screen with a draw rate above 60 (v10.4.1 / v10.6) -----------------------------------------
 * #included after deckfilter.c (needs its d3d11.h). Why: since v9.2 the draw rate can be above the
 * Refresh Rate option (set-fps 120). settings_apply 0x140083a00 hands it to framework_set_draw_fps
 * 0x140509fe0, which also queues it as the swap chain's refresh rate: refresh_queue 0x140466220 (only
 * caller 0x14050a05e) adds command type 2, run by LgxSystemWin vf5 0x140466410 on the draw thread:
 * GetDesc, and when BufferDesc.RefreshRate.Numerator differs, ResizeTarget with {fps, 1}. WinMain creates
 * the swap chain windowed at a fixed 60 Hz (0x1403a377c), so the vanilla 60 never changes anything; 120
 * makes the draw thread call ResizeTarget while the main thread is still in settings_apply's screen-mode
 * switch (0x14050a090 -> fs_state 0x140466050 = SetFullscreenState). fs_state returns 1 only for S_OK;
 * on anything else the switch rebuilds the request as borderless (0x14050a17e). Result: every start
 * was borderless instead of full screen (the user's screen also has no 120 Hz mode: 60 / 165 only).
 * Fix, only while the draw rate is raised above the option (draw rate 60 / 30 stay vanilla):
 *  - refresh_queue does nothing (no ResizeTarget racing the switch, same as vanilla's no-op 60);
 *  - fs_state (all 4 callers: the screen-mode switch and WM_ACTIVATE / WM_DESTROY in 0x14050a520), when
 *    entering full screen from a window: ResizeTarget to a refresh the screen has (the draw rate if a
 *    mode has it, else the next higher rate, else the highest above 60, else nothing) on the calling
 *    (window) thread right before SetFullscreenState, the order DXGI asks for. If SetFullscreenState
 *    still fails, the old target is put back and it is tried once more before the game's fallback.
 *  - the target-size command keeps that refresh too (after Alt-Tab, see target_size_cb).
 * Already in full screen: left as it is (no mode change from here). */
typedef void (*RefreshQueueFn)(uint8_t *sys, void *hwnd, int hz);
typedef int (*FsStateFn)(uint8_t *sys, void *hwnd, uint8_t enter, void *output);
static RefreshQueueFn refresh_queue_orig;
static FsStateFn fs_state_orig;
static int g_draw_raised;   /* draw rate above the Refresh Rate option (set by draw_fps_cb) */
static int g_fs_hz;         /* refresh for full screen while raised; 0 = leave it to the game */

/* fps itself if the screen has it, else the lowest rate above it, else the highest above 60, else 0 */
static int pick_refresh(const int *hz, int n, int fps)
{
    int i, above = 0, top = 0;
    for (i = 0; i < n; i++) {
        if (hz[i] == fps) return fps;
        if (hz[i] > fps && (!above || hz[i] < above)) above = hz[i];
        if (hz[i] > 60 && hz[i] > top) top = hz[i];
    }
    return above ? above : top;
}

/* refresh rates of the primary screen at its current resolution and colour depth */
static int screen_rates(int *hz, int max)
{
    DEVMODEA cur, m;
    DWORD i;
    int n = 0, j;
    memset(&cur, 0, sizeof cur);
    cur.dmSize = sizeof cur;
    if (!EnumDisplaySettingsA(NULL, ENUM_CURRENT_SETTINGS, &cur)) return 0;
    for (i = 0; n < max; i++) {
        memset(&m, 0, sizeof m);
        m.dmSize = sizeof m;
        if (!EnumDisplaySettingsA(NULL, i, &m)) break;
        if (m.dmPelsWidth != cur.dmPelsWidth || m.dmPelsHeight != cur.dmPelsHeight ||
            m.dmBitsPerPel != cur.dmBitsPerPel || m.dmDisplayFrequency <= 1)
            continue;
        for (j = 0; j < n && hz[j] != (int)m.dmDisplayFrequency; j++) {}
        if (j == n) hz[n++] = (int)m.dmDisplayFrequency;
    }
    return n;
}

/* draw_fps_cb, every settings_apply: fps = the draw rate it passes on */
static void display_draw_rate(int fps)
{
    static int logged = -1;
    int hz[64], n = 0;
    g_draw_raised = fps > 60;
    if (!g_draw_raised) { g_fs_hz = 0; return; }
    n = screen_rates(hz, 64);
    g_fs_hz = pick_refresh(hz, n, fps);
    if (g_fs_hz != logged) {
        elog("draw rate %d: refresh queue skipped, full screen at %d Hz (%d screen rates)", fps, g_fs_hz, n);
        logged = g_fs_hz;
    }
}

static void refresh_queue_hook(uint8_t *sys, void *hwnd, int hz)
{
    if (g_draw_raised) return;   /* the refresh goes with the switch to full screen (fs_state_hook) */
    refresh_queue_orig(sys, hwnd, hz);
}

/* windowed swap chain of hwnd -> ResizeTarget to hz; 1 = done (*sc_out, *old = what to put back) */
static int fs_set_refresh(uint8_t *sys, void *hwnd, int hz, IDXGISwapChain **sc_out, DXGI_MODE_DESC *old)
{
    uint8_t *node = *(uint8_t **)(sys + 0x810);
    IDXGISwapChain *sc;
    DXGI_SWAP_CHAIN_DESC d;
    DXGI_MODE_DESC m;
    BOOL fs = FALSE;
    HRESULT hr;
    while (node && *(void **)(node + 0x10) != hwnd) node = *(uint8_t **)(node + 8);
    if (!node || !(sc = *(IDXGISwapChain **)(node + 0x70))) return 0;
    if (FAILED(sc->lpVtbl->GetFullscreenState(sc, &fs, NULL)) || fs) return 0;
    if (FAILED(sc->lpVtbl->GetDesc(sc, &d))) return 0;
    if (d.BufferDesc.RefreshRate.Numerator == (UINT)hz && d.BufferDesc.RefreshRate.Denominator == 1) return 0;
    m = d.BufferDesc;
    m.RefreshRate.Numerator = (UINT)hz;
    m.RefreshRate.Denominator = 1;
    hr = sc->lpVtbl->ResizeTarget(sc, &m);
    if (FAILED(hr)) {
        elog("full screen: ResizeTarget %ux%u %d Hz failed %#lx", m.Width, m.Height, hz, (unsigned long)hr);
        return 0;
    }
    *sc_out = sc;
    *old = d.BufferDesc;
    return 1;
}

static int fs_state_hook(uint8_t *sys, void *hwnd, uint8_t enter, void *output)
{
    IDXGISwapChain *sc = NULL;
    DXGI_MODE_DESC old;
    int r, moved = 0, hz = g_fs_hz;
    memset(&old, 0, sizeof old);
    if (enter && hz > 0) GUARDED("full screen refresh", moved = fs_set_refresh(sys, hwnd, hz, &sc, &old));
    r = fs_state_orig(sys, hwnd, enter, output);
    if (moved && !r) {
        GUARDED("full screen refresh", sc->lpVtbl->ResizeTarget(sc, &old));
        r = fs_state_orig(sys, hwnd, enter, output);
        elog("full screen at %d Hz failed; at the old %u Hz: %s", hz, old.RefreshRate.Numerator,
             r ? "ok" : "failed (the game goes borderless)");
    } else if (moved) {
        elog("full screen at %d Hz", hz);
    }
    return r;
}

/* Target-size command (type 0) in LgxSystemWin vf5, mid hook 0x140466649 right before its ResizeTarget
 * (draw thread, after the switch): the mode desc at rbp-0x39 is a copy of GetDesc's BufferDesc, so its
 * refresh may be the swap chain's created 60 Hz. WM_ACTIVATE re-enters full screen and queues this command
 * with force = 1 (0x14050a640), which would drop the screen back to 60 Hz after Alt-Tab; while raised the
 * refresh becomes g_fs_hz. In a window ResizeTarget ignores the refresh. */
static int target_size_hooked;

static void target_size_cb(Regs *r)
{
    if (g_draw_raised && g_fs_hz > 0) {
        uint32_t *rate = (uint32_t *)(r->rbp - 0x31);   /* DXGI_MODE_DESC.RefreshRate {Numerator, Denominator} */
        rate[0] = (uint32_t)g_fs_hz;
        rate[1] = 1;
    }
}

static void install_display(void)
{
    static const uint8_t queue_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10,
                                          0x48, 0x89, 0x74, 0x24, 0x18};
    static const uint8_t fs_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18,
                                       0x48, 0x89, 0x7C, 0x24, 0x20};
    static const uint8_t size_bytes[] = {0x89, 0x55, 0xC7, 0x41, 0x8B, 0x46, 0x10, 0x89, 0x45, 0xCB,
                                         0x48, 0x8B, 0x4F, 0x70};
    refresh_queue_orig = (RefreshQueueFn)hook("refresh queue", RVA(0x140466220), queue_bytes, sizeof queue_bytes,
                                              (void *)refresh_queue_hook);
    fs_state_orig = (FsStateFn)hook("full screen state", RVA(0x140466050), fs_bytes, sizeof fs_bytes,
                                    (void *)fs_state_hook);
    target_size_hooked = mid_hook("target size refresh", RVA(0x140466649), size_bytes, sizeof size_bytes, target_size_cb);
}

/* ---- self test: fake swap chain and originals ---- */
static int t_q_calls, t_q_hz, t_fs_calls, t_fs_fail, t_rt_calls, t_fs_full;
static UINT t_rt_hz[4], t_desc_hz;

static void t_queue_orig(uint8_t *sys, void *hwnd, int hz) { (void)sys; (void)hwnd; t_q_calls++; t_q_hz = hz; }
static int t_fs_orig(uint8_t *sys, void *hwnd, uint8_t enter, void *output)
{
    (void)sys; (void)hwnd; (void)enter; (void)output;
    return ++t_fs_calls > t_fs_fail;
}
static HRESULT STDMETHODCALLTYPE t_sc_fsstate(IDXGISwapChain *sc, BOOL *fs, IDXGIOutput **out)
{
    (void)sc;
    if (out) *out = NULL;
    *fs = t_fs_full;
    return S_OK;
}
static HRESULT STDMETHODCALLTYPE t_sc_desc(IDXGISwapChain *sc, DXGI_SWAP_CHAIN_DESC *d)
{
    (void)sc;
    memset(d, 0, sizeof *d);
    d->BufferDesc.Width = 2560;
    d->BufferDesc.Height = 1440;
    d->BufferDesc.RefreshRate.Numerator = t_desc_hz;
    d->BufferDesc.RefreshRate.Denominator = 1;
    return S_OK;
}
static HRESULT STDMETHODCALLTYPE t_sc_resize(IDXGISwapChain *sc, const DXGI_MODE_DESC *m)
{
    (void)sc;
    if (t_rt_calls < 4) t_rt_hz[t_rt_calls] = m->Width == 2560 && m->Height == 1440 ? m->RefreshRate.Numerator : 0;
    t_rt_calls++;
    return S_OK;
}

static void t_fs_run(int hz, int enter, int full, UINT desc_hz, int fail)
{
    t_fs_calls = t_rt_calls = 0;
    memset(t_rt_hz, 0, sizeof t_rt_hz);
    t_fs_full = full;
    t_desc_hz = desc_hz;
    t_fs_fail = fail;
    g_fs_hz = hz;
    {
        static IDXGISwapChainVtbl vt;
        static IDXGISwapChain sc = {&vt};
        uint8_t sys[0x818], node[0x78], other[0x78];
        void *hwnd = (void *)(uintptr_t)0x1234;
        memset(sys, 0, sizeof sys);
        memset(node, 0, sizeof node);
        memset(other, 0, sizeof other);
        vt.GetFullscreenState = t_sc_fsstate;
        vt.GetDesc = t_sc_desc;
        vt.ResizeTarget = t_sc_resize;
        *(uint8_t **)(sys + 0x810) = other;            /* the list: another window first */
        *(void **)(other + 0x10) = (void *)(uintptr_t)0x9999;
        *(uint8_t **)(other + 8) = node;
        *(void **)(node + 0x10) = hwnd;
        *(IDXGISwapChain **)(node + 0x70) = &sc;
        fs_state_hook(sys, hwnd, (uint8_t)enter, NULL);
    }
}

static void self_test_display(void)
{
    static const int laptop[] = {165, 60}, monitor[] = {60, 120, 144}, gaps[] = {60, 144, 165}, plain[] = {60},
                     odd[] = {60, 100};
    RefreshQueueFn q_saved = refresh_queue_orig;
    FsStateFn fs_saved = fs_state_orig;
    int raised_saved = g_draw_raised, hz_saved = g_fs_hz;
    CHECK(pick_refresh(laptop, 2, 120) == 165 && pick_refresh(monitor, 3, 120) == 120 && pick_refresh(gaps, 3, 120) == 144 &&
          pick_refresh(plain, 1, 120) == 0 && pick_refresh(odd, 2, 120) == 100 && pick_refresh(laptop, 2, 240) == 165 &&
          pick_refresh(NULL, 0, 120) == 0,
          "full screen refresh: 120 -> 165 on a 60/165 screen, 120 if it exists, next higher, else highest above 60");
    CHECK(refresh_queue_orig && fs_state_orig && RVA(0x140466220)[0] == 0xFF && RVA(0x140466050)[0] == 0xFF,
          "full screen hooks installed at 0x140466220 / 0x140466050");
    refresh_queue_orig = t_queue_orig;
    fs_state_orig = t_fs_orig;
    t_q_calls = 0;
    g_draw_raised = 0;
    refresh_queue_hook(NULL, NULL, 60);
    g_draw_raised = 1;
    refresh_queue_hook(NULL, NULL, 120);
    CHECK(t_q_calls == 1 && t_q_hz == 60, "refresh queue: vanilla rate passes, a raised draw rate is not queued");
    t_fs_run(165, 1, 0, 60, 0);
    CHECK(t_rt_calls == 1 && t_rt_hz[0] == 165 && t_fs_calls == 1, "full screen: ResizeTarget 165 Hz, then SetFullscreenState");
    t_fs_run(165, 1, 0, 60, 1);
    CHECK(t_rt_calls == 2 && t_rt_hz[0] == 165 && t_rt_hz[1] == 60 && t_fs_calls == 2,
          "full screen: failure -> old 60 Hz target put back, one retry");
    t_fs_run(165, 1, 0, 60, 2);
    CHECK(t_fs_calls == 2, "full screen: second failure is left to the game (borderless)");
    t_fs_run(0, 1, 0, 60, 0);
    CHECK(t_rt_calls == 0 && t_fs_calls == 1, "full screen: draw rate 60 -> untouched");
    t_fs_run(165, 0, 0, 60, 0);
    CHECK(t_rt_calls == 0 && t_fs_calls == 1, "full screen: leaving full screen -> untouched");
    t_fs_run(165, 1, 1, 60, 0);
    CHECK(t_rt_calls == 0 && t_fs_calls == 1, "full screen: already full screen -> untouched");
    t_fs_run(165, 1, 0, 165, 0);
    CHECK(t_rt_calls == 0 && t_fs_calls == 1, "full screen: target already 165 Hz -> no ResizeTarget");
    {
        uint8_t frame[0x40];
        uint32_t *rate = (uint32_t *)(frame + 0x40 - 0x31);
        Regs regs;
        memset(&regs, 0, sizeof regs);
        memset(frame, 0, sizeof frame);
        regs.rbp = (uint64_t)(frame + 0x40);
        rate[0] = 60;
        rate[1] = 1;
        g_draw_raised = 0;
        target_size_cb(&regs);
        CHECK(rate[0] == 60 && regs.resume == 0, "target size: draw rate 60 keeps GetDesc's refresh");
        g_draw_raised = 1;
        g_fs_hz = 165;
        target_size_cb(&regs);
        CHECK(rate[0] == 165 && rate[1] == 1 && regs.resume == 0, "target size: raised -> 165 Hz, stolen bytes still run");
    }
    CHECK(target_size_hooked && RVA(0x140466649)[0] == 0xFF, "target size refresh hooked at 0x140466649");
    refresh_queue_orig = q_saved;
    fs_state_orig = fs_saved;
    g_draw_raised = raised_saved;
    g_fs_hz = hz_saved;
}
