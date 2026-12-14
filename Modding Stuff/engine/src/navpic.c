/* Navigator pictures of fan characters (v10.6.46), included by vgdd2_engine.c.
 *
 * A Room table seat shows its player's navigator (the main menu character, g_save +0x40038) as a picture
 * from ui/menu/fightmenu/fightmenu.gtx: sprite 0xB9 + navigator - 1. That sheet has 232 sprites: 0xB9-0xE6
 * are the 46 game characters, 0xE7 is unrelated, and the sprite routine 0x1403b7630 has no bound. A fan
 * character (47-57) as navigator therefore drew a wrong sprite (47) or read past the sprite list and
 * crashed (48+): tester crash 2026-11-03, navigator 51 Sophie Belle, room_tables_draw 0x14021d412 ->
 * 0x1403b80c3. The game builds this sprite number the same way at five places:
 *   0x14021d3b1  room_tables_draw (Room table seats)          sheet [rsp+0x78]
 *   0x1401ed656  sub_1401ecea0                                  sheet r13
 *   0x1402014fc  sub_140200970 (next to the Fighter Log)        sheet rdi
 *   0x140201782  sub_140200970                                  sheet r8
 *   0x14022b1d7  sub_14022ab40 (room screens)                   sheet rbx
 * A mid hook right after each one rewrites r9 for numbers past 46. v10.6.47: the fan fighters' own pictures
 * are new sprites 232 + character - 47 of the same sheet (modtool build-icons from icons.json
 * "navigator_pictures", made by navpics.py; the package installs them): drawn when the sheet has that
 * sprite as a real picture (one part on a page, 136 px high). Otherwise, as v10.6.46: Yu-yu (DD1) 55 and
 * Tohya (DD1) 56 show their DD2 characters 19 and 21 (only while those numbers are the Dear Days 1 art
 * entries of vgdd2_fanchars.txt, not a custom fighter), every other fan character shows no picture (sprite
 * -1: the sprite routine returns at once). Any sprite the sheet does not have is skipped too. Characters
 * 1-46 are untouched. Display only.
 * Ours (v10.6.56): our sheet already had fan sprites, the CPU list plates of tools/mod_pipeline/make_cpu_plate.py at the
 * plate numbering (0xB8 + character; 47 -> 0xF1, 57 -> 0xF2, 58 -> 0xF3; since v10.6.57 this hook also serves the CPU list). The donor's 232 + character - 47
 * would show another fighter's plate, so the pictures are looked up there (nav_own_sprite), up to 58. make_cpu_plate.py fills
 * every fan navigator's plate (the donor's nav_NN.png where we have no crop). */
#define NAV_GAME_CHARS   46
#define NAV_SPRITE_BASE  0xB8            /* sprite = 0xB8 + character */
#define NAV_FAN_SPRITE   232             /* v10.6.47: fan character 47's own picture, 48 the next, ... */
#define NAV_HEIGHT       136             /* every navigator picture is one part this high */

static int g_nav_hooked, g_nav_sites;
static uint8_t g_nav_logged[FAN_LAST + 1];   /* logged character n once (v10.6.146: was a 32-bit mask, 32-63) */

/* the picture shown for character v: v itself (1-46), the DD2 original of a DD1-art fan fighter, or 0 */
static int nav_picture(int v)
{
    const FanChar *c;
    if (v >= 1 && v <= NAV_GAME_CHARS) return v;
    if (v != 55 && v != 56) return 0;
    c = fan_char(v);
    if (!c || c->layout != 0 || c->s240 <= 0.0f) return 0;   /* a custom fighter ("N L" line) is someone else */
    return v == 55 ? 19 : 21;
}

static int nav_sheet_has(const uint8_t *sheet, int sprite)
{
    const uint8_t *gtsh;
    if (!sheet || sprite < 0 || !*(const uint8_t *const *)(sheet + 0x20)) return 0;
    gtsh = *(const uint8_t *const *)(sheet + 0x18);
    return gtsh && memcmp(gtsh, "GTSH", 4) == 0 && *(const uint32_t *)(gtsh + 0xC) > (uint32_t)sprite;
}

