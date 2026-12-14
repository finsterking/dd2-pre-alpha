/* ---- v10.6.62: lobby tag + worldwide search in memory (lobbytag.c) ------------------------------------------------
 * #included from vgdd2_engine.c before replay.c / roomlist.c (both read the tag the exe holds).
 *
 * User 2026-11-04: "we want all the online stuff for ours as well". The donor package gets its online separation from
 * lobbypatch.py, which patches VGDD2.exe on disk: the lobby tag "ver.1.7.2" (SetLobbyData app_version at 0x14003fd71,
 * the two search filters at 0x14005ee01 / 0x140064c16, the window title) becomes "dd2fan.NN", and both lobby searches
 * (quick match 0x14005ee6b, room list 0x140064cbd) call AddRequestLobbyListDistanceFilter(Worldwide) before
 * RequestLobbyList, through two int3 gaps (0x1406929d2, 0x1405fc665). This project never edits the game files, so the
 * same bytes are written here, in memory, at start: roomlist.c and replay.c then see exactly what they see on a
 * lobbypatch.py exe (roomlist.c's worldwide check looks for this call).
 *
 * The tag is ours, not the donor's: "dd2m." + 4 hex digits of a hash of the card data the ModLoader preset mounts
 * (modloader/cache/runtime: card registry, ability rows, name parts, retail additions / replacements) and
 * ENGINE_VERSION. Players only meet players with the same mods on (same versions): online fights run the rules on both
 * sides, so any other mix would desync. Without a runtime cache (no preset) nothing is changed.
 * v10.6.96 (user 2026-11-08: "make sure our lobby tag matches the new one"): when the preset ships
 * modloader\cache\runtime\lobby_tag.txt (build_presets.py copies mods/shared/data/lobby_tag.txt, = the author's
 * "dd2fan.NN"), that tag is used instead of the hash: our players meet the author's players (the tester add-on
 * already does). A deck with cards their package lacks still desyncs against them; the file is the user's choice. */

#define LT_ORIGINAL "ver.1.7.2"
#define LT_LEN 9                                           /* the tag replaces "ver.1.7.2" in place: 9 characters */
static const uintptr_t g_lt_strings[] = {0x1406ac948, 0x1406b0af0, 0x1406b1498, 0x14083bc78};
static const uintptr_t g_lt_search[] = {0x14005ee6b, 0x140064cbd};
#define LT_PART1 0x1406929d2
#define LT_PART1_ROOM 20
#define LT_PART2 0x1405fc665
#define LT_PART2_ROOM 17
static const uint8_t g_lt_search_orig[9] = {0x48, 0x8B, 0x08, 0x48, 0x8B, 0x01, 0xFF, 0x50, 0x20};

static char g_lt_tag[LT_LEN + 1];
static int g_lt_state;                                     /* 0 not done, 1 patched, 2 already patched, -1 left alone */

static size_t lt_part1(uint8_t *c)                         /* lobbypatch.py part1_code() */
{
    static const uint8_t head[] = {0x48, 0x8B, 0x08,             /* mov rcx, [rax]     ISteamMatchmaking*         */
                                   0x51,                         /* push rcx                                      */
                                   0x48, 0x83, 0xEC, 0x20,       /* sub rsp, 0x20                                 */
                                   0x48, 0x8B, 0x01,             /* mov rax, [rcx]     vtable                     */
                                   0x6A, 0x03, 0x5A};            /* push 3 ; pop rdx   Worldwide                  */
    int32_t rel;
    memcpy(c, head, sizeof head);
    c[sizeof head] = 0xE9;                                       /* jmp part2                                     */
    rel = (int32_t)((int64_t)LT_PART2 - (int64_t)(LT_PART1 + sizeof head + 5));
    memcpy(c + sizeof head + 1, &rel, 4);
    return sizeof head + 5;
}

static size_t lt_part2(uint8_t *c)                         /* lobbypatch.py part2_code() */
{
    static const uint8_t code[] = {0xFF, 0x50, 0x48,             /* call [rax+0x48]  AddRequestLobbyListDistanceFilter */
                                   0x48, 0x83, 0xC4, 0x20,       /* add rsp, 0x20                                 */
                                   0x59,                         /* pop rcx                                       */
                                   0x48, 0x8B, 0x01,             /* mov rax, [rcx]                                */
                                   0xFF, 0x60, 0x20};            /* jmp [rax+0x20]   RequestLobbyList             */
    memcpy(c, code, sizeof code);
    return sizeof code;
}

