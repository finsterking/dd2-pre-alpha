/* ---- v10.6.125: recoloured particle effects for chosen cards (effcolor.c) ------------------------------------------------
 * #included from vgdd2_engine.c after scenario.c (uses hook, RVA, elog, GUARDED, CHECK, FC_ID, bigrooms.c's rm_near_stub /
 * rm_write).
 *
 * User 2026-11-15: "let's do it for just Glendios rn, for both skill burst, ACT, ... to use the same black red color Link
 * Joker uses" (Star-vader, "Omega" Glendios BT15/000, id 17600).
 *
 * The fight plays its particle effects by ROW of table/common/effekseer/effekseer.tbb (table 0x9a, 472 rows of 128 bytes:
 * a flag byte + the path of a prefab or effect). effect_row_path 0x14007b4d0(row) -> that path, read by EffectCtrl play
 * 0x1400554b0 (row prefab -> sub_1404ed4d0 instantiates it by path, loaded on demand) and EffectObj 0x140055db0.
 *   Skill burst: FightAnimActSkillActivate vf37 0x140107ce0 state 1 picks row 199 (kind 0 / 3 ACT, blue) / 200 (1 CONT, red)
 *     / 201 (2 AUTO, green) from act +0x128 (= the ability row's kind) and plays it on the card's FightAnimCard through
 *     card_effect_play 0x140341510(view, out, row): calls at 0x140107dad and 0x140107ddc. Rows 202-204 = the same in the
 *     area version (not seen played by this act; covered anyway).
 *   ACT / usable border: the user control (0x14015e600 / 0x14015e9e0) calls card_border_set 0x14034b340(anim mgr, card, on)
 *     at 0x14015e7a0 / 0x14015ebca / 0x14015ed92 / 0x14015eee5 -> view_find -> 0x140341e50(view, on): on = stop slot 0,
 *     play row 186 (frame_0001, blue) in the view's EffectCtrl. 0x140349b60 (user control reset) calls 0x140341e50 with 0.
 * Those six calls go (near stubs) to ec_skill_play / ec_border_set. When the card (view +0x638 -> card, card +0x18 id) is
 * in g_ec_cards they set that card's palette for the duration of the game's call; the detour of 0x14007b4d0 then answers
 * the palette's prefab for the rows it covers, else the table's path as always. The recoloured prefabs + .lcefk files are
 * copies of the game's RED variants with other RGB bytes (modding/effcolor.py, same names' length, layout untouched).
 * A palette prefab missing from the archive (archive_exists 0x1403af5d0, checked once per path) = the game's row.
 * Visual only: nothing is recorded, sent or decided by it (replays, online, spectating unchanged).
 *
 * v10.6.127 (user: the "skill burst" meant the vanguard skill CUT-IN, "a zoomed in picture of the unit and squares flying
 * out", and of the finishing cut-in "just the streaks"): both are fight::FightAbilityLinkUI (FightUI +0x290, getter
 * 0x1401acec0(fight_ui_get 0x1400cab80())). Its start 0x140193930(ui, req) copies req +0 kind -> +0x188, req +8 card id ->
 * +0x190; its vf40 0x140194590 -> 0x140193de0 plays the background effect by kind with effect_ctrl_play 0x140055630 at
 * 0x140193f47: kind 0 row 408 eff_fight_premium_cutin_0011.2db (electric STREAKS; the finishing cut-in from
 * attack_cutin_check 0x1400fcd00), kind 1 row 410 eff_fight_skill_cutin_0012.2db (green SQUARES, AUTO), kind 2 row 409
 * eff_fight_skill_cutin_0011.2db (blue squares, ACT; both from the skill act's 0x140108290). These rows are plain .lcefk
 * paths (EffectObj 0x140055db0 asks effect_row_path too). The call at 0x140193f47 goes (near stub) to ec_link_play: the
 * ui's +0x190 card picks the palette for the game's call. (FightSkillActivateUI's own background rows 390 / 391 and
 * FightPremiumRideUI's 387 / 388 are other cut-ins, not touched.) */

