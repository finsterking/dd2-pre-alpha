/* ---- v10.6.63: cards "regarded as" another card count toward that card's copy limit in the deck ------------------
 * #included by vgdd2_engine.c after miqdard.c. No new numbers. Uses card_known / card_info (set in install()).
 *
 * The deck rules count copies by card NAME, never by card id:
 *   deck check 0x140287090(recipe, list): for each distinct card of the list, the copies whose name equals its name
 *     in main + ride + G (0x140286ca0 each) must be <= its limit (master +0x64 via 0x1402773e0; error "Cards with
 *     same name exceeding the limit." = deck_menu 0/4). Called by the deck validity check 0x140284dd0 (deck list,
 *     fights, rooms).
 *   0x140286ca0(recipe, list, name) = number of cards of the list whose name equals `name` (inline wcscmp).
 *   0x140285a20(recipe, card id) = copies of that card's name in the deck (restricted list, DeckCheckMgr 0x140051ca0).
 *   deck editor 0x14035da50: builds name groups (0x84 bytes: wchar name[64] + count at +0x80) of the collection;
 *     adding a card needs group count < limit (0x14035d300), so 4 copies of one name is the most it takes.
 * The name every one of them uses is 0x140276940(&card) = card info +0xA0 (the name in the current language;
 * info = card_data_info: +0x40 Japanese name, +0x60 + 8 * n Japanese ability paragraph n, all from language 0).
 *
 * CR 2.1.2 / 8.1.5.2: "This card is (also) regarded as "X"" with no zone gives the card the name X in every zone
 * and in deck construction, so it counts toward X's 4 copies. The 2025 promos' alt-arts (D-PR/1108 will+Dress
 * Season2, Urara Haneyama = Aspiring Maiden, Alana; the Mini-chara triggers; Gabwelius, ...) and the game's own
 * DZ-SS11/026 Vyrgilla (= Soul Saver Dragon) have their own names, so 4 + 4 went into one deck (user 2026-11-06).
 * Fix: 0x140276940 is replaced (same result for every caller); called from the four deck-count sites above it
 * answers with the regarded card's name instead, so those cards join the regarded card's group / count.
 * Which cards: found once from the Japanese text (same in every language), paragraph =
 * {CONT}：このカードは「X」として扱う / としても扱う (line breaks U+E001 ignored); a zone (【...】 before the colon),
 * "ファイト中、", "ライドされる際、" or "「X」を含む" does not match, as those do not apply when building a deck.
 * X = the Japanese name of the regarded card; the lowest id with that name is used (all printings share it). */
#define DN_NAME_FN      0x140276940     /* card's current-language name (card info +0xA0) */
#define DN_RET_GROUPS   0x14035db84     /* deck editor: name groups (copy cap when adding) */
#define DN_RET_COUNT    0x140286cfa     /* count of a name in a deck list (each card of the list) */
#define DN_RET_CHECK    0x140287156     /* deck check: the name of each distinct card */
#define DN_RET_RESTRICT 0x140285a55     /* restricted list: copies of a card's name */
#define DN_INFO_JP_NAME 0x40
#define DN_INFO_JP_TEXT 0x60            /* 8 paragraphs, 8 bytes apart */
#define DN_INFO_NAME    0xA0
#define DN_MAX_ID       0x8000          /* card_data_info's id range */
#define DN_MAX          256
#define DN_NAME_LEN     96

typedef struct DnAlias { uint32_t id, target; wchar_t name[DN_NAME_LEN]; } DnAlias;
static DnAlias g_dn[DN_MAX];
static int g_dn_count, g_dn_scanned, g_dn_replaced, g_dn_logs;
static const uintptr_t g_dn_sites[] = {DN_RET_GROUPS, DN_RET_COUNT, DN_RET_CHECK, DN_RET_RESTRICT};

