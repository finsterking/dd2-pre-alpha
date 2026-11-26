"""2026-11-22 (user: native G guard never offered in game, "why isn't there a button at the bottom", "it needs to be these buttons",
"make it G on the keyboard and L2 for pads"; + Spark Kid silent close):
- G GUARD button back on (DD2_GGUARD_BUTTON), drawn like the game's bottom bar ([G] G Guard, left of [L] Log);
- G key or pad L2 toggles it like a click (L2 bit = GB_PAD_L2, a guess next to L1 0x10000 / R1 0x20000: the pad bits seen while the
  button shows are logged as "G guard pad bits" so a wrong guess is fixed from one log);
- an always-on access-violation logger (autoplay.c ap_veh) installed by install_gunits.
Stage 1 then stage 2; each stage is skipped when already applied, refused when an anchor is missing."""
import sys
from pathlib import Path

STAGE1 = [
    ("#define GUNIT_STATUS_CANNOT 0xa7\n",
     "#define GUNIT_STATUS_CANNOT 0xa7\n"
     "#define DD2_GGUARD_BUTTON 1        /* 2026-11-22 user: the native offer never showed in game; the button is back (bottom right) */\n"),
    ("#define GB_Y0 440.0f\n#define GB_Y1 540.0f\n", "#define GB_Y0 880.0f\n#define GB_Y1 980.0f\n"),
    ('on ? "End with no guard" : "Click, then no guard"', 'on ? "Now choose no guard" : "Click, then no guard"'),
    ("#ifdef DD2_GGUARD_BUTTON\n    gunit_guard_game =",
     "    /* 2026-11-22 (Spark Kid Dragoon closed the game with no log line): log access violations in normal play too, with the exe\n"
     "       return addresses on the stack (autoplay.c ap_veh, first 6; it only logs and lets the fault go on as before) */\n"
     "    AddVectoredExceptionHandler(1, ap_veh);\n"
     "    elog(\"crash logger: on (access violations -> 'autoplay: access violation' lines in this log)\");\n"
     "#ifdef DD2_GGUARD_BUTTON\n    gunit_guard_game ="),
]

NEW_UI = '''static void gb_ui(void)
{
    /* the game's bottom bar look: a dark slanted plate, a white key box, white text (2026-11-22 user screenshot) */
    float mx, my, cy = (GB_Y0 + GB_Y1) / 2;
    int on = gu_gguard_armed, hover = df_mouse(&mx, &my) && gb_on_button(mx, my);
    float edge[8] = {GB_X0 + 12, GB_Y0 - 2, GB_X1 + 2, GB_Y0 - 2, GB_X1 - 12, GB_Y1 + 2, GB_X0 - 2, GB_Y1 + 2};
    float plate[8] = {GB_X0 + 12, GB_Y0, GB_X1, GB_Y0, GB_X1 - 12, GB_Y1, GB_X0, GB_Y1};
    uint32_t rim = on ? DF_RGBA(90, 230, 130, 255) : hover ? DF_RGBA(120, 210, 255, 255) : DF_RGBA(70, 74, 90, 220);
    df_poly(edge, 4, rim, rim, GB_Y0 - 2, GB_Y1 + 2);
    df_poly(plate, 4, on ? DF_RGBA(18, 60, 34, 235) : DF_RGBA(26, 28, 36, 235), on ? DF_RGBA(10, 34, 20, 235) : DF_RGBA(10, 11, 16, 235),
            GB_Y0, GB_Y1);
    df_rect(GB_X0 + 24, cy - 15, GB_X0 + 54, cy + 15, DF_RGBA(255, 255, 255, 255), DF_RGBA(235, 235, 235, 255));
    df_text(GB_X0 + 39, cy - 14, 26, "G", DF_RGBA(10, 10, 14, 255), 2);
    df_text(GB_X0 + 66, cy - 15, 28, on ? "G Guard: V" : "G Guard", on ? DF_RGBA(170, 255, 190, 255) : DF_RGBA(255, 255, 255, 255), 0);
}
'''