#define EC_ROW_PATH      0x14007b4d0
#define EC_EXISTS        0x1403af5d0
#define EC_CARD_PLAY     0x140341510
#define EC_BORDER_SET    0x14034b340
#define EC_VIEW_CARD     0x638          /* FightAnimCard +0x638 = its card (0x14033f120) */
#define EC_LINK_SITE     0x140193f47    /* v10.6.127: FightAbilityLinkUI background effect_ctrl_play call */
#define EC_CTRL_PLAY     0x140055630
#define EC_FIGHT_UI      0x1400cab80
#define EC_LINK_UI       0x1401acec0
#define EC_LINK_CARD     0x190          /* FightAbilityLinkUI +0x190 = card id (0x140193965) */

typedef struct EcRow { int16_t row; const char *path; } EcRow;
typedef struct EcPalette { const char *name; const EcRow *rows; int n; } EcPalette;

/* Link Joker crimson (effcolor.py JOBS: skill 9001 / 9011, frame 9001 / 9011) */
static const EcRow g_ec_lj_rows[] = {
    {199, "effect/prefab/fight/eff_fight_skill_9001.lcprefab"}, {200, "effect/prefab/fight/eff_fight_skill_9001.lcprefab"},
    {201, "effect/prefab/fight/eff_fight_skill_9001.lcprefab"}, {202, "effect/prefab/fight/eff_fight_skill_9011.lcprefab"},
    {203, "effect/prefab/fight/eff_fight_skill_9011.lcprefab"}, {204, "effect/prefab/fight/eff_fight_skill_9011.lcprefab"},
    {186, "effect/prefab/fight/eff_fight_frame_9001.lcprefab"}, {187, "effect/prefab/fight/eff_fight_frame_9001.lcprefab"},
    {188, "effect/prefab/fight/eff_fight_frame_9011.lcprefab"}, {189, "effect/prefab/fight/eff_fight_frame_9011.lcprefab"},
    {408, "effect/efkefc/fight/eff_fight_premium_cutin_9011.2db.lcefk"},   /* v10.6.127 finishing cut-in streaks */
    {409, "effect/efkefc/fight/eff_fight_skill_cutin_9011.2db.lcefk"},     /* v10.6.127 skill cut-in squares (ACT) */
    {410, "effect/efkefc/fight/eff_fight_skill_cutin_9011.2db.lcefk"},     /*            (AUTO) */
};
static const EcPalette g_ec_palettes[] = {
    {"Link Joker", g_ec_lj_rows, (int)(sizeof g_ec_lj_rows / sizeof g_ec_lj_rows[0])},
};
typedef struct EcCard { uint32_t id; int palette; } EcCard;
static const EcCard g_ec_cards[] = {
    {17600, 0},     /* Star-vader, "Omega" Glendios BT15/000 */
};

typedef const char *(*EcRowPathFn)(int row);
typedef uint8_t (*EcExistsFn)(const char *path);
typedef void *(*EcCardPlayFn)(uint8_t *view, void *out, int row);
typedef void (*EcBorderSetFn)(void *mgr, uint8_t *card, uint8_t on);
static EcRowPathFn ec_row_path_orig;
static EcExistsFn ec_exists = NULL;
static EcCardPlayFn ec_card_play = NULL;
static EcBorderSetFn ec_border_set_orig = NULL;
typedef void *(*EcCtrlPlayFn)(void *ctrl, int row, uint8_t flag);
typedef uint8_t *(*EcFightUiFn)(void);
typedef uint8_t *(*EcLinkUiFn)(uint8_t *fight_ui);
static EcCtrlPlayFn ec_ctrl_play = NULL;
static EcFightUiFn ec_fight_ui = NULL;
static EcLinkUiFn ec_link_ui = NULL;

