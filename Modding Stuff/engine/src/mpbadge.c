/* [Mental Pollution] unit badge (v10.6.18) and SweetLink badge (v10.6.104), included by vgdd2_engine.c.
 *
 * The field view's unit badge pass 0x140343fe0 draws the game's state icons on each unit from the fight
 * sheet ui/fight/fight (sheet in rsi): ..., 0x1b6, 0x1b8 Malwyrm (status 199, 0x1401189f0), then Hollow:
 *   0x140344cfd  call card_is_hollow 0x1401185f0 (status 208)   -> no: skip to 0x140344e52
 *                circle check 0x140125fe0(r12w), card_is_face_up  -> no: skip
 *                badge position (0x1403564c0, 0x140356500, 0x140355e30, 0x140342d90; [rbp+0x58]++ on side 1)
 *   0x140344e3d  mov r9d, 0x1b7; mov r8, rsi; mov rdx, rdi; lea rcx, [rbp+0x40]
 *   0x140344e4d  call 0x140342540 (draw sprite r9 of sheet r8 at the badge matrix)
 * [Mental Pollution] (engine status 494, card_has_mp) uses Hollow's slot: card_is_hollow answers yes for a
 * polluted unit only when called from the badge pass (return address 0x140344d02; its 4 other callers are
 * rules: events 0x19c, ...), and a mid hook at 0x140344e3d sets the same registers with sprite 665 (the
 * user's badge, icons/icons.json "unit_badges", appended to the sheet by `modtool build-icons`). The sprite
 * routine 0x1403b7630 does not bound the sprite number (records at sheet+0x20, GTSH at sheet+0x18), so the
 * badge is skipped when the sheet has no sprite 665. A unit both hollowed and polluted shows Hollow
 * (Stoicheia and Dragon Empire never share a deck). Display only: nothing here changes the fight.
 *
 * v10.6.104 SweetLink (user 2026-11-14: "new icon for the Sweet Link state", a bell-and-heart charm): the same
 * slot draws sprite 667 on a unit in the SweetLink state. The fan cards (DZ-LBT02) encode the state only as
 * a condition of their own abilities ("your soul has another card with the same card name as this card",
 * kind 5 zone 0x80055), so there is no status to read: sl_in_state checks it the same way. A card has the
 * SweetLink keyword when it has the name of one of the eight base cards in slb_keyword (every printing of
 * them shares the name; SweetLinker, Hamstera 091 has no keyword), and it is in the state when its owner's
 * soul (zone list position 10 of the fighter, +0x470 + 0x28 x position, as collab_lb.c reads the order
 * zone) holds another card with the same name in the game's card data (card_name_of 0x140277030 = a pointer
 * into the card data, the current language's name). Hollow > [Mental Pollution] > SweetLink.
 *
 * v10.6.137 Love and Berry (user 2026-11-16: new H / D / F icons, "The Love, Berry Units will show these icons
 * when the correct order is in the order zone"): a <Fashionable Witch> with Fashion Magic Cards written on it
 * (DZ-BT05/EX01-EX08, collab_lb.c g_lb_written: Hair & Makeup, Dress Up, Footwear) shows the letter of each
 * written card that has a same-named card in its owner's order zone, in a row H D F left to right (a first column
 * version covered the vanguard's soul count; the badge space is y-up). collab_lb.c lbb_mask gives the mask (bit 0 H, bit 1 D, bit 2 F) and the same slot draws ONE
 * sprite, 668 + mask - 1: icons.json "stack_badges" builds the 7 combinations as multi-part sprites 668-674
 * (atlas.stack_badges; empty slots keep their place). Lowest priority: Hollow > [Mental Pollution] > SweetLink >
 * Love and Berry. Skipped when the sheet has no sprite 674 (icons not rebuilt). */