static void lt_search_hook(uintptr_t site, uint8_t out[9])  /* call part1 ; nop4 */
{
    int32_t rel = (int32_t)((int64_t)LT_PART1 - (int64_t)(site + 5));
    out[0] = 0xE8;
    memcpy(out + 1, &rel, 4);
    out[5] = 0x0F; out[6] = 0x1F; out[7] = 0x40; out[8] = 0x00;
}

static uint64_t lt_fnv(uint64_t h, const uint8_t *p, size_t n)
{
    while (n--) { h ^= *p++; h *= 0x100000001B3ull; }
    return h;
}

/* v10.6.96: the tag a preset ships in modloader\cache\runtime\lobby_tag.txt (first line, exactly LT_LEN printable
 * ASCII characters, e.g. "dd2fan.51"); 0 when there is no such file or its line does not fit the 9-character slot */
static int lt_file_tag(const char *dir, char *out)
{
    char path[MAX_PATH], line[64];
    FILE *f = NULL;
    size_t n;
    _snprintf_s(path, sizeof path, _TRUNCATE, "%smodloader\\cache\\runtime\\lobby_tag.txt", dir);
    if (fopen_s(&f, path, "rb") != 0 || !f) return 0;
    n = fread(line, 1, sizeof line - 1, f);
    fclose(f);
    line[n] = 0;
    n = strcspn(line, "\r\n");
    while (n && line[n - 1] == ' ') n--;
    if (n != LT_LEN) { elog("v10.6.96 lobby tag: lobby_tag.txt line is %u characters, not %d: ignored", (unsigned)n, LT_LEN); return 0; }
    for (size_t i = 0; i < n; i++)
        if (line[i] < 0x21 || line[i] > 0x7E) { elog("v10.6.96 lobby tag: lobby_tag.txt has a character outside printable ASCII: ignored"); return 0; }
    memcpy(out, line, LT_LEN);
    out[LT_LEN] = 0;
    return 1;
}

/* "dd2m.XXXX" from the mounted preset's card data (or the preset's lobby_tag.txt, v10.6.96); 0 when there is none */
static int lt_make_tag(char *out)
{
    static const char *files[] = {"card_registry.bin", "ability_rows.bin", "name_parts.tsv",
                                  "donor_v30_retail_additions.bin", "donor_v30_retail_replacements.bin"};
    char dir[MAX_PATH], path[MAX_PATH], *slash;
    uint8_t buf[65536];
    uint64_t h = 0xCBF29CE484222325ull;
    size_t i, n;
    int found = 0;
    if (!GetModuleFileNameA(NULL, dir, MAX_PATH) || (slash = strrchr(dir, '\\')) == NULL) return 0;
    slash[1] = 0;
    for (i = 0; i < sizeof files / sizeof files[0]; i++) {
        FILE *f = NULL;
        _snprintf_s(path, sizeof path, _TRUNCATE, "%smodloader\\cache\\runtime\\%s", dir, files[i]);
        h = lt_fnv(h, (const uint8_t *)files[i], strlen(files[i]) + 1);
        if (fopen_s(&f, path, "rb") != 0 || !f) continue;
        if (i < 2) found++;
        while ((n = fread(buf, 1, sizeof buf, f)) > 0) h = lt_fnv(h, buf, n);
        fclose(f);
    }
    if (found < 2) return 0;                                /* no card registry + ability rows: not a ModLoader preset */
    if (lt_file_tag(dir, out)) return 1;                    /* v10.6.96: the preset names the tag (the author's) */
    h = lt_fnv(h, (const uint8_t *)ENGINE_VERSION, sizeof ENGINE_VERSION);
    h ^= h >> 32; h ^= h >> 16;
    _snprintf_s(out, LT_LEN + 1, _TRUNCATE, "dd2m.%04X", (unsigned)(h & 0xFFFF));
    return 1;
}

static int lt_write(uintptr_t va, const void *bytes, size_t n)
{
    uint8_t *p = RVA(va);
    DWORD old;
    if (!VirtualProtect(p, n, PAGE_EXECUTE_READWRITE, &old)) return 0;
    memcpy(p, bytes, n);
    VirtualProtect(p, n, old, &old);
    FlushInstructionCache(GetCurrentProcess(), p, n);
    return 1;
}