static int g_ec_active = -1;                 /* palette of the card whose effect the game is starting, -1 = none */
static int g_ec_hooked, g_ec_calls;          /* 0x14007b4d0 detoured; call sites redirected (of 7) */
static int g_ec_logs;
#define EC_MAX_PATHS 16
static const char *g_ec_seen[EC_MAX_PATHS];  /* prefab paths checked against the archive */
static int8_t g_ec_have[EC_MAX_PATHS];

static int ec_palette_of_id(uint32_t id)
{
    size_t i;
    for (i = 0; i < sizeof g_ec_cards / sizeof g_ec_cards[0]; i++)
        if (g_ec_cards[i].id == id) return g_ec_cards[i].palette;
    return -1;
}

static int ec_palette_of_card(uint8_t *card)
{
    int p = -1;
    if (!card) return -1;
    __try { p = ec_palette_of_id(FC_ID(card)); } __except (EXCEPTION_EXECUTE_HANDLER) { p = -1; }
    return p;
}

static int ec_palette_of_view(uint8_t *view)
{
    uint8_t *card = NULL;
    if (!view) return -1;
    __try { card = *(uint8_t **)(view + EC_VIEW_CARD); } __except (EXCEPTION_EXECUTE_HANDLER) { card = NULL; }
    return ec_palette_of_card(card);
}

/* 1 = the archive has the file (asked once per path; no exists function = assume yes) */
static int ec_have(const char *path)
{
    int i;
    for (i = 0; i < EC_MAX_PATHS && g_ec_seen[i]; i++)
        if (g_ec_seen[i] == path) return g_ec_have[i];
    if (i == EC_MAX_PATHS) return 1;
    g_ec_seen[i] = path;
    g_ec_have[i] = (int8_t)(ec_exists ? ec_exists(path) != 0 : 1);
    if (!g_ec_have[i]) elog("v10.6.125 effect colours: %s is not in the archive: the game's effect instead", path);
    return g_ec_have[i];
}

/* the path the palette in force gives `row`, or NULL (= the table's) */
static const char *ec_override(int row)
{
    const EcPalette *p;
    int i;
    if (g_ec_active < 0 || g_ec_active >= (int)(sizeof g_ec_palettes / sizeof g_ec_palettes[0])) return NULL;
    p = &g_ec_palettes[g_ec_active];
    for (i = 0; i < p->n; i++)
        if (p->rows[i].row == row) return ec_have(p->rows[i].path) ? p->rows[i].path : NULL;
    return NULL;
}

static const char *ec_row_path(int row)
{
    const char *s = NULL;
    GUARDED("effect colours row", s = ec_override(row));
    if (s) {
        if (g_ec_logs++ < 20) elog("v10.6.125 effect colours: row %d -> %s (%s)", row, s, g_ec_palettes[g_ec_active].name);
        return s;
    }
    return ec_row_path_orig(row);
}

/* calls at 0x140107dad / 0x140107ddc (skill burst on the activating card's view) */
static void *ec_skill_play(uint8_t *view, void *out, int row)
{
    int saved = g_ec_active;
    void *r;
    g_ec_active = ec_palette_of_view(view);
    r = ec_card_play(view, out, row);
    g_ec_active = saved;
    return r;
}

/* calls at 0x14015e7a0 / 0x14015ebca / 0x14015ed92 / 0x14015eee5 (border on / off for a card) */
static void ec_border_set(void *mgr, uint8_t *card, uint8_t on)
{
    int saved = g_ec_active;
    g_ec_active = on ? ec_palette_of_card(card) : -1;
    ec_border_set_orig(mgr, card, on);
    g_ec_active = saved;
}

/* v10.6.127: the call at 0x140193f47 (FightAbilityLinkUI background: skill cut-in squares / finishing cut-in streaks) */
static int ec_link_palette(void)
{
    uint8_t *ui = NULL;
    uint32_t id = 0;
    if (!ec_fight_ui || !ec_link_ui) return -1;
    __try {
        uint8_t *fui = ec_fight_ui();
        ui = fui ? ec_link_ui(fui) : NULL;
        if (ui) id = *(uint32_t *)(ui + EC_LINK_CARD) & 0x7FFFFFFFu;
    } __except (EXCEPTION_EXECUTE_HANDLER) { ui = NULL; }
    return ui ? ec_palette_of_id(id) : -1;
}

