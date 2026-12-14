/* freezewatch.c - v10.6.40 freeze recorder (#included by vgdd2_engine.c after the card modules).
 *
 * Testers report freezes (no crash) in all kinds of fights, with modded and unmodded cards, that a retry does not
 * repeat. This module records where the game is when it happens, into vgdd2_freeze.log next to the DLL (appended,
 * kept across game starts; the engine log itself is kept once more as vgdd2_engine.prev.log by DllMain).
 *
 * Three triggers, all watched by one background thread (fw_thread, every 250 ms):
 *  - HANG: the game loop has not finished a frame for FW_HANG_MS (fw_frame is called from replay.c's game loop
 *    hook rp_loop_cb, once a frame): the main thread is stuck. The watchdog suspends it for a moment, copies its
 *    registers and the top of its stack, resumes it, then unwinds the copy (RtlVirtualUnwind) and also scans it for
 *    return addresses into VGDD2.exe / this DLL (mid-hook stubs have no unwind data). 8 samples 250 ms apart (a loop
 *    shows up as changing addresses inside one function), then one sample of every other thread. A line "frames
 *    again after N s" follows if it was only a long load. Window minimized or gone (shutting down) = not watched.
 *  - STALL: frames run but the fight does not move: the CPU's thinker (FighterThinkAI) has had a decision open for
 *    FW_THINK_MS, or nobody has a decision open and nothing was asked or decided for FW_IDLE_MS while the
 *    fight::Fight task runs its flow (state 3). Not in replays / watched fights (kind 8: they hold decisions).
 *  - Ctrl+F11 (game window in front): a report on demand, for "it looks frozen". A beep says it was written.
 * STALL / Ctrl+F11 reports start with a snapshot made ON the main thread (between two frames): fight task state,
 * turn, phase, the thinkers' open decisions and their ages, the last think events, the FightAnim manager's live
 * acts (class, blocking or not) and unsettled card objects (exactly what anim_busy 0x14034aa60 waits for), the
 * replay module's modes, the engine's fault count. A HANG report has the same snapshot read from the watchdog
 * thread without calling game code.
 *
 * Game facts used (modding/re/names.txt): think_request 0x14014a430 (think, kind) -> bool sets think +0x274 busy,
 * +0x278 kind; think_deliver 0x14014a8c0 (replay.c detour, calls fw_deliver); slot = think +0x280; fight_update
 * 0x1402d4770 = fight::Fight vf28 (+0x118 state, +0x11c next, +0x120 prev, +0x124 change, +0x128 frames); anim_mgr
 * 0x1400c51e0; anim_busy: 32 act slots at ctrl+0x2fd0 (0x18 each: cached object, key a, key b; resolved by
 * 0x1404ea640(cached) / 0x1404ea650(&a, 1)), live = +0xcb == 0, kind hash 0x7762de51 (vf2), non-blocking +0x1a0;
 * card objects at ctrl+0x140 + side*0x1718 + 0x20 + j*0x20 (j < 0xb8), kind hash 0x1eaadd23, card_settled
 * 0x14033fa30. g_game 0x140bfd3f0: +0x6A0 kind, +0x2D48 online, +0x33D8 turn player, +0x33DC turn, +0x33E0 phase.
 * Addresses in the reports: VGDD2.exe as 0x14xxxxxxx (vgre.py func <addr>), this DLL as eng+<offset> (build\dinput8.map
 * of the SAME build), others as module+offset.
 */
#include <tlhelp32.h>

#define FW_HANG_MS     8000      /* no game-loop frame this long: the main thread is stuck */
#define FW_THINK_MS    30000     /* the CPU has had a decision open this long */
#define FW_IDLE_MS     45000     /* nothing asked or decided this long while the fight runs */
#define FW_FRAMES      40        /* unwound frames per sample */
#define FW_SCAN        24        /* return-address candidates per sample */
#define FW_STACK       0x10000   /* bytes of stack copied per sample */
#define FW_THINKERS    6
#define FW_RING        24
#define FW_SNAP        24576

enum { FW_HANG = 1, FW_STALL, FW_KEY };

typedef struct { uint8_t *think; int32_t kind; int open; ULONGLONG t_req, t_del; LONG reqs, dels; } FwThink;
typedef struct { ULONGLONG t; char what; uint8_t *think; int32_t kind; } FwEv;
typedef struct { DWORD64 rip, rsp; DWORD64 pc[FW_FRAMES]; int n; DWORD64 scan[FW_SCAN]; uint32_t scan_off[FW_SCAN]; int ns; int ok; } FwSample;
typedef struct { uint8_t *base; uint32_t size; char name[40]; } FwMod;

static volatile LONG fw_frames;                 /* game-loop frames (fw_frame) */
static volatile ULONGLONG fw_frame_ms;          /* tick of the last one */
static volatile DWORD fw_main_tid;              /* the thread running the game loop */
static uint8_t *volatile fw_app;                /* the game loop's app (+0x158 steps, +0x16c update fps) */
static uint8_t *volatile fw_fight;              /* the fight::Fight task, from its update */
static volatile LONG fw_fight_seen;             /* fw_frames at its last update */
static FwThink fw_th[FW_THINKERS];
static FwEv fw_ring[FW_RING];
static volatile LONG fw_ring_n;
static volatile LONG fw_progress;               /* decisions asked + made */
static volatile ULONGLONG fw_progress_ms;
static int fw_fight_no;
static ULONGLONG fw_fight_ms, fw_start_ms;
static SYSTEMTIME fw_start_st;
static HANDLE fw_log_h = INVALID_HANDLE_VALUE;
static char fw_log_path[MAX_PATH];
static int fw_reports, fw_header_done;
static HMODULE fw_self;
static uint8_t *fw_eng_lo, *fw_eng_hi, *fw_exe_hi;
static int fw_no_thread;                        /* self test: no watchdog thread */
static int fw_hooked;                           /* think_request + fight_update detours */
static volatile LONG fw_snap_req;               /* 0 none, 1 asked, 2 being made on the main thread */
static volatile LONG fw_snap_done;
static char fw_snap[FW_SNAP];
static int fw_snap_len;
static FwMod fw_mods[96];
static int fw_nmods;
static uint8_t fw_stack[FW_STACK];
static const char *fw_test_cls;                 /* self test: the class name fw_rtti answers */
static volatile LONG fw_stop;                   /* never set in the game: the watchdog runs until the process ends */

/* ---- small helpers ------------------------------------------------------------------------------------------- */

