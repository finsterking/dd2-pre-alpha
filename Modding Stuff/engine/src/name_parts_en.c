/* ---- English name parts for mod cards (ModLoader, 2026-10-28) ----------------------------------
 * '"X" in its card name' (filter 2, name part key k) ends in the candidate name compare 0x1401257e0(unit, needle,
 * mode, flag, flag), mode 2 = contains, with the needle = the Japanese part text from the card database's fragment
 * table ([0x140bfd220]+0x940028, count +0x94001c). The game compares it with Japanese card names; ModLoader cards
 * are registered with English names only, so retail parts (94 "Armed Arms", 95 "Silhouette", 72 "Blue Deathster",
 * ...) never matched them (DZ-BT12 1.0.1: Machineries Factory, Grand Arms Silhouette, the Armed Arms cards). The
 * loader's own repair for this is not installed in donor mode, and the engine hooks the functions it would use.
 * Hook: when the stock compare says no for mode 2, look the needle's key up and test the card's name
 * (0x140277030 = the registered English name for mod cards) against the part's English text
 * (name_part_english.h, generated and checked against the retail cards by Modding Stuff/tools/
 * make_name_part_english.py). Only "no" -> "yes" for a positive contains query; modes 1/4/15 unchanged. */
#include "name_part_english.h"
#include "name_part_mod_jp.h"
#include "name_part_not.h"

typedef uint8_t (*NameCmpFn)(void *unit, const wchar_t *needle, uint32_t mode, uint8_t f1, uint8_t f2);
static NameCmpFn namecmp_orig;

static const wchar_t *part_english(const wchar_t *needle)
{
    uint8_t *g = *(uint8_t **)RVA(0x140bfd220);
    const wchar_t *const *arr;
    int n, k;
    size_t i;
    if (!g || !needle) return NULL;
    n = *(int32_t *)(g + 0x94001c);
    arr = *(const wchar_t *const **)(g + 0x940028);
    if (!arr || n <= 0) return NULL;
    if (n > GAME_NAME_PARTS) n = GAME_NAME_PARTS;          /* only the retail (Japanese) parts need this */
    for (k = 0; k < n; k++)
        if (arr[k] == needle) break;
    if (k == n)
        for (k = 0; k < n; k++)
            if (arr[k] && wcscmp(arr[k], needle) == 0) break;
    if (k == n) return NULL;
    for (i = 0; i < sizeof g_part_en / sizeof g_part_en[0]; i++)
        if (g_part_en[i].key == k) return g_part_en[i].en;
    return NULL;
}

/* The other way round (2026-10-30, "Silver Thorn" never matched BT07/004 Luquier): mod parts are English needles, but
 * retail cards keep Japanese names, so such a part also tests the retail name for its Japanese text. */
/* v10.6.133 (2026-11-10): a RETAIL part (its English text from name_part_english.h) also tries the table's spellings for
 * that English word: part 114 "Raizer" never matched the mod cards "Phoenixraizer", "Gattlingraizer" ... (FC02 Perfect
 * Raizer and the retail Raizer cards read part 114; v10.6.132 fixed only our own part 415). */
/* v10.6.129: a part may have several Japanese spellings (Beast Tamer = 獣使い and ビーストテイマー): every entry is tried. */
static int part_mod_jp_in(const wchar_t *needle, const wchar_t *name)
{
    size_t i;
    if (!needle || !name) return 0;
    for (i = 0; i < sizeof g_part_mod_jp / sizeof g_part_mod_jp[0]; i++)
        if (wcscmp(g_part_mod_jp[i].en, needle) == 0 && wcsstr(name, g_part_mod_jp[i].jp)) return 1;
    return 0;
}

/* v10.6.134 (2026-11-10): the English text of a part can sit inside another word or name ("Stark" in "Starker Wind",
 * "Witch" in "Witch Doctor", retail "Eva" in "Miracle Pop, Eva"), and mod cards have English names in this game. 1 when
 * `name` holds `part` only inside the texts name_part_not.h lists for that part. */
static int part_by_accident(const wchar_t *part, const wchar_t *name)
{
    wchar_t buf[160];
    size_t i, n;
    int hit = 0;
    if (!part || !name) return 0;
    n = wcslen(name);
    if (n >= sizeof buf / sizeof buf[0]) return 0;
    memcpy(buf, name, (n + 1) * sizeof(wchar_t));
    for (i = 0; i < sizeof g_part_not / sizeof g_part_not[0]; i++) {
        size_t len = wcslen(g_part_not[i].text);
        wchar_t *p = buf;
        if (wcscmp(g_part_not[i].part, part) != 0) continue;
        while ((p = wcsstr(p, g_part_not[i].text)) != NULL) {
            wmemset(p, L'\x01', len);
            p += len;
            hit = 1;
        }
    }
    return hit && !wcsstr(buf, part);
}

/* v10.6.136 diagnostic (2026-11-11, user + testers: "vanguard with Deletor / Regalia" +3000 never applies, vgsim says it
 * should): one line per new (path, card, needle, answer), at most 300, to see whether the check runs and what it reads. */
