// Speed hook loaded into a running VGDD2 by DD2-Speed-Watcher.exe. F3 cycles 1x / 2x / 4x / 5x.
// Works on any VGDD2.exe (Steam, author package, Super mod). When the game already has our engine's built-in
// F3 speed (speed.c), it adds nothing: two hooks on the same clock would multiply the speeds.
#define WIN32_LEAN_AND_MEAN
#include <windows.h>

#include <atomic>
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <cwchar>
#include <iterator>

#include "speed_only_clock.h"

namespace {
using QueryPerformanceCounterFn = BOOL(WINAPI *)(LARGE_INTEGER *);

constexpr DWORD kPollIntervalMs = 40;
// Strings only a module with its own speed hook on the same clock has: our engine's speed.c (F3) and the mod
// loader's speed control (F5, the I:\Dear Days 2 Modded copy).
constexpr const char *kBuiltInMarkers[] = {"speed: F3 cycles", "speed control enabled; F5 cycles"};
constexpr wchar_t kTitleMark[] = L"      >> ";
HMODULE g_module = nullptr;
std::atomic<QueryPerformanceCounterFn> g_real_qpc{nullptr};
std::atomic<std::uint32_t> g_speed_scale{dd2speed::kScaleUnit};
SRWLOCK g_clock_lock = SRWLOCK_INIT;
dd2speed::ClockState g_clock;
void *volatile *g_slot = nullptr;

void log_message(const wchar_t *message) {
    wchar_t path[MAX_PATH]{}, game[MAX_PATH]{}, line[700]{};
    const DWORD length = GetModuleFileNameW(g_module, path, MAX_PATH);
    wchar_t *slash = length && length < MAX_PATH ? wcsrchr(path, L'\\') : nullptr;
    if (slash == nullptr)
        return;
    wcscpy_s(slash + 1, MAX_PATH - static_cast<std::size_t>(slash + 1 - path), L"DD2-Speed.log");
    GetModuleFileNameW(nullptr, game, MAX_PATH);
    SYSTEMTIME now{};
    GetLocalTime(&now);
    swprintf_s(line, L"%04u-%02u-%02u %02u:%02u  %s  (%s)", now.wYear, now.wMonth, now.wDay, now.wHour,
               now.wMinute, message, game);
    const HANDLE file = CreateFileW(path, FILE_APPEND_DATA, FILE_SHARE_READ | FILE_SHARE_WRITE, nullptr,
                                    OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, nullptr);
    if (file == INVALID_HANDLE_VALUE)
        return;
    char buffer[1500]{};
    const int count = WideCharToMultiByte(CP_UTF8, 0, line, -1, buffer, static_cast<int>(sizeof(buffer) - 2),
                                          nullptr, nullptr);
    if (count > 0) {
        buffer[count - 1] = '\r';
        buffer[count] = '\n';
        DWORD written = 0;
        WriteFile(file, buffer, static_cast<DWORD>(count + 1), &written, nullptr);
    }
    CloseHandle(file);
}

BOOL WINAPI speed_qpc(LARGE_INTEGER *counter) {
    const auto original = g_real_qpc.load(std::memory_order_acquire);
    if (original == nullptr)
        return FALSE;
    const BOOL ok = original(counter);
    if (!ok || counter == nullptr)
        return ok;
    const auto real = static_cast<std::uint64_t>(counter->QuadPart);
    const auto scale = g_speed_scale.load(std::memory_order_relaxed);
    AcquireSRWLockExclusive(&g_clock_lock);
    const std::uint64_t virtual_now = dd2speed::advance_clock(g_clock, real, scale);
    ReleaseSRWLockExclusive(&g_clock_lock);
    counter->QuadPart = static_cast<LONGLONG>(virtual_now);
    return ok;
}

// The key of the game's own speed when the code at `function` lives in a module that has one, else nullptr.
const wchar_t *built_in_speed(const void *function) {
    HMODULE owner = nullptr;
    if (function == nullptr ||
        !GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
                            static_cast<LPCWSTR>(function), &owner) || owner == g_module)
        return nullptr;
    const auto *base = reinterpret_cast<const std::uint8_t *>(owner);
    const auto *nt = reinterpret_cast<const IMAGE_NT_HEADERS64 *>(
        base + reinterpret_cast<const IMAGE_DOS_HEADER *>(base)->e_lfanew);
    const auto *section = IMAGE_FIRST_SECTION(nt);
    for (WORD s = 0; s < nt->FileHeader.NumberOfSections; ++s, ++section) {
        if (!(section->Characteristics & IMAGE_SCN_MEM_READ) || (section->Characteristics & IMAGE_SCN_MEM_DISCARDABLE))
            continue;
        const auto *data = base + section->VirtualAddress;
        const std::size_t size = section->Misc.VirtualSize;
        for (std::size_t m = 0; m < std::size(kBuiltInMarkers); ++m) {
            const std::size_t marker = std::strlen(kBuiltInMarkers[m]);
            for (std::size_t i = 0; i + marker <= size; ++i)
                if (data[i] == 's' && std::memcmp(data + i, kBuiltInMarkers[m], marker) == 0)
                    return m == 0 ? L"F3" : L"F5";
        }
    }
    return nullptr;
}

