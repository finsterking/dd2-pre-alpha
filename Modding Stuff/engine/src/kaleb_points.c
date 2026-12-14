/* ---- Kaleb's Customs (private DLC, ours 2026-12-10): Point Counters, GS-TD02 ---------------------------------------
 * #included by vgdd2_engine.c before cardfilter.c, only when make_addon_engine runs with VGDD2_ADDON_KALEB=1.
 *
 * Kaleb's rules: GS-TD02/004 Tap The Hyper, rode upon by a grade 1, goes into your order zone (its own row: action 84) and
 * is your point keeper. Up to five Point Counters on it; +1 when your unit's attack hits; all removed at the end of your
 * turn; cards put one on "one of your point keepers", count them, or remove one. No retail unit keeps live abilities in
 * the order zone (units only sit there, D-BT08/044), so the keeper's three rules are applied here, not by its rows.
 *   keeper        a card 27924 in the player's order zone (zone list ePosition 17 = fighter + 0x470 + 17 * 0x28, the
 *                 layout collab_lb.c checks at 0x140133fae; checked again here, off on a mismatch).
 *   count         per player, 0 to 5 x the player's keepers, kept by the DLL (as markers / D-Legion keep fight state).
 *                 shortcut: reset when the FightMgr changes or the turn number goes back (a new fight or a replay starts at
 *                 turn 1, dl_fresh); move to the fight_setup detour if a fight can ever restart at a later turn.
 *                 2026-12-12 Kaleb: "you can have up to five Point Counters on THIS card", so a second keeper holds five
 *                 more: the cap is 5 x the keepers in the order zone. shortcut: one total per player, not per keeper card
 *                 (equal while keepers never leave the order zone; none of the 40 cards moves one); per-card counts if one does.
 *   event 24      "this unit's attack hits": +1 for the attacker's owner, if they have a keeper. The exe fires 24 through
 *                 fire_event_list (0x1400d1758, data/exe_fire_sites.json), NOT fire_event: fire_list_hook calls
 *                 kaleb_points_hit with its card, the LIVE attacker (dl_site_mate reads FC_FLAGS of it). Until 2026-12-12 the
 *                 count listened in fire_hook and never saw a hit (Kaleb's report: Tap's on-hit counter never came).
 *   event 70      (fire_hook) the turn player's end of turn: that player's count -> 0 (the event markers.c uses).
 *   condition 2790  your Point Counters <cmp> count (count_compare 1 >=, 2 <=, 3 >, 4 <, 5 =, 6 !=; 0 = >=).
 *   action 2790   put a Point Counter on one of your point keepers (nothing without a keeper or at 5).
 *   action 2791   remove one of your Point Counters.
 *   numbers 2795 / 2796 / 2797  1000 / 2000 / 3000 x your Point Counters (effect amounts, as markers.c's 134).
 *   action 2792   CONT: stat `amount & 0xFF` (1 power / 2 shield / 3 critical) + amount2 per your Point Counter (GS-TD02/001
 *                 #0). The path of gc1.c's 918 in a CONT: status_of_effect -> that stat's status kind (the game's table
 *                 0x140802920) and the per-x amount (dzbt11_e4.c's per_x_amount chain), re-applied every CONT pass.
 * Shown on screen (2026-12-11): kaleb_points_draw, a "POINT COUNTERS n/5" label per keeper (below). vgsim: engine.py kaleb_*
 * (KALEB_POINTS_MARK); the label is display only. */
#define KP_KEEPER_ID     27924u
#define KP_MAX           5
#define KP_POS_ORDER     17
#define KP_ZONE_LIST(f, pos) ((uint8_t *)(f) + 0x470 + (size_t)(pos) * 0x28)   /* +0xC count, +0x18 FightCard ** */

static int32_t kp_points[2];
static uint8_t *kp_game;
static int32_t kp_turn;
static int kp_zone_ok;
static int (*kp_keeper_fn)(uint16_t player);           /* keepers in the order zone; the self test swaps in a fake */