static void *ec_link_play(void *ctrl, int row, uint8_t flag)
{
    int saved = g_ec_active;
    void *r;
    g_ec_active = ec_link_palette();
    r = ec_ctrl_play(ctrl, row, flag);
    g_ec_active = saved;
    return r;
}

/* rel32 call at `site` to `target`? */
static int ec_call_to(uint64_t site, uint64_t target)
{
    uint8_t *s = RVA(site);
    return s[0] == 0xE8 && s + 5 + *(int32_t *)(s + 1) == RVA(target);
}

static int ec_redirect(uint64_t site, void *to)
{
    uint8_t *stub = rm_near_stub(to), call[5] = {0xE8};
    if (!stub) return 0;
    *(int32_t *)(call + 1) = (int32_t)(stub - (RVA(site) + 5));
    return rm_write(RVA(site), call, sizeof call);
}

static const uint64_t g_ec_skill_sites[] = {0x140107dad, 0x140107ddc};
static const uint64_t g_ec_border_sites[] = {0x14015e7a0, 0x14015ebca, 0x14015ed92, 0x14015eee5};

static void install_effcolor(void)
{
    /* push rbx ; sub rsp, 0x20 ; mov ebx, ecx ; mov edx, 1 ; mov ecx, 0x9a */
    static const uint8_t row_b[] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x20, 0x8B, 0xD9, 0xBA, 0x01, 0x00, 0x00, 0x00,
                                    0xB9, 0x9A, 0x00, 0x00, 0x00};
    /* exists: mov [rsp+8], rbx ; push rbp ; push rsi ; push rdi ; sub rsp, 0x50 */
    static const uint8_t ex_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x55, 0x56, 0x57, 0x48, 0x83, 0xEC, 0x50};
    /* border: push rbx ; sub rsp, 0x20 ; movzx ebx, r8b ; call view_find */
    static const uint8_t bs_b[] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x20, 0x41, 0x0F, 0xB6, 0xD8, 0xE8};
    size_t i;
    int ok = 1;
    for (i = 0; i < sizeof g_ec_skill_sites / sizeof g_ec_skill_sites[0]; i++) ok &= ec_call_to(g_ec_skill_sites[i], EC_CARD_PLAY);
    for (i = 0; i < sizeof g_ec_border_sites / sizeof g_ec_border_sites[0]; i++) ok &= ec_call_to(g_ec_border_sites[i], EC_BORDER_SET);
    ok &= memcmp(RVA(EC_BORDER_SET), bs_b, sizeof bs_b) == 0;
    if (memcmp(RVA(EC_EXISTS), ex_b, sizeof ex_b) == 0) ec_exists = (EcExistsFn)RVA(EC_EXISTS);
    if (!ok) {
        elog("v10.6.125 effect colours: call sites not as expected: OFF (the game's colours)");
        return;
    }
    ec_row_path_orig = (EcRowPathFn)hook("effect row path", RVA(EC_ROW_PATH), row_b, sizeof row_b, (void *)ec_row_path);
    if (!ec_row_path_orig) return;
    g_ec_hooked = 1;
    ec_card_play = (EcCardPlayFn)RVA(EC_CARD_PLAY);
    ec_border_set_orig = (EcBorderSetFn)RVA(EC_BORDER_SET);
    for (i = 0; i < sizeof g_ec_skill_sites / sizeof g_ec_skill_sites[0]; i++) g_ec_calls += ec_redirect(g_ec_skill_sites[i], (void *)ec_skill_play);
    for (i = 0; i < sizeof g_ec_border_sites / sizeof g_ec_border_sites[0]; i++) g_ec_calls += ec_redirect(g_ec_border_sites[i], (void *)ec_border_set);
    /* v10.6.127: FightAbilityLinkUI's background call; getters checked: fight_ui_get = push rdi ; sub rsp, 0x20 ;
       mov rdi, [g_game] ...; link ui = mov [rsp+8], rbx ; push rdi ; sub rsp, 0x20 ; mov rdi, rcx ; mov rcx, [rcx+0x290];
       start stores req +8 to +0x190: mov eax, [rdi+8] ; mov [rbx+0x190], eax */
    {
        static const uint8_t fui_b[] = {0x40, 0x57, 0x48, 0x83, 0xEC, 0x20, 0x48, 0x8B, 0x3D};
        static const uint8_t lui_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x83, 0xEC, 0x20, 0x48, 0x8B, 0xF9,
                                        0x48, 0x8B, 0x89, 0x90, 0x02, 0x00, 0x00};
        static const uint8_t st_b[] = {0x8B, 0x47, 0x08, 0x89, 0x83, 0x90, 0x01, 0x00, 0x00};
        if (ec_call_to(EC_LINK_SITE, EC_CTRL_PLAY) && memcmp(RVA(EC_FIGHT_UI), fui_b, sizeof fui_b) == 0 &&
            memcmp(RVA(EC_LINK_UI), lui_b, sizeof lui_b) == 0 && memcmp(RVA(0x140193965), st_b, sizeof st_b) == 0) {
            ec_ctrl_play = (EcCtrlPlayFn)RVA(EC_CTRL_PLAY);
            ec_fight_ui = (EcFightUiFn)RVA(EC_FIGHT_UI);
            ec_link_ui = (EcLinkUiFn)RVA(EC_LINK_UI);
            g_ec_calls += ec_redirect(EC_LINK_SITE, (void *)ec_link_play);
        } else elog("v10.6.127 effect colours: ability link cut-in not as expected: its colours stay the game's");
    }
    elog("v10.6.127 effect colours: on (%d of 7 calls, %d card(s)%s)", g_ec_calls, (int)(sizeof g_ec_cards / sizeof g_ec_cards[0]),
         ec_exists ? "" : ", no archive check");
}