static void install_lobby_tag(void)
{
    uint8_t c1[LT_PART1_ROOM], c2[LT_PART2_ROOM], hook9[9], cc[LT_PART1_ROOM];
    size_t n1 = lt_part1(c1), n2 = lt_part2(c2), i;
    int strings_orig = 1, strings_ours = 1, search_orig = 1, search_ours = 1;
    if (!lt_make_tag(g_lt_tag)) {
        g_lt_state = -1;
        elog("v10.6.62 lobby tag: no ModLoader preset in modloader\\cache\\runtime, lobby tag and search NOT changed");
        return;
    }
    memset(cc, 0xCC, sizeof cc);
    for (i = 0; i < sizeof g_lt_strings / sizeof g_lt_strings[0]; i++) {
        strings_orig &= memcmp(RVA(g_lt_strings[i]), LT_ORIGINAL, LT_LEN + 1) == 0;
        strings_ours &= memcmp(RVA(g_lt_strings[i]), g_lt_tag, LT_LEN + 1) == 0;
    }
    for (i = 0; i < sizeof g_lt_search / sizeof g_lt_search[0]; i++) {
        lt_search_hook(g_lt_search[i], hook9);
        search_orig &= memcmp(RVA(g_lt_search[i]), g_lt_search_orig, 9) == 0;
        search_ours &= memcmp(RVA(g_lt_search[i]), hook9, 9) == 0;
    }
    search_orig &= memcmp(RVA(LT_PART1), cc, LT_PART1_ROOM) == 0 && memcmp(RVA(LT_PART2), cc, LT_PART2_ROOM) == 0;
    search_ours &= memcmp(RVA(LT_PART1), c1, n1) == 0 && memcmp(RVA(LT_PART2), c2, n2) == 0;
    if (strings_ours && search_ours) {
        g_lt_state = 2;
        elog("v10.6.62 lobby tag: \"%s\" + worldwide search already in place", g_lt_tag);
        return;
    }
    if (!strings_orig || !search_orig) {
        g_lt_state = -1;
        elog("v10.6.62 lobby tag: the exe's lobby strings or searches are not the Steam ver.1.7.2 bytes (patched on disk?), NOT changed");
        return;
    }
    for (i = 0; i < sizeof g_lt_strings / sizeof g_lt_strings[0]; i++)
        if (!lt_write(g_lt_strings[i], g_lt_tag, LT_LEN + 1)) break;
    if (i == sizeof g_lt_strings / sizeof g_lt_strings[0] && lt_write(LT_PART1, c1, n1) && lt_write(LT_PART2, c2, n2)) {
        for (i = 0; i < sizeof g_lt_search / sizeof g_lt_search[0]; i++) {
            lt_search_hook(g_lt_search[i], hook9);
            if (!lt_write(g_lt_search[i], hook9, 9)) break;
        }
    }
    g_lt_state = i == sizeof g_lt_search / sizeof g_lt_search[0] ? 1 : -1;
    elog("v10.6.62 lobby tag: \"%s\" (%s), worldwide search %s", g_lt_tag,
         strncmp(g_lt_tag, "dd2m.", 5) == 0 ? "only players with the same mods meet" : "from lobby_tag.txt: the author's lobby, v10.6.96",
         g_lt_state == 1 ? "on" : "FAILED (VirtualProtect)");
}

/* ---- self test -------------------------------------------------------------------------------------------- */

static void self_test_lobby_tag(void)
{
    uint8_t c1[LT_PART1_ROOM], c2[LT_PART2_ROOM], hook9[9];
    size_t n1 = lt_part1(c1), n2 = lt_part2(c2), i;
    int ok = 1;
    char tag[LT_LEN + 1];
    CHECK(n1 <= LT_PART1_ROOM && n2 <= LT_PART2_ROOM, "lobby tag: search code fits lobbypatch.py's int3 gaps");
    CHECK(n1 == 19 && c1[14] == 0xE9 && LT_PART1 + 19 + *(int32_t *)(c1 + 15) == LT_PART2,
          "lobby tag: part 1 jumps to part 2 (as lobbypatch.py)");
    lt_search_hook(g_lt_search[1], hook9);
    CHECK(g_lt_search[1] + 5 + *(int32_t *)(hook9 + 1) == LT_PART1, "lobby tag: the search sites call part 1");
    if (g_lt_state == 1 || g_lt_state == 2) {
        for (i = 0; i < sizeof g_lt_strings / sizeof g_lt_strings[0]; i++)
            ok &= memcmp(RVA(g_lt_strings[i]), g_lt_tag, LT_LEN + 1) == 0;
        CHECK(ok, "lobby tag: all four strings hold the tag");
        CHECK(lt_make_tag(tag) && strcmp(tag, g_lt_tag) == 0 && strlen(tag) == LT_LEN &&
              (strncmp(tag, "dd2m.", 5) == 0 || strncmp(tag, "dd2fan.", 7) == 0),
              "lobby tag: same tag on a second read of the preset (dd2m.XXXX or the file's dd2fan.NN)");
        CHECK(memcmp(RVA(LT_PART1), c1, n1) == 0 && memcmp(RVA(LT_PART2), c2, n2) == 0,
              "lobby tag: worldwide search code in place");
    }
}