static int kp_has_keeper(uint16_t player)               /* how many point keepers (27924) are in the player's order zone */
{
    uint8_t *g = game(), *f, *list, **data;
    int i, n, k = 0;
    if (!g || player > 1 || !kp_zone_ok || !fighter_of) return 0;
    f = (uint8_t *)fighter_of(g + (player + 0x1C) * 0x38);
    if (!f) return 0;
    list = KP_ZONE_LIST(f, KP_POS_ORDER);
    n = *(int32_t *)(list + 0xC);
    data = *(uint8_t ***)(list + 0x18);
    if (!data || n <= 0) return 0;
    if (n > 256) n = 256;
    for (i = 0; i < n; i++)
        if (data[i] && FC_ID(data[i]) == KP_KEEPER_ID) k++;
    return k;
}

static void kp_fresh(void)
{
    uint8_t *g = game();
    int32_t t = turn_no();
    if (g != kp_game || t < kp_turn) { kp_points[0] = kp_points[1] = 0; kp_game = g; }
    kp_turn = t;
}

static int kp_get(uint16_t player)
{
    if (player > 1) return 0;
    kp_fresh();
    return kp_points[player];
}

/* +n (n < 0 removes), kept in 0 .. 5 x keepers; no keeper -> nothing added. Returns the change. */
static int kp_add(uint16_t player, int n)
{
    int before, keepers, v;
    if (player > 1) return 0;
    kp_fresh();
    keepers = kp_keeper_fn ? kp_keeper_fn(player) : 0;
    if (n > 0 && keepers <= 0) return 0;
    before = kp_points[player];
    v = before + n;
    if (v < 0) v = 0;
    if (n > 0 && v > KP_MAX * keepers) v = before > KP_MAX * keepers ? before : KP_MAX * keepers;   /* never lowered by an add */
    kp_points[player] = v;
    if (kp_points[player] != before) elog("kaleb: player %u Point Counters %d -> %d", player, before, kp_points[player]);
    return kp_points[player] - before;
}

/* event 70 (fire_hook): the turn player's end of turn removes all of that player's counters */
static void kaleb_points_event(uint16_t player, uint16_t ev, uint8_t *rec)
{
    (void)rec;
    if (ev == 70) kp_add(player, -0x7FFF);
}

/* event 24 (fire_list_hook): `live` = the attacking unit whose attack hit; +1 for its owner */
static void kaleb_points_hit(uint8_t *live)
{
    if (live) kp_add(FC_PLAYER(live), 1);
}

static uint8_t kaleb_points_condition(void *ctx, int count, uint16_t cmp)
{
    uint8_t r = 0;
    GUARDED("kaleb condition 2790", {
        int n = ctx ? kp_get(*(uint16_t *)((uint8_t *)ctx + 4)) : 0;
        switch (cmp) {
        case 2: r = n <= count; break;
        case 3: r = n > count; break;
        case 4: r = n < count; break;
        case 5: r = n == count; break;
        case 6: r = n != count; break;
        default: r = n >= count; break;
        }
    })
    return r;
}

static int kaleb_points_number(void *ctx, int value)
{
    int n = 0;
    GUARDED("kaleb numbers 2795-2797", n = ctx ? (value - 2794) * 1000 * kp_get(*(uint16_t *)((uint8_t *)ctx + 4)) : 0);
    return n;
}

static void kaleb_points_action(uint16_t player, int16_t action)
{
    kp_add(player, action == 2790 ? 1 : -1);
}

#define KP_ACT_CONT 2792
/* status_of_effect: 2792 -> the stat's status kind; 0 = not ours, -1 = no status */
static int32_t kaleb_points_status_kind(uint8_t *eff)
{
    int32_t st;
    if (!eff || *(int16_t *)(eff + 0x68) != KP_ACT_CONT) return 0;
    st = *(int32_t *)(eff + 0x6C) & 0xFF;
    return st >= 1 && st <= 3 ? ((int32_t *)RVA(0x140802920))[st] : -1;
}

/* per_x_amount chain (dzbt11_e4.c x4_perx_hook): 2792's amount = amount2 x the ability owner's Point Counters */
static int32_t kaleb_points_perx(void *rec, void *ab, void *eff, int32_t r)
{
    int32_t out = r;
    (void)ab;
    if (!eff || *(int16_t *)((uint8_t *)eff + 0x68) != KP_ACT_CONT) return r;
    GUARDED("kaleb action 2792 CONT amount",
            out = rec ? *(int32_t *)((uint8_t *)eff + 0x70) * kp_get(OWNER((uint8_t *)rec)) : 0);
    return out;
}