static void fw_write(const char *s, int n)
{
    DWORD w;
    if (fw_log_h == INVALID_HANDLE_VALUE && fw_log_path[0]) {
        WIN32_FILE_ATTRIBUTE_DATA a;
        if (GetFileAttributesExA(fw_log_path, GetFileExInfoStandard, &a) && (a.nFileSizeHigh || a.nFileSizeLow > 8u << 20)) {
            char old[MAX_PATH];
            strcpy_s(old, sizeof old, fw_log_path);
            strcpy_s(old + strlen(old) - 4, sizeof old - (strlen(old) - 4), ".old.log");
            MoveFileExA(fw_log_path, old, MOVEFILE_REPLACE_EXISTING);
        }
        fw_log_h = CreateFileA(fw_log_path, FILE_APPEND_DATA, FILE_SHARE_READ | FILE_SHARE_WRITE, NULL, OPEN_ALWAYS,
                               FILE_ATTRIBUTE_NORMAL, NULL);
    }
    if (fw_log_h != INVALID_HANDLE_VALUE && n > 0) WriteFile(fw_log_h, s, (DWORD)n, &w, NULL);
}

static void fw_logf(const char *fmt, ...)
{
    char b[1200];
    int n;
    va_list ap;
    va_start(ap, fmt);
    n = _vsnprintf_s(b, sizeof b - 2, _TRUNCATE, fmt, ap);
    va_end(ap);
    if (n < 0) n = (int)strlen(b);
    b[n++] = '\r'; b[n++] = '\n';
    fw_write(b, n);
}

static void fw_sp(const char *fmt, ...)         /* append a line to the snapshot text */
{
    va_list ap;
    int n;
    if (fw_snap_len >= FW_SNAP - 4) return;
    va_start(ap, fmt);
    n = _vsnprintf_s(fw_snap + fw_snap_len, FW_SNAP - 2 - fw_snap_len, _TRUNCATE, fmt, ap);
    va_end(ap);
    if (n < 0) n = (int)strlen(fw_snap + fw_snap_len);
    fw_snap_len += n;
    fw_snap[fw_snap_len++] = '\r'; fw_snap[fw_snap_len++] = '\n'; fw_snap[fw_snap_len] = 0;
}

static void fw_cat(char *line, size_t cap, const char *fmt, ...)   /* append to a line, truncating */
{
    size_t o = strlen(line);
    va_list ap;
    if (o + 1 >= cap) return;
    va_start(ap, fmt);
    _vsnprintf_s(line + o, cap - o, _TRUNCATE, fmt, ap);
    va_end(ap);
}

/* v10.6.46: time since `then`, 0 when `then` is newer than `now`: the main thread stamps fw_frame_ms /
 * fw_progress_ms / t_req after this thread read the clock, and the unsigned difference wrapped to
 * 18446744073709552 s -> every HANG report before v10.6.46 was false and stalled the game ~2 s */
static ULONGLONG fw_ago(ULONGLONG now, ULONGLONG then) { return now > then ? now - then : 0; }
static double fw_sec(ULONGLONG now, ULONGLONG then) { return then ? (double)fw_ago(now, then) / 1000.0 : -1.0; }

/* ".?AVFighterThinkUser@fight@@" body -> "fight::FighterThinkUser" (templates are copied as they are) */
static void fw_demangle(const char *m, char *out, size_t n)
{
    const char *part[6];
    size_t len[6];
    int k = 0, i;
    out[0] = 0;
    if (m[0] == '?') { strncpy_s(out, n, m, _TRUNCATE); return; }
    while (*m && *m != '@' && k < 6) {
        const char *e = strchr(m, '@');
        if (!e) e = m + strlen(m);
        part[k] = m; len[k] = (size_t)(e - m); k++;
        m = *e ? e + 1 : e;
    }
    for (i = k - 1; i >= 0; i--) {
        size_t o = strlen(out);
        if (o + len[i] + 3 >= n) break;
        memcpy(out + o, part[i], len[i]);
        out[o + len[i]] = 0;
        if (i) strcat_s(out, n, "::");
    }
}

static const char *fw_rtti(const void *obj, char *out, size_t n)
{
    out[0] = 0;
    if (fw_test_cls) { strncpy_s(out, n, fw_test_cls, _TRUNCATE); return out; }
    __try {
        const uint8_t *vt = obj ? *(const uint8_t *const *)obj : NULL;
        const uint8_t *col, *base;
        const char *name;
        if (!vt || vt < g_base || vt >= fw_exe_hi) return out;
        col = *(const uint8_t *const *)(vt - 8);
        if (col < g_base || col >= fw_exe_hi || *(const int32_t *)col != 1) return out;
        base = col - *(const int32_t *)(col + 0x14);
        name = (const char *)(base + *(const int32_t *)(col + 0xC) + 0x10);
        if (strncmp(name, ".?AV", 4) != 0 && strncmp(name, ".?AU", 4) != 0) return out;
        fw_demangle(name + 4, out, n);
    } __except (EXCEPTION_EXECUTE_HANDLER) { out[0] = 0; }
    return out;
}

typedef BOOL (WINAPI *FwEnumModsFn)(HANDLE, HMODULE *, DWORD, LPDWORD);
typedef BOOL (WINAPI *FwModInfoFn)(HANDLE, HMODULE, void *, DWORD);
typedef DWORD (WINAPI *FwModNameFn)(HANDLE, HMODULE, LPSTR, DWORD);
typedef struct { void *base; DWORD size; void *entry; } FwModInfo;   /* = MODULEINFO */

/* Module table for naming addresses, made while the game runs normally (no loader lock taken later) */
static void fw_build_modules(void)
{
    HMODULE k32 = GetModuleHandleA("kernel32.dll"), mods[96];
    FwEnumModsFn en = k32 ? (FwEnumModsFn)GetProcAddress(k32, "K32EnumProcessModules") : NULL;
    FwModInfoFn mi = k32 ? (FwModInfoFn)GetProcAddress(k32, "K32GetModuleInformation") : NULL;
    FwModNameFn mn = k32 ? (FwModNameFn)GetProcAddress(k32, "K32GetModuleBaseNameA") : NULL;
    DWORD need = 0, i, n;
    if (!en || !mi || !mn || !en(GetCurrentProcess(), mods, sizeof mods, &need)) return;
    n = need / sizeof mods[0];
    if (n > 96) n = 96;
    fw_nmods = 0;
    for (i = 0; i < n; i++) {
        FwModInfo info;
        FwMod *m = &fw_mods[fw_nmods];
        if (!mi(GetCurrentProcess(), mods[i], &info, sizeof info)) continue;
        m->base = (uint8_t *)info.base; m->size = info.size;
        if (!mn(GetCurrentProcess(), mods[i], m->name, sizeof m->name)) strcpy_s(m->name, sizeof m->name, "?");
        fw_nmods++;
    }
}

