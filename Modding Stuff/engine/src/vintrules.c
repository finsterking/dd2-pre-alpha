/* ---- v10.6.144: Options > FIGHT "Vintage Rules" OLD / NEW (vintrules.c) -----------------------------------------------
 * #included from vgdd2_engine.c right after exfmt.c (uses its lobby writer, privhands.c's lobby reader, replay.c's state
 * and optrows.c's row 26). User 2026-11-12: "old rules would be how vintage is now, new rules would be updated vintage to
 * new rules"; Room Fights use the host's setting. Research: Modding Stuff/notes/rules/rules_history_20261112.md.
 *
 * OLD (the default, byte 0) = the game as it is. NEW = a Vintage fight (g+0x6A4 == 2) takes the Standard branch of the
 * three g+0x6A4 readers that still play the pre-2018 rules (exfmt.c's RE of all 28 readers):
 *   0x14012B41A guard candidates: Vintage = hand units of grade <= the vanguard; Standard = any grade (+ Blitz orders,
 *               which Vintage decks do not have)
 *   0x140132681 trigger effects:  Vintage = only with a unit of the trigger's clan on the field; Standard = always
 *   0x14014851D janken winner:    Vintage = goes first without being asked; Standard = chooses first or second
 *               (a CPU winner keeps the Vintage answer under NEW: see vr_janken_cb)
 * The mulligan (bottom, draw, shuffle), G Assist (2 from hand), Stride (or grade 3 at the start of the turn) and the stand
 * trigger (status 0x8C: no drive checks later) are already the current rules in both formats: nothing to change.
 *
 * Which setting a fight uses is fixed once, after fight_setup (replay.c's detour), so both peers and replays agree:
 *   - live watch of a room, or an online fight in a room (lobby has room_regulation): the room's lobby key
 *     "dd2fan_vrules" (written by the host next to exfmt.c's key) = "1"; any other online fight (Free / Rank) = OLD
 *     for both. Every player in a NEW room needs this engine: an older one ignores the key and plays OLD (desync);
 *   - replay playback: the mark in the recording's header (options[0x3F], a copy nothing reads; older recordings and
 *     engines: OLD);
 *   - every other fight: this player's own Options row.
 */

#define VR_LOBBY_KEY   "dd2fan_vrules"
#define VR_REPLAY_MARK 0x4E                 /* 'N' in RpHeader.options[0x3F] */

static int g_vr_on;                         /* all three fight hooks installed */
static int g_vr_new;                        /* this fight: Vintage with the NEW rules */
static uint64_t g_vr_key_lobby;
static int g_vr_key_val = -1;

static int vr_option_new(void) { return or_get(OR_ITEM_VRULES); }

/* replay.c rp_record_begin: the mark for the recording's header */
static uint8_t vr_replay_mark(void) { return g_vr_new ? VR_REPLAY_MARK : 0; }

/* replay.c rp_setup_hook, after the game's fight_setup succeeded (g+0x6A4 is this fight's regulation now) */
static void vr_fight_setup_end(uint8_t *g, int playing)
{
    const char *v = NULL;
    int reg = g ? *(const int32_t *)(g + 0x6A4) : 0, from;
    g_vr_new = 0;
    if (!g_vr_on || reg != 2) return;
    if ((playing && rp_live) || (!playing && rp_online && rp_online(g))) {
        if (cf_room_regulation() >= 0) v = cf_lobby(VR_LOBBY_KEY);   /* rooms only: other online fights stay OLD */
        g_vr_new = v && strcmp(v, "1") == 0;
        from = 0;
    } else if (playing) {
        g_vr_new = rp.h.options[sizeof rp.h.options - 1] == VR_REPLAY_MARK;
        from = 1;
    } else {
        g_vr_new = vr_option_new();
        from = 2;
    }
    elog("vintage rules: %s (%s)", g_vr_new ? "NEW" : "OLD",
         from == 0 ? "the room's setting" : from == 1 ? "the recording" : "this player's option");
}

