/* ---- v10.6.162: three small speed fixes (ideas from the DD2 Super mod's TimerRes1ms / NoBgThrottle / GpuPollFix) ---
 * #included from vgdd2_engine.c after fastfwd.c (uses bigrooms.c's rm_near_stub).
 *
 * 1. Timer: the game asks for 1 ms timer resolution only through a callback it registers (0x1403a2b20 timeBeginPeriod(1),
 *    0x1403a2b30 timeEndPeriod(1), stored by 0x1403a3a26 / 0x1403a3a86), so between those calls Sleep(1) can take a whole
 *    15.6 ms tick. We hold timeBeginPeriod(1) for the session (the game's begin / end pairs stack on top of ours).
 * 2. Power throttling: Windows 11 slows a process it thinks is in the background (EcoQoS) and ignores its timer
 *    resolution while the window is hidden. SetProcessInformation(ProcessPowerThrottling) with ControlMask
 *    EXECUTION_SPEED | IGNORE_TIMER_RESOLUTION (0x5) and StateMask 0 opts out of both.
 * 3. GPU poll: the draw thread waits for the GPU's event query (lgx frame 0x140466410: ctx->GetData, vtable +0xE8) with
 *    "mov ecx, 1; call Sleep wrapper 0x1403a4bc0" at 0x1404666f3. That call goes to perf_gpu_wait instead: a 1 ms
 *    high-resolution waitable timer (Windows 10 1803+), Sleep(1) where it cannot be made.
 * 1 + 2 run on their own short thread (winmm / SetProcessInformation are not for DllMain's loader lock). */

#include <mmsystem.h>
#pragma comment(lib, "winmm.lib")

#define PERF_GPU_CALL   0x1404666f8   /* call 0x1403a4bc0 (Sleep(1) in the GPU poll loop) */
#define PERF_SLEEP_WRAP 0x1403a4bc0   /* jmp [Sleep] */

#ifndef CREATE_WAITABLE_TIMER_HIGH_RESOLUTION
#define CREATE_WAITABLE_TIMER_HIGH_RESOLUTION 0x00000002
#endif

static int g_perf_gpu;                /* 1 = GPU poll call redirected */
static int g_perf_timer, g_perf_throttle;

static void perf_setup(void)
{
    typedef struct { ULONG Version, ControlMask, StateMask; } PowerThrottle;   /* PROCESS_POWER_THROTTLING_STATE */
    typedef BOOL(WINAPI *SetPI)(HANDLE, int, LPVOID, DWORD);
    PowerThrottle pt = {1, 0x5, 0};
    SetPI set = (SetPI)GetProcAddress(GetModuleHandleA("kernel32.dll"), "SetProcessInformation");
    g_perf_timer = timeBeginPeriod(1) == TIMERR_NOERROR;
    elog("perf: timeBeginPeriod(1) for the session: %s", g_perf_timer ? "ok" : "refused");
    if (!set) { elog("perf: no SetProcessInformation (Windows 7) - power throttling left alone"); return; }
    if (set(GetCurrentProcess(), 4 /* ProcessPowerThrottling */, &pt, sizeof pt)) {
        g_perf_throttle = 1;
        elog("perf: Windows power throttling off (execution speed + timer resolution)");
        return;
    }
    pt.ControlMask = 0x1;   /* older Windows 10 knows only the execution-speed flag */
    g_perf_throttle = set(GetCurrentProcess(), 4, &pt, sizeof pt) != 0;
    elog("perf: power throttling off %s (error %lu)", g_perf_throttle ? "for execution speed only" : "FAILED",
         GetLastError());
}

static DWORD WINAPI perf_thread(LPVOID arg) { (void)arg; perf_setup(); return 0; }

/* replaces Sleep(ms) at the GPU poll; one timer per thread */
static void WINAPI perf_gpu_wait(DWORD ms)
{
    static __declspec(thread) HANDLE timer;
    static __declspec(thread) int no_timer;
    LARGE_INTEGER due;
    if (!timer && !no_timer) {
        timer = CreateWaitableTimerExW(NULL, NULL, CREATE_WAITABLE_TIMER_HIGH_RESOLUTION, TIMER_ALL_ACCESS);
        no_timer = !timer;
    }
    due.QuadPart = -(LONGLONG)ms * 10000;   /* relative, 100 ns units */
    if (!timer || !SetWaitableTimer(timer, &due, 0, NULL, NULL, FALSE) || WaitForSingleObject(timer, 100) != WAIT_OBJECT_0)
        Sleep(ms);
}

static void install_perf(void)
{
    static const uint8_t site[] = {0xB9, 0x01, 0x00, 0x00, 0x00, 0xE8};   /* 0x1404666f3 mov ecx, 1; call ... */
    uint8_t *call = RVA(PERF_GPU_CALL), *stub;
    int32_t rel;
    DWORD old;
    HANDLE th = CreateThread(NULL, 0, perf_thread, NULL, 0, NULL);
    if (th) CloseHandle(th); else perf_setup();
    if (memcmp(call - 5, site, sizeof site) != 0 || call + 5 + *(int32_t *)(call + 1) != RVA(PERF_SLEEP_WRAP)) {
        elog("perf: GPU poll site differs - Sleep(1) left as it is");
        return;
    }
    if (!(stub = rm_near_stub((void *)perf_gpu_wait))) { elog("perf: no stub page near the exe - GPU poll left alone"); return; }
    rel = (int32_t)(stub - (call + 5));
    if (!VirtualProtect(call + 1, 4, PAGE_EXECUTE_READWRITE, &old)) return;
    *(int32_t *)(call + 1) = rel;
    VirtualProtect(call + 1, 4, old, &old);
    FlushInstructionCache(GetCurrentProcess(), call, 5);
    g_perf_gpu = 1;
    elog("perf: GPU poll Sleep(1) at %p -> 1 ms high-resolution wait (stub %p)", (void *)call, (void *)stub);
}

static void self_test_perf(void)
{
    uint8_t *call = RVA(PERF_GPU_CALL);
    LARGE_INTEGER f, a, b;
    double ms;
    int i;
    CHECK(g_perf_gpu && call[0] == 0xE8 && call + 5 + *(int32_t *)(call + 1) != RVA(PERF_SLEEP_WRAP),
          "perf: GPU poll call redirected");
    perf_setup();
    CHECK(g_perf_timer, "perf: timeBeginPeriod(1)");
    CHECK(g_perf_throttle, "perf: power throttling opt-out accepted");
    QueryPerformanceFrequency(&f);
    QueryPerformanceCounter(&a);
    for (i = 0; i < 20; i++) perf_gpu_wait(1);
    QueryPerformanceCounter(&b);
    ms = (double)(b.QuadPart - a.QuadPart) * 1000.0 / (double)f.QuadPart / 20.0;
    elog("  perf: GPU wait averages %.2f ms", ms);
    CHECK(ms >= 0.5 && ms < 4.0, "perf: GPU wait is about 1 ms (not a 15.6 ms tick)");
    timeEndPeriod(1);   /* the test's own perf_setup */
}