STAGE2 = [
    ("#define GB_X0 1690.0f              /* G GUARD button in a fight */\n#define GB_X1 1900.0f\n#define GB_Y0 880.0f\n#define GB_Y1 980.0f\n",
     "#define GB_X0 774.0f               /* G GUARD button in a fight: on the game's bottom bar, left of [L] Log (1920x1080 overlay) */\n"
     "#define GB_X1 994.0f\n#define GB_Y0 1015.0f\n#define GB_Y1 1066.0f\n"
     "#define GB_PAD_L2 0x40000u         /* GUESS: L1 0x10000 / R1 0x20000 (cpuversion.c), L2 assumed next; see \"G guard pad bits\" */\n"),
    ("static int gu_key_g(void)\n{\n    DWORD pid = 0;\n    if (!(GetAsyncKeyState('G') & 0x8000)) return 0;\n",
     "static int gu_key_g(void)\n{\n    DWORD pid = 0;\n"
     "    {   /* pad L2 (the game's own latched pad bits, PS4 through Steam too); the bits seen are logged to check the guess */\n"
     "        static uint32_t seen;\n        static int logs;\n"
     "        uint32_t held = cv_pad_held(cv_pad_object());\n"
     "        if (held && held != seen && logs < 20) { logs++; elog(\"G guard pad bits %#x (L2 is taken as %#x)\", held, GB_PAD_L2); }\n"
     "        seen = held;\n        if (held & GB_PAD_L2) return 1;\n    }\n"
     "    if (!(GetAsyncKeyState('G') & 0x8000)) return 0;\n"),
]

NO_GUARD_FN = """/* 2026-11-22 user: "the button should be there in the guard step so the player can choose to use it, not have to say no guard
 * first". One press = the game's own No Guard (V) is pressed for the player: the guard select closes the game's way (state 5) with
 * the G guard armed, the G guardian rows are offered (311), then the guard select opens again (state 2 -> 4) for hand guards.
 * Key down now, key up >= 80 ms later (gb_no_guard_release, every tick of the guard step): a game that polls once a frame sees it.
 * shortcut: a synthetic V key (SendInput); upgrade to the guard select's own decide-empty call once that is mapped. */
static ULONGLONG gb_v_down;
static void gb_v_key(int up)
{
    INPUT in;
    memset(&in, 0, sizeof in);
    in.type = INPUT_KEYBOARD;
    in.ki.wVk = 'V';
    in.ki.wScan = (WORD)MapVirtualKeyA('V', 0);
    in.ki.dwFlags = up ? KEYEVENTF_KEYUP : 0;
    SendInput(1, &in, sizeof in);
}
static void gb_no_guard(void)
{
    if (gu_gguard_armed) return;
    gu_gguard_armed = 1;
    gb_v_key(0);
    gb_v_down = GetTickCount64();
    elog("G guard: chosen (No Guard pressed for the player, then the G guardian offer)");
}
static void gb_no_guard_release(void)
{
    if (gb_v_down && GetTickCount64() - gb_v_down >= 80) { gb_v_key(1); gb_v_down = 0; }
}

static uint64_t gunit_guard_hook(uint8_t *step, uint64_t a2, uint64_t a3, uint64_t a4)
{
    int restart = 0;
    gb_no_guard_release();
"""

STAGE3 = [
    ("static uint64_t gunit_guard_hook(uint8_t *step, uint64_t a2, uint64_t a3, uint64_t a4)\n{\n    int restart = 0;\n", NO_GUARD_FN),
    ("if (key && !gu_gguard_key) gu_gguard_armed = !gu_gguard_armed;", "if (key && !gu_gguard_key) gb_no_guard();"),
    ("if (in_fight) gu_gguard_armed = !gu_gguard_armed;", "if (in_fight) gb_no_guard();"),
    ('on ? "G Guard: V" : "G Guard"', '"G Guard"'),
]


def replace_gb_ui(c):
    a = c.index("static void gb_ui(void)\n{")
    b = c.index("\n}\n", a) + 3
    return c[:a] + NEW_UI + c[b:]


for p in map(Path, sys.argv[1:]):
    c = p.read_text(encoding="utf-8")
    for name, edits in (("stage 1", STAGE1), ("stage 2", STAGE2), ("stage 3", STAGE3)):
        if name == "stage 1" and "DD2_GGUARD_BUTTON 1" in c or name == "stage 2" and "GB_PAD_L2" in c or name == "stage 3" and "gb_no_guard" in c:
            print(p, name, "already applied"); continue
        for old, new in edits:
            if c.count(old) != 1:
                raise SystemExit(f"{p} {name}: anchor found {c.count(old)}x: {old[:60]!r}")
            c = c.replace(old, new)
        if name == "stage 2":
            c = replace_gb_ui(c)
        print(p, name, "applied")
    p.write_text(c, encoding="utf-8", newline="\n")