/* v10.6.47: the sheet's sprite is a navigator picture: one part, on a page, NAV_HEIGHT high (records at
   sheet+0x20: u32 parts, u32 offset of the first part from GTSH; part: i32 page, u32 rect, i16 x, y, u16 w, h) */
static int nav_is_picture(const uint8_t *sheet, int sprite)
{
    const uint8_t *rec, *part;
    if (!nav_sheet_has(sheet, sprite)) return 0;
    rec = *(const uint8_t *const *)(sheet + 0x20) + 12 * (size_t)sprite;
    if (*(const uint32_t *)rec != 1) return 0;
    part = *(const uint8_t *const *)(sheet + 0x18) + *(const uint32_t *)(rec + 4);
    return *(const int32_t *)part >= 0 && *(const uint16_t *)(part + 14) == NAV_HEIGHT;
}

/* ours: where make_cpu_plate.py put character v's plate (see the top) */
static int nav_own_sprite(int v)
{
    if (v == 47) return 0xF1;
    if (v >= 57 && v <= FAN_LAST) return 0xF2 + v - 57;   /* 57 0xF2, 58 0xF3, v10.6.58: 59 0xF4, 60 0xF5, v10.6.60: 61 0xF6, v10.6.70: 62 0xF7, v10.6.146: ... 99 0x11C */
    return NAV_SPRITE_BASE + v;
}

/* r9d = 0xB8 + character, as the game computed it; returns the sprite to draw (-1 = none) */
static int32_t nav_sprite(int32_t sprite, const uint8_t *sheet)
{
    int v = sprite - NAV_SPRITE_BASE, pic;
    if (sprite == -1 || v <= NAV_GAME_CHARS) return sprite;   /* the game's own (or below the pictures: not ours) */
    if (v <= FAN_LAST && nav_is_picture(sheet, nav_own_sprite(v))) {
        if (!g_nav_logged[v]) {
            g_nav_logged[v] = 1;
            elog("navigator pictures: character %d shown with its own picture (sprite %d)", v, nav_own_sprite(v));
        }
        return nav_own_sprite(v);
    }
    pic = nav_picture(v);
    sprite = pic ? NAV_SPRITE_BASE + pic : -1;
    if (sprite != -1 && sheet && !nav_sheet_has(sheet, sprite)) sprite = -1;
    if (v >= 0 && v <= FAN_LAST && !g_nav_logged[v]) {
        g_nav_logged[v] = 1;
        if (pic) elog("navigator pictures: character %d shown as character %d", v, pic);
        else elog("navigator pictures: character %d has no picture in the game: none shown", v);
    }
    return sprite;
}

static void nav_fix(Regs *r, const uint8_t *sheet)
{
    GUARDED("navigator picture", r->r9 = (uint32_t)nav_sprite((int32_t)(uint32_t)r->r9, sheet));
}

static void nav_cb_tables(Regs *r) { nav_fix(r, *(const uint8_t *const *)(r->rsp + 0x78)); }
static void nav_cb_r13(Regs *r) { nav_fix(r, (const uint8_t *)r->r13); }
static void nav_cb_rdi(Regs *r) { nav_fix(r, (const uint8_t *)r->rdi); }
static void nav_cb_r8(Regs *r) { nav_fix(r, (const uint8_t *)r->r8); }
static void nav_cb_rbx(Regs *r) { nav_fix(r, (const uint8_t *)r->rbx); }

typedef struct NavSite {
    const char *name;
    uint64_t calc;                        /* add r9d, 0xb9 / lea r9d, [rsi+0xb8] (7 bytes) */
    uint64_t site;                        /* the instruction after it */
    const uint8_t *bytes;
    size_t len;
    MidCb cb;
} NavSite;