/* JP paragraph -> 1 and the regarded name in out, for "{CONT}：このカードは「X」として扱う / としても扱う" */
static int dn_parse(const wchar_t *p, wchar_t *out, size_t cap)
{
    static const wchar_t head[] = L"\xFF1A\x3053\x306E\x30AB\x30FC\x30C9\x306F\x300C";   /* ：このカードは「 */
    static const wchar_t tail[] = L"\x3068\x3057\x3066";                                /* として */
    static const wchar_t tail2[] = L"\x6271\x3046";                                     /* 扱う */
    size_t i = 2, k, n = 0;
    if (!p || p[0] != 0xE06E || p[1] != 0x02) return 0;           /* {CONT} icon */
#define DN_SKIP() while (p[i] == 0xE001) i++
    for (k = 0; head[k]; k++, i++) { DN_SKIP(); if (p[i] != head[k]) return 0; }
    for (;; i++) {
        DN_SKIP();
        if (!p[i]) return 0;
        if (p[i] == 0x300D) break;                                  /* 」 */
        if (n + 1 >= cap) return 0;
        out[n++] = p[i];
    }
    out[n] = 0;
    if (!n) return 0;
    i++;
    for (k = 0; tail[k]; k++, i++) { DN_SKIP(); if (p[i] != tail[k]) return 0; }
    DN_SKIP();
    if (p[i] == 0x3082) i++;                                        /* も */
    for (k = 0; tail2[k]; k++, i++) { DN_SKIP(); if (p[i] != tail2[k]) return 0; }
#undef DN_SKIP
    return 1;
}

static const wchar_t *dn_wstr(uint8_t *info, size_t off) { return *(const wchar_t **)(info + off); }

/* every card's JP paragraphs -> the alias list, then each regarded name -> the lowest id with that JP name */
static void dn_scan(void *data)
{
    uint32_t id;
    int a, hops;
    g_dn_count = 0;
    for (id = 1; id < DN_MAX_ID && g_dn_count < DN_MAX; id++) {
        uint8_t *info;
        int p;
        if (!card_known(data, id) || !(info = card_info(data, id))) continue;
        for (p = 0; p < 8; p++) {
            DnAlias *d = &g_dn[g_dn_count];
            if (dn_parse(dn_wstr(info, DN_INFO_JP_TEXT + 8 * p), d->name, DN_NAME_LEN)) {
                d->id = id;
                d->target = 0;
                g_dn_count++;
                break;
            }
        }
    }
    for (id = 1; id < DN_MAX_ID && g_dn_count; id++) {
        uint8_t *info;
        const wchar_t *jp;
        if (!card_known(data, id) || !(info = card_info(data, id)) || !(jp = dn_wstr(info, DN_INFO_JP_NAME)) || !jp[0])
            continue;
        for (a = 0; a < g_dn_count; a++)
            if (!g_dn[a].target && g_dn[a].id != id && wcscmp(jp, g_dn[a].name) == 0) g_dn[a].target = id;
    }
    /* a regarded card that is itself regarded as another one: follow it (a few steps, no loops) */
    for (a = 0; a < g_dn_count; a++)
        for (hops = 0; hops < 4 && g_dn[a].target; hops++) {
            int b, next = -1;
            for (b = 0; b < g_dn_count; b++)
                if (g_dn[b].id == g_dn[a].target && g_dn[b].target && g_dn[b].target != g_dn[a].id) next = b;
            if (next < 0) break;
            g_dn[a].target = g_dn[next].target;
        }
}

/* the id whose name a deck count uses for card `id` */
static uint32_t dn_alias(void *data, uint32_t id)
{
    int a;
    if (!g_dn_scanned) {
        int found = 0;
        dn_scan(data);
        g_dn_scanned = 1;
        for (a = 0; a < g_dn_count; a++) found += g_dn[a].target != 0;
        elog("v10.6.63 deck names: %d cards are regarded as another card (%d of those cards exist); they count "
             "toward its copy limit", g_dn_count, found);
        for (a = 0; a < g_dn_count && a < 64; a++)
            elog("  card %u counts as card %u", g_dn[a].id, g_dn[a].target);
    }
    for (a = 0; a < g_dn_count; a++)
        if (g_dn[a].id == id) return g_dn[a].target ? g_dn[a].target : id;
    return id;
}