/* ---- the on-screen label (user 2026-12-11 picked "B"): "POINT COUNTERS n/5" for each player with a point keeper ----------
 * Drawn every frame inside the battle log's draw (battlelog.c bl_draw, after its HUD-hidden / font checks: cut-ins hide it
 * too), with its helpers: the fight sheet's red bar (cb_sheet 12 sprite 21, the log header) and the game's font (bl_text).
 * The bottom side = bl_bottom (the log's own "you"). Place: vgdd2_ui.ini next to VGDD2.exe (read when it changes, as the log's
 * keys): kaleb_points_x / kaleb_points_y (bottom side), kaleb_points_top_x / kaleb_points_top_y, kaleb_points_h.
 * shortcut: the built-in place was chosen without a screenshot of a fight (no game launches): move it from the user's one.
 * No battle log (its draw hook not installed) = no label. */
typedef struct { float x, y, top_x, top_y, h; } KpPlace;
static const KpPlace kp_place_default = {1500, 860, 1500, 170, 34};
static KpPlace kp_place = {1500, 860, 1500, 170, 34};
static ULONGLONG kp_ini_check;
static FILETIME kp_ini_time;

static void kp_place_parse(const char *buf, KpPlace *p)
{
    static const struct { const char *key; size_t off; } keys[] = {
        {"kaleb_points_x", offsetof(KpPlace, x)}, {"kaleb_points_y", offsetof(KpPlace, y)},
        {"kaleb_points_top_x", offsetof(KpPlace, top_x)}, {"kaleb_points_top_y", offsetof(KpPlace, top_y)},
        {"kaleb_points_h", offsetof(KpPlace, h)}};
    size_t i;
    *p = kp_place_default;
    for (i = 0; i < sizeof keys / sizeof keys[0]; i++) {
        const char *k = buf, *v;
        size_t n = strlen(keys[i].key);
        while ((k = strstr(k, keys[i].key)) != NULL) {
            v = k + n;
            while (*v == ' ' || *v == '\t') v++;
            if (*v == '=' && (k == buf || k[-1] == '\n' || k[-1] == '\r' || k[-1] == ' ')) {
                *(float *)((uint8_t *)p + keys[i].off) = strtof(v + 1, NULL);
                break;
            }
            k += n;
        }
    }
    if (p->h < 16) p->h = 16;
}

static void kp_place_poll(ULONGLONG now)
{
    WIN32_FILE_ATTRIBUTE_DATA a;
    if (!cb_ini_path[0] || now - kp_ini_check < 500) return;
    kp_ini_check = now;
    if (!GetFileAttributesExA(cb_ini_path, GetFileExInfoStandard, &a)) { kp_place = kp_place_default; return; }
    if (!CompareFileTime(&a.ftLastWriteTime, &kp_ini_time)) return;
    kp_ini_time = a.ftLastWriteTime;
    {
        char buf[4096];
        FILE *f = NULL;
        if (fopen_s(&f, cb_ini_path, "rb") == 0 && f) {
            size_t n = fread(buf, 1, sizeof buf - 1, f);
            fclose(f);
            buf[n] = 0;
            kp_place_parse(buf, &kp_place);
            elog("kaleb points: label at %.0f,%.0f / top %.0f,%.0f height %.0f", kp_place.x, kp_place.y, kp_place.top_x,
                 kp_place.top_y, kp_place.h);
        }
    }
}

static void kp_label(wchar_t *out, size_t cap, int top, int n, int max)
{
    _snwprintf_s(out, cap, _TRUNCATE, top ? L"OPPONENT POINT COUNTERS %d/%d" : L"POINT COUNTERS %d/%d", n, max);
}