/* exfmt.c ex_server_cb (host, every frame): the host's own row as the room's key */
static void vr_write_key(void)
{
    const uint8_t *cl = *(uint8_t *const *)RVA(0x140bfd240);
    void *(*mm_fn)(void) = ex_mm ? ex_mm : ph_mm;
    uint64_t lobby;
    void *mm;
    int want = vr_option_new();
    if (!cl || !mm_fn || !ex_set_lobby) return;
    lobby = *(const uint64_t *)(cl + 0x138);
    if (!lobby || (lobby == g_vr_key_lobby && want == g_vr_key_val)) return;
    if (!(mm = mm_fn())) return;
    if (ex_set_lobby(mm, lobby, VR_LOBBY_KEY, want ? "1" : "0")) {
        g_vr_key_lobby = lobby;
        g_vr_key_val = want;
        elog("vintage rules: this room plays %s (lobby key %s)", want ? "NEW" : "OLD", VR_LOBBY_KEY);
    }
}

/* the three sites replace `mov rax, [g_game]; (...;) cmp dword [rax+0x6a4], 2; jne std`: the Vintage branch only when
   OLD */
static int vr_old_vintage(Regs *r)
{
    const uint8_t *g = *(const uint8_t *const *)RVA(0x140bfd3f0);
    r->rax = (uint64_t)g;
    return g && *(const int32_t *)(g + 0x6A4) == 2 && !g_vr_new;
}
static void vr_guard_cb(Regs *r) { r->resume = (uint64_t)RVA(vr_old_vintage(r) ? 0x14012b427 : 0x14012b57b); }
static void vr_trigger_cb(Regs *r)
{
    r->r13 = 0;                             /* the stolen `xor r13d, r13d` */
    r->resume = (uint64_t)RVA(vr_old_vintage(r) ? 0x14013268e : 0x1401328c1);
}
/* rdi = the asked thinker: a CPU (FighterThinkAI) keeps the Vintage answer even under NEW - whether the Vintage CPU
   scripts answer FightLuaUpdate_WentSelect is not known, and an unanswered request would stall the fight */
static void vr_janken_cb(Regs *r)
{
    int old = vr_old_vintage(r), cpu = 0;
    if (!old && g_vr_new && r->rdi) GUARDED("vintage rules: janken thinker",
        cpu = *(void *const *)r->rdi == (void *)RVA(0x140763a88));
    r->resume = (uint64_t)RVA(old || cpu ? 0x140148526 : 0x140148532);
}

static void install_vintage_rules(void)
{
    static const uint8_t guard_b[] = {0x48, 0x8B, 0x05, 0xD6, 0x1F, 0xAD, 0x00, 0x83, 0xB8, 0xA4, 0x06, 0x00, 0x00, 0x02,
                                      0x0F, 0x85, 0x54, 0x01, 0x00, 0x00};
    static const uint8_t trig_b[] = {0x48, 0x8B, 0x05, 0x72, 0xAD, 0xAC, 0x00, 0x45, 0x33, 0xED, 0x83, 0xB8, 0xA4, 0x06,
                                     0x00, 0x00, 0x02, 0x0F, 0x85, 0x33, 0x02, 0x00, 0x00};
    static const uint8_t janken_b[] = {0x48, 0x8B, 0x05, 0xD3, 0x4E, 0xAB, 0x00, 0x83, 0xB8, 0xA4, 0x06, 0x00, 0x00, 0x02,
                                       0x75, 0x0C};
    if (!g_or_on) {
        elog("vintage rules: the Options rows are off, NOT installed (Vintage keeps its rules)");
        return;
    }
    /* all or nothing: half of NEW would be a third rule set */
    if (memcmp(RVA(0x14012b413), guard_b, sizeof guard_b) != 0 || memcmp(RVA(0x140132677), trig_b, sizeof trig_b) != 0 ||
        memcmp(RVA(0x140148516), janken_b, sizeof janken_b) != 0) {
        elog("vintage rules: unexpected bytes, NOT installed (Vintage keeps its rules)");
        return;
    }
    g_vr_on = mid_hook("vintage rules: guard grade", RVA(0x14012b413), guard_b, sizeof guard_b, vr_guard_cb) &&
              mid_hook("vintage rules: trigger clan", RVA(0x140132677), trig_b, sizeof trig_b, vr_trigger_cb) &&
              mid_hook("vintage rules: janken choice", RVA(0x140148516), janken_b, sizeof janken_b, vr_janken_cb);
    elog("vintage rules: %s (Options row %s)", g_vr_on ? "on" : "PARTLY hooked", vr_option_new() ? "NEW" : "OLD");
}