static int dn_deck_site(uintptr_t ret)
{
    size_t i;
    for (i = 0; i < sizeof g_dn_sites / sizeof g_dn_sites[0]; i++)
        if (ret == g_dn_sites[i]) return 1;
    return 0;
}

/* 0x140276940, full replacement: (&card) -> card info +0xA0, 0 for an unknown id */
static const wchar_t *dn_name_of(const uint32_t *idp, int deck)
{
    void *data = *(void **)RVA(0x140bfd220);
    uint32_t id = *idp & 0x7FFFFFFFu, use = id;
    if (deck && data) GUARDED("v10.6.63 deck name", {
        use = dn_alias(data, id);
        if (use != id && !card_known(data, use)) use = id;
    })
    if (!card_known(data, use)) return NULL;
    return dn_wstr(card_info(data, use), DN_INFO_NAME);
}

static const wchar_t *dn_name_hook(const uint32_t *idp)
{
    uintptr_t ret = (uintptr_t)_ReturnAddress() - (uintptr_t)g_base + 0x140000000ull;
    return dn_name_of(idp, dn_deck_site(ret));
}

static void install_deck_names(void)
{
    /* 0x140276940: mov [rsp+8],rbx; push rdi; sub rsp,0x20; mov ebx,[rcx]; mov rdi,[rip+0x9868cd] (g_card_data) */
    static const uint8_t name_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x83, 0xEC, 0x20, 0x8B, 0x19,
                                         0x48, 0x8B, 0x3D, 0xCD, 0x68, 0x98, 0x00};
    /* each deck site's call (E8 rel32 to 0x140276940), so a different exe build is left alone */
    size_t i;
    for (i = 0; i < sizeof g_dn_sites / sizeof g_dn_sites[0]; i++) {
        const uint8_t *call = RVA(g_dn_sites[i] - 5);
        if (call[0] != 0xE8 || (uintptr_t)(call + 5 + *(const int32_t *)(call + 1)) != (uintptr_t)RVA(DN_NAME_FN)) {
            elog("v10.6.63 deck names: call site %llx is not a call of the name getter, NOT installed",
                 (unsigned long long)(g_dn_sites[i] - 5));
            return;
        }
    }
    /* full replacement: the stolen bytes hold a rip-relative load, so the trampoline is never used */
    g_dn_replaced = hook("deck names (card name getter)", RVA(DN_NAME_FN), name_bytes, sizeof name_bytes,
                         (void *)dn_name_hook) != NULL;
    elog("v10.6.63 deck names: %s", g_dn_replaced ? "on (\"regarded as\" cards count toward that card's 4 copies)" : "OFF");
}

/* ---- self test -------------------------------------------------------------------------------------------- */

/* fake card data: ids 1953 Alana, 2059 Alana SP, 13628 Urara (also Alana), 13668 / 13669 Mini-chara (both
 * Heartiness Tear Sorceress, which is id 500), 12231 (during this fight), 210 (when rode upon), 11503 (zone) */