static int fw_in_code(DWORD64 a)               /* VGDD2.exe or this DLL */
{
    return ((uint8_t *)a >= g_base && (uint8_t *)a < fw_exe_hi) || ((uint8_t *)a >= fw_eng_lo && (uint8_t *)a < fw_eng_hi);
}

static void fw_addr(char *b, size_t n, DWORD64 a)
{
    int i;
    if ((uint8_t *)a >= g_base && (uint8_t *)a < fw_exe_hi) {
        _snprintf_s(b, n, _TRUNCATE, "%llx", (unsigned long long)(a - (DWORD64)g_base + 0x140000000ull));
        return;
    }
    if ((uint8_t *)a >= fw_eng_lo && (uint8_t *)a < fw_eng_hi) {
        _snprintf_s(b, n, _TRUNCATE, "eng+%llx", (unsigned long long)(a - (DWORD64)fw_eng_lo));
        return;
    }
    for (i = 0; i < fw_nmods; i++)
        if ((uint8_t *)a >= fw_mods[i].base && (uint8_t *)a < fw_mods[i].base + fw_mods[i].size) {
            _snprintf_s(b, n, _TRUNCATE, "%s+%llx", fw_mods[i].name, (unsigned long long)(a - (DWORD64)fw_mods[i].base));
            return;
        }
    _snprintf_s(b, n, _TRUNCATE, "?%llx", (unsigned long long)a);
}

/* a value on the stack that points right after a call instruction in VGDD2.exe / this DLL */
static int fw_after_call(DWORD64 v)
{
    const uint8_t *p = (const uint8_t *)v;
    if (!fw_in_code(v) || !fw_in_code(v - 8)) return 0;
    __try {
        if (p[-5] == 0xE8) return 1;                                         /* call rel32 */
        if (p[-6] == 0xFF && (p[-5] == 0x15 || (p[-5] & 0xF8) == 0x90)) return 1;   /* call [rip+d32] / [reg+d32] */
        if (p[-3] == 0xFF && (p[-2] & 0xF8) == 0x50) return 1;               /* call [reg+d8] */
        if (p[-2] == 0xFF && (p[-1] & 0xF8) == 0xD0) return 1;               /* call reg */
        if (p[-3] == 0x41 && p[-2] == 0xFF && (p[-1] & 0xF8) == 0xD0) return 1;
        if (p[-4] == 0xFF && p[-3] == 0x54 && p[-2] == 0x24) return 1;       /* call [rsp+d8] */
        if (p[-7] == 0x41 && p[-6] == 0xFF && (p[-5] & 0xF8) == 0x90) return 1;
        if (p[-4] == 0x41 && p[-3] == 0xFF && (p[-2] & 0xF8) == 0x50) return 1;
    } __except (EXCEPTION_EXECUTE_HANDLER) { return 0; }
    return 0;
}

/* One sample of a thread: suspend, copy registers + the top of the stack, resume; then unwind and scan the copy.
   Nothing that can take a lock runs while the thread is suspended (it may hold the heap or loader lock). */
static int fw_sample(DWORD tid, FwSample *s)
{
    HANDLE h;
    CONTEXT c;
    MEMORY_BASIC_INFORMATION mbi;
    size_t len = 0;
    DWORD64 lo, delta;
    int ok;
    memset(s, 0, sizeof *s);
    h = OpenThread(THREAD_SUSPEND_RESUME | THREAD_GET_CONTEXT | THREAD_QUERY_INFORMATION, FALSE, tid);
    if (!h) return 0;
    if (SuspendThread(h) == (DWORD)-1) { CloseHandle(h); return 0; }
    memset(&c, 0, sizeof c);
    c.ContextFlags = CONTEXT_CONTROL | CONTEXT_INTEGER;
    ok = GetThreadContext(h, &c) != 0;
    if (ok && VirtualQuery((void *)c.Rsp, &mbi, sizeof mbi)) {
        len = (size_t)((uint8_t *)mbi.BaseAddress + mbi.RegionSize - (uint8_t *)c.Rsp);
        if (len > FW_STACK) len = FW_STACK;
        __try { memcpy(fw_stack, (void *)c.Rsp, len); } __except (EXCEPTION_EXECUTE_HANDLER) { len = 0; }
    }
    ResumeThread(h);
    CloseHandle(h);
    if (!ok) return 0;
    s->ok = 1; s->rip = c.Rip; s->rsp = c.Rsp;
    lo = c.Rsp; delta = (DWORD64)fw_stack - lo;
    __try {                                     /* unwind on the copy: rsp (and rbp if it points into it) moved */
        CONTEXT u = c;
        int i;
        u.Rsp += delta;
        if (u.Rbp >= lo && u.Rbp < lo + len) u.Rbp += delta;
        for (i = 0; i < FW_FRAMES && u.Rip; i++) {
            DWORD64 pc = u.Rip, base = 0, est = 0;
            void *hd = NULL;
            PRUNTIME_FUNCTION fe;
            s->pc[s->n++] = pc;
            if (u.Rsp < (DWORD64)fw_stack || u.Rsp + 8 > (DWORD64)fw_stack + len) break;
            fe = RtlLookupFunctionEntry(pc, &base, NULL);
            if (!fe) {                          /* leaf, or code without unwind data (hook stubs): stop there */
                char b[48];
                fw_addr(b, sizeof b, pc);
                if (b[0] == '?' || i > 0) break;
                u.Rip = *(DWORD64 *)u.Rsp; u.Rsp += 8;
            } else {
                RtlVirtualUnwind(UNW_FLAG_NHANDLER, base, pc, fe, &u, &hd, &est, NULL);
            }
            if (u.Rbp >= lo && u.Rbp < lo + len) u.Rbp += delta;
        }
    } __except (EXCEPTION_EXECUTE_HANDLER) { }
    __try {                                     /* return addresses into the game / this DLL, nearest first */
        size_t off;
        for (off = 0; off + 8 <= len && off < 0x6000 && s->ns < FW_SCAN; off += 8) {
            DWORD64 v = *(DWORD64 *)(fw_stack + off);
            if (fw_after_call(v)) { s->scan[s->ns] = v; s->scan_off[s->ns] = (uint32_t)off; s->ns++; }
        }
    } __except (EXCEPTION_EXECUTE_HANDLER) { }
    return 1;
}