void *volatile *find_qpc_slot(std::uint8_t *game) {
    const auto *dos = reinterpret_cast<const IMAGE_DOS_HEADER *>(game);
    if (dos->e_magic != IMAGE_DOS_SIGNATURE || dos->e_lfanew <= 0 || dos->e_lfanew > 0x1000)
        return nullptr;
    const auto *nt = reinterpret_cast<const IMAGE_NT_HEADERS64 *>(game + dos->e_lfanew);
    if (nt->Signature != IMAGE_NT_SIGNATURE || nt->OptionalHeader.Magic != IMAGE_NT_OPTIONAL_HDR64_MAGIC)
        return nullptr;
    const auto &directory = nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT];
    if (directory.VirtualAddress == 0 || directory.Size < sizeof(IMAGE_IMPORT_DESCRIPTOR))
        return nullptr;
    const auto *descriptor = reinterpret_cast<const IMAGE_IMPORT_DESCRIPTOR *>(game + directory.VirtualAddress);
    for (; descriptor->Name != 0; ++descriptor) {
        if (_stricmp(reinterpret_cast<const char *>(game + descriptor->Name), "KERNEL32.dll") != 0)
            continue;
        const auto *names = reinterpret_cast<const IMAGE_THUNK_DATA64 *>(
            game + (descriptor->OriginalFirstThunk ? descriptor->OriginalFirstThunk : descriptor->FirstThunk));
        auto *thunks = reinterpret_cast<IMAGE_THUNK_DATA64 *>(game + descriptor->FirstThunk);
        for (std::size_t index = 0; names[index].u1.AddressOfData != 0; ++index) {
            if (IMAGE_SNAP_BY_ORDINAL64(names[index].u1.Ordinal))
                continue;
            const auto *by_name = reinterpret_cast<const IMAGE_IMPORT_BY_NAME *>(game + names[index].u1.AddressOfData);
            if (std::strcmp(by_name->Name, "QueryPerformanceCounter") == 0)
                return reinterpret_cast<void *volatile *>(&thunks[index].u1.Function);
        }
    }
    return nullptr;
}

// false = nothing hooked (the reason is in the log)
bool install_hook() {
    void *volatile *slot = find_qpc_slot(reinterpret_cast<std::uint8_t *>(GetModuleHandleW(nullptr)));
    if (slot == nullptr) {
        log_message(L"No QueryPerformanceCounter import in this game: nothing added.");
        return false;
    }
    const auto original = reinterpret_cast<QueryPerformanceCounterFn>(*slot);
    if (original == nullptr || original == &speed_qpc)
        return false;
    if (const wchar_t *key = built_in_speed(reinterpret_cast<const void *>(original))) {
        wchar_t message[128]{};
        swprintf_s(message, L"This game already has its own speed: use %s in game. Nothing added.", key);
        log_message(message);
        return false;
    }
    DWORD protection = 0;
    if (!VirtualProtect(const_cast<void **>(slot), sizeof(void *), PAGE_READWRITE, &protection)) {
        log_message(L"Could not write the clock import: nothing added.");
        return false;
    }
    g_real_qpc.store(original, std::memory_order_release);
    InterlockedExchangePointer(slot, reinterpret_cast<void *>(&speed_qpc));
    DWORD ignored = 0;
    VirtualProtect(const_cast<void **>(slot), sizeof(void *), protection, &ignored);
    g_slot = slot;
    log_message(L"Speed ready: F3 cycles 1x, 2x, 4x, 5x.");
    return true;
}

