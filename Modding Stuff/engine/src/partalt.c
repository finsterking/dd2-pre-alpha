/* ---- partalt.c (ours, add-on only, g-engine-3 2026-11-28): a second Japanese spelling for an add-on name part -------
 * The add-on ships ONE Japanese text per name part (column 12) and the game's two name compares test
 * wcsstr(Japanese card name, part text): 0x1401257e0(unit, needle, mode, f1, f2) for units and 0x140119a80(card, ...) for
 * trigger filters / records (both mode 2 = contains). Part 410 / add-on 488 "Witch" ships as 魔女, so the cards whose
 * Japanese name writes ウィッチ (G-CHB02/052 NeNe, G-BT01/065 Nono, G-BT03/067 Pharmacy Witch, G-FC02/009 MiMi, /026
 * CooCoo, his EB07/015 LuLu) never counted as Witch; the English rule text and the ModLoader (name_part_mod_jp.h) count
 * them (ids-sprites-2 2026-11-28, side-session-notes ids-sprites_witch_part_fix_20261128.md).
 * Fix: hook both compares; for mode 2 only and only "no" -> "yes": when the stock answer is no and the needle equals a
 * listed part text, ask the game's own compare again with each extra spelling (same name source, same rules). The table
 * is keyed by the shipped TEXT, not the part id (independent of PART_REMAP). His engine only calls these functions. */
static const struct { const wchar_t *part, *alt; } g_part_alt[] = {
    {L"\x9b54\x5973", L"\x30a6\x30a3\x30c3\x30c1"},   /* 魔女 -> ウィッチ (Witch) */
};

typedef uint8_t (*PaCmpFn)(void *obj, const wchar_t *needle, uint32_t mode, uint8_t f1, uint8_t f2);
static PaCmpFn pa_unit_orig, pa_card_orig;

static uint8_t pa_retry(PaCmpFn orig, void *obj, const wchar_t *needle, uint32_t mode, uint8_t f1, uint8_t f2, uint8_t r)
{
    size_t i;
    if (r || mode != 2 || !obj || !needle || !orig) return r;
    for (i = 0; i < sizeof g_part_alt / sizeof g_part_alt[0]; i++)
        if (wcscmp(needle, g_part_alt[i].part) == 0 && orig(obj, g_part_alt[i].alt, mode, f1, f2)) return 1;
    return r;
}

static uint8_t pa_unit_hook(void *unit, const wchar_t *needle, uint32_t mode, uint8_t f1, uint8_t f2)
{
    uint8_t r = pa_unit_orig(unit, needle, mode, f1, f2);
    GUARDED("name part 2nd spelling", r = pa_retry(pa_unit_orig, unit, needle, mode, f1, f2, r));
    return r;
}

static uint8_t pa_card_hook(void *card, const wchar_t *needle, uint32_t mode, uint8_t f1, uint8_t f2)
{
    uint8_t r = pa_card_orig(card, needle, mode, f1, f2);
    GUARDED("name part 2nd spelling (trigger)", r = pa_retry(pa_card_orig, card, needle, mode, f1, f2, r));
    return r;
}

static uint8_t pa_fake_cmp(void *obj, const wchar_t *needle, uint32_t mode, uint8_t f1, uint8_t f2)
{
    (void)mode; (void)f1; (void)f2;
    return wcsstr((const wchar_t *)obj, needle) != NULL;   /* self test: obj = the card's Japanese name */
}

static void self_test_partalt(void)
{
    static const wchar_t nene[] = L"\x30a2\x30af\x30a2\x30a6\x30a3\x30c3\x30c1 \x30cd\x30cd";   /* アクアウィッチ ネネ */
    static const wchar_t negro[] = L"\x6b7b\x6d77\x306e\x546a\x8853\x58eb";                     /* 死海の呪術士 */
    static const wchar_t cumin[] = L"\x732b\x306e\x9b54\x5973 \x30af\x30df\x30f3";              /* 猫の魔女 クミン */
    const wchar_t *witch = g_part_alt[0].part;
    CHECK(pa_retry(pa_fake_cmp, (void *)nene, witch, 2, 0, 0, pa_fake_cmp((void *)nene, witch, 2, 0, 0)) == 1,
          "partalt: Witch (majo) matches a ui-cchi name (NeNe)");
    CHECK(pa_retry(pa_fake_cmp, (void *)negro, witch, 2, 0, 0, 0) == 0, "partalt: Witch Doctor (jujutsushi) stays no");
    CHECK(pa_retry(pa_fake_cmp, (void *)cumin, witch, 2, 0, 0, 1) == 1, "partalt: a stock yes stays yes");
    CHECK(pa_retry(pa_fake_cmp, (void *)nene, L"\x30cd\x30d3\x30e5\x30e9", 2, 0, 0, 0) == 0, "partalt: another needle unchanged");
    CHECK(pa_retry(pa_fake_cmp, (void *)nene, witch, 1, 0, 0, 0) == 0, "partalt: mode 1 (exact) unchanged");
}

static void install_partalt(void)
{
    static const uint8_t cmp_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10,
                                        0x48, 0x89, 0x7c, 0x24, 0x18};
    pa_unit_orig = (PaCmpFn)hook("name part 2nd spelling", RVA(0x1401257e0), cmp_bytes, sizeof cmp_bytes, (void *)pa_unit_hook);
    pa_card_orig = (PaCmpFn)hook("name part 2nd spelling (trigger)", RVA(0x140119a80), cmp_bytes, sizeof cmp_bytes,
                                 (void *)pa_card_hook);
}