static void fw_print_sample(const char *label, const FwSample *s, int max_frames)
{
    char line[1400], a[56];
    int i;
    if (!s->ok) { fw_logf("  %s: no sample", label); return; }
    line[0] = 0;
    fw_cat(line, sizeof line, "  %s: frames", label);
    for (i = 0; i < s->n && i < max_frames; i++) { fw_addr(a, sizeof a, s->pc[i]); fw_cat(line, sizeof line, " %s", a); }
    fw_logf("%s", line);
    if (!s->ns) return;
    line[0] = 0;
    fw_cat(line, sizeof line, "    stack scan");
    for (i = 0; i < s->ns; i++) { fw_addr(a, sizeof a, s->scan[i]); fw_cat(line, sizeof line, " %s@%x", a, s->scan_off[i]); }
    fw_logf("%s", line);
}

typedef HRESULT (WINAPI *FwThreadDescFn)(HANDLE, PWSTR *);

static void fw_other_threads(void)
{
    HANDLE snap = CreateToolhelp32Snapshot(TH32CS_SNAPTHREAD, 0);
    THREADENTRY32 te;
    DWORD me = GetCurrentThreadId(), pid = GetCurrentProcessId();
    FwThreadDescFn desc = (FwThreadDescFn)GetProcAddress(GetModuleHandleA("kernel32.dll"), "GetThreadDescription");
    int count = 0;
    if (snap == INVALID_HANDLE_VALUE) return;
    te.dwSize = sizeof te;
    if (Thread32First(snap, &te)) {
        do {
            FwSample s;
            char label[96], name[48] = "";
            if (te.th32OwnerProcessID != pid || te.th32ThreadID == me || te.th32ThreadID == fw_main_tid) continue;
            if (++count > 48) break;
            if (desc) {
                HANDLE h = OpenThread(THREAD_QUERY_LIMITED_INFORMATION, FALSE, te.th32ThreadID);
                PWSTR w = NULL;
                if (h && SUCCEEDED(desc(h, &w)) && w) {
                    WideCharToMultiByte(CP_UTF8, 0, w, -1, name, sizeof name, NULL, NULL);
                    LocalFree(w);
                }
                if (h) CloseHandle(h);
            }
            _snprintf_s(label, sizeof label, _TRUNCATE, "thread %lu%s%s", te.th32ThreadID, name[0] ? " " : "", name);
            fw_sample(te.th32ThreadID, &s);
            s.ns = s.ns > 8 ? 8 : s.ns;
            fw_print_sample(label, &s, 14);
        } while (Thread32Next(snap, &te));
    }
    CloseHandle(snap);
}

/* GUARDED's filter (vgdd2_engine.c guard_filter): one line per fault, at most 20 a fight, in both logs. Runs while
   the exception is dispatched (before the block is left), on the faulting thread. */
static void fw_fault(const char *name, EXCEPTION_POINTERS *ep)
{
    char a[56] = "?", ret[56] = "?", line[300];
    uint8_t *g = NULL;
    int turn = -1, phase = -1;
    DWORD code = 0;
    __try {
        code = ep->ExceptionRecord->ExceptionCode;
        fw_addr(a, sizeof a, (DWORD64)ep->ExceptionRecord->ExceptionAddress);
        fw_addr(ret, sizeof ret, *(DWORD64 *)ep->ContextRecord->Rsp);
        g = *(uint8_t **)RVA(0x140bfd3f0);
        if (g) { turn = TURN_NO(g); phase = PHASE(g); }
    } __except (EXCEPTION_EXECUTE_HANDLER) { }
    _snprintf_s(line, sizeof line, _TRUNCATE, "FAULT in %s (code %#lx at %s, [rsp] %s; fight #%d turn %d phase %d): skipped",
                name, code, a, ret, fw_fight_no, turn, phase);
    elog("%s", line);
    if (fw_log_path[0]) {
        SYSTEMTIME st;
        GetLocalTime(&st);
        if (!fw_header_done) {
            fw_logf("\r\n======== game started %04u-%02u-%02u %02u:%02u:%02u, engine v%s ========", fw_start_st.wYear,
                    fw_start_st.wMonth, fw_start_st.wDay, fw_start_st.wHour, fw_start_st.wMinute, fw_start_st.wSecond, ENGINE_VERSION);
            fw_header_done = 1;
        }
        fw_logf("%02u:%02u:%02u %s", st.wHour, st.wMinute, st.wSecond, line);
    }
}

/* ---- think bookkeeping (main thread) ------------------------------------------------------------------------- */

static FwThink *fw_slot(uint8_t *think)
{
    int i, pick = -1;
    ULONGLONG oldest = ~0ull;
    for (i = 0; i < FW_THINKERS; i++) if (fw_th[i].think == think) return &fw_th[i];
    for (i = 0; i < FW_THINKERS; i++) {
        ULONGLONG last = fw_th[i].t_req > fw_th[i].t_del ? fw_th[i].t_req : fw_th[i].t_del;
        if (!fw_th[i].think) { pick = i; break; }
        if (last < oldest) { oldest = last; pick = i; }
    }
    memset(&fw_th[pick], 0, sizeof fw_th[pick]);
    fw_th[pick].think = think;
    return &fw_th[pick];
}

static void fw_event(uint8_t *think, int32_t kind, char what)
{
    ULONGLONG now = GetTickCount64();
    FwThink *t = fw_slot(think);
    LONG k = InterlockedIncrement(&fw_ring_n) - 1;
    FwEv *e = &fw_ring[k % FW_RING];
    e->t = now; e->what = what; e->think = think; e->kind = kind;
    if (what == 'R') { t->open = 1; t->kind = kind; t->t_req = now; t->reqs++; }
    else { t->open = 0; t->t_del = now; t->dels++; }
    fw_progress_ms = now;
    InterlockedIncrement(&fw_progress);
}

/* replay.c's think_deliver detour: every decision of every thinker */
static void fw_deliver(uint8_t *think)
{
    GUARDED("freeze watch deliver", fw_event(think, *(int32_t *)(think + 0x278), 'D'));
}

typedef uint64_t (*FwReqFn)(uint8_t *think, int64_t kind, void *a3, void *a4);
static FwReqFn fw_req_orig;
static uint64_t fw_req_hook(uint8_t *think, int64_t kind, void *a3, void *a4)
{
    uint64_t r = fw_req_orig(think, kind, a3, a4);
    if ((uint8_t)r) GUARDED("freeze watch request", fw_event(think, (int32_t)kind, 'R'));
    return r;
}

typedef uint64_t (*FwUpdFn)(uint8_t *task, void *a2, void *a3, void *a4);
static FwUpdFn fw_fight_orig;
static uint64_t fw_fight_hook(uint8_t *task, void *a2, void *a3, void *a4)
{
    fw_fight = task;
    fw_fight_seen = fw_frames;
    return fw_fight_orig(task, a2, a3, a4);
}

