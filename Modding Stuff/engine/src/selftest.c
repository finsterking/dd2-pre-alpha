/* Load the engine DLL and a NOT-running copy of VGDD2.exe, run EngineSelfTest, and check that
 * DirectInput8Create is forwarded to the real dinput8.dll. Usage: selftest <dinput8.dll> <VGDD2.exe copy> */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>

typedef int (*SelfTest)(HMODULE, const char *);
typedef HRESULT(WINAPI *DI8Create)(HINSTANCE, DWORD, const GUID *, void **, void *);
static const GUID IID_IDirectInput8W = {0xBF798031, 0x483A, 0x4DA2, {0xAA, 0x99, 0x5D, 0x64, 0xED, 0x36, 0x97, 0x00}};

int main(int argc, char **argv)
{
    HMODULE eng, game;
    SelfTest t;
    DI8Create c;
    void *di = NULL;
    HRESULT hr;
    int r;
    if (argc < 3) { printf("usage: selftest <dinput8.dll> <exe>\n"); return 2; }
    eng = LoadLibraryA(argv[1]);   /* DllMain hooks this harness's own exe: timestamp check must refuse */
    if (!eng) { printf("cannot load %s (%lu)\n", argv[1], GetLastError()); return 1; }
    game = LoadLibraryExA(argv[2], NULL, DONT_RESOLVE_DLL_REFERENCES);
    if (!game) { printf("cannot map %s (%lu)\n", argv[2], GetLastError()); return 1; }
    t = (SelfTest)GetProcAddress(eng, "EngineSelfTest");
    r = t(game, argc > 3 ? argv[3] : NULL);
    printf("self test: %d failed (%s)\n", r, r == 0 ? "all passed" : "FAILED, see the log");
    c = (DI8Create)GetProcAddress(eng, "DirectInput8Create");
    hr = c(GetModuleHandleA(NULL), 0x0800, &IID_IDirectInput8W, &di, NULL);
    printf("DirectInput8Create forwarded: hr=%#lx object=%p (%s)\n", (unsigned long)hr, di, SUCCEEDED(hr) && di ? "ok" : "FAILED");
    return r == 0 && SUCCEEDED(hr) ? 0 : 1;
}
