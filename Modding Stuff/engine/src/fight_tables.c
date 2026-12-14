/* ---- fight token table from the ModLoader preset (2026-10-29) ---------------------------------
 * The fight builds an 11-entry path list (char[11][128] at 0x140154990.., token table = entry 2) and hands it to
 * the table loader 0x1402bbc50(this, paths, count), which reads MOUNTED ARCHIVES only: the loader's resource
 * override of table/fight/fight_token_card.tbb never reaches it, so mod tokens (DZ-BT12 Idealize Queen's Fort,
 * DZ-BT10 Rosarossa, D-IB01 Bomb) were never in a fight. Every ModLoader preset now mounts
 * modloader/cache/runtime/tokens/assets.lpkg with its token table at FIGHT_TOKEN_MOD (build_presets.py); this hook
 * reads that path instead, only while the package file exists (a path missing from the archives crashes the
 * flattener 0x1402bb708, as the shop's rate files did). */
#define FIGHT_TOKEN_PATH "table/fight/fight_token_card.tbb"
#define FIGHT_TOKEN_MOD "table/fight/fight_token_card_mod.tbb"
#define FIGHT_TOKEN_PACKAGE L"modloader\\cache\\runtime\\tokens\\assets.lpkg"

typedef uint8_t (*TableLoadFn)(void *self, const char (*paths)[128], int count);
static TableLoadFn tableload_orig;
static char g_table_paths[64][128];
static int g_token_package = -1;   /* -1 not checked yet, 0 no, 1 yes */

/* v10.6.194 (user 2026-11-17: no mod "choose one" ever showed buttons on the ModLoader install; the 10.6.190 log: the fight's
 * choice table had the archive's 138 rows and label 151 was empty): the choice table + labels come through the same loader,
 * so the preset now puts their _mod copies into the same package (build_presets.py, labels under every language path) and
 * writes runtime/choice_tables.txt; with that marker these two paths are read instead (an older preset has no marker). */
#define FIGHT_CHOICE_TBB "table/fight/fight_ability_select.tbb"
#define FIGHT_CHOICE_MBB "table/fight/fight_ability_select.mbb"
#define FIGHT_CHOICE_MOD_TBB "table/fight/fight_ability_select_mod.tbb"
#define FIGHT_CHOICE_MOD_MBB "table/fight/fight_ability_select_mod.mbb"
#define FIGHT_CHOICE_MARKER L"modloader\\cache\\runtime\\choice_tables.txt"
static int g_choice_tables = -1;   /* -1 not checked yet */

static int choice_marker_present(void)
{
    if (g_choice_tables < 0) {
        wchar_t path[MAX_PATH];
        DWORD n = GetModuleFileNameW(NULL, path, MAX_PATH);
        wchar_t *slash = n ? wcsrchr(path, L'\\') : NULL;
        g_choice_tables = 0;
        if (slash && wcscpy_s(slash + 1, MAX_PATH - (size_t)(slash + 1 - path), FIGHT_CHOICE_MARKER) == 0)
            g_choice_tables = GetFileAttributesW(path) != INVALID_FILE_ATTRIBUTES;
        elog("fight choice table: %s", g_choice_tables ? "using the preset's " FIGHT_CHOICE_MOD_TBB " + labels"
                                                        : "no marker, the archive's table");
    }
    return g_choice_tables;
}

static int token_package_present(void)
{
    if (g_token_package < 0) {
        wchar_t path[MAX_PATH];
        DWORD n = GetModuleFileNameW(NULL, path, MAX_PATH);
        wchar_t *slash = n ? wcsrchr(path, L'\\') : NULL;
        g_token_package = 0;
        if (slash && wcscpy_s(slash + 1, MAX_PATH - (size_t)(slash + 1 - path), FIGHT_TOKEN_PACKAGE) == 0)
            g_token_package = GetFileAttributesW(path) != INVALID_FILE_ATTRIBUTES;
        elog("fight token table: preset package %s", g_token_package ? "found, using " FIGHT_TOKEN_MOD : "not found");
    }
    return g_token_package;
}

static uint8_t tableload_hook(void *self, const char (*paths)[128], int count)
{
    int i, hit = -1;
    GUARDED("fight token table", {
        if (paths && count > 0 && count <= 64)
            for (i = 0; i < count; i++)
                if (strncmp(paths[i], FIGHT_TOKEN_PATH, 128) == 0) { hit = i; break; }
        if (hit >= 0 && token_package_present()) {
            memcpy(g_table_paths, paths, (size_t)count * 128);
            strcpy_s(g_table_paths[hit], 128, FIGHT_TOKEN_MOD);
            for (i = 0; i < count && choice_marker_present(); i++) {
                if (strncmp(paths[i], FIGHT_CHOICE_TBB, 128) == 0) strcpy_s(g_table_paths[i], 128, FIGHT_CHOICE_MOD_TBB);
                else if (strncmp(paths[i], FIGHT_CHOICE_MBB, 128) == 0) strcpy_s(g_table_paths[i], 128, FIGHT_CHOICE_MOD_MBB);
            }
            paths = (const char (*)[128])g_table_paths;
        }
    })
    return tableload_orig(self, paths, count);
}

static void install_fight_tables(void)
{
    static const uint8_t load_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x6c, 0x24, 0x10,
                                         0x48, 0x89, 0x74, 0x24, 0x18};
    tableload_orig = (TableLoadFn)hook("table loader paths", RVA(0x1402bbc50), load_bytes, sizeof load_bytes,
                                       (void *)tableload_hook);
}
