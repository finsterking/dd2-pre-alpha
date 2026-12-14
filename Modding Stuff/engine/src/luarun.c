/* luarun: run a Lua file with the Lua 5.3.2 built into VGDD2.exe (the VM the CPU AI's scripts run in), for offline
 * tests of the fan AI's scripts (modding/packs/cpus/ai/). Nothing of the game runs: the exe is mapped as an image
 * (LoadLibraryEx, no DllMain), its imports are bound here so its Lua code can call the C runtime, and only Lua
 * functions are called (addresses: memory note vgdd2-ai-revamp / aibridge.c). Imports that do not resolve
 * (steam_api64.dll ...) point at a stub that stops the program.
 *
 *   build\luarun.exe <VGDD2.exe or backup copy> <script.lua> [args...]     (args -> global table arg, 1-based)
 *
 * Exit code 0 = the script ran without an error, 1 = error (message on stderr), 2 = setup failure.
 * Build: luarun.bat (next to build.bat). */
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define EXE_TIMESTAMP 0x6A052B59u
typedef struct lua_State lua_State;
typedef void *(*LuaAlloc)(void *ud, void *ptr, size_t osize, size_t nsize);

static unsigned char *g_base;
#define RVA(x) (g_base + ((x) - 0x140000000ull))

/* Memory as the game's AI Lua slot has it: a fixed pool (0x700000 bytes, sub_140173950) with a 0x28-byte header per
   block. LUARUN_LIMIT=<bytes> makes allocations fail above that much (0x700000 = the game's pool); LUARUN_STATS=1
   prints the peak and the number of allocations at the end. */
static size_t g_mem_now, g_mem_peak, g_mem_limit, g_mem_allocs, g_mem_failed;
static size_t block_cost(size_t n) { return ((n + 15) & ~(size_t)15) + 0x28; }

static void *l_alloc(void *ud, void *ptr, size_t osize, size_t nsize)
{
    size_t old = ptr ? block_cost(osize) : 0;
    (void)ud;
    if (nsize == 0) { free(ptr); g_mem_now -= old; return NULL; }
    if (g_mem_limit && block_cost(nsize) > old && g_mem_now - old + block_cost(nsize) > g_mem_limit) {
        g_mem_failed++;
        return NULL;
    }
    ptr = realloc(ptr, nsize);
    if (!ptr) return NULL;
    g_mem_now = g_mem_now - old + block_cost(nsize);
    if (g_mem_now > g_mem_peak) g_mem_peak = g_mem_now;
    g_mem_allocs++;
    return ptr;
}

static void mem_report(void)
{
    char v[32];
    if (GetEnvironmentVariableA("LUARUN_STATS", v, sizeof v) > 0)
        fprintf(stderr, "luarun memory: peak %.2f MB, %llu allocations, %llu refused (limit %.2f MB)\n",
                g_mem_peak / 1048576.0, (unsigned long long)g_mem_allocs, (unsigned long long)g_mem_failed,
                g_mem_limit / 1048576.0);
}

static void unresolved(void)
{
    fprintf(stderr, "luarun: the script reached a game import that is not available here\n");
    ExitProcess(2);
}

static int bind_imports(void)
{
    PIMAGE_NT_HEADERS nt = (PIMAGE_NT_HEADERS)(g_base + ((PIMAGE_DOS_HEADER)g_base)->e_lfanew);
    IMAGE_DATA_DIRECTORY d = nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT];
    PIMAGE_IMPORT_DESCRIPTOR imp;
    int missing = 0;
    if (nt->FileHeader.TimeDateStamp != EXE_TIMESTAMP) {
        fprintf(stderr, "luarun: not the VGDD2.exe build this tool knows (timestamp %08lX)\n", nt->FileHeader.TimeDateStamp);
        return 0;
    }
    if (!d.VirtualAddress) return 1;
    for (imp = (PIMAGE_IMPORT_DESCRIPTOR)(g_base + d.VirtualAddress); imp->Name; imp++) {
        const char *dll = (const char *)(g_base + imp->Name);
        HMODULE h = LoadLibraryA(dll);
        PIMAGE_THUNK_DATA name = (PIMAGE_THUNK_DATA)(g_base + (imp->OriginalFirstThunk ? imp->OriginalFirstThunk : imp->FirstThunk));
        PIMAGE_THUNK_DATA iat = (PIMAGE_THUNK_DATA)(g_base + imp->FirstThunk);
        for (; name->u1.AddressOfData; name++, iat++) {
            FARPROC f = NULL;
            DWORD old;
            if (h) {
                if (IMAGE_SNAP_BY_ORDINAL64(name->u1.Ordinal))
                    f = GetProcAddress(h, (LPCSTR)(ULONG_PTR)IMAGE_ORDINAL64(name->u1.Ordinal));
                else
                    f = GetProcAddress(h, (LPCSTR)((PIMAGE_IMPORT_BY_NAME)(g_base + name->u1.AddressOfData))->Name);
            }
            if (!f) missing++;
            VirtualProtect(&iat->u1.Function, sizeof iat->u1.Function, PAGE_READWRITE, &old);
            iat->u1.Function = (ULONGLONG)(f ? (void *)f : (void *)unresolved);
            VirtualProtect(&iat->u1.Function, sizeof iat->u1.Function, old, &old);
        }
    }
    (void)missing;
    return 1;
}

