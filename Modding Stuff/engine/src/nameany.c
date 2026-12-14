/* ---- v10.6.101 name parts that list several names: "A|B|C" (#included by vgdd2_engine.c) --------------------------
 *
 * User 2026-11-13 (tester replay 20261113-200135_CPU.vgr): "First-Class Mage, Fern could only grab Stark" -> "can't we
 * just improve their filter?". Her ACT (DZ-BT11/EX01 #2, EXS01 #2) names SIX name parts: "Frieren", "Stark", "Sein",
 * "Ubel", "Land" or "Heiter". A select has three filter pairs, so the card had three selects in a row (Frieren OR Stark,
 * then Sein OR Ubel OR Land, then Heiter), each only when nothing was revealed yet: a Sein among the seven cards was
 * offered only after the player took nothing from the first prompt.
 *
 * Now the game's own name filter takes a name part (card_text column 12) that lists several names separated by '|':
 * "Frieren|Stark|Sein|Ubel|Land|Heiter" = the card name contains ANY of them. Every name-part use goes through the game's
 * wstr_contains 0x1402c8ba0 (haystack = one of the card's names, needle = the part), which only two functions call:
 * card_has_name 0x1401257e0 (query criteria: selects, conditions, costs, effect targets; filter 2 contains, filter 15
 * lacks, filter 33 original name contains) and name_list_match 0x1401256c0 (card records: trigger / history filters,
 * event matching). Detoured: a needle with '|' passes when the name contains any non-empty piece, each piece tested by
 * the game's own code (the trampoline); "lacks" negates it, i.e. lacks all of them. A needle without '|' goes straight to
 * the game. No card name contains '|' (all card names checked 2026-11-13). The card's real + extra names and status-124
 * renames are listed by the callers as before, so "Mage of a Peaceful Era, Frieren" (EX05, "This card is regarded as
 * 'Forefront Knight, Teithfallt'" = action 246 -> status 124, its name replaced as printed) still does not match.
 * Limit: a query copies the part into 0x40 wchar (query_add_name 0x14011bde0): keep a part within 63 characters.
 */

typedef uint8_t (*WstrContainsFn)(const wchar_t *hay, const wchar_t *needle);
static WstrContainsFn wcont_orig;
static int g_na_logged;

#define NA_SEP   L'|'
#define NA_PIECE 128

static uint8_t na_contains_any(const wchar_t *hay, const wchar_t *needle)
{
    wchar_t piece[NA_PIECE];
    const wchar_t *s = needle, *e;
    size_t n;
    for (;;) {
        for (e = s; *e && *e != NA_SEP; e++) {}
        n = (size_t)(e - s);
        if (n > 0 && n < NA_PIECE) {
            memcpy(piece, s, n * sizeof(wchar_t));
            piece[n] = 0;
            if (wcont_orig(hay, piece)) return 1;
        }
        if (!*e) return 0;
        s = e + 1;
    }
}

static uint8_t wcont_hook(const wchar_t *hay, const wchar_t *needle)
{
    uint8_t r = 0;
    if (!hay || !needle || !wcschr(needle, NA_SEP)) return wcont_orig(hay, needle);
    GUARDED("name part A|B|C", {
        if (!g_na_logged) { g_na_logged = 1; elog("name part \"%ls\": any of its names (first use this session)", needle); }
        r = na_contains_any(hay, needle);
    });
    return r;
}

static void install_nameany(void)
{
    static const uint8_t b[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10, 0x57, 0x48, 0x83, 0xec, 0x20};
    wcont_orig = (WstrContainsFn)hook("name contains (name parts A|B|C)", RVA(0x1402c8ba0), b, sizeof b, (void *)wcont_hook);
    if (!wcont_orig) elog("name parts A|B|C: OFF (wstr_contains not as expected); such a part then matches nothing");
}

/* ---- self test ---------------------------------------------------------------------------------------------------- */
static int t_na_calls;
static const wchar_t *t_na_last;

static uint8_t t_na_contains(const wchar_t *hay, const wchar_t *needle)   /* the game's semantics: empty needle = no */
{
    t_na_calls++; t_na_last = needle;
    return (uint8_t)(needle[0] && wcsstr(hay, needle) != NULL);
}

static void self_test_nameany(void)
{
    static const wchar_t fern[] = L"Frieren|Stark|Sein|Übel|Land|Heiter";
    static const wchar_t fern_jp[] = L"フリーレン|シュタルク";   /* Frieren|Stark */
    static const wchar_t plain[] = L"Stark";
    wchar_t longpart[200];
    WstrContainsFn w0 = wcont_orig;
    int i;

    elog("self test: name parts A|B|C (wstr_contains detour)");
    CHECK(w0 != NULL && RVA(0x1402c8ba0)[0] == 0xFF, "wstr_contains 0x1402c8ba0 hooked (name parts A|B|C on)");

    wcont_orig = t_na_contains;
    t_na_calls = 0;
    CHECK(wcont_hook(L"Confrontation With the Lord of the Mountain, Stark", plain) == 1 && t_na_calls == 1 && t_na_last == plain,
          "a part without '|' goes to the game's test unchanged (same string, one call)");
    CHECK(wcont_hook(L"Barrier Analysis, Frieren", fern) == 1, "\"Frieren|Stark|Sein|Ubel|Land|Heiter\": Barrier Analysis, Frieren matches");
    CHECK(wcont_hook(L"Priest With Innate Talent, Sein", fern) == 1 && wcont_hook(L"Talkative Killer, Übel", fern) == 1 &&
          wcont_hook(L"Illusionary Magic User, Land", fern) == 1 && wcont_hook(L"\"Priest\" Who Guides People, Heiter", fern) == 1,
          "... Sein, Ubel, Land and Heiter match");
    CHECK(wcont_hook(L"Einsam Extermination, Fern", fern) == 0 && wcont_hook(L"Forefront Knight, Teithfallt", fern) == 0,
          "... a Fern and Teithfallt (EX05's replaced name) do not");
    CHECK(wcont_hook(L"結界の解析 フリーレン", fern_jp) == 1 &&
          wcont_hook(L"幻影鬼の討伐 フェルン", fern_jp) == 0,
          "JP part: the Frieren card matches, the Fern card does not");
    CHECK(wcont_hook(L"Village Hero, Stark", L"|Stark||") == 1 && wcont_hook(L"Village Hero, Stark", L"||") == 0 &&
          wcont_hook(L"Einsam Extermination, Fern", L"Fern|") == 1, "empty pieces never match, the others still do");
    for (i = 0; i < 150; i++) longpart[i] = L'x';
    longpart[150] = L'|'; wcscpy(longpart + 151, L"Stark");
    CHECK(wcont_hook(L"Village Hero, Stark", longpart) == 1 && wcont_hook(L"xxxx", longpart) == 0,
          "a piece of 128 or more characters is skipped, the next piece still tested");
    t_na_calls = 0;
    CHECK(wcont_hook(L"Barrier Analysis, Frieren", fern) == 1 && t_na_calls == 1, "the first matching piece ends the test");
    wcont_orig = w0;
}