static void self_test_vintage_rules(void)
{
    uint8_t game[0x700], *game0 = *(uint8_t **)RVA(0x140bfd3f0), keep = or_opts()[OR_BYTE_VRULES];
    RpGameBoolFn on0 = rp_online;
    Regs rg;
    int ok;
    rp_online = t_rp_online;                /* offline (the real one reads a live FightMgr) */
    elog("v10.6.144 Vintage Rules (OLD / NEW):");
    CHECK(g_vr_on, "vintage rules: all three hooks installed");
    memset(game, 0, sizeof game);
    *(uint8_t **)RVA(0x140bfd3f0) = game;
    *(int32_t *)(game + 0x6A4) = 2;
    g_vr_new = 0;
    memset(&rg, 0, sizeof rg); rg.r13 = 7;
    vr_guard_cb(&rg);
    ok = rg.resume == (uint64_t)RVA(0x14012b427) && rg.rax == (uint64_t)game;
    vr_trigger_cb(&rg);
    ok = ok && rg.resume == (uint64_t)RVA(0x14013268e) && rg.r13 == 0;
    vr_janken_cb(&rg);
    CHECK(ok && rg.resume == (uint64_t)RVA(0x140148526), "vintage rules: OLD Vintage fight = the game's Vintage branches");
    g_vr_new = 1;
    vr_guard_cb(&rg);
    ok = rg.resume == (uint64_t)RVA(0x14012b57b);
    vr_trigger_cb(&rg);
    ok = ok && rg.resume == (uint64_t)RVA(0x1401328c1);
    vr_janken_cb(&rg);
    CHECK(ok && rg.resume == (uint64_t)RVA(0x140148532), "vintage rules: NEW Vintage fight = the Standard branches");
    {
        void *cpu_think[2] = {(void *)RVA(0x140763a88), NULL};
        rg.rdi = (uint64_t)cpu_think;
        vr_janken_cb(&rg);
        rg.rdi = 0;
        CHECK(rg.resume == (uint64_t)RVA(0x140148526), "vintage rules: NEW, a CPU janken winner still goes first unasked");
    }
    *(int32_t *)(game + 0x6A4) = 1;
    vr_guard_cb(&rg);
    ok = rg.resume == (uint64_t)RVA(0x14012b57b);
    g_vr_new = 0;
    vr_janken_cb(&rg);
    CHECK(ok && rg.resume == (uint64_t)RVA(0x140148532), "vintage rules: Standard fights unchanged");
    /* the row through the Options screen's own get / set (fpsoption.c detours) */
    or_opts()[OR_BYTE_VRULES] = 0;
    ((FoSetFn)RVA(FO_SET_SITE))(OR_ITEM_VRULES, 1);
    CHECK(or_opts()[OR_BYTE_VRULES] == 1 && vr_option_new() && ((FoGetFn)RVA(FO_GET_SITE))(OR_ITEM_VRULES) == 1,
          "vintage rules: the Options row (item 26) sets and reads g_options+0x16");
    /* which setting a fight takes */
    *(int32_t *)(game + 0x6A4) = 2;
    or_opts()[OR_BYTE_VRULES] = 1;
    vr_fight_setup_end(game, 0);
    ok = g_vr_new == g_vr_on;
    CHECK(ok && vr_replay_mark() == (g_vr_new ? VR_REPLAY_MARK : 0), "vintage rules: an offline Vintage fight takes the row, the recording is marked");
    *(int32_t *)(game + 0x6A4) = 1;
    vr_fight_setup_end(game, 0);
    CHECK(!g_vr_new && vr_replay_mark() == 0, "vintage rules: never in a Standard / Extreme fight");
    *(int32_t *)(game + 0x6A4) = 2;
    or_opts()[OR_BYTE_VRULES] = 0;
    rp.h.options[sizeof rp.h.options - 1] = VR_REPLAY_MARK;
    rp_live = 0;
    vr_fight_setup_end(game, 1);
    ok = g_vr_new == g_vr_on;
    rp.h.options[sizeof rp.h.options - 1] = 0;
    vr_fight_setup_end(game, 1);
    CHECK(ok && !g_vr_new, "vintage rules: a replay plays the rules it was recorded with, OLD without the mark");
    or_opts()[OR_BYTE_VRULES] = keep;
    *(uint8_t **)RVA(0x140bfd3f0) = game0;
    rp_online = on0;
    g_vr_new = 0;
    g_vr_key_lobby = 0; g_vr_key_val = -1;  /* exfmt.c's room test wrote its fake lobby through vr_write_key */
}