#define KP_WK_KEEPERS 4                                 /* width cache: up to 4 keepers (20 counters); more = measured each frame */
static void kaleb_points_draw(void *ctx)
{
    static float wk[2][KP_WK_KEEPERS][KP_MAX * KP_WK_KEEPERS + 1];   /* bl_text's width cache, one per label text */
    uint8_t *g = game(), *bar;
    int side;
    if (!ctx || !g || !kp_keeper_fn) return;
    kp_place_poll(GetTickCount64());
    bar = cb_sheet(12, 21);
    for (side = 0; side < 2; side++) {
        uint16_t player = (uint16_t)(side ? !bl_bottom(g) : bl_bottom(g));
        int n, keepers;
        float h = kp_place.h, x = side ? kp_place.top_x : kp_place.x, y = side ? kp_place.top_y : kp_place.y, tw, pad = h * 0.5f;
        float once = 0, *w;
        wchar_t s[48];
        if ((keepers = kp_keeper_fn(player)) <= 0) continue;
        n = kp_get(player);
        kp_label(s, 48, side, n, KP_MAX * keepers);
        w = keepers <= KP_WK_KEEPERS && n <= KP_MAX * KP_WK_KEEPERS ? &wk[side][keepers - 1][n] : &once;
        if (*w <= 0) bl_text(ctx, -4000, y, h * 0.62f, s, w, 0, 0xFFFFFF00u, 0);   /* measure, invisible */
        tw = *w * h * 0.62f;
        if (bar) cb_put(ctx, bar, 21, x, y, tw + 2 * pad, h, 0xFFFFFFFFu);
        bl_text(ctx, x + pad, y + h * 0.19f, h * 0.62f, s, w, 0, 0xFFFFFFFFu, 0);
    }
}

static int kp_fake_keepers[2];
static int kp_fake_keeper(uint16_t player) { return player < 2 ? kp_fake_keepers[player] : 0; }

