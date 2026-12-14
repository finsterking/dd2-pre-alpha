/* ---- v10.6.93 fight log: what a recording does not say (#included by vgdd2_engine.c after selfplay.c) ----
 *
 * User (2026-11-12): the fan CPU AI has to learn any deck's cards by itself (modding/learn.py reads recorded fights).
 * A recording (.vgr, replay.c) holds the decisions only: it does not say which ability a prompt belonged to, nor how
 * much damage or how many cards a player had when it decided. So every recording gets a text file next to it with
 * the same name and the ending .vgx:
 *
 *   V 1
 *   D <n> <slot> <request kind> <turn> <phase> <turn player> <damage 0> <damage 1> <hand 0> <hand 1>
 *        decision number n of the recording (in the file's order), and the state it was made in
 *   A <n> <owner slot> <card id> <ability index> <turn>
 *        an ability began to resolve (its cost was paid, its conditions held) after n decisions; index = its number
 *        among the card's own abilities, -1 for one the card was given
 *
 * Decisions: replay.c's deliver hook (after the decision went into the recording). Abilities:
 * fight::FightActAbilityActivate (ctor 0x14031a390: +0x1b0 the ability, +0x1b8 a card record with the owner at +4
 * and the card at +0xd0) runs its update 0x14031bd30 as a state machine (+0x110 state, +0x114 next, +0x11c change);
 * state 7 resolves the effects one at a time. The update is detoured: a change into state 7 from an earlier state
 * is one resolved ability. Nothing in the game is changed.
 */

typedef void (*FlActFn)(uint8_t *act);
typedef void *(*FlAbilityAtFn)(uint8_t *card, int no, int zero);

static FILE *fl_out;
static int fl_decisions, fl_abilities;
static FlActFn fl_act_orig;
static void st_act(unsigned owner, unsigned id, int index);   /* v10.6.130 study.c: the same line into a study run's .vgs */
static FlAbilityAtFn fl_ability_at;             /* card_ability_at 0x1401156B0 */
static int fl_hooked;

static void fl_close(void)
{
    if (!fl_out) return;
    fclose(fl_out);
    fl_out = NULL;
}

/* replay.c: a recording was begun at `vgr` */
static void fl_begin(const char *vgr)
{
    char path[MAX_PATH];
    size_t n = strlen(vgr);
    fl_close();
    fl_decisions = fl_abilities = 0;
    if (n < 5 || n >= MAX_PATH || _stricmp(vgr + n - 4, ".vgr") != 0) return;
    strcpy_s(path, sizeof path, vgr);
    path[n - 1] = 'x';
    fl_out = _fsopen(path, "wb", _SH_DENYWR);
    if (fl_out) fputs("V 1\n", fl_out);
}

/* replay.c: decision of `think` is in the recording now */
static void fl_decision(uint8_t *think)
{
    uint8_t *g, *f0, *f1;
    if (!fl_out) return;
    g = game();
    if (!g) return;
    f0 = rp_fighter(g, 0); f1 = rp_fighter(g, 1);
    fprintf(fl_out, "D %d %u %d %d %d %u %d %d %d %d\n", fl_decisions, (unsigned)*(uint16_t *)(think + 0x280),
            *(int32_t *)(think + 0x278), TURN_NO(g), PHASE(g), (unsigned)TURN_PLAYER(g),
            sf_zone_count(f0, 12), sf_zone_count(f1, 12), sf_zone_count(f0, 9), sf_zone_count(f1, 9));
    fl_decisions++;
}

static void fl_act_note(uint8_t *act)
{
    uint8_t *ref = act + 0x1B8, *card = (uint8_t *)LIVE(ref), *g = game();
    void *ability = *(void **)(act + 0x1B0);
    int idx = -1, i, n;
    if (!card || !ability) return;
    n = *(int32_t *)(card + 0x9C);
    for (i = 0; i < n && i < 32; i++) {
        if (fl_ability_at(card, i, 0) == ability) { idx = i; break; }
    }
    if (fl_out) {
        fprintf(fl_out, "A %d %u %u %d %d\n", fl_decisions, (unsigned)OWNER(ref), (unsigned)FC_ID(card), idx, g ? TURN_NO(g) : 0);
        fl_abilities++;
    }
    st_act((unsigned)OWNER(ref), (unsigned)FC_ID(card), idx);
}