static void np_log(const char *path, uint32_t id, const wchar_t *needle, const wchar_t *name, uint8_t r0, uint8_t r)
{
    static struct { uint32_t id; const wchar_t *needle; uint8_t r; const char *path; } seen[256];
    static int n, lines;
    int i;
    for (i = 0; i < n; i++)
        if (seen[i].id == id && seen[i].needle == needle && seen[i].r == r && seen[i].path == path) return;
    if (lines >= 300) return;
    if (n < 256) { seen[n].id = id; seen[n].needle = needle; seen[n].r = r; seen[n].path = path; n++; }
    lines++;
    elog("name check (%s): card %u \"%ls\" needle \"%ls\" (en \"%ls\"): game %u -> %u", path, id, name ? name : L"(null)",
         needle ? needle : L"(null)", part_english(needle) ? part_english(needle) : L"-", r0, r);
}

/* The repair both hooks share. r = the stock compare's answer for a "contains" query. */
static uint8_t name_part_fix(uint8_t r, uint32_t id, const wchar_t *needle, const char *path)
{
    const wchar_t *en = part_english(needle);
    const wchar_t *key = en ? en : needle;
    const wchar_t *name = card_name_of(&id);
    int by_en = r && !en;                       /* the stock compare found a MOD part: its needle is the English text */
    uint8_t r0 = r;
    if (!name) { np_log(path, id, needle, name, r0, r); return r; }
    if (!r && ((en && wcsstr(name, en)) || part_mod_jp_in(key, name))) {   /* v10.6.133: a retail part's other spellings too */
        r = 1;
        by_en = 1;
    }
    /* shortcut: tests the card's own name only; a unit that matched through another name of its list (a Legion mate)
     * while its own name holds the accident loses the match. Upgrade if such a pair ever exists. */
    if (r && by_en && part_by_accident(key, name)) r = 0;
    np_log(path, id, needle, name, r0, r);
    return r;
}

static uint8_t namecmp_hook(void *unit, const wchar_t *needle, uint32_t mode, uint8_t f1, uint8_t f2)
{
    uint8_t r = namecmp_orig(unit, needle, mode, f1, f2);
    if (mode != 2 || !unit) return r;
    GUARDED("name part English", {
        r = name_part_fix(r, *(uint32_t *)((uint8_t *)unit + 0x18) & 0x7fffffffu, needle, "unit");
    })
    return r;
}

/* v10.6.49 (2026-11-02, Riot Horn never stood): TRIGGER filters do not go through 0x1401257e0. The trigger pair check
 * 0x1400b1e20 (filter 2 = name part) reads the needle from the fragment table and calls 0x140119a80(card, needle, mode 2,
 * 0, 0) with the CARD struct (+0 = card id | bit 31), so "Beast Deity" (162) in a trigger filter never matched a mod card's
 * English name (BT10/092, BT13/003), and a mod part in a trigger filter never matched a retail card. Same repair there. */
static NameCmpFn cardcmp_orig;

static uint8_t cardcmp_hook(void *card, const wchar_t *needle, uint32_t mode, uint8_t f1, uint8_t f2)
{
    uint8_t r = cardcmp_orig(card, needle, mode, f1, f2);
    if (mode != 2 || !card) return r;
    GUARDED("name part English (trigger)", {
        r = name_part_fix(r, *(uint32_t *)card & 0x7fffffffu, needle, "record");
    })
    return r;
}

static void self_test_name_part_not(void)
{
    CHECK(part_by_accident(L"Stark", L"Starker Wind") == 1, "name part: \"Stark\" is not in \"Starker Wind\"");
    CHECK(part_by_accident(L"Witch", L"Witch Doctor of the Dead Sea, Negrobolt") == 1
          && part_by_accident(L"Witch", L"WitchingVibrato, Lifel") == 1, "name part: Witch Doctor / WitchingVibrato are no \"Witch\"");
    CHECK(part_by_accident(L"Witch", L"Witch of Cats, Cumin") == 0, "name part: a real \"Witch\" still matches");
    CHECK(part_by_accident(L"Witch", L"Witch Doctor's Witch") == 0, "name part: a real part next to the accident still matches");
    CHECK(part_by_accident(L"Eva", L"Miracle Pop, Eva") == 1 && part_by_accident(L"Land", L"Starker Wind") == 0,
          "name part: a retail part's English text, and only the texts listed for that part");
}

static void install_name_parts_en(void)
{
    static const uint8_t cmp_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10,
                                        0x48, 0x89, 0x7c, 0x24, 0x18};
    namecmp_orig = (NameCmpFn)hook("name part English", RVA(0x1401257e0), cmp_bytes, sizeof cmp_bytes,
                                   (void *)namecmp_hook);
    cardcmp_orig = (NameCmpFn)hook("name part English (trigger)", RVA(0x140119a80), cmp_bytes, sizeof cmp_bytes,
                                   (void *)cardcmp_hook);
}