int main(int argc, char **argv)
{
    lua_State *(*newstate)(LuaAlloc, void *);
    void (*openlibs)(lua_State *);
    int (*loadbufferx)(lua_State *, const char *, size_t, const char *, const char *);
    int (*pcallk)(lua_State *, int, int, int, intptr_t, void *);
    const char *(*tolstring)(lua_State *, int, size_t *);
    void (*createtable)(lua_State *, int, int);
    void (*pushstring)(lua_State *, const char *);
    void (*rawseti)(lua_State *, int, long long);
    void (*setglobal)(lua_State *, const char *);
    lua_State *L;
    FILE *f = NULL;
    char *buf, chunk[MAX_PATH + 2];
    long size;
    int i, r;
    if (argc < 3) { fprintf(stderr, "usage: luarun <VGDD2.exe> <script.lua> [args...]\n"); return 2; }
    g_base = (unsigned char *)LoadLibraryExA(argv[1], NULL, DONT_RESOLVE_DLL_REFERENCES);
    if (!g_base) { fprintf(stderr, "luarun: cannot map %s (error %lu)\n", argv[1], GetLastError()); return 2; }
    if (!bind_imports()) return 2;
    newstate = (lua_State *(*)(LuaAlloc, void *))RVA(0x1402A8E00);
    openlibs = (void (*)(lua_State *))RVA(0x14029DFA0);
    loadbufferx = (int (*)(lua_State *, const char *, size_t, const char *, const char *))RVA(0x1402923B0);
    pcallk = (int (*)(lua_State *, int, int, int, intptr_t, void *))RVA(0x140290440);
    tolstring = (const char *(*)(lua_State *, int, size_t *))RVA(0x1402910D0);
    createtable = (void (*)(lua_State *, int, int))RVA(0x14028FC50);
    pushstring = (void (*)(lua_State *, const char *))RVA(0x140290770);
    rawseti = (void (*)(lua_State *, int, long long))RVA(0x140290AA0);
    setglobal = (void (*)(lua_State *, const char *))RVA(0x140290C70);
    if (fopen_s(&f, argv[2], "rb") != 0 || !f) { fprintf(stderr, "luarun: cannot read %s\n", argv[2]); return 2; }
    fseek(f, 0, SEEK_END);
    size = ftell(f);
    fseek(f, 0, SEEK_SET);
    buf = (char *)malloc((size_t)size + 1);
    if (!buf || fread(buf, 1, (size_t)size, f) != (size_t)size) { fclose(f); return 2; }
    fclose(f);
    {
        char v[32];
        if (GetEnvironmentVariableA("LUARUN_LIMIT", v, sizeof v) > 0) g_mem_limit = (size_t)strtoull(v, NULL, 0);
    }
    L = newstate(l_alloc, NULL);
    if (!L) { fprintf(stderr, "luarun: lua_newstate failed\n"); return 2; }
    openlibs(L);
    createtable(L, argc, 0);                    /* arg = {script args...}, arg[0] = the script */
    for (i = 2; i < argc; i++) { pushstring(L, argv[i]); rawseti(L, -2, i - 2); }
    setglobal(L, "arg");
    sprintf_s(chunk, sizeof chunk, "@%s", argv[2]);
    r = loadbufferx(L, buf, (size_t)size, chunk, NULL);
    if (r == 0) r = pcallk(L, 0, 0, 0, 0, NULL);
    if (r != 0) {
        size_t n = 0;
        const char *msg = tolstring(L, -1, &n);
        fprintf(stderr, "lua error: %s\n", msg ? msg : "(no message)");
        fflush(stdout);
        mem_report();
        return 1;
    }
    fflush(stdout);
    mem_report();
    return 0;
}