#define MPB_SPRITE      665
#define SLB_SPRITE      667
#define LBB_SPRITE      668              /* Love and Berry: 668 + mask - 1, masks 1-7 -> 668-674 */
#define LBB_LAST        674
#define MPB_RET_BADGE   0x140344d02      /* card_is_hollow's return address in the badge pass */
#define MPB_DRAW_SITE   0x140344e3d      /* mov r9d, 0x1b7 (+ the three argument moves, 16 bytes) */
#define MPB_DRAW_CALL   0x140344e4d      /* call 0x140342540 */
#define MPB_AFTER_DRAW  0x140344e52
#define SLB_POS_SOUL    10
#define SLB_ZONE_LIST(f, pos) ((uint8_t *)(f) + 0x470 + (size_t)(pos) * 0x28)   /* +0xC count, +0x18 FightCard ** */

typedef uint8_t (*HollowFn)(uint8_t *card);
static HollowFn mpb_hollow_orig;
static int (*mpb_has_mp_fn)(uint8_t *card) = card_has_mp;
static int sl_in_state(uint8_t *card);
static int (*mpb_sweet_fn)(uint8_t *card) = sl_in_state;
static int lbb_mask(uint8_t *card);      /* collab_lb.c (included later) */
static int (*mpb_lb_fn)(uint8_t *card) = lbb_mask;
static int g_mpb_pending;                /* sprite to draw at the draw site instead of Hollow's, 0 = Hollow's own */
static int g_mpb_hooked, g_mpb_drawn_logs, g_slb_drawn_logs, g_mpb_missing_logged, g_slb_missing_logged;
static int g_lbb_drawn_logs, g_lbb_missing_logged;
static int g_slb_zone_ok;                /* the fighter's zone lists are where SLB_ZONE_LIST reads them */

/* the SweetLinker cards printed with the SweetLink keyword (base ids; reprints match by name) */
static const uint32_t slb_keyword[] = {17004 /* Vraty */, 17009 /* Ricorie */, 17028 /* Sucre */, 17038 /* Parlket */,
                                       17052 /* Uiteena */, 17072 /* Squeela */, 17084 /* Benalmia */,
                                       17085 /* Pecerne */};

static int slb_same_name(uint32_t a, uint32_t b)
{
    const wchar_t *x, *y;
    if (a == b) return 1;
    if (!a || !b || !card_name_of) return 0;
    x = card_name_of(&a);
    y = card_name_of(&b);
    return x && y && x[0] && wcscmp(x, y) == 0;
}

static int slb_has_keyword(uint32_t id)
{
    size_t i;
    for (i = 0; i < sizeof slb_keyword / sizeof slb_keyword[0]; i++)
        if (slb_same_name(id, slb_keyword[i])) return 1;
    return 0;
}

/* a unit (FightCard) is in the SweetLink state: it has the keyword and its owner's soul has another card with its name */
static int sl_in_state(uint8_t *card)
{
    uint8_t *g = game(), *f, *list, **data;
    uint32_t id;
    uint16_t player;
    int i, n;
    if (!card || !g || !g_slb_zone_ok || !fighter_of) return 0;
    id = FC_ID(card);
    player = FC_PLAYER(card);
    if (player > 1 || !slb_has_keyword(id)) return 0;
    f = (uint8_t *)fighter_of(g + (player + 0x1C) * 0x38);
    if (!f) return 0;
    list = SLB_ZONE_LIST(f, SLB_POS_SOUL);
    n = *(int32_t *)(list + 0xC);
    data = *(uint8_t ***)(list + 0x18);
    if (!data || n <= 0) return 0;
    if (n > 256) n = 256;
    for (i = 0; i < n; i++)
        if (data[i] && data[i] != card && slb_same_name(id, FC_ID(data[i]))) return 1;
    return 0;
}

/* card_is_hollow's answer: the game's own, except at the badge pass, where a polluted unit (or one in the
 * SweetLink state, or a Love and Berry unit with written cards in the order zone) that is not hollowed also
 * gets the badge (and the draw site then swaps the sprite) */
static uint8_t mpb_answer(uint8_t *card, uint8_t hollow, int at_badge)
{
    int m;
    if (!at_badge) return hollow;
    g_mpb_pending = 0;
    if (!hollow && card) {
        if (mpb_has_mp_fn(card)) g_mpb_pending = MPB_SPRITE;
        else if (mpb_sweet_fn(card)) g_mpb_pending = SLB_SPRITE;
        else if ((m = mpb_lb_fn(card)) >= 1 && m <= 7) g_mpb_pending = LBB_SPRITE + m - 1;
        if (g_mpb_pending) return 1;
    }
    return hollow;
}

