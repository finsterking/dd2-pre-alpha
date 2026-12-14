/* ---- speed.c: game speed on F3 (tester add-on vt46, user 2026-11-18: "fix our DD2-Speed-Watcher.exe to work with
 * everything") -------------------------------------------------------------------------------------------------------
 * The mod loader's speed control (modloader/native/dd2_modloader.cpp "Game speed control", F5 1x / 2x / 4x / 5x) in the
 * engine, so every install of the author's package + our tester pack has it without the loader or the external
 * DD2-Speed-Watcher.exe (which hooks the same import from outside: do not use both, the speeds would multiply).
 * #included from vgdd2_engine.c after perf.c (uses of_active, elog, GUARDED).
 *
 * - The game times everything through QueryPerformanceCounter (17 call sites, no Sleep pacing), so this exe's import
 *   thunk for it is swapped (found by name: a moved table fails safe). Only this exe's calls see the scaled clock.
 * - A virtual clock accumulated from real deltas: changing the speed never makes time jump, and it never goes back.
 * - F3 (F5 is the author's save-slot panel, saveslots.c) cycles 1x, 2x, 4x, 5x, only while the game window is in front.
 * - Online fights always run at 1x (of_active): their turn timer is wall-clock (FightTimerUI uses QPC, onlinefps.c).
 * - The current speed is shown in the window title ("  >> 4x SPEED <<"), reasserted when the game rewrites its title.
 * No card rules change; the fingerprint does not include it beyond the engine file itself. */

typedef BOOL(WINAPI *SpQpcFn)(LARGE_INTEGER *);
static SpQpcFn sp_real_qpc;
static volatile LONG sp_scale = 1000;            /* 1000 = 1x */
static SRWLOCK sp_lock = SRWLOCK_INIT;
static uint64_t sp_last_real, sp_virtual;
static const LONG sp_steps[] = {1000, 2000, 4000, 5000};

static uint64_t sp_advance(uint64_t real, LONG scale)   /* the virtual clock after a real reading (lock held) */
{
    uint64_t delta;
    if (!sp_last_real) { sp_last_real = sp_virtual = real; return real; }
    delta = real > sp_last_real ? real - sp_last_real : 0;
    sp_last_real = real;
    sp_virtual += delta * (uint64_t)scale / 1000;
    return sp_virtual;
}

static BOOL WINAPI sp_qpc(LARGE_INTEGER *c)
{
    BOOL ok = sp_real_qpc ? sp_real_qpc(c) : FALSE;
    LONG scale = of_active ? 1000 : sp_scale;
    if (!ok || !c) return ok;
    AcquireSRWLockExclusive(&sp_lock);
    c->QuadPart = (LONGLONG)sp_advance((uint64_t)c->QuadPart, scale);
    ReleaseSRWLockExclusive(&sp_lock);
    return ok;
}

static void *sp_patch_import(const char *dll, const char *fn, void *repl)
{
    uint8_t *base = (uint8_t *)GetModuleHandleA(NULL);
    IMAGE_NT_HEADERS64 *nt = (IMAGE_NT_HEADERS64 *)(base + ((IMAGE_DOS_HEADER *)base)->e_lfanew);
    IMAGE_DATA_DIRECTORY dir = nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT];
    IMAGE_IMPORT_DESCRIPTOR *imp;
    if (!dir.VirtualAddress) return NULL;
    for (imp = (IMAGE_IMPORT_DESCRIPTOR *)(base + dir.VirtualAddress); imp->Name; imp++) {
        IMAGE_THUNK_DATA64 *names, *thunks;
        size_t i;
        if (_stricmp((const char *)(base + imp->Name), dll)) continue;
        names = (IMAGE_THUNK_DATA64 *)(base + (imp->OriginalFirstThunk ? imp->OriginalFirstThunk : imp->FirstThunk));
        thunks = (IMAGE_THUNK_DATA64 *)(base + imp->FirstThunk);
        for (i = 0; names[i].u1.AddressOfData; i++) {
            DWORD old;
            void *prev;
            if (IMAGE_SNAP_BY_ORDINAL64(names[i].u1.Ordinal) ||
                strcmp(((IMAGE_IMPORT_BY_NAME *)(base + names[i].u1.AddressOfData))->Name, fn)) continue;
            if (!VirtualProtect(&thunks[i], sizeof thunks[i], PAGE_READWRITE, &old)) return NULL;
            prev = (void *)thunks[i].u1.Function;
            thunks[i].u1.Function = (ULONGLONG)repl;
            VirtualProtect(&thunks[i], sizeof thunks[i], old, &old);
            return prev;
        }
    }
    return NULL;
}