static void install_nav_pictures(void)
{
    static const uint8_t add_b9[] = {0x41, 0x81, 0xC1, 0xB9, 0x00, 0x00, 0x00};   /* add r9d, 0xb9 */
    static const uint8_t lea_b8[] = {0x44, 0x8D, 0x8E, 0xB8, 0x00, 0x00, 0x00};   /* lea r9d, [rsi+0xb8] */
    /* mov byte [rsp+0x58],1; movdqa xmm0,xmm12; psrldq xmm0,8 */
    static const uint8_t s_tables[] = {0xC6, 0x44, 0x24, 0x58, 0x01, 0x66, 0x41, 0x0F, 0x6F, 0xC4, 0x66, 0x0F,
                                       0x73, 0xD8, 0x08};
    /* mov dword [rsp+0x20],-1; mov r8,r13; mov rdx,rdi */
    static const uint8_t s_ecea0[] = {0xC7, 0x44, 0x24, 0x20, 0xFF, 0xFF, 0xFF, 0xFF, 0x4D, 0x8B, 0xC5, 0x48, 0x8B,
                                      0xD7};
    /* movd [rsp+0x50],xmm0; mov r8,rdi; movss xmm0,[rsp+0x6c] */
    static const uint8_t s_log1[] = {0x66, 0x0F, 0x7E, 0x44, 0x24, 0x50, 0x4C, 0x8B, 0xC7, 0xF3, 0x0F, 0x10, 0x44,
                                     0x24, 0x6C};
    /* psrldq xmm0,8; mov edx,1; movd [rsp+0x50],xmm0 */
    static const uint8_t s_log2[] = {0x66, 0x0F, 0x73, 0xD8, 0x08, 0xBA, 0x01, 0x00, 0x00, 0x00, 0x66, 0x0F, 0x7E,
                                     0x44, 0x24, 0x50};
    /* mov dword [rsp+0x20],-1; mov r8,rbx; lea rcx,[rsp+0x40] */
    static const uint8_t s_room[] = {0xC7, 0x44, 0x24, 0x20, 0xFF, 0xFF, 0xFF, 0xFF, 0x4C, 0x8B, 0xC3, 0x48, 0x8D,
                                     0x4C, 0x24, 0x40};
    static const NavSite sites[] = {
        {"navigator picture (room tables)", 0x14021d3b1, 0x14021d3b8, s_tables, sizeof s_tables, nav_cb_tables},
        {"navigator picture (0x1401ecea0)", 0x1401ed656, 0x1401ed65d, s_ecea0, sizeof s_ecea0, nav_cb_r13},
        {"navigator picture (0x140200970 a)", 0x1402014fc, 0x140201503, s_log1, sizeof s_log1, nav_cb_rdi},
        {"navigator picture (0x140200970 b)", 0x140201782, 0x140201789, s_log2, sizeof s_log2, nav_cb_r8},
        {"navigator picture (0x14022ab40)", 0x14022b1d7, 0x14022b1de, s_room, sizeof s_room, nav_cb_rbx},
    };
    size_t i;
    for (i = 0; i < sizeof sites / sizeof sites[0]; i++) {
        const NavSite *s = &sites[i];
        const uint8_t *calc = s->calc == 0x14022b1d7 ? lea_b8 : add_b9;
        if (memcmp(RVA(s->calc), calc, 7) != 0) {
            elog("%s: unexpected bytes at %p, NOT installed", s->name, (void *)RVA(s->calc));
            continue;
        }
        if (mid_hook(s->name, RVA(s->site), s->bytes, s->len, s->cb)) g_nav_sites++;
    }
    g_nav_hooked = g_nav_sites == (int)(sizeof sites / sizeof sites[0]);
    elog("navigator pictures: %d of %d sites (fan characters 47-%d: their own plates, else none)",
         g_nav_sites, (int)(sizeof sites / sizeof sites[0]), FAN_LAST);
}

/* ---- self test -------------------------------------------------------------------------------------------- */