static uint8_t mpb_hollow_hook(uint8_t *card)
{
    uint8_t r = mpb_hollow_orig(card);
    if (_ReturnAddress() == (void *)RVA(MPB_RET_BADGE))
        GUARDED("MP badge check", r = mpb_answer(card, r, 1));
    return r;
}

static int mpb_sheet_has(const uint8_t *sheet, int sprite)
{
    const uint8_t *gtsh;
    if (!sheet || !*(const uint8_t *const *)(sheet + 0x20)) return 0;
    gtsh = *(const uint8_t *const *)(sheet + 0x18);
    return gtsh && memcmp(gtsh, "GTSH", 4) == 0 && *(const uint32_t *)(gtsh + 0xC) > (uint32_t)sprite;
}

/* at 0x140344e3d, about to draw the Hollow badge: for a polluted unit draw sprite 665 instead, for a unit in
 * the SweetLink state sprite 667, for a Love and Berry unit 668-674 */
static void mpb_draw_cb(Regs *r)
{
    int sprite = g_mpb_pending, mp = sprite == MPB_SPRITE, lb = sprite >= LBB_SPRITE && sprite <= LBB_LAST;
    if (!sprite) return;
    g_mpb_pending = 0;
    GUARDED("MP badge draw", {
        /* the Love and Berry combinations come as one set: drawn only when the sheet has all 7 */
        if (mpb_sheet_has((const uint8_t *)r->rsi, lb ? LBB_LAST : sprite)) {
            int *logs = mp ? &g_mpb_drawn_logs : lb ? &g_lbb_drawn_logs : &g_slb_drawn_logs;
            r->r9 = (uint64_t)sprite;                 /* the stolen moves, with our sprite */
            r->r8 = r->rsi;
            r->rdx = r->rdi;
            r->rcx = r->rbp + 0x40;
            r->resume = (uint64_t)RVA(MPB_DRAW_CALL);
            if (*logs < 3) {
                (*logs)++;
                elog("MP badge: %s badge drawn (sprite %d)", mp ? "[Mental Pollution]" : lb ? "Love and Berry" : "SweetLink",
                     sprite);
            }
        } else {
            int *logged = mp ? &g_mpb_missing_logged : lb ? &g_lbb_missing_logged : &g_slb_missing_logged;
            r->resume = (uint64_t)RVA(MPB_AFTER_DRAW);   /* no such sprite: no badge */
            if (!*logged) {
                *logged = 1;
                elog("MP badge: the fight sheet has no sprite %d (run modtool build-icons); badge skipped",
                     lb ? LBB_LAST : sprite);
            }
        }
    })
}