static const wchar_t *t_dn_jp(uint32_t id, int col)
{
    switch (id) {
    case 1953: case 2059: return col < 0 ? L"\x61A7\x61AC\x306E\x4E59\x5973 \x30A2\x30E9\x30CA" : NULL;   /* 憧憬の乙女 アラナ */
    case 500:  return col < 0 ? L"\x6D99\x6EF4\x8CE6\x6D3B\x306E\x5973\x9B54\x8853\x5E2B" : NULL;            /* 涙滴賦活の女魔術師 */
    case 13628:
        if (col < 0) return L"will+Dress Season2, \x7FBD\x5C71\x3046\x3089\x3089";
        return col == 0 ? L"\xE06E\x02\xFF1A\x3053\x306E\x30AB\x30FC\x30C9\x306F\x300C\x61A7\x61AC\x306E\x4E59\x5973"
                          L" \x30A2\x30E9\x30CA\x300D\x3068\x3057\x3066\x3082\xE001\x6271\x3046\x3002" : NULL;
    case 13668: case 13669:
        if (col < 0) return id == 13668 ? L"A" : L"B";
        return col == 1 ? L"\xE06E\x02\xFF1A\x3053\x306E\x30AB\x30FC\x30C9\x306F\x300C\x6D99\x6EF4\x8CE6\x6D3B"
                          L"\x306E\x5973\x9B54\x8853\x5E2B\x300D\x3068\x3057\x3066\x6271\x3046\x3002" : NULL;
    case 12231:   /* {CONT}：ファイト中、このカードは「…」としても扱う */
        if (col < 0) return L"C";
        return col == 0 ? L"\xE06E\x02\xFF1A\x30D5\x30A1\x30A4\x30C8\x4E2D\x3001\x3053\x306E\x30AB\x30FC\x30C9\x306F"
                          L"\x300C\x61A7\x61AC\x306E\x4E59\x5973 \x30A2\x30E9\x30CA\x300D\x3068\x3057\x3066\x3082\x6271\x3046" : NULL;
    case 11503:   /* {CONT}【{RC}】：このカードは「…」としても扱う */
        if (col < 0) return L"D";
        return col == 0 ? L"\xE06E\x02\x3010\xE06E\x06\x3011\xFF1A\x3053\x306E\x30AB\x30FC\x30C9\x306F\x300C\x61A7"
                          L"\x61AC\x306E\x4E59\x5973 \x30A2\x30E9\x30CA\x300D\x3068\x3057\x3066\x3082\x6271\x3046" : NULL;
    case 11006:   /* {CONT}：このカードは「ブラスティナ」を含むカードとしても扱う (part of a name) */
        if (col < 0) return L"E";
        return col == 0 ? L"\xE06E\x02\xFF1A\x3053\x306E\x30AB\x30FC\x30C9\x306F\x300C\x30D6\x30E9\x30B9\x30C6"
                          L"\x30A3\x30CA\x300D\x3092\x542B\x3080\x30AB\x30FC\x30C9\x3068\x3057\x3066\x3082\x6271\x3046" : NULL;
    }
    return NULL;
}
static uint8_t t_dn_known(void *data, uint32_t id)
{
    (void)data;
    return id == 1953 || id == 2059 || id == 500 || id == 13628 || id == 13668 || id == 13669 || id == 12231 ||
           id == 11503 || id == 11006;
}
static uint8_t *t_dn_info(void *data, uint32_t id)
{
    static uint8_t info[16][0x128];
    static uint32_t ids[16];
    static const wchar_t *cur[16];
    int s, p;
    (void)data;
    for (s = 0; s < 15 && ids[s] && ids[s] != id; s++) {}
    ids[s] = id;
    memset(info[s], 0, sizeof info[s]);
    *(uint32_t *)info[s] = id;
    *(const wchar_t **)(info[s] + DN_INFO_JP_NAME) = t_dn_jp(id, -1);
    for (p = 0; p < 8; p++) *(const wchar_t **)(info[s] + DN_INFO_JP_TEXT + 8 * p) = t_dn_jp(id, p);
    cur[s] = id == 1953 || id == 2059 ? L"Aspiring Maiden, Alana" : id == 13628 ? L"will+Dress Season2, Urara Haneyama" :
             id == 500 ? L"Heartiness Tear Sorceress" : L"other";
    *(const wchar_t **)(info[s] + DN_INFO_NAME) = cur[s];
    return info[s];
}