/* engine_fight_reset (every fight setup) */
static void fw_fight_reset(void)
{
    memset(fw_th, 0, sizeof fw_th);
    fw_ring_n = 0;
    fw_fight_no++;
    fw_fight_ms = fw_progress_ms = GetTickCount64();
}

/* ---- the snapshot ---------------------------------------------------------------------------------------------- */

typedef uint8_t *(*FwGetFn)(void);
typedef uint8_t *(*FwRes1Fn)(void *cached);
typedef uint8_t *(*FwRes2Fn)(void *key, uint8_t flag);
typedef uint8_t (*FwKindFn)(void *obj, uint32_t hash);
typedef uint8_t (*FwBusyFn)(void *ctrl, uint8_t acts);
typedef uint8_t (*FwSettledFn)(void *obj);

static uint8_t *fw_resolve(uint8_t *slot)       /* slot +0 cached object, +8 / +0x10 key (as anim_busy) */
{
    uint8_t *o = NULL;
    __try {
        if (*(void **)slot) o = ((FwRes1Fn)RVA(0x1404ea640))(*(void **)slot);
        if (!o && *(void **)(slot + 8) && *(void **)(slot + 0x10)) o = ((FwRes2Fn)RVA(0x1404ea650))(slot + 8, 1);
    } __except (EXCEPTION_EXECUTE_HANDLER) { o = NULL; }
    return o;
}

static uint8_t fw_is_kind(uint8_t *o, uint32_t hash)
{
    __try { return (*(FwKindFn *)(*(uint8_t **)o + 0x10))(o, hash); } __except (EXCEPTION_EXECUTE_HANDLER) { return 0; }
}

static void fw_anim_census(void)                /* main thread only: calls the game's own lookups */
{
    uint8_t *ctrl = NULL;
    int i, side, j, unsettled = 0, live = 0;
    char cls[96];
    __try { ctrl = ((FwGetFn)RVA(0x1400c51e0))(); } __except (EXCEPTION_EXECUTE_HANDLER) { ctrl = NULL; }
    if (!ctrl) { fw_sp("FightAnim manager: none"); return; }
    __try {
        fw_sp("FightAnim manager %p: anim_busy(acts) %u, anim_busy(cards only) %u", (void *)ctrl,
              ((FwBusyFn)RVA(0x14034aa60))(ctrl, 1), ((FwBusyFn)RVA(0x14034aa60))(ctrl, 0));
    } __except (EXCEPTION_EXECUTE_HANDLER) { fw_sp("FightAnim manager %p: anim_busy faulted", (void *)ctrl); }
    for (i = 0; i < 32; i++) {
        uint8_t *o = fw_resolve(ctrl + 0x2FD0 + i * 0x18);
        if (!o) continue;
        live++;
        __try {
            uint8_t k = fw_is_kind(o, 0x7762de51);
            int32_t *v = (int32_t *)(o + 0x110);
            fw_sp("  act slot %2d %s %p: ca %u cb %u nonblocking %u%s | +110: %d %d %d %d %d %d %d %d", i,
                  fw_rtti(o, cls, sizeof cls), (void *)o, o[0xCA], o[0xCB], o[0x1A0],
                  (k && !o[0xCB] && !o[0x1A0]) ? " BLOCKING" : "", v[0], v[1], v[2], v[3], v[4], v[5], v[6], v[7]);
        } __except (EXCEPTION_EXECUTE_HANDLER) { fw_sp("  act slot %2d %p: unreadable", i, (void *)o); }
    }
    if (!live) fw_sp("  no live anim acts");
    for (side = 0; side < 2; side++)
        for (j = 0; j < 0xB8; j++) {
            uint8_t *o = fw_resolve(ctrl + 0x140 + side * 0x1718 + 0x20 + j * 0x20);
            if (!o) continue;
            __try {
                if (o[0xCB] || !fw_is_kind(o, 0x1eaadd23) || ((FwSettledFn)RVA(0x14033fa30))(o)) continue;
                if (++unsettled <= 12)
                    fw_sp("  unsettled card object side %d slot %d %s %p: +614 %d +618 %d", side, j,
                          fw_rtti(o, cls, sizeof cls), (void *)o, *(int32_t *)(o + 0x614), *(int32_t *)(o + 0x618));
            } __except (EXCEPTION_EXECUTE_HANDLER) { }
        }
    fw_sp("  unsettled card objects: %d", unsettled);
}

static void fw_snapshot(int on_main)
{
    ULONGLONG now = GetTickCount64();
    uint8_t *g = NULL, *f = fw_fight, *app = fw_app;
    char cls[96];
    int i;
    LONG n;
    fw_snap_len = 0; fw_snap[0] = 0;
    fw_sp("snapshot made %s", on_main ? "on the main thread" : "from the watchdog thread (main thread not answering)");
    __try {
        g = *(uint8_t **)RVA(0x140bfd3f0);
        fw_sp("fight #%d of this game, %.1f s since its setup; decisions asked + made: %ld, last %.1f s ago",
              fw_fight_no, fw_sec(now, fw_fight_ms), fw_progress, fw_sec(now, fw_progress_ms));
        if (g)
            fw_sp("FightMgr %p: kind %d, online %#x, turn %d (player %u), phase %d", (void *)g, *(int32_t *)(g + 0x6A0),
                  *(uint32_t *)(g + 0x2D48), TURN_NO(g), TURN_PLAYER(g), PHASE(g));
        else
            fw_sp("FightMgr: none (not in a fight)");
        if (f && fw_frames - fw_fight_seen < 240)
            fw_sp("Fight task %p: state %d, next %d, prev %d, change %u, frames in state %d", (void *)f,
                  *(int32_t *)(f + 0x118), *(int32_t *)(f + 0x11C), *(int32_t *)(f + 0x120), f[0x124], *(int32_t *)(f + 0x128));
        else
            fw_sp("Fight task: not updating (last update %ld frames ago)", f ? fw_frames - fw_fight_seen : -1);
        if (app)
            fw_sp("game loop: %ld frames, steps this frame %d, update fps %.0f, max catch-up %d", fw_frames,
                  *(int32_t *)(app + 0x158), *(float *)(app + 0x16C), *(int32_t *)(app + 0x168));
        fw_sp("replay module: mode %d, paused %d, speed %d, seek %d (fast %d), turbo %d, cmd %ld, live %d, step x%d, held fps %.0f",
              rp_mode, rp_paused, rp_speed, rp_seek_kind, rp_seek_fast, rp_turbo, rp_cmd, rp_live, rp_loop_k, rp_fps_saved);
        fw_sp("engine faults so far: %d (FAULT lines in vgdd2_engine.log); engine history records held back: %s",
              g_faults, g_hist_skip_turn >= 0 ? "yes, a list got nearly full this fight" : "never");
        for (i = 0; i < FW_THINKERS; i++) {
            FwThink *t = &fw_th[i];
            if (!t->think) continue;
            __try {
                fw_sp("thinker %p %s slot %u: busy %u, kind %d | open %d (kind %d, %.1f s ago), last made %.1f s ago, asked %ld made %ld",
                      (void *)t->think, fw_rtti(t->think, cls, sizeof cls), *(uint16_t *)(t->think + 0x280),
                      t->think[0x274], *(int32_t *)(t->think + 0x278), t->open, t->kind, fw_sec(now, t->t_req),
                      fw_sec(now, t->t_del), t->reqs, t->dels);
            } __except (EXCEPTION_EXECUTE_HANDLER) { fw_sp("thinker %p: unreadable", (void *)t->think); }
        }
        n = fw_ring_n;
        if (n) {
            LONG k = n > FW_RING ? n - FW_RING : 0;
            char line[1400];
            line[0] = 0;
            fw_cat(line, sizeof line, "last think events (s ago, R asked / D made, slot/kind):");
            for (; k < n; k++) {
                FwEv *e = &fw_ring[k % FW_RING];
                uint16_t slot = 0xFFFF;
                __try { slot = *(uint16_t *)(e->think + 0x280); } __except (EXCEPTION_EXECUTE_HANDLER) { }
                fw_cat(line, sizeof line, " %.1f%c%u/%d", fw_sec(now, e->t), e->what, slot, e->kind);
            }
            fw_sp("%s", line);
        }
    } __except (EXCEPTION_EXECUTE_HANDLER) { fw_sp("(snapshot faulted)"); }
    if (on_main) {
        __try {                                 /* what voice_wait_busy 0x14016c350 waits for */
            fw_sp("voices playing: %d", ((int (*)(void))RVA(0x140077780))());
        } __except (EXCEPTION_EXECUTE_HANDLER) { fw_sp("voices playing: unreadable"); }
    }
    if (on_main && g) fw_anim_census();
}