static void install_mp_badge(void)
{
    /* 0x1401185f0 card_is_hollow: push rbx; sub rsp,0x20; mov eax,[rcx+0x5c]; mov rbx,rcx; shr eax,0xa */
    static const uint8_t hollow_bytes[] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x20, 0x8B, 0x41, 0x5C, 0x48, 0x8B, 0xD9,
                                           0xC1, 0xE8, 0x0A};
    /* 0x140344e3d: mov r9d,0x1b7; mov r8,rsi; mov rdx,rdi; lea rcx,[rbp+0x40] */
    static const uint8_t draw_bytes[] = {0x41, 0xB9, 0xB7, 0x01, 0x00, 0x00, 0x4C, 0x8B, 0xC6, 0x48, 0x8B, 0xD7,
                                         0x48, 0x8D, 0x4D, 0x40};
    /* the call after the moves and the badge-pass call site, so a different exe build is left alone */
    static const uint8_t call_bytes[] = {0xE8};
    static const uint8_t ret_bytes[] = {0x84, 0xC0, 0x0F, 0x84};   /* 0x140344d02: test al,al; je */
    /* zone list of a fighter: movsx rax,ax; lea rax,[rax+rax*4]; lea rax,[rax+0x8e]; lea rax,[rbx+rax*8] (0x140133fae) */
    static const uint8_t zone_bytes[] = {0x48, 0x0f, 0xbf, 0xc0, 0x48, 0x8d, 0x04, 0x80, 0x48, 0x8d, 0x80, 0x8e, 0x00,
                                         0x00, 0x00, 0x48, 0x8d, 0x04, 0xc3};
    if (memcmp(RVA(MPB_DRAW_CALL), call_bytes, 1) != 0 || memcmp(RVA(MPB_RET_BADGE), ret_bytes, 4) != 0 ||
        memcmp(RVA(MPB_DRAW_SITE), draw_bytes, sizeof draw_bytes) != 0) {
        elog("MP badge: unexpected bytes in the field view badge pass, NOT installed");
        return;
    }
    if (!mid_hook("MP badge sprite", RVA(MPB_DRAW_SITE), draw_bytes, sizeof draw_bytes, mpb_draw_cb)) return;
    mpb_hollow_orig = (HollowFn)hook("MP badge (card_is_hollow)", RVA(0x1401185f0), hollow_bytes, sizeof hollow_bytes,
                                     (void *)mpb_hollow_hook);
    g_mpb_hooked = mpb_hollow_orig != NULL;
    g_slb_zone_ok = memcmp(RVA(0x140133fae), zone_bytes, sizeof zone_bytes) == 0;
    elog("MP badge: %s; SweetLink badge (sprite %d) %s; Love and Berry H/D/F badge (sprites %d-%d) %s",
         g_mpb_hooked ? "on ([Mental Pollution] units show sprite 665 in Hollow's place)" : "OFF",
         SLB_SPRITE, g_mpb_hooked && g_slb_zone_ok ? "on" : "OFF (zone list bytes differ)", LBB_SPRITE, LBB_LAST,
         g_mpb_hooked ? "on" : "OFF");
}

/* ---- self test -------------------------------------------------------------------------------------------- */

static int t_mpb_mp, t_mpb_sweet, t_mpb_lb;
static int t_mpb_has_mp(uint8_t *card) { (void)card; return t_mpb_mp; }
static int t_mpb_in_sweet(uint8_t *card) { (void)card; return t_mpb_sweet; }
static int t_mpb_lb_mask(uint8_t *card) { (void)card; return t_mpb_lb; }
static const wchar_t *t_slb_name(uint32_t *id)
{
    switch (*id & 0x7FFFFFFFu) {
    case 17004: case 17174: case 17194: return L"SweetLinker, Vraty";      /* base + two printings */
    case 17009: return L"SweetLinker, Ricorie";
    case 17091: return L"SweetLinker, Hamstera";                          /* no SweetLink keyword */
    case 17028: return L"SweetLinker, Sucre";
    case 17038: return L"SweetLinker, Parlket";
    case 17052: return L"SweetLinker, Uiteena";
    case 17072: return L"SweetLinker, Squeela";
    case 17084: return L"SweetLinker, Benalmia";
    case 17085: return L"SweetLinker, Pecerne";
    default: return NULL;
    }
}
static uint8_t *t_slb_fighter_of[2];
static void *t_slb_fighter(void *slot)
{
    ptrdiff_t i = ((uint8_t *)slot - g_test_game) / 0x38 - 0x1C;
    return (i == 0 || i == 1) ? t_slb_fighter_of[i] : NULL;
}