static void self_test_nav_pictures(void)
{
    static uint8_t gtsh[0x20], recs[16], sheet[0x30];
    size_t saved_n = g_fan_n;
    uint8_t saved_logged[sizeof g_nav_logged];
    FanChar saved[FAN_MAX];
    Regs r;
    elog("self test: navigator pictures (v10.6.46)");
    CHECK(g_nav_hooked && RVA(0x14021d3b8)[0] == 0xFF && RVA(0x1401ed65d)[0] == 0xFF && RVA(0x140201503)[0] == 0xFF &&
          RVA(0x140201789)[0] == 0xFF && RVA(0x14022b1de)[0] == 0xFF, "navigator pictures: all 5 sites hooked");
    memcpy(saved, g_fans, sizeof saved);
    memcpy(saved_logged, g_nav_logged, sizeof saved_logged);

    memcpy(gtsh, "GTSH", 4);
    *(uint32_t *)(gtsh + 0xC) = 232;                              /* fightmenu.gtx unmodded */
    *(uint8_t **)(sheet + 0x18) = gtsh;
    *(uint8_t **)(sheet + 0x20) = recs;
    CHECK(nav_sprite(0xB9, sheet) == 0xB9 && nav_sprite(0xB8 + 46, sheet) == 0xE6 && nav_sprite(0xB8 + 30, sheet) == 0xD6,
          "navigator pictures: characters 1 / 30 / 46 keep the game's sprite");
    CHECK(nav_sprite(-1, sheet) == -1 && nav_sprite(0x54, sheet) == 0x54 && nav_sprite(0xB8, sheet) == 0xB8,
          "navigator pictures: -1 and numbers below the pictures are left alone");
    CHECK(nav_sprite(0xB8 + 51, sheet) == -1 && nav_sprite(0xB8 + 47, sheet) == -1 && nav_sprite(0xB8 + 57, sheet) == -1,
          "navigator pictures: fan characters 47 / 51 / 57 show no picture (no read past sprite 231)");
    CHECK(nav_sprite(0xB8 + 1000, sheet) == -1 && nav_sprite(0x7FFFFFF0, NULL) == -1,
          "navigator pictures: any number past the pictures -> none");

    /* 55 / 56 = Dear Days 1 art lines (12 values): the DD2 originals 19 / 21 */
    g_fan_n = 2;
    memset(g_fans, 0, 2 * sizeof g_fans[0]);
    g_fans[0].id = 55; g_fans[0].s240 = 0.9f;
    g_fans[1].id = 56; g_fans[1].s240 = 0.9f;
    CHECK(nav_sprite(0xB8 + 55, sheet) == 0xB8 + 19 && nav_sprite(0xB8 + 56, sheet) == 0xB8 + 21,
          "navigator pictures: Yu-yu (DD1) 55 / Tohya (DD1) 56 show DD2 Yu-yu 19 / Tohya 21");
    g_fans[0].layout = 46; g_fans[0].s240 = 0.0f;                /* a custom fighter "55 46" */
    CHECK(nav_sprite(0xB8 + 55, sheet) == -1, "navigator pictures: a custom fighter at 55 shows no picture");
    g_fan_n = 0;
    CHECK(nav_sprite(0xB8 + 56, sheet) == -1, "navigator pictures: 56 not installed -> no picture");
    g_fan_n = 2;
    *(uint32_t *)(gtsh + 0xC) = 0xB8 + 20;                        /* a sheet without sprite 0xB8 + 21 */
    CHECK(nav_sprite(0xB8 + 56, sheet) == -1, "navigator pictures: a sprite the sheet lacks is skipped");

    /* v10.6.47: the fan fighters' own pictures (sprites 232 + character - 47) */
    {
        static uint8_t g2[0x400], recs2[12 * 242], sheet2[0x30];
        memset(g2, 0, sizeof g2); memset(recs2, 0, sizeof recs2);
        memcpy(g2, "GTSH", 4);
        *(uint32_t *)(g2 + 0xC) = 242;
        *(uint8_t **)(sheet2 + 0x18) = g2;
        *(uint8_t **)(sheet2 + 0x20) = recs2;
        *(uint32_t *)(recs2 + 12 * 235) = 1; *(uint32_t *)(recs2 + 12 * 235 + 4) = 0x100;   /* 51: a picture (ours: 0xB8 + 51) */
        *(int32_t *)(g2 + 0x100) = 10; *(uint16_t *)(g2 + 0x10E) = 136;
        *(uint32_t *)(recs2 + 12 * 232) = 1; *(uint32_t *)(recs2 + 12 * 232 + 4) = 0x140;   /* 48: layout box only */
        *(int32_t *)(g2 + 0x140) = -1; *(uint16_t *)(g2 + 0x14E) = 1;
        *(uint32_t *)(recs2 + 12 * 239) = 1; *(uint32_t *)(recs2 + 12 * 239 + 4) = 0x180;   /* 55: 78 px high */
        *(int32_t *)(g2 + 0x180) = 10; *(uint16_t *)(g2 + 0x18E) = 78;
        g_fan_n = 0;
        CHECK(nav_sprite(0xB8 + 51, sheet2) == 235, "navigator pictures: fan 51 with its own picture -> sprite 235 (ours)");
        CHECK(nav_sprite(0xB8 + 48, sheet2) == -1, "navigator pictures: a layout-box-only sprite is not a picture -> none");
        CHECK(nav_sprite(0xB8 + 55, sheet2) == -1, "navigator pictures: a sprite of another height is not a picture -> fallback");
        CHECK(nav_sprite(0xB8 + 57, sheet2) == -1, "navigator pictures: 57 (ours 0xF2 = 242) past the sheet's 242 sprites -> none");
        CHECK(nav_own_sprite(47) == 0xF1 && nav_own_sprite(58) == 0xF3 && nav_own_sprite(50) == 0xB8 + 50 &&
              nav_own_sprite(59) == 0xF4 && nav_own_sprite(60) == 0xF5 && nav_own_sprite(61) == 0xF6 && nav_own_sprite(62) == 0xF7 &&
              nav_own_sprite(63) == 0xF8 && nav_own_sprite(99) == 0x11C && nav_own_sprite(110) == 0x127 &&
              nav_own_sprite(199) == 0x180 && nav_own_sprite(200) == 0xB8 + 200,
              "navigator pictures: our plate numbering (47 0xF1, 50 0xEA, 58 0xF3, ... 63 0xF8, 99 0x11C, 110 0x127, 199 0x180, 200 not ours)");
        CHECK(nav_sprite(0xB8 + 30, sheet2) == 0xB8 + 30, "navigator pictures: game character 30 unchanged with fan pictures");
        *(uint32_t *)(g2 + 0xC) = 232;
        CHECK(nav_sprite(0xB8 + 51, sheet2) == -1, "navigator pictures: unmodded sheet (232 sprites) -> none for 51");
        g_fan_n = 2;
    }

    /* through a callback: r9 rewritten in place, upper half cleared */
    *(uint32_t *)(gtsh + 0xC) = 232;
    memset(&r, 0, sizeof r);
    r.r9 = 0xFFFFFFFF00000000ull | (uint32_t)(0xB8 + 51); r.rdi = (uint64_t)sheet;
    nav_cb_rdi(&r);
    CHECK(r.r9 == 0xFFFFFFFFull && r.resume == 0, "navigator pictures: callback sets r9d = -1 for 51 and continues");
    r.r9 = 0xB8 + 12; nav_cb_rdi(&r);
    CHECK(r.r9 == 0xB8 + 12, "navigator pictures: callback leaves character 12 alone");

    memcpy(g_fans, saved, sizeof saved);
    g_fan_n = saved_n;
    memcpy(g_nav_logged, saved_logged, sizeof saved_logged);
}