/* ---- main thread: once a frame (replay.c rp_loop_cb) ----------------------------------------------------------- */

static void fw_frame(uint8_t *app)
{
    fw_app = app;
    if (!fw_main_tid) fw_main_tid = GetCurrentThreadId();
    InterlockedIncrement(&fw_frames);
    fw_frame_ms = GetTickCount64();
    if (fw_snap_req == 1 && InterlockedCompareExchange(&fw_snap_req, 2, 1) == 1) {
        GUARDED("freeze watch snapshot", fw_snapshot(1));
        fw_snap_done = 1;
        fw_snap_req = 0;
    }
}

/* ---- reports (watchdog thread) ----------------------------------------------------------------------------------- */

static const char *fw_why_name(int why) { return why == FW_HANG ? "HANG" : why == FW_STALL ? "STALL" : "Ctrl+F11"; }

static void fw_report(int why, const char *reason)
{
    SYSTEMTIME st;
    ULONGLONG now = GetTickCount64();
    int i, snap = 0;                            /* 0 made here, 1 made on the main thread, 2 none */
    GetLocalTime(&st);
    fw_reports++;
    if (!fw_header_done) {
        fw_logf("\r\n======== game started %04u-%02u-%02u %02u:%02u:%02u, engine v%s ========", fw_start_st.wYear,
                fw_start_st.wMonth, fw_start_st.wDay, fw_start_st.wHour, fw_start_st.wMinute, fw_start_st.wSecond, ENGINE_VERSION);
        fw_header_done = 1;
    }
    fw_logf("\r\n---- report %d: %s at %02u:%02u:%02u (game up %.0f s): %s", fw_reports, fw_why_name(why), st.wHour,
            st.wMinute, st.wSecond, fw_sec(now, fw_start_ms), reason);
    fw_logf("main thread %lu: last game-loop frame %.1f s ago (%ld frames so far)", fw_main_tid, fw_sec(now, fw_frame_ms), fw_frames);
    if (why != FW_HANG) {                       /* the main thread runs: let it make the snapshot between frames */
        fw_snap_done = 0;
        InterlockedExchange(&fw_snap_req, 1);
        for (i = 0; i < 30 && !fw_snap_done; i++) Sleep(100);
        if (fw_snap_done) snap = 1;
        else if (InterlockedCompareExchange(&fw_snap_req, 0, 1) == 1) snap = 0;   /* not started: withdrawn */
        else {                                  /* started: give it time to finish, never write over it */
            for (i = 0; i < 30 && !fw_snap_done; i++) Sleep(100);
            snap = fw_snap_done ? 1 : 2;
        }
    }
    if (snap == 0) fw_snapshot(0);
    if (snap != 2) fw_write(fw_snap, fw_snap_len);
    else fw_logf("(the main thread started the snapshot but did not finish it in 6 s)");
    for (i = 0; i < (why == FW_HANG ? 8 : 4); i++) {
        FwSample s;
        char label[40];
        if (i) Sleep(250);
        _snprintf_s(label, sizeof label, _TRUNCATE, "main sample %d", i + 1);
        fw_sample(fw_main_tid, &s);
        fw_print_sample(label, &s, FW_FRAMES);
    }
    fw_other_threads();
    fw_logf("---- end of report %d", fw_reports);
    if (why != FW_HANG) elog("freeze watch: report %d (%s) written to vgdd2_freeze.log: %s", fw_reports, fw_why_name(why), reason);
    if (why == FW_KEY) MessageBeep(MB_OK);
}

static int fw_is_cpu(uint8_t *think)
{
    char cls[96];
    fw_rtti(think, cls, sizeof cls);
    return strstr(cls, "FighterThinkAI") != NULL;
}

/* why the fight looks stuck, or NULL */
static const char *fw_stall_reason(ULONGLONG now, char *buf, size_t n)
{
    uint8_t *f = fw_fight, *g;
    int i, open = 0;
    if (!f || fw_frames - fw_fight_seen > 120) return NULL;
    __try {
        g = game();
        if (!g || *(int32_t *)(g + 0x6A0) == 8 || *(int32_t *)(f + 0x118) != 3) return NULL;
    } __except (EXCEPTION_EXECUTE_HANDLER) { return NULL; }
    for (i = 0; i < FW_THINKERS; i++) {
        FwThink *t = &fw_th[i];
        if (!t->think || !t->open) continue;
        open++;
        if (fw_is_cpu(t->think) && fw_ago(now, t->t_req) >= FW_THINK_MS) {
            _snprintf_s(buf, n, _TRUNCATE, "the CPU has had decision kind %d open for %.0f s", t->kind, fw_sec(now, t->t_req));
            return buf;
        }
    }
    if (!open && fw_ago(now, fw_progress_ms) >= FW_IDLE_MS) {
        _snprintf_s(buf, n, _TRUNCATE, "nothing was asked or decided for %.0f s while the fight runs", fw_sec(now, fw_progress_ms));
        return buf;
    }
    return NULL;
}

