// DD2 Speed Watcher: one tool for every VGDD2 install (Steam, author package, Super mod, tester pack).
// Stays open, waits for any VGDD2.exe from any folder, and loads dd2_speed_attach.dll into each game once its window
// shows. Game files are never changed. Old shortcuts that pass a game path still work: the path is ignored.
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <tlhelp32.h>

#include <cstdint>
#include <cstdio>
#include <cwchar>
#include <map>
#include <string>

namespace {
std::wstring module_directory() {
    std::wstring path(32768, L'\0');
    const DWORD size = GetModuleFileNameW(nullptr, path.data(), static_cast<DWORD>(path.size()));
    if (size == 0 || size >= path.size())
        return {};
    path.resize(size);
    const auto slash = path.find_last_of(L"\\/");
    return slash == std::wstring::npos ? std::wstring{} : path.substr(0, slash + 1);
}

std::wstring process_path(DWORD pid) {
    const HANDLE process = OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, FALSE, pid);
    if (process == nullptr)
        return L"VGDD2.exe";
    std::wstring path(32768, L'\0');
    DWORD length = static_cast<DWORD>(path.size());
    if (QueryFullProcessImageNameW(process, 0, path.data(), &length))
        path.resize(length);
    else
        path = L"VGDD2.exe";
    CloseHandle(process);
    return path;
}

std::map<DWORD, bool> running_games() {   // pid -> false (not handled yet)
    std::map<DWORD, bool> games;
    const HANDLE snapshot = CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0);
    if (snapshot == INVALID_HANDLE_VALUE)
        return games;
    PROCESSENTRY32W entry{};
    entry.dwSize = sizeof(entry);
    if (Process32FirstW(snapshot, &entry)) {
        do {
            if (_wcsicmp(entry.szExeFile, L"VGDD2.exe") == 0)
                games[entry.th32ProcessID] = false;
        } while (Process32NextW(snapshot, &entry));
    }
    CloseHandle(snapshot);
    return games;
}

struct WindowQuery { DWORD pid; bool found; };
BOOL CALLBACK visible_window(HWND window, LPARAM data) {
    auto *query = reinterpret_cast<WindowQuery *>(data);
    DWORD owner = 0;
    GetWindowThreadProcessId(window, &owner);
    if (owner == query->pid && IsWindowVisible(window) && GetWindow(window, GW_OWNER) == nullptr) {
        query->found = true;
        return FALSE;
    }
    return TRUE;
}

bool has_visible_window(DWORD pid) {
    WindowQuery query{pid, false};
    EnumWindows(&visible_window, reinterpret_cast<LPARAM>(&query));
    return query.found;
}

// Base address of `name` inside process `pid`, or nullptr.
std::uint8_t *remote_module(DWORD pid, const wchar_t *name) {
    const HANDLE snapshot = CreateToolhelp32Snapshot(TH32CS_SNAPMODULE | TH32CS_SNAPMODULE32, pid);
    if (snapshot == INVALID_HANDLE_VALUE)
        return nullptr;
    MODULEENTRY32W entry{};
    entry.dwSize = sizeof(entry);
    std::uint8_t *result = nullptr;
    if (Module32FirstW(snapshot, &entry)) {
        do {
            if (_wcsicmp(entry.szModule, name) == 0) {
                result = entry.modBaseAddr;
                break;
            }
        } while (Module32NextW(snapshot, &entry));
    }
    CloseHandle(snapshot);
    return result;
}

void *remote_load_library(DWORD pid) {
    const auto local_function = reinterpret_cast<const std::uint8_t *>(
        GetProcAddress(GetModuleHandleW(L"kernel32.dll"), "LoadLibraryW"));
    MEMORY_BASIC_INFORMATION memory{};
    if (local_function == nullptr || VirtualQuery(local_function, &memory, sizeof(memory)) == 0)
        return nullptr;
    wchar_t local_path[MAX_PATH]{};
    if (GetModuleFileNameW(reinterpret_cast<HMODULE>(memory.AllocationBase), local_path, MAX_PATH) == 0)
        return nullptr;
    const wchar_t *local_name = wcsrchr(local_path, L'\\');
    std::uint8_t *remote_base = remote_module(pid, local_name == nullptr ? local_path : local_name + 1);
    if (remote_base == nullptr)
        return nullptr;
    return remote_base + (local_function - reinterpret_cast<const std::uint8_t *>(memory.AllocationBase));
}