static void self_test_mp_badge(void)
{
    static uint8_t card[0x100], gtsh[0x20], recs[16], sheet[0x30];
    static uint8_t g[0x1000], fighter[2][0x1000], unit[3][0x100], soul[4][0x100];
    static void *souls[2][4];
    int (*has0)(uint8_t *) = mpb_has_mp_fn, (*sweet0)(uint8_t *) = mpb_sweet_fn, (*lb0)(uint8_t *) = mpb_lb_fn;
    CardNameFn nm0 = card_name_of;
    FighterFn fo0 = fighter_of;
    uint8_t *tg0 = g_test_game;
    int zok = g_slb_zone_ok, i;
    Regs r;

    CHECK(g_mpb_hooked && RVA(0x1401185f0)[0] == 0xFF && RVA(MPB_DRAW_SITE)[0] == 0xFF,
          "MP badge: card_is_hollow hook + badge sprite mid hook installed");
    CHECK(g_slb_zone_ok, "SweetLink badge: a fighter's zone lists are at +0x470 + 0x28 x position (soul = 10)");
    mpb_has_mp_fn = t_mpb_has_mp;
    mpb_sweet_fn = t_mpb_in_sweet;
    mpb_lb_fn = t_mpb_lb_mask;
    t_mpb_lb = 0;

    /* the rules callers of card_is_hollow are untouched */
    t_mpb_mp = 1; t_mpb_sweet = 1; g_mpb_pending = 0;
    CHECK(mpb_answer(card, 0, 0) == 0 && !g_mpb_pending, "MP badge: other callers, polluted unit -> still not hollowed");
    CHECK(mpb_answer(card, 1, 0) == 1, "MP badge: other callers, hollowed -> hollowed");
    /* the badge pass */
    t_mpb_sweet = 0;
    CHECK(mpb_answer(card, 0, 1) == 1 && g_mpb_pending == MPB_SPRITE, "MP badge: badge pass, polluted -> badge, sprite 665 pending");
    CHECK(mpb_answer(card, 1, 1) == 1 && !g_mpb_pending, "MP badge: badge pass, hollowed (+ polluted) -> Hollow's own badge");
    t_mpb_sweet = 1;
    CHECK(mpb_answer(card, 0, 1) == 1 && g_mpb_pending == MPB_SPRITE, "SweetLink badge: polluted + SweetLink -> [Mental Pollution] wins");
    t_mpb_mp = 0;
    CHECK(mpb_answer(card, 0, 1) == 1 && g_mpb_pending == SLB_SPRITE, "SweetLink badge: badge pass, SweetLink -> badge, sprite 667 pending");
    CHECK(mpb_answer(card, 1, 1) == 1 && !g_mpb_pending, "SweetLink badge: hollowed + SweetLink -> Hollow's own badge");
    CHECK(mpb_answer(card, 0, 0) == 0 && !g_mpb_pending, "SweetLink badge: other callers, SweetLink unit -> still not hollowed");
    t_mpb_sweet = 0;
    CHECK(mpb_answer(card, 0, 1) == 0 && !g_mpb_pending, "MP badge: badge pass, neither -> no badge");
    CHECK(mpb_answer(NULL, 0, 1) == 0, "MP badge: no card -> no badge");
    /* v10.6.137 Love and Berry: mask 1-7 -> sprite 668-674, lowest priority */
    t_mpb_lb = 1;
    CHECK(mpb_answer(card, 0, 1) == 1 && g_mpb_pending == LBB_SPRITE, "LB badge: badge pass, H only (mask 1) -> sprite 668 pending");
    t_mpb_lb = 7;
    CHECK(mpb_answer(card, 0, 1) == 1 && g_mpb_pending == LBB_LAST, "LB badge: badge pass, H+D+F (mask 7) -> sprite 674 pending");
    t_mpb_lb = 4;
    CHECK(mpb_answer(card, 0, 1) == 1 && g_mpb_pending == LBB_SPRITE + 3, "LB badge: badge pass, F only (mask 4) -> sprite 671 pending");
    CHECK(mpb_answer(card, 1, 1) == 1 && !g_mpb_pending, "LB badge: hollowed -> Hollow's own badge");
    CHECK(mpb_answer(card, 0, 0) == 0 && !g_mpb_pending, "LB badge: other callers of card_is_hollow -> still not hollowed");
    t_mpb_sweet = 1;
    CHECK(mpb_answer(card, 0, 1) == 1 && g_mpb_pending == SLB_SPRITE, "LB badge: SweetLink wins over Love and Berry");
    t_mpb_sweet = 0; t_mpb_mp = 1;
    CHECK(mpb_answer(card, 0, 1) == 1 && g_mpb_pending == MPB_SPRITE, "LB badge: [Mental Pollution] wins over Love and Berry");
    t_mpb_mp = 0; t_mpb_lb = 8;
    CHECK(mpb_answer(card, 0, 1) == 0 && !g_mpb_pending, "LB badge: a mask outside 1-7 -> no badge");
    t_mpb_lb = 0;

    /* through the hook from a non-badge caller: a card with flag 0x400 makes the game's check answer no at once */
    t_mpb_mp = 1;
    *(uint32_t *)(card + 0x5C) = 0x400;
    CHECK(mpb_hollow_orig && ((HollowFn)RVA(0x1401185f0))(card) == 0 && !g_mpb_pending,
          "MP badge: hooked card_is_hollow from elsewhere -> the game's answer");

    /* the draw site: the pending sprite when the sheet has it, else the draw is skipped */
    memcpy(gtsh, "GTSH", 4);
    *(uint32_t *)(gtsh + 0xC) = SLB_SPRITE + 1;
    *(uint8_t **)(sheet + 0x18) = gtsh;
    *(uint8_t **)(sheet + 0x20) = recs;
    memset(&r, 0, sizeof r);
    r.rsi = (uint64_t)sheet; r.rdi = 0x1234; r.rbp = 0x5000; r.r9 = 0x1b7;
    g_mpb_pending = 0;
    mpb_draw_cb(&r);
    CHECK(r.resume == 0 && r.r9 == 0x1b7, "MP badge: Hollow's own badge draws unchanged");
    g_mpb_pending = MPB_SPRITE;
    mpb_draw_cb(&r);
    CHECK(r.r9 == MPB_SPRITE && r.r8 == (uint64_t)sheet && r.rdx == 0x1234 && r.rcx == 0x5040 &&
          r.resume == (uint64_t)RVA(MPB_DRAW_CALL) && !g_mpb_pending,
          "MP badge: polluted unit -> sprite 665 with Hollow's arguments, straight to the draw call");
    memset(&r, 0, sizeof r);
    r.rsi = (uint64_t)sheet; r.rdi = 0x1234; r.rbp = 0x5000; r.r9 = 0x1b7;
    g_mpb_pending = SLB_SPRITE;
    mpb_draw_cb(&r);
    CHECK(r.r9 == SLB_SPRITE && r.r8 == (uint64_t)sheet && r.rdx == 0x1234 && r.rcx == 0x5040 &&
          r.resume == (uint64_t)RVA(MPB_DRAW_CALL) && !g_mpb_pending,
          "SweetLink badge: SweetLink unit -> sprite 667 with Hollow's arguments, straight to the draw call");
    /* v10.6.137: a sheet with all the Love and Berry sprites (675) draws them, one with 668 only (674 missing) not */
    *(uint32_t *)(gtsh + 0xC) = LBB_LAST + 1;
    memset(&r, 0, sizeof r);
    r.rsi = (uint64_t)sheet; r.rdi = 0x1234; r.rbp = 0x5000; r.r9 = 0x1b7;
    g_mpb_pending = LBB_SPRITE + 5;
    mpb_draw_cb(&r);
    CHECK(r.r9 == LBB_SPRITE + 5 && r.r8 == (uint64_t)sheet && r.rdx == 0x1234 && r.rcx == 0x5040 &&
          r.resume == (uint64_t)RVA(MPB_DRAW_CALL) && !g_mpb_pending,
          "LB badge: D+F unit -> sprite 673 with Hollow's arguments, straight to the draw call");
    *(uint32_t *)(gtsh + 0xC) = LBB_SPRITE + 1;
    memset(&r, 0, sizeof r);
    r.rsi = (uint64_t)sheet; r.r9 = 0x1b7;
    g_mpb_pending = LBB_SPRITE;
    mpb_draw_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(MPB_AFTER_DRAW) && r.r9 == 0x1b7,
          "LB badge: sheet without all of 668-674 -> no badge, no draw (even for 668 itself)");
    *(uint32_t *)(gtsh + 0xC) = SLB_SPRITE;            /* a sheet with 665 + 666 only (icons not rebuilt) */
    memset(&r, 0, sizeof r);
    r.rsi = (uint64_t)sheet; r.r9 = 0x1b7;
    g_mpb_pending = SLB_SPRITE;
    mpb_draw_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(MPB_AFTER_DRAW) && r.r9 == 0x1b7, "SweetLink badge: sheet without sprite 667 -> no badge, no draw");
    *(uint32_t *)(gtsh + 0xC) = MPB_SPRITE;            /* the unmodded sheet: 665 sprites */
    memset(&r, 0, sizeof r);
    r.rsi = (uint64_t)sheet; r.r9 = 0x1b7;
    g_mpb_pending = MPB_SPRITE;
    mpb_draw_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(MPB_AFTER_DRAW) && r.r9 == 0x1b7, "MP badge: sheet without sprite 665 -> no badge, no draw");

    /* the SweetLink state itself: keyword by name, another same-named card in the owner's soul */
    memset(g, 0, sizeof g); memset(fighter, 0, sizeof fighter); memset(unit, 0, sizeof unit); memset(soul, 0, sizeof soul);
    g_test_game = g;
    card_name_of = t_slb_name;
    fighter_of = t_slb_fighter;
    g_slb_zone_ok = 1;
    t_slb_fighter_of[0] = fighter[0]; t_slb_fighter_of[1] = fighter[1];
    for (i = 0; i < 2; i++) {
        uint8_t *l = SLB_ZONE_LIST(fighter[i], SLB_POS_SOUL);
        *(void ***)(l + 0x18) = souls[i];
    }
    *(uint32_t *)(unit[0] + 0x18) = 17004; FC_PLAYER(unit[0]) = 0;            /* Vraty, player 0 */
    *(uint32_t *)(unit[1] + 0x18) = 0x80000000u | 17091; FC_PLAYER(unit[1]) = 0;   /* Hamstera (flag bit set) */
    *(uint32_t *)(unit[2] + 0x18) = 17009; FC_PLAYER(unit[2]) = 1;            /* Ricorie, player 1 */
    *(uint32_t *)(soul[0] + 0x18) = 17009;                                    /* Ricorie */
    *(uint32_t *)(soul[1] + 0x18) = 17091;                                    /* Hamstera */
    *(uint32_t *)(soul[2] + 0x18) = 17194;                                    /* Vraty SR printing */
    *(uint32_t *)(soul[3] + 0x18) = 17009;                                    /* Ricorie */
    souls[0][0] = soul[0]; souls[0][1] = soul[1];
    *(int32_t *)(SLB_ZONE_LIST(fighter[0], SLB_POS_SOUL) + 0xC) = 2;
    CHECK(!sl_in_state(unit[0]), "SweetLink badge: Vraty, soul Ricorie + Hamstera -> not in the state");
    CHECK(!sl_in_state(unit[1]), "SweetLink badge: Hamstera (no keyword) with a Hamstera in the soul -> no badge");
    souls[0][2] = soul[2];
    *(int32_t *)(SLB_ZONE_LIST(fighter[0], SLB_POS_SOUL) + 0xC) = 3;
    CHECK(sl_in_state(unit[0]), "SweetLink badge: Vraty with a Vraty printing (another id, same name) in the soul -> SweetLink");
    CHECK(!sl_in_state(unit[2]), "SweetLink badge: player 1's Ricorie does not look at player 0's soul");
    souls[1][0] = soul[3];
    *(int32_t *)(SLB_ZONE_LIST(fighter[1], SLB_POS_SOUL) + 0xC) = 1;
    CHECK(sl_in_state(unit[2]), "SweetLink badge: player 1's Ricorie with a Ricorie in player 1's soul -> SweetLink");
    souls[1][0] = unit[2];
    CHECK(!sl_in_state(unit[2]), "SweetLink badge: the unit itself listed in the soul does not count as another card");
    souls[1][0] = soul[3];
    g_slb_zone_ok = 0;
    CHECK(!sl_in_state(unit[2]), "SweetLink badge: zone list bytes differ -> never in the state");
    g_slb_zone_ok = 1;
    FC_PLAYER(unit[2]) = 2;
    CHECK(!sl_in_state(unit[2]) && !sl_in_state(NULL), "SweetLink badge: bad player / no card -> not in the state");
    CHECK(slb_has_keyword(17174) && !slb_has_keyword(17091) && !slb_has_keyword(99999),
          "SweetLink badge: keyword by name (Vraty FFR04 yes, Hamstera no, unknown id no)");

    card_name_of = nm0;
    fighter_of = fo0;
    g_test_game = tg0;
    g_slb_zone_ok = zok;
    mpb_has_mp_fn = has0;
    mpb_sweet_fn = sweet0;
    mpb_lb_fn = lb0;
    g_mpb_pending = 0;
    *(uint32_t *)(card + 0x5C) = 0;
}