static void fl_act_hook(uint8_t *act)
{
    if (fl_out || st_on()) {
        __try {
            if (act[0x11C] && *(int32_t *)(act + 0x114) == 7 && *(int32_t *)(act + 0x110) < 7) fl_act_note(act);
        } __except (EXCEPTION_EXECUTE_HANDLER) { }
    }
    fl_act_orig(act);
}

static const uint8_t fl_act_bytes[] = {0x40, 0x56, 0x41, 0x56, 0x48, 0x83, 0xEC, 0x38, 0x33, 0xF6, 0x4C, 0x8B, 0xF1,
                                       0x40, 0x38, 0xB1, 0x1C, 0x01, 0x00, 0x00};

static void install_fightlog(void)
{
    if (!rp_hooked) { elog("fight log: NOT installed (no recordings)"); return; }
    fl_ability_at = (FlAbilityAtFn)RVA(0x1401156B0);
    fl_act_orig = (FlActFn)hook("fight log ability act", RVA(0x14031bd30), fl_act_bytes, sizeof fl_act_bytes, (void *)fl_act_hook);
    fl_hooked = fl_act_orig != NULL;
    elog("fight log: %s", fl_hooked ? "installed (a .vgx file next to every recording: state per decision, resolved abilities)"
                                    : "decisions only (unexpected bytes at the ability act: no ability lines)");
}

/* ---- self test ---------------------------------------------------------------------------------------- */

static void *t_fl_abilities[4];
static void *t_fl_ability_at(uint8_t *card, int no, int zero) { (void)card; (void)zero; return no >= 0 && no < 4 ? t_fl_abilities[no] : NULL; }
static int t_fl_orig_calls;
static void t_fl_act_orig(uint8_t *act) { (void)act; t_fl_orig_calls++; }