/* ---- self test -------------------------------------------------------------------------------------------- */
static int t_ec_rows[8], t_ec_nrows, t_ec_play_pal, t_ec_border_pal, t_ec_exists_n;
static const char *t_ec_last;
static uint8_t t_ec_have = 1;
static const char *t_ec_row_path(int row) { t_ec_rows[t_ec_nrows++ & 7] = row; return "TABLE"; }
static uint8_t t_ec_exists(const char *path) { (void)path; t_ec_exists_n++; return t_ec_have; }
static void *t_ec_card_play(uint8_t *view, void *out, int row)
{
    (void)view; (void)out;
    t_ec_play_pal = g_ec_active;
    t_ec_last = ec_row_path(row);
    return out;
}
static void t_ec_border(void *mgr, uint8_t *card, uint8_t on)
{
    (void)mgr; (void)card; (void)on;
    t_ec_border_pal = g_ec_active;
    t_ec_last = ec_row_path(186);
}
static uint8_t t_ec_fui[0x10], t_ec_lui[0x200], *t_ec_lui_p = t_ec_lui;
static uint8_t *t_ec_fight_ui(void) { return t_ec_fui; }
static uint8_t *t_ec_link_ui(uint8_t *f) { return f == t_ec_fui ? t_ec_lui_p : NULL; }
static void *t_ec_ctrl_play(void *ctrl, int row, uint8_t flag)
{
    (void)flag;
    t_ec_play_pal = g_ec_active;
    t_ec_last = ec_row_path(row);
    return ctrl;
}

