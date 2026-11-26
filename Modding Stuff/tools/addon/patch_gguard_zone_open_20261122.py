"""G guard pick, round 2 (user 2026-11-22: the pick window "opened by itself ... won't that be annoying at every attack").
The G guardians are no longer in the guard pick from the start (the game opens its list window by itself for candidates that
are not in the hand). Now: the G zone glows while a G guard is possible; choosing the G zone (the zone list button on it, or
the G key / pad L2) presses No Guard for the player, the guard select opens again WITH the G guardians, and the pick goes on
as before (pay the cost, call, select again). Only under DD2_GGUARD_PICK. Usage: python patch_gguard_zone_open_20261122.py gunits.c
"""
import sys

p = sys.argv[1]
raw = open(p, "rb").read()
crlf = b"\r\n" in raw
s = raw.decode("utf-8").replace("\r\n", "\n")
if "gp_reopen" in s:
    sys.exit("already patched")
BOTH = "#if defined(DD2_GGUARD_BUTTON) || defined(DD2_GGUARD_PICK)\n"


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:60], s.count(old))
    s = s.replace(old, new)


rep("static void *gp_card;", "static int gp_want, gp_reopen;           /* PICK: G guardians in the pick now / No Guard pressed to reopen the select */\nstatic void *gp_card;")
rep("#ifdef DD2_GGUARD_BUTTON\nstatic int gu_key_g(void)", BOTH + "static int gu_key_g(void)")
rep("    if (gu_gguard_armed) return;\n    gu_gguard_armed = 1;\n    gb_v_key(0);",
    "#ifdef DD2_GGUARD_PICK\n    if (gp_reopen || gp_want) return;\n    gp_reopen = 1;\n#else\n    if (gu_gguard_armed) return;\n    gu_gguard_armed = 1;\n#endif\n    gb_v_key(0);")
rep("            if (gp_allowed(side) && (n = gp_candidates(fighter, cards, 16)) > 0) {",
    "            if (gp_want && gp_allowed(side) && (n = gp_candidates(fighter, cards, 16)) > 0) {")
rep("            if (lit) {\n", "            if (lit || gp_allowed(*(int16_t *)(fighter + 0x440))) {   /* the G zone glows before the G guardians are in the pick */\n")
rep("                if (gp_logs++ < 40) elog(\"G guard: %d G guardian(s) glow in the G zone\", lit);",
    "                if (gp_logs++ < 40) elog(\"G guard: the G zone glows (%d G guardian(s) in the pick)\", lit);")
# the zone list button on the G zone = choose G guard (user_ctrl_zone_button 0x14015e0e0, called only on the press: 0x14015fa0a)
rep("static int gp_take_result(uint8_t *res)", '''typedef uint16_t (*GpZoneFn)(uint8_t *ctrl);
static GpZoneFn gp_zone_game;
static void gb_no_guard(void);
static uint16_t gp_zone_hook(uint8_t *ctrl)
{
    uint16_t zone = gp_zone_game(ctrl);
    GUARDED("G guard zone", {
        if (zone == GP_PLACE_GZONE && GetTickCount64() - gb_tick < 300) {   /* gb_tick: the guard select is open, G guard possible */
            uint8_t *fighter = *(uint8_t **)(ctrl + 0x140);
            int16_t slot = ((int16_t (*)(void *))RVA(0x14015a100))(ctrl + 0x5908);   /* cursor_slot */
            if (fighter && slot == *(int16_t *)(fighter + 0x440)) { gb_no_guard(); zone = 0; }   /* 0 = no list opens */
        }
    });
    return zone;
}

static int gp_take_result(uint8_t *res)''')
rep("#ifdef DD2_GGUARD_BUTTON\n    int key = gu_key_g();\n#endif", BOTH + "    int key = gu_key_g();\n#endif")
rep("    if (state == 3) { gu_gguard_open = 0; gp_card = NULL; }\n    if (state == 1) { gu_gguard_armed = 0; gp_card = NULL; }",
    "    if (state == 3) { gu_gguard_open = 0; gp_card = NULL; }   /* gp_want survives 3: it is on the way back to the select */\n    if (state == 1) { gu_gguard_armed = 0; gp_card = NULL; gp_want = gp_reopen = 0; }")
rep("gp_take_pick(step)) gu_gguard_armed = 1;", "gp_take_pick(step)) { gu_gguard_armed = 1; gp_want = 0; }")
rep("#ifdef DD2_GGUARD_BUTTON\n    if (state == 4 && !rp_is_online()", BOTH + "    if (state == 4 && !rp_is_online()")
rep("    if (state == 5 && gu_gguard_armed) {", '''#ifdef DD2_GGUARD_PICK
    if (state == 5 && gp_reopen) {   /* the G zone was chosen: the select opens again, now with the G guardians (no event fired) */
        gp_reopen = 0;
        gp_want = 1;
        gb_v_key(1);                 /* V up before the select reopens: it must not read as a new No Guard */
        gb_v_down = 0;
        *(int32_t *)(step + 0x114) = 2;
        step[0x11c] = 1;
        return 1;
    }
#endif
    if (state == 5 && gu_gguard_armed) {''')
rep("#ifdef DD2_GGUARD_BUTTON\n    gb_no_guard_release();", BOTH + "    gb_no_guard_release();")
rep("        gp_glow_game = (GpGlowFn)hook(\"G guard glow\"", '''        {   /* 0x14015e0e0: mov [rsp+8],rbx ; mov [rsp+10],rsi ; mov [rsp+18],rdi */
            static const uint8_t zone_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10, 0x48, 0x89, 0x7C, 0x24, 0x18};
            gp_zone_game = (GpZoneFn)hook("G guard zone", RVA(0x14015e0e0), zone_b, sizeof zone_b, (void *)gp_zone_hook);
            if (!gp_zone_game) elog("G guard: the G zone press is NOT hooked (the G key still chooses G guard)");
        }
        gp_glow_game = (GpGlowFn)hook("G guard glow"''')
rep('elog("G guard: by pick (G guardians glow in the G zone during your guard step) %s"',
    'elog("G guard: by pick (the G zone glows; choose it or press G, then pick a G guardian) %s"')
if crlf:
    s = s.replace("\n", "\r\n")
open(p, "wb").write(s.encode("utf-8"))
print("patched", p)