static DWORD WINAPI fw_thread(LPVOID unused)
{
    int key_was = 0, hang = 0, hang_again = 0;
    LONG stall_at = -1;
    ULONGLONG hang_from = 0, hang_next = 0, mods_at = 0;
    (void)unused;
    while (!fw_stop) {
        ULONGLONG now;
        int key;
        Sleep(250);
        now = GetTickCount64();
        if (!fw_frames) continue;               /* the game loop has not started */
        if (now - fw_start_ms > 20000 && fw_ago(now, fw_frame_ms) < 1000 && now - mods_at >= 60000) {
            fw_build_modules();                 /* module names, refreshed only while the game runs normally */
            mods_at = now;
        }
        __try {
            HWND fg = GetForegroundWindow();
            DWORD pid = 0;
            if (fg) GetWindowThreadProcessId(fg, &pid);
            key = pid == GetCurrentProcessId() && (GetAsyncKeyState(VK_CONTROL) & 0x8000) && (GetAsyncKeyState(VK_F11) & 0x8000);
            if (key && !key_was) fw_report(FW_KEY, "asked for with Ctrl+F11");
            key_was = key;
            if (fw_ago(now, fw_frame_ms) >= FW_HANG_MS && !(df_hwnd && (IsIconic(df_hwnd) || !IsWindow(df_hwnd)))) {
                if (!hang) {
                    char why[96];
                    hang = 1; hang_again = 0; hang_from = fw_frame_ms; hang_next = now + 30000;
                    _snprintf_s(why, sizeof why, _TRUNCATE, "no game-loop frame for %.1f s", fw_sec(now, fw_frame_ms));
                    fw_report(FW_HANG, why);
                } else if (now >= hang_next && hang_again < 3) {
                    FwSample s;
                    int i;
                    hang_again++; hang_next = now + 30000;
                    fw_logf("still no frame after %.0f s:", fw_sec(now, hang_from));
                    for (i = 0; i < 3; i++) {
                        char label[40];
                        if (i) Sleep(250);
                        _snprintf_s(label, sizeof label, _TRUNCATE, "main sample %d", i + 1);
                        fw_sample(fw_main_tid, &s);
                        fw_print_sample(label, &s, FW_FRAMES);
                    }
                }
            } else if (hang && fw_ago(now, fw_frame_ms) < 1000) {
                fw_logf("frames again after %.1f s (a long wait, not a hang)", (double)(fw_frame_ms - hang_from) / 1000.0);
                elog("freeze watch: the main thread finished no frame for %.1f s (vgdd2_freeze.log)", (double)(fw_frame_ms - hang_from) / 1000.0);
                hang = 0;
            }
            if (!hang && stall_at != fw_progress) {
                char why[160];
                const char *r = fw_stall_reason(now, why, sizeof why);
                if (r) { stall_at = fw_progress; fw_report(FW_STALL, r); }
            }
        } __except (EXCEPTION_EXECUTE_HANDLER) { }
    }
    return 0;
}

static void install_freeze_watch(void)
{
    static const uint8_t req_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x83, 0xEC, 0x20,
                                        0x80, 0xB9, 0x74, 0x02, 0x00, 0x00, 0x00};   /* think_request 0x14014a430 */
    static const uint8_t upd_bytes[] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x50, 0x80, 0xB9, 0x78, 0x01, 0x00, 0x00,
                                        0x00, 0x48, 0x8B, 0xD9};                     /* fight_update 0x1402d4770 */
    IMAGE_NT_HEADERS *nt = (IMAGE_NT_HEADERS *)(g_base + ((IMAGE_DOS_HEADER *)g_base)->e_lfanew);
    HMODULE self = NULL;
    fw_exe_hi = g_base + nt->OptionalHeader.SizeOfImage;
    if (GetModuleHandleExA(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
                           (LPCSTR)(void *)install_freeze_watch, &self) && self) {
        IMAGE_NT_HEADERS *en = (IMAGE_NT_HEADERS *)((uint8_t *)self + ((IMAGE_DOS_HEADER *)self)->e_lfanew);
        fw_self = self;
        fw_eng_lo = (uint8_t *)self; fw_eng_hi = fw_eng_lo + en->OptionalHeader.SizeOfImage;
        if (GetModuleFileNameA(self, fw_log_path, MAX_PATH)) {
            char *slash = strrchr(fw_log_path, '\\');
            if (slash) strcpy_s(slash + 1, MAX_PATH - (slash + 1 - fw_log_path), "vgdd2_freeze.log");
            else fw_log_path[0] = 0;
        }
    }
    fw_start_ms = fw_progress_ms = GetTickCount64();
    GetLocalTime(&fw_start_st);
    fw_req_orig = (FwReqFn)hook("freeze watch: think request", RVA(0x14014a430), req_bytes, sizeof req_bytes, (void *)fw_req_hook);
    fw_fight_orig = (FwUpdFn)hook("freeze watch: fight update", RVA(0x1402d4770), upd_bytes, sizeof upd_bytes, (void *)fw_fight_hook);
    fw_hooked = fw_req_orig && fw_fight_orig;
    if (!fw_no_thread) {
        HANDLE t;
        fw_write("", 0);                        /* opens (creates) vgdd2_freeze.log now: one handle, no race */
        t = CreateThread(NULL, 0, fw_thread, NULL, 0, NULL);
        if (t) CloseHandle(t);
        elog("freeze watch: %s; reports go to %s (Ctrl+F11 = report now)", t ? "on" : "thread NOT started",
             fw_log_path[0] ? fw_log_path : "(no path)");
    }
}

/* ---- self test ---------------------------------------------------------------------------------------------- */

static volatile LONG fw_test_stop;
static __declspec(noinline) DWORD WINAPI fw_test_spin(LPVOID p)
{
    volatile LONG *stop = (volatile LONG *)p;
    volatile uint8_t pad[256];                  /* a stack frame, so the function has unwind data */
    pad[0] = 1;
    while (!*stop) { pad[1]++; YieldProcessor(); }
    return pad[0];
}