static void self_test_effcolor(void)
{
    static uint8_t view[0x700], card[0x40], other[0x40];
    EcRowPathFn r0 = ec_row_path_orig;
    EcExistsFn e0 = ec_exists;
    EcCardPlayFn p0 = ec_card_play;
    EcBorderSetFn b0 = ec_border_set_orig;
    size_t i;
    int sites = 1;
    elog("self test: effect colours for chosen cards (effcolor.c)");
    for (i = 0; i < sizeof g_ec_skill_sites / sizeof g_ec_skill_sites[0]; i++) {
        uint8_t *s = RVA(g_ec_skill_sites[i]), *stub = s[0] == 0xE8 ? s + 5 + *(int32_t *)(s + 1) : NULL;
        sites &= stub && stub[0] == 0xFF && stub[1] == 0x25 && *(void **)(stub + 6) == (void *)ec_skill_play;
    }
    for (i = 0; i < sizeof g_ec_border_sites / sizeof g_ec_border_sites[0]; i++) {
        uint8_t *s = RVA(g_ec_border_sites[i]), *stub = s[0] == 0xE8 ? s + 5 + *(int32_t *)(s + 1) : NULL;
        sites &= stub && stub[0] == 0xFF && stub[1] == 0x25 && *(void **)(stub + 6) == (void *)ec_border_set;
    }
    {
        uint8_t *s = RVA(EC_LINK_SITE), *stub = s[0] == 0xE8 ? s + 5 + *(int32_t *)(s + 1) : NULL;
        sites &= stub && stub[0] == 0xFF && stub[1] == 0x25 && *(void **)(stub + 6) == (void *)ec_link_play;
    }
    CHECK(g_ec_hooked && g_ec_calls == 7 && sites && RVA(EC_ROW_PATH)[0] == 0xFF && ec_exists == (EcExistsFn)RVA(EC_EXISTS) &&
          ec_ctrl_play == (EcCtrlPlayFn)RVA(EC_CTRL_PLAY),
          "v10.6.127: row path detoured, the 2 skill burst + 4 border + 1 ability link cut-in calls go to ours, archive check found");

    ec_row_path_orig = t_ec_row_path; ec_exists = t_ec_exists; ec_card_play = t_ec_card_play; ec_border_set_orig = t_ec_border;
    memset(view, 0, sizeof view); memset(card, 0, sizeof card); memset(other, 0, sizeof other);
    *(uint32_t *)(card + 0x18) = 17600u | 0x80000000u;      /* bit 31 is not part of the id */
    *(uint32_t *)(other + 0x18) = 17632u;
    *(uint8_t **)(view + EC_VIEW_CARD) = card;
    memset((void *)g_ec_seen, 0, sizeof g_ec_seen); t_ec_exists_n = 0; t_ec_have = 1; t_ec_nrows = 0; g_ec_active = -1;

    CHECK(ec_skill_play(view, view, 199) == view && t_ec_play_pal == 0 &&
          t_ec_last && strcmp(t_ec_last, "effect/prefab/fight/eff_fight_skill_9001.lcprefab") == 0 && t_ec_nrows == 0 &&
          g_ec_active == -1, "Glendios' skill burst (row 199, ACT) -> Link Joker skill prefab, palette dropped after the call");
    ec_skill_play(view, view, 201);
    CHECK(strcmp(t_ec_last, "effect/prefab/fight/eff_fight_skill_9001.lcprefab") == 0, "row 201 (AUTO green) -> the same Link Joker prefab");
    ec_skill_play(view, view, 204);
    CHECK(strcmp(t_ec_last, "effect/prefab/fight/eff_fight_skill_9011.lcprefab") == 0, "row 204 (area version) -> skill 9011");
    ec_skill_play(view, view, 168);
    CHECK(strcmp(t_ec_last, "TABLE") == 0 && t_ec_nrows == 1 && t_ec_rows[0] == 168,
          "a row the palette does not cover (168) -> the table's path even for Glendios");
    CHECK(t_ec_exists_n == 2, "each palette prefab is checked against the archive once");

    *(uint8_t **)(view + EC_VIEW_CARD) = other; t_ec_nrows = 0;
    ec_skill_play(view, view, 199);
    CHECK(strcmp(t_ec_last, "TABLE") == 0 && t_ec_play_pal == -1 && t_ec_nrows == 1 && t_ec_rows[0] == 199,
          "another card (17632) -> the game's row 199");
    *(uint8_t **)(view + EC_VIEW_CARD) = NULL;
    ec_skill_play(view, view, 199);
    CHECK(strcmp(t_ec_last, "TABLE") == 0, "a view without a card -> the game's row");
    ec_skill_play(NULL, view, 199);
    CHECK(strcmp(t_ec_last, "TABLE") == 0, "no view -> the game's row");

    ec_border_set(NULL, card, 1);
    CHECK(t_ec_border_pal == 0 && strcmp(t_ec_last, "effect/prefab/fight/eff_fight_frame_9001.lcprefab") == 0 && g_ec_active == -1,
          "Glendios' usable border (row 186) -> Link Joker frame prefab");
    ec_border_set(NULL, other, 1);
    CHECK(t_ec_border_pal == -1 && strcmp(t_ec_last, "TABLE") == 0, "another card's border -> the game's row 186");
    ec_border_set(NULL, card, 0);
    CHECK(t_ec_border_pal == -1, "border off -> no palette");
    t_ec_nrows = 0;
    CHECK(strcmp(ec_row_path(186), "TABLE") == 0 && t_ec_nrows == 1, "outside our calls row 186 is the table's");

    memset((void *)g_ec_seen, 0, sizeof g_ec_seen); t_ec_have = 0;
    ec_border_set(NULL, card, 1);
    CHECK(strcmp(t_ec_last, "TABLE") == 0, "palette prefab missing from the archive -> the game's row");
    t_ec_have = 1; memset((void *)g_ec_seen, 0, sizeof g_ec_seen);

    /* v10.6.127: the ability link cut-in (skill cut-in squares 409 / 410, finishing cut-in streaks 408) */
    {
        EcCtrlPlayFn c0 = ec_ctrl_play;
        EcFightUiFn f0 = ec_fight_ui;
        EcLinkUiFn l0 = ec_link_ui;
        ec_ctrl_play = t_ec_ctrl_play; ec_fight_ui = t_ec_fight_ui; ec_link_ui = t_ec_link_ui;
        memset(t_ec_lui, 0, sizeof t_ec_lui); t_ec_lui_p = t_ec_lui;
        *(uint32_t *)(t_ec_lui + EC_LINK_CARD) = 17600u;
        CHECK(ec_link_play(view, 409, 0) == view && t_ec_play_pal == 0 && g_ec_active == -1 &&
              strcmp(t_ec_last, "effect/efkefc/fight/eff_fight_skill_cutin_9011.2db.lcefk") == 0,
              "Glendios' ACT skill cut-in squares (row 409) -> skill_cutin_9011");
        ec_link_play(view, 410, 0);
        CHECK(strcmp(t_ec_last, "effect/efkefc/fight/eff_fight_skill_cutin_9011.2db.lcefk") == 0, "AUTO squares (row 410) -> the same file");
        ec_link_play(view, 408, 0);
        CHECK(strcmp(t_ec_last, "effect/efkefc/fight/eff_fight_premium_cutin_9011.2db.lcefk") == 0,
              "Glendios' finishing cut-in streaks (row 408) -> premium_cutin_9011");
        *(uint32_t *)(t_ec_lui + EC_LINK_CARD) = 17632u;
        ec_link_play(view, 409, 0);
        CHECK(strcmp(t_ec_last, "TABLE") == 0 && t_ec_play_pal == -1, "another card's cut-in -> the game's row");
        t_ec_lui_p = NULL;
        ec_link_play(view, 408, 0);
        CHECK(strcmp(t_ec_last, "TABLE") == 0, "no ability link UI -> the game's row");
        ec_ctrl_play = c0; ec_fight_ui = f0; ec_link_ui = l0;
    }

    ec_row_path_orig = r0; ec_exists = e0; ec_card_play = p0; ec_border_set_orig = b0;
    g_ec_active = -1; g_ec_logs = 0;
}