BOOL CALLBACK find_game_window(HWND window, LPARAM found) {
    DWORD owner = 0;
    GetWindowThreadProcessId(window, &owner);
    if (owner != GetCurrentProcessId() || !IsWindowVisible(window) || GetWindow(window, GW_OWNER) != nullptr)
        return TRUE;
    *reinterpret_cast<HWND *>(found) = window;
    return FALSE;
}

// The speed in the window title (the game's own title kept), as the engine's speed.c does it.
void show_speed(std::uint32_t scale) {
    HWND window = nullptr;
    EnumWindows(&find_game_window, reinterpret_cast<LPARAM>(&window));
    wchar_t title[320]{};
    if (window == nullptr || GetWindowTextW(window, title, 260) <= 0)
        return;
    if (wchar_t *mark = wcsstr(title, kTitleMark))
        *mark = 0;
    if (scale != dd2speed::kScaleUnit)
        swprintf_s(title + wcslen(title), 320 - wcslen(title), L"%s%ux SPEED <<", kTitleMark,
                   scale / dd2speed::kScaleUnit);
    SetWindowTextW(window, title);
}

DWORD WINAPI worker_thread(LPVOID) {
    bool was_down = false;
    void *checked = reinterpret_cast<void *>(&speed_qpc);
    const DWORD self = GetCurrentProcessId();
    for (;;) {
        Sleep(kPollIntervalMs);
        void *now = *g_slot;
        if (now != checked) {   // someone hooked the clock after us: scan that module once
            checked = now;
            if (const wchar_t *key = built_in_speed(now)) {
                // the game's own speed calls us underneath, so we stay at 1x and leave the speed to it
                g_speed_scale.store(dd2speed::kScaleUnit, std::memory_order_relaxed);
                wchar_t message[128]{};
                swprintf_s(message, L"The game's own speed took over: use %s in game.", key);
                log_message(message);
                return 0;
            }
        }
        DWORD owner = 0;
        GetWindowThreadProcessId(GetForegroundWindow(), &owner);
        const bool down = owner == self && (GetAsyncKeyState(VK_F3) & 0x8000) != 0;
        const auto scale = g_speed_scale.load(std::memory_order_relaxed);
        if (down && !was_down) {
            const auto next = dd2speed::next_speed_step(scale);
            g_speed_scale.store(next, std::memory_order_relaxed);
            show_speed(next);
        } else if (!down && scale != dd2speed::kScaleUnit) {   // the game rewrote its title: put the speed back
            HWND window = nullptr;
            EnumWindows(&find_game_window, reinterpret_cast<LPARAM>(&window));
            wchar_t title[320]{};
            if (window != nullptr && GetWindowTextW(window, title, 320) > 0 && !wcsstr(title, L"SPEED <<"))
                show_speed(scale);
        }
        was_down = down;
    }
}
} // namespace

BOOL APIENTRY DllMain(HMODULE module, DWORD reason, LPVOID) {
    if (reason == DLL_PROCESS_ATTACH) {
        g_module = module;
        DisableThreadLibraryCalls(module);
        if (!install_hook())
            return FALSE;   // unloads again: LoadLibrary returns NULL to the watcher
        const HANDLE thread = CreateThread(nullptr, 0, &worker_thread, nullptr, 0, nullptr);
        if (thread != nullptr)
            CloseHandle(thread);
    }
    return TRUE;
}