static void self_test_deck_names(void)
{
    CardKnownFn k0 = card_known; CardInfoFn i0 = card_info;
    uint8_t *data0 = *(uint8_t **)RVA(0x140bfd220);
    static uint8_t fake_data[8];
    uint32_t urara = 13628, alana = 1953, sp = 2059, mini1 = 13668, mini2 = 13669, fight = 12231, zone = 11503,
             part = 11006, unknown = 99, flagged = 13628u | 0x80000000u;
    wchar_t buf[DN_NAME_LEN];
    static DnAlias saved[DN_MAX];
    int s0 = g_dn_scanned, c0 = g_dn_count, a;
    const wchar_t *n;
    memcpy(saved, g_dn, sizeof g_dn);

    CHECK(g_dn_replaced && RVA(DN_NAME_FN)[0] == 0xFF, "v10.6.63 deck names: card name getter replaced");
    CHECK(dn_parse(L"\xE06E\x02\xFF1A\x3053\x306E\x30AB\x30FC\x30C9\x306F\x300CX Y\x300D\x3068\x3057\x3066\x6271\x3046",
                   buf, DN_NAME_LEN) && wcscmp(buf, L"X Y") == 0, "v10.6.63 deck names: \"regarded as\" parsed");
    CHECK(!dn_parse(L"\xE06E\x01\xFF1A\x3053\x306E\x30AB\x30FC\x30C9\x306F\x300CX\x300D\x3068\x3057\x3066\x6271\x3046",
                    buf, DN_NAME_LEN), "v10.6.63 deck names: an AUTO paragraph is not a name ability");
    CHECK(!dn_parse(L"\xE06E\x02\xFF1A\x3053\x306E\x30AB\x30FC\x30C9\x306F\x300CX", buf, DN_NAME_LEN) && !dn_parse(NULL, buf, 4),
          "v10.6.63 deck names: unterminated / missing text -> no name");

    card_known = t_dn_known; card_info = t_dn_info;
    *(uint8_t **)RVA(0x140bfd220) = fake_data;
    g_dn_scanned = 0;
    n = dn_name_of(&urara, 1);
    CHECK(n && wcscmp(n, L"Aspiring Maiden, Alana") == 0, "v10.6.63 deck names: deck count sees Urara as Alana");
    n = dn_name_of(&flagged, 1);
    CHECK(n && wcscmp(n, L"Aspiring Maiden, Alana") == 0, "v10.6.63 deck names: per-copy flag ignored");
    n = dn_name_of(&urara, 0);
    CHECK(n && wcscmp(n, L"will+Dress Season2, Urara Haneyama") == 0, "v10.6.63 deck names: other callers see Urara's own name");
    CHECK(dn_alias(fake_data, alana) == alana && dn_alias(fake_data, sp) == sp, "v10.6.63 deck names: Alana stays Alana");
    CHECK(dn_alias(fake_data, mini1) == 500 && dn_alias(fake_data, mini2) == 500,
          "v10.6.63 deck names: two Mini-chara both count as Heartiness Tear Sorceress");
    CHECK(dn_alias(fake_data, fight) == fight && dn_alias(fake_data, zone) == zone && dn_alias(fake_data, part) == part,
          "v10.6.63 deck names: \"during this fight\", zone and part-of-name abilities do not count");
    CHECK(dn_name_of(&unknown, 1) == NULL && dn_name_of(&unknown, 0) == NULL, "v10.6.63 deck names: unknown id -> no name");
    for (a = 0; a < g_dn_count && g_dn[a].id != urara; a++) {}
    CHECK(g_dn_count == 3 && a < g_dn_count && g_dn[a].target == alana, "v10.6.63 deck names: 3 aliases, Urara -> lowest Alana id");
    CHECK(dn_deck_site(DN_RET_GROUPS) && dn_deck_site(DN_RET_CHECK) && !dn_deck_site(0x14035db7f),
          "v10.6.63 deck names: only the deck-count return addresses");

    *(uint8_t **)RVA(0x140bfd220) = data0;
    card_known = k0; card_info = i0;
    memcpy(g_dn, saved, sizeof g_dn);
    g_dn_scanned = s0; g_dn_count = c0;
}