static HWND sp_window(void)
{
    HWND w = NULL;
    DWORD pid;
    while ((w = FindWindowExW(NULL, w, NULL, NULL)) != NULL) {
        GetWindowThreadProcessId(w, &pid);
        if (pid == GetCurrentProcessId() && IsWindowVisible(w) && !GetWindow(w, GW_OWNER)) return w;
    }
    return NULL;
}

static void sp_show(LONG scale)
{
    HWND w = sp_window();
    wchar_t t[320], *mark;
    if (!w || !GetWindowTextW(w, t, 260)) return;
    if ((mark = wcsstr(t, L"      >> ")) != NULL) *mark = 0;       /* our old suffix off, the game's / deckfilter's title kept */
    if (scale != 1000) swprintf_s(t + wcslen(t), 320 - wcslen(t), L"      >> %ldx SPEED <<", scale / 1000);
    SetWindowTextW(w, t);
}

static DWORD WINAPI sp_thread(LPVOID unused)
{
    int was = 0;
    (void)unused;
    for (;;) {
        DWORD owner = 0;
        int down;
        Sleep(40);
        GetWindowThreadProcessId(GetForegroundWindow(), &owner);
        down = owner == GetCurrentProcessId() && (GetAsyncKeyState(VK_F3) & 0x8000);
        if (down && !was) {
            int i;
            LONG next = 1000;
            for (i = 0; i < 4; i++)
                if (sp_steps[i] == sp_scale) next = sp_steps[(i + 1) % 4];
            InterlockedExchange(&sp_scale, next);
            sp_show(next);
            elog("speed: %ldx (F3)%s", next / 1000, of_active ? " - online fight: stays 1x until it ends" : "");
        } else if (!down && sp_scale != 1000) {     /* the game rewrote its title: put the speed back on it */
            HWND w = sp_window();
            wchar_t t[320];
            if (w && GetWindowTextW(w, t, 320) && !wcsstr(t, L"SPEED")) sp_show(sp_scale);
        }
        was = down;
    }
}

static void install_speed(void)
{
    void *prev = sp_patch_import("KERNEL32.dll", "QueryPerformanceCounter", (void *)sp_qpc);
    HANDLE th;
    if (!prev) { elog("speed: no QueryPerformanceCounter import in the exe - F3 speed left out"); return; }
    sp_real_qpc = (SpQpcFn)prev;
    th = CreateThread(NULL, 0, sp_thread, NULL, 0, NULL);
    if (th) CloseHandle(th);
    elog("speed: F3 cycles 1x / 2x / 4x / 5x (online fights stay 1x)");
}

static void self_test_speed(void)
{
    uint64_t a;
    sp_last_real = sp_virtual = 0;
    a = sp_advance(1000, 1000);
    CHECK(a == 1000, "speed: the first reading is the real clock");
    CHECK(sp_advance(1100, 4000) == 1400, "speed: 100 real ticks at 4x = 400");
    CHECK(sp_advance(1050, 4000) == 1400, "speed: a counter going back never moves the clock back");
    CHECK(sp_advance(1150, 1000) == 1500, "speed: back at 1x the clock goes on without a jump");
    sp_last_real = sp_virtual = 0;
}