static void self_test_freeze_watch(void)
{
    char b[96];
    ULONGLONG now = GetTickCount64();
    static uint8_t fight[0x200], think[0x300], gm[0x3400];
    uint8_t *saved_game = g_test_game;
    elog("self test: freeze watch (v10.6.40)");
    CHECK(fw_hooked && RVA(0x14014a430)[0] == 0xFF && RVA(0x1402d4770)[0] == 0xFF, "freeze watch: think request + fight update hooked");
    fw_demangle("FighterThinkUser@fight@@", b, sizeof b);
    CHECK(strcmp(b, "fight::FighterThinkUser") == 0, "freeze watch: class names read as fight::FighterThinkUser");
    fw_addr(b, sizeof b, (DWORD64)(g_base + 0x31bdb2));
    CHECK(strcmp(b, "14031bdb2") == 0, "freeze watch: game addresses printed as the exe's own (vgre) addresses");
    fw_addr(b, sizeof b, (DWORD64)fw_eng_lo + 0x1234);
    CHECK(strcmp(b, "eng+1234") == 0, "freeze watch: DLL addresses printed as eng+offset");
    /* v10.6.46: a frame stamped after this thread read the clock is "0 s ago", not 18446744073709552 s */
    CHECK(fw_ago(1000, 1016) == 0 && fw_ago(9016, 1016) == 8000 && fw_sec(1000, 1016) == 0.0,
          "freeze watch: a stamp newer than the clock reads as 0 s ago (no false HANG)");
    CHECK(!(fw_ago(1000, 1016) >= FW_HANG_MS) && fw_ago(1000 + FW_HANG_MS, 1000) >= FW_HANG_MS,
          "freeze watch: HANG only after FW_HANG_MS without a frame");
    {                                           /* a sample of a spinning thread unwinds to its thread start */
        DWORD tid = 0;
        HANDLE t;
        FwSample s;
        DWORD64 base = 0;
        PRUNTIME_FUNCTION fe = RtlLookupFunctionEntry((DWORD64)(void *)fw_test_spin, &base, NULL);
        fw_test_stop = 0;
        t = CreateThread(NULL, 0, fw_test_spin, (LPVOID)&fw_test_stop, 0, &tid);
        Sleep(50);
        fw_build_modules();
        fw_sample(tid, &s);
        fw_test_stop = 1;
        if (t) { WaitForSingleObject(t, 2000); CloseHandle(t); }
        CHECK(s.ok && fe && s.rip >= base + fe->BeginAddress && s.rip < base + fe->EndAddress,
              "freeze watch: a thread sample's top frame is the function it runs");
        CHECK(s.n >= 3, "freeze watch: the sample unwinds past it (thread start frames)");
        elog("  spin sample: %d frames, %d scan hits", s.n, s.ns);
    }
    /* bookkeeping and stall rules (fake objects; class names forced) */
    fw_fight_reset();
    fw_event(think, 3, 'R');
    CHECK(fw_th[0].think == think && fw_th[0].open && fw_th[0].kind == 3, "freeze watch: a request is noted open");
    *(int32_t *)(think + 0x278) = 3;
    fw_deliver(think);
    CHECK(!fw_th[0].open && fw_th[0].dels == 1 && fw_progress >= 2, "freeze watch: the decision closes it");
    g_test_game = gm;
    *(int32_t *)(gm + 0x6A0) = 0;
    *(int32_t *)(fight + 0x118) = 3;
    fw_fight = fight; fw_fight_seen = fw_frames;
    fw_test_cls = "fight::FighterThinkAI";
    fw_event(think, 5, 'R');
    fw_th[0].t_req = now - FW_THINK_MS - 1000;
    CHECK(fw_stall_reason(now, b, sizeof b) != NULL, "freeze watch: the CPU thinking 30 s+ is a stall");
    fw_test_cls = "fight::FighterThinkUser";
    CHECK(fw_stall_reason(now, b, sizeof b) == NULL, "freeze watch: the player thinking long is not");
    fw_th[0].open = 0;
    fw_progress_ms = now - FW_IDLE_MS - 1000;
    CHECK(fw_stall_reason(now, b, sizeof b) != NULL, "freeze watch: nothing asked or decided 45 s+ is a stall");
    *(int32_t *)(gm + 0x6A0) = 8;
    CHECK(fw_stall_reason(now, b, sizeof b) == NULL, "freeze watch: not in replays / watched fights (kind 8)");
    *(int32_t *)(gm + 0x6A0) = 0; *(int32_t *)(fight + 0x118) = 4;
    CHECK(fw_stall_reason(now, b, sizeof b) == NULL, "freeze watch: not outside the fight flow (state 3)");
    fw_snapshot(0);
    CHECK(fw_snap_len > 0 && strstr(fw_snap, "thinker") != NULL, "freeze watch: the snapshot is written without faults");
    {                                           /* GUARDED: the fault is counted (and logged above with its address) */
        int before = g_faults, fight_before = g_fight_faults;
        volatile uint8_t *bad = (volatile uint8_t *)(uintptr_t)8;
        GUARDED("freeze watch self test", (void)*bad);
        CHECK(g_faults == before + 1 && g_fight_faults == fight_before + 1, "freeze watch: a guarded fault is counted and logged with its address");
    }
    fw_test_cls = NULL; fw_fight = NULL; g_test_game = saved_game;
    fw_fight_reset();
    /* v10.6.40 fixes from the freeze audit */
    rp_lock_on(); rp_lock_on();                 /* as if a fault skipped two unlocks */
    rp_lock_release_mine();
    CHECK(rp_lock_depth == 0 && rp_lock_tid == 0, "freeze audit: the overlay lock is released after a fault skipped its unlock");
    g_x4_count_depth = 3; g_fight_faults = 5; g_hist_synth = 2;
    engine_fight_reset();
    CHECK(g_x4_count_depth == 0 && g_fight_faults == 0 && g_hist_synth == 0,
          "freeze audit: fight setup resets E4's count depth, the per-fight fault cap and the history-room flag");
    {                                           /* history room: engine records stop 32 short of full */
        static uint8_t list[0x28], rec[0x10];
        *(int32_t *)(list + 0x10) = 256; *(int32_t *)(list + 0xC) = 230;
        CHECK(hist_no_room(list, rec) == 0, "freeze audit: a game record is always appended (the game decides)");
        g_hist_synth = 1;
        CHECK(hist_no_room(list, rec) == 1, "freeze audit: an engine record is held back 32 short of a full history list");
        *(int32_t *)(list + 0xC) = 100;
        CHECK(hist_no_room(list, rec) == 0, "freeze audit: an engine record goes in while there is room");
        g_hist_synth = 0;
        g_hist_full_turn = g_hist_skip_turn = -1;
    }
}