static void self_test_kaleb_points(void)
{
    int (*real)(uint16_t) = kp_keeper_fn;
    uint8_t ctx[8] = {0}, live[0x20] = {0};
    int i;
    kp_keeper_fn = kp_fake_keeper;
    kp_fake_keepers[0] = 1; kp_fake_keepers[1] = 0;
    kp_points[0] = kp_points[1] = 0;
    kp_game = game(); kp_turn = turn_no();
    for (i = 0; i < 7; i++) kaleb_points_hit(NULL);             /* no card: nothing */
    kaleb_points_event(0, 24, NULL);                              /* fire_hook never counts 24 (the exe fires it as a list) */
    CHECK(kp_get(0) == 0, "kaleb: event 24 without a card adds nothing");
    *(uint16_t *)(live + 0xC) = 0;
    kaleb_points_hit(live);                                       /* fire_list_hook's card = the LIVE attacker */
    CHECK(kp_get(0) == 1 && kp_get(1) == 0, "kaleb: event 24 (attack hits) counted from fire_list_hook (the live attacker's owner)");
    kaleb_points_action(0, 2791);
    for (i = 0; i < 7; i++) kaleb_points_action(0, 2790);
    kaleb_points_action(1, 2790);                                 /* player 1 has no keeper */
    CHECK(kp_get(0) == 5 && kp_get(1) == 0, "kaleb: point counters (hit +1, max 5, cleared at the end of your turn)");
    *(uint16_t *)(ctx + 4) = 0;
    CHECK(kaleb_points_number(ctx, 2797) == 15000 && kaleb_points_number(ctx, 2795) == 5000 &&
          kaleb_points_condition(ctx, 1, 1) && !kaleb_points_condition(ctx, 2, 2), "kaleb: numbers 2795/2797 + condition 2790");
    kaleb_points_event(1, 70, NULL);
    CHECK(kp_get(0) == 5, "kaleb: the opponent's end of turn keeps your counters");
    kaleb_points_action(0, 2791);
    kaleb_points_event(0, 70, NULL);
    CHECK(kp_get(0) == 0, "kaleb: action 2791 removes one, your end of turn removes all");
    kp_fake_keepers[0] = 2;                                       /* Kaleb 2026-12-12: up to five on THIS card, per keeper */
    for (i = 0; i < 12; i++) kaleb_points_action(0, 2790);
    i = kp_get(0);
    kp_fake_keepers[0] = 1;
    kaleb_points_action(0, 2790);                                 /* a keeper gone: an add never lowers the count */
    CHECK(i == 10 && kp_get(0) == 10, "kaleb: two point keepers hold up to 10 Point Counters");
    kaleb_points_event(0, 70, NULL);
    {   /* through the author's dispatchers (the lines kaleb_files adds); GUARDED: fake contexts */
        uint8_t eff[0x80] = {0};
        int v = -1;
        uint8_t c1 = 0, c2 = 1;
        kp_points[0] = 2;
        GUARDED("kaleb self test: condition hook", { c1 = cond_hook(ctx, NULL, NULL, NULL, 2790, NULL, NULL, 2, 5);
                                                     c2 = cond_hook(ctx, NULL, NULL, NULL, 2790, NULL, NULL, 3, 1); });
        CHECK(c1 == 1 && c2 == 0, "kaleb: condition 2790 through the condition hook");
        *(int16_t *)(eff + 0x68) = 2790;
        GUARDED("kaleb self test: effect hook", eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL));
        CHECK(kp_get(0) == 3, "kaleb: action 2790 through the effect hook");
        GUARDED("kaleb self test: number hook", v = resolve_hook(ctx, 2796, NULL, NULL));
        CHECK(v == 6000, "kaleb: number 2796 through the number hook");
    }
    {   /* action 2792 (CONT): power status kind + amount2 x points through the per-x amount */
        uint8_t eff[0x80] = {0}, crec[8] = {0};
        kp_points[0] = 3;
        *(int16_t *)(eff + 0x68) = KP_ACT_CONT; *(int32_t *)(eff + 0x6C) = 1; *(int32_t *)(eff + 0x70) = 2000;
        *(uint16_t *)(crec + 4) = 0;
        CHECK(kaleb_points_perx(crec, NULL, eff, 777) == 6000 && kaleb_points_status_kind(eff) == ((int32_t *)RVA(0x140802920))[1],
              "kaleb: action 2792 CONT = power status, 2000 x 3 points");
        CHECK(status_of_effect(eff) == ((int32_t *)RVA(0x140802920))[1], "kaleb: action 2792 through status_of_effect (power)");
        *(int16_t *)(eff + 0x68) = 918;
        CHECK(kaleb_points_perx(crec, NULL, eff, 777) == 777 && kaleb_points_status_kind(eff) == 0, "kaleb: 2792 leaves other actions alone");
    }
    {   /* the on-screen label: its text and the vgdd2_ui.ini keys (the drawing itself needs a fight: not testable here) */
        wchar_t s[48];
        KpPlace p;
        kp_label(s, 48, 0, 3, 5);
        CHECK(!wcscmp(s, L"POINT COUNTERS 3/5"), "kaleb: Point Counter label text");
        kp_label(s, 48, 1, 7, 10);
        CHECK(!wcscmp(s, L"OPPONENT POINT COUNTERS 7/10"), "kaleb: Point Counter label maximum = 5 x keepers");
        kp_place_parse("battlelog_x = 4\nkaleb_points_top_x = 1200\r\nkaleb_points_y=700\nkaleb_points_h = 40\n", &p);
        CHECK(p.top_x == 1200 && p.y == 700 && p.h == 40 && p.x == kp_place_default.x && p.top_y == kp_place_default.top_y,
              "kaleb: Point Counter label place from vgdd2_ui.ini (kaleb_points_x / _y / _top_x / _top_y / _h)");
    }
    kp_keeper_fn = real;
    kp_points[0] = kp_points[1] = 0;
    kp_fake_keepers[0] = kp_fake_keepers[1] = 0;
}

static void install_kaleb_points(void)
{
    /* zone list of a fighter (0x140133fae, as collab_lb.c): movsx rax,ax; lea rax,[rax+rax*4]; lea rax,[rax+0x8e]; lea rax,[rbx+rax*8] */
    static const uint8_t zone_bytes[] = {0x48, 0x0f, 0xbf, 0xc0, 0x48, 0x8d, 0x04, 0x80, 0x48, 0x8d, 0x80, 0x8e, 0x00,
                                         0x00, 0x00, 0x48, 0x8d, 0x04, 0xc3};
    kp_zone_ok = memcmp(RVA(0x140133fae), zone_bytes, sizeof zone_bytes) == 0;
    kp_keeper_fn = kp_has_keeper;
    elog("kaleb points: order zone list %s", kp_zone_ok ? "ok" : "MISMATCH: no keeper is ever found (points off)");
}