bool inject(DWORD pid, const std::wstring &dll_path) {
    const HANDLE process = OpenProcess(PROCESS_CREATE_THREAD | PROCESS_QUERY_INFORMATION | PROCESS_VM_OPERATION |
                                       PROCESS_VM_WRITE | PROCESS_VM_READ, FALSE, pid);
    if (process == nullptr)
        return false;
    const auto bytes = (dll_path.size() + 1) * sizeof(wchar_t);
    void *remote_string = VirtualAllocEx(process, nullptr, bytes, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
    const auto remote_function = reinterpret_cast<LPTHREAD_START_ROUTINE>(remote_load_library(pid));
    bool loaded = false;
    if (remote_string != nullptr && remote_function != nullptr &&
        WriteProcessMemory(process, remote_string, dll_path.c_str(), bytes, nullptr)) {
        const HANDLE thread = CreateRemoteThread(process, nullptr, 0, remote_function, remote_string, 0, nullptr);
        if (thread != nullptr) {
            if (WaitForSingleObject(thread, 15000) == WAIT_OBJECT_0) {
                DWORD result = 0;
                loaded = GetExitCodeThread(thread, &result) && result != 0;
            }
            CloseHandle(thread);
        }
    }
    if (remote_string != nullptr)
        VirtualFreeEx(process, remote_string, 0, MEM_RELEASE);
    CloseHandle(process);
    return loaded;
}

long long file_size(const std::wstring &path) {
    WIN32_FILE_ATTRIBUTE_DATA data{};
    if (!GetFileAttributesExW(path.c_str(), GetFileExInfoStandard, &data))
        return 0;
    return (static_cast<long long>(data.nFileSizeHigh) << 32) | data.nFileSizeLow;
}

std::wstring last_log_line(const std::wstring &log_path) {
    FILE *file = nullptr;
    if (_wfopen_s(&file, log_path.c_str(), L"rb") != 0 || file == nullptr)
        return {};
    char buffer[2048]{};
    _fseeki64(file, 0, SEEK_END);
    const long long size = _ftelli64(file);
    _fseeki64(file, size > 2000 ? size - 2000 : 0, SEEK_SET);
    const size_t count = fread(buffer, 1, 2000, file);
    fclose(file);
    std::string text(buffer, count);
    while (!text.empty() && (text.back() == '\n' || text.back() == '\r'))
        text.pop_back();
    text = text.substr(text.find_last_of('\n') + 1);   // npos + 1 = 0: the whole text
    std::wstring wide(text.size(), L'\0');
    wide.resize(MultiByteToWideChar(CP_UTF8, 0, text.data(), static_cast<int>(text.size()), wide.data(),
                                    static_cast<int>(wide.size())));
    return wide;
}

void stamp() {
    SYSTEMTIME now{};
    GetLocalTime(&now);
    wprintf(L"[%02u:%02u] ", now.wHour, now.wMinute);
}
} // namespace

int wmain() {
    SetConsoleTitleW(L"DD2 Speed Watcher");
    setvbuf(stdout, nullptr, _IONBF, 0);   // messages show at once, also when output goes to a file
    const auto folder = module_directory();
    const auto dll = folder + L"dd2_speed_attach.dll";
    const auto log = folder + L"DD2-Speed.log";
    if (folder.empty() || GetFileAttributesW(dll.c_str()) == INVALID_FILE_ATTRIBUTES) {
        fwprintf(stderr, L"dd2_speed_attach.dll is missing next to this program.\nPress Enter to close.\n");
        getwchar();
        return 1;
    }
    wprintf(L"DD2 Speed Watcher - one for every Dear Days 2 install.\n"
            L"Leave this window open and start the game any way you like.\n"
            L"In game, F3 cycles 1x / 2x / 4x / 5x. Game files are never changed.\n\n");
    std::map<DWORD, bool> games;   // pid -> handled
    bool said_waiting = false;
    for (;;) {
        auto now = running_games();
        for (auto &[pid, handled] : now) {
            const auto known = games.find(pid);
            handled = known != games.end() && known->second;
            if (handled || !has_visible_window(pid))
                continue;
            handled = true;
            const auto game = process_path(pid);
            stamp();
            const auto log_before = file_size(log);
            if (remote_module(pid, L"dd2_speed_attach.dll") != nullptr)
                wprintf(L"Speed is already on in %ls. F3 in game.\n", game.c_str());
            else if (inject(pid, dll))
                wprintf(L"Speed ON for %ls. F3 in game.\n", game.c_str());
            else if (file_size(log) > log_before)   // the DLL said why (e.g. the game has the built-in speed)
                wprintf(L"%ls\n", last_log_line(log).c_str());
            else
                wprintf(L"Could not attach to %ls (game files untouched).\n", game.c_str());
            said_waiting = false;
        }
        for (const auto &[pid, handled] : games)
            if (handled && now.find(pid) == now.end()) {
                stamp();
                wprintf(L"Game closed. Waiting for the next one...\n");
            }
        games.swap(now);
        if (games.empty() && !said_waiting) {
            stamp();
            wprintf(L"Waiting for Dear Days 2 to start...\n");
            said_waiting = true;
        }
        Sleep(1000);
    }
}