static void self_test_fightlog(void)
{
    char dir[MAX_PATH], vgr[MAX_PATH], vgx[MAX_PATH], text[2048];
    uint8_t *act = (uint8_t *)calloc(1, 0x1200), *card = (uint8_t *)calloc(1, 0x200), *think = (uint8_t *)calloc(1, 0x380);
    uint8_t *cards0 = (uint8_t *)calloc(8, 0xE8), *cards1 = (uint8_t *)calloc(8, 0xE8), *f0 = (uint8_t *)calloc(1, 0x9AA0), *f1 = (uint8_t *)calloc(1, 0x9AA0);
    FlActFn orig0 = fl_act_orig;
    FlAbilityAtFn at0 = fl_ability_at;
    RpFighterOfFn fo0 = rp_fighter_of;
    uint8_t *g0 = g_test_game;
    FILE *f = NULL;
    size_t n;
    int i, x, y;
    elog("fight log self test");
    CHECK(fl_hooked && RVA(0x14031bd30)[0] == 0xFF, "fight log: ability act update hooked");
    if (!act || !card || !think || !cards0 || !cards1 || !f0 || !f1) { CHECK(0, "fight log: scratch memory"); goto done; }
    GetTempPathA(MAX_PATH, dir);
    _snprintf_s(vgr, sizeof vgr, _TRUNCATE, "%svgdd2_fightlog_selftest.vgr", dir);
    _snprintf_s(vgx, sizeof vgx, _TRUNCATE, "%svgdd2_fightlog_selftest.vgx", dir);
    DeleteFileA(vgx);
    memset(t_rp_game, 0, sizeof t_rp_game);
    g_test_game = t_rp_game;
    *(int32_t *)(t_rp_game + 0x33DC) = 5; *(int32_t *)(t_rp_game + 0x33E0) = 5; *(uint16_t *)(t_rp_game + 0x33D8) = 1;
    *(int32_t *)(f0 + 0x454) = 8; *(uint8_t **)(f0 + 0x460) = cards0;
    *(int32_t *)(f1 + 0x454) = 8; *(uint8_t **)(f1 + 0x460) = cards1;
    for (i = 0; i < 8; i++) {
        *(uint16_t *)(cards0 + (size_t)i * 0xE8 + 0x20) = (uint16_t)(i < 3 ? 12 : i < 5 ? 9 : 8);     /* 3 damage, 2 in hand */
        *(uint16_t *)(cards1 + (size_t)i * 0xE8 + 0x20) = (uint16_t)(i < 1 ? 12 : i < 7 ? 9 : 8);     /* 1 damage, 6 in hand */
    }
    t_rp_fighters[0] = f0; t_rp_fighters[1] = f1;
    rp_fighter_of = t_rp_fighter_of;
    fl_ability_at = t_fl_ability_at;
    fl_act_orig = t_fl_act_orig;
    fl_begin(vgr);
    CHECK(fl_out != NULL, "fight log: a .vgx file is begun next to the recording");
    *(uint16_t *)(think + 0x280) = 0; *(int32_t *)(think + 0x278) = 9;
    fl_decision(think);
    *(uint32_t *)(card + 0x18) = 6402u | 0x80000000u;
    *(int32_t *)(card + 0x9C) = 3;
    x = 1; y = 2;
    t_fl_abilities[0] = &x; t_fl_abilities[1] = &y; t_fl_abilities[2] = NULL;
    *(void **)(act + 0x1B0) = &y;
    *(uint16_t *)(act + 0x1B8 + 4) = 1;
    *(void **)(act + 0x1B8 + 0xD0) = card;
    t_fl_orig_calls = 0;
    *(int32_t *)(act + 0x110) = 3; *(int32_t *)(act + 0x114) = 7; act[0x11C] = 1;
    fl_act_hook(act);                           /* into state 7 from state 3: resolved */
    *(int32_t *)(act + 0x110) = 7; act[0x11C] = 0;
    fl_act_hook(act);                           /* running in state 7 */
    *(int32_t *)(act + 0x110) = 8; *(int32_t *)(act + 0x114) = 7; act[0x11C] = 1;
    fl_act_hook(act);                           /* back into 7 for its next effect: not again */
    *(int32_t *)(act + 0x110) = 2; *(int32_t *)(act + 0x114) = 10; act[0x11C] = 1;
    fl_act_hook(act);                           /* declined: to the end without state 7 */
    *(void **)(act + 0x1B0) = &i;               /* an ability the card was given */
    *(int32_t *)(act + 0x110) = 1; *(int32_t *)(act + 0x114) = 7; act[0x11C] = 1;
    fl_act_hook(act);
    *(uint16_t *)(think + 0x280) = 1; *(int32_t *)(think + 0x278) = 17;
    fl_decision(think);
    fl_close();
    text[0] = 0;
    if (fopen_s(&f, vgx, "rb") == 0 && f) { n = fread(text, 1, sizeof text - 1, f); text[n] = 0; fclose(f); }
    CHECK(strcmp(text, "V 1\nD 0 0 9 5 5 1 3 1 2 6\nA 1 1 6402 1 5\nA 1 1 6402 -1 5\nD 1 1 17 5 5 1 3 1 2 6\n") == 0 && t_fl_orig_calls == 5,
          "fight log: state per decision; an ability is noted once when its effects begin (not when declined), the game's code always runs");
    fl_act_hook(act);
    CHECK(t_fl_orig_calls == 6, "fight log: without a recording nothing is written");
    DeleteFileA(vgx);
done:
    fl_close();
    fl_act_orig = orig0; fl_ability_at = at0; rp_fighter_of = fo0;
    t_rp_fighters[0] = t_rp_fighters[1] = NULL;
    g_test_game = g0;
    free(act); free(card); free(think); free(cards0); free(cards1); free(f0); free(f1);
}
