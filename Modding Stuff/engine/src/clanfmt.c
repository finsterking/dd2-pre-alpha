/* clanfmt.c (v10.6.66): Vintage One Clan decks and rooms.
 * User 2026-11-07: "Vintage BT16 onwards bushiroad changed the rules so only One clan can be used in a deck";
 * picked "locked clan decks": create a deck by picking a clan, and the card list only shows that clan.
 * #included by vgdd2_engine.c after ranked.c. install_clan_format() runs after install_spectate(): privhands.c
 * checks the Room Info bytes this file changes. Uses deckfilter.c (df_live, df_used) and privhands.c (lobby).
 *
 * ---- the mark ---------------------------------------------------------------------------------------------------
 * A deck save slot is 0x258 bytes; the game's deck object is its first 0x250 (every copy moves 0x250: the slot
 * store 0x1402CFCF0, the editor's working copy at DeckCustom +0xC320, list sorting, Copy Deck; the engine's library
 * keeps all 0x258). Its u32 at +0x1FC is zeroed by the deck init 0x1402CECF0 (memset 0x14C..0x20F) and nothing in
 * the game reads or writes it (only unrelated objects use that offset; the 12-byte last-save time is +0x1F0, the
 * last-fight time +0x200). A One Clan deck carries mark 0xC1A0 << 16 | (clan ^ 0xA5) << 8 | clan there, on a
 * Vintage deck only (regulation +0x1D4 == 2). To the game it is a plain Vintage deck everywhere (lists, fights,
 * rooms, replays); its nation +0x150 is still worked out by the editor from the first vanguard's clan. The
 * editor's save builds a fresh record (0x1402CECF0, then 0x1403693E0 fills it), so the mark is written again
 * after every save (cf_save_hook).
 *
 * ---- creating one: menu::DeckMenu state 9 (popup, 0x1403729F0) -------------------------------------------------------
 * On an empty cell the popup lists deck_menu.mbb section 5 "{Std} Create New", "{Vin} Create New", "Load a Recipe",
 * "Cancel" (one of the first two is left out when the list is for one regulation: DeckMenu +0x14FCC 1 / 2). The
 * result is 5 + item (0x1400AFE00). Vintage Create New opens the editor at once (child 7, menu::DeckCustom on the
 * first free slot), which lists every Vintage card. Hooks:
 *   0x140372C2C (20 B: items built, popup not open yet; list rsp+0x20 {alloc, +0xC count, +0x10 cap, +0x18 16-byte
 *     items {u8 on, +8 wchar *text}}, title rsp+0x70, eax = first cursor): "{Vin} Create New (One Clan)" goes in
 *     after Vintage Create New. For the engine's own steps the items become the Vintage nations, then the clans of
 *     the chosen nation (deck_menu section 0x11, the editor's own clan table: 6 rows of 6 clans; only clans with a
 *     Vintage card in the card data), with the game's Cancel last.
 *   0x140373208 (19 B: the result in eax, rdi = DeckMenu): One Clan -> nation step, nation -> clan step (a step =
 *     the popup state again: +0x10DBC = 9, +0x10DC4 = 1, out through the function's end 0x140373395); clan -> the
 *     game's own Vintage Create New result, the clan kept for the editor that opens next; Cancel in the clan step
 *     -> nation step; Cancel / B in the nation step -> result 4 (unknown = back to the list, like the game's own
 *     Cancel). Items after One Clan are shifted back for the game.
 * ---- the deck editor (menu::DeckCustom) ---------------------------------------------------------------------------
 *   init (vf12 0x14035FD00) at 0x14035FECA (20 B), right before deckedit_build_groups(+0xC060, regulation +0xD2A8,
 *     nation +0xC570): the slot (+0xC310)'s mark, or for an empty slot the clan just picked, locks this editor.
 *     The rebuild after the deck view (0x140369A80, 20 B, same call) keeps the lock.
 *   owned-card list 0x14035C760(list +8, regulation, nation) (only caller deckedit_build_groups; for Vintage it takes
 *     every Vintage card): detoured; a locked build keeps only the clan's cards (8-byte entries {id, ?} at +0x20,
 *     count +0x14). Every card the editor can add comes from this list.
 *   editor -> record 0x1403693E0(editor, record): detoured; the locked editor's mark is written after it.
 * ---- deck list: deckfilter.c tab ONE CLAN (marked Vintage decks) --------------------------------------------------
 * ---- rooms --------------------------------------------------------------------------------------------------------
 * Room Fight's Fight Regulation is an index 0 STANDARD / 1 VINTAGE / 2 D SKILL STANDARD (RoomCreateWin +0x875C ->
 * RoomTask +0x3FC -> lobby room_regulation; the room's deck picker 0x1402238F0 makes its list regulation from
 * index == 1). A One Clan room is VINTAGE with the room's unused "Replay Watch Permission" flag off: RoomCreateWin
 * +0x876A (default 1) -> RoomTask +0x40A -> server +0x3B2 -> lobby room_watchingreplay "false" (the host writes it
 * every frame, joiners read it into RoomTask +0x40A and Room Info +0x8632; the game never acts on it). No game code
 * sees a new regulation number.
 *   0x14021A0B4 (14 B, regulation case of room_create_row_popup): 4 items STANDARD / VINTAGE / D SKILL STANDARD /
 *     VINTAGE (ONE CLAN), cursor on the current one; the game's tail 0x14021A4CE adds Cancel and opens it.
 *   0x14021A5FC (18 B, common tail of the popup's result, ebx = item): item 3 (stored as 3) -> 1 with the flag
 *     off; items 0-2 -> flag on.
 *   create window value: privhands.c's hook (0x1402197AE) calls cf_room_create_value: row 2 "VINTAGE (ONE CLAN)".
 *   Room Info: row 5 shown (the `je` at 0x140226D5E NOPped) and relabelled "One Clan Decks" (text_fixes.json);
 *     its value 0x140227199 (18 B) reads ON when +0x8632 is 0.
 *   deck picker: 0x140223A47 (16 B, right before the DeckMenu ctor 0x1402059C0; rax = the new DeckMenu) notes the
 *     picker of a One Clan room (lobby room_watchingreplay "false"). The deck row refresh 0x14036D3F0(list =
 *     DeckMenu+0x4398, slot) and the deck check 0x140284DD0 are detoured: in that picker a deck whose cards are not
 *     all of one clan fails the check, so it shows "Cannot Use". Any one-clan Vintage deck can be used there, marked
 *     or not (the rule is about what is in the deck). Forgotten when that DeckMenu closes (deckfilter.c dtor hook).
 * ---- which clans a card may be in (cf_card_mask; the editor list and the room check both use it) -------------------
 * Its own clan (master +0x2C), plus, read from the Japanese name / text (card info +0x40 / +0x60 + 8n, the same in
 * every language):
 *   - "{CONT}：このカードは《X》にも属する" (also belongs to clan X: BT09 Blaster Blade / Blaster Dark Spirit = Gold
 *     Paladin too);
 *   - the Clan Fight exceptions (user 2026-11-07): a card named "Blaster Dark" (JP ブラスター・ダーク) may be in a Royal
 *     Paladin deck; a Яeverse unit (Я in quotes in its JP name: 抹消者 ボーイングセイバー・ドラゴン “Я”) may be in a
 *     Link Joker deck.
 * A deck is one clan when some clan is allowed for every card in it.
 */

#define CF_MARK         0x1FC               /* deck record: u32 the game zeroes and never uses */
#define CF_MAGIC        0xC1A00000u
#define CF_CODE_TAG     0xC1A0              /* v10.6.71: codes[28] of a One Clan record, codes[29] = the mark's low half */
#define CF_CLANS        32
#define CF_NATIONS      6
#define CF_NEW_MS       20000               /* a clan picked counts for an editor opening this soon after */
/* menu::DeckMenu */
#define CF_DM_LIST      0x4398
#define CF_DM_NEXT      0x10DBC
#define CF_DM_CHANGE    0x10DC4
#define CF_DM_FILTER    0x14FCC             /* list regulation: 0 both, 1 Standard, 2 Vintage */
#define CF_POPUP_END    0x140373395         /* 0x1403729F0's way out (lea r11, [rsp+0x300]) */
/* menu::DeckCustom */
#define CF_ED_SLOT      0xC310
#define CF_ED_REG       0xD2A8
/* menu::RoomCreateWin / RoomInformation */
#define CF_RW_REG       0x875C
#define CF_RW_FLAG      0x876A              /* "Replay Watch Permission": 0 = One Clan room */
#define CF_RI_FLAG      0x8632
#define CF_RI_REG       0x861C              /* RoomInformation: the room's regulation index (row 0) */

static const wchar_t *const g_cf_clan_names[CF_CLANS] = {
    NULL, NULL, L"Royal Paladin", L"Oracle Think Tank", L"Angel Feather", L"Shadow Paladin", L"Gold Paladin",
    L"Genesis", L"Kagero", L"Nubatama", L"Tachikaze", L"Murakumo", L"Narukami", L"Nova Grappler",
    L"Dimension Police", L"Link Joker", L"Spike Brothers", L"Dark Irregulars", L"Pale Moon", L"Gear Chronicle",
    L"Granblue", L"Bermuda Triangle", L"Aqua Force", L"Megacolony", L"Great Nature", L"Neo Nectar"};
static const wchar_t *const g_cf_nation_names[CF_NATIONS] = {
    L"United Sanctuary", L"Dragon Empire", L"Star Gate", L"Dark Zone", L"Magallanica", L"Zoo"};
static const uint8_t g_cf_rows_builtin[CF_NATIONS][6] = {      /* = deck_menu section 0x11 of ver.1.7.2 */
    {2, 3, 4, 5, 6, 7}, {8, 9, 10, 11, 12, 0}, {13, 14, 15, 0, 0, 0}, {16, 17, 18, 19, 0, 0},
    {20, 21, 22, 0, 0, 0}, {23, 24, 25, 0, 0, 0}};
static const wchar_t g_cf_create_text[] = L"\xE073 Create New (One Clan)";
static const wchar_t g_cf_clan_title[] = L"Select a clan to use.";
static const wchar_t g_cf_room_text[] = L"VINTAGE (ONE CLAN)";
static const wchar_t g_cf_sp_room_text[] = L"STANDARD (SNEAK PREVIEW)";  /* v10.6.71: Standard + flag off (sealed.c) */
static const wchar_t g_ex_room_text[] = L"EXTREME";     /* v10.6.77: Vintage + flag on + the host's key (exfmt.c) */
static int g_ex_pick;                       /* v10.6.77: the create window's Fight Regulation is EXTREME */
static int g_ex_room_hold = -1;             /* v10.6.97 roomset.c: the room's EXTREME (0/1) while its settings window is open, else -1 */
static int g_ex_room_ok;                    /* v10.6.77: exfmt.c's room hooks are in (the EXTREME item is offered) */
/* clan names as Japanese card text writes them in 《》 */
static const wchar_t *const g_cf_clan_jp[CF_CLANS] = {
    NULL, NULL,
    L"\x30ED\x30A4\x30E4\x30EB\x30D1\x30E9\x30C7\x30A3\x30F3",          /* 2 ロイヤルパラディン */
    L"\x30AA\x30E9\x30AF\x30EB\x30B7\x30F3\x30AF\x30BF\x30F3\x30AF",    /* 3 オラクルシンクタンク */
    L"\x30A8\x30F3\x30B8\x30A7\x30EB\x30D5\x30A7\x30B6\x30FC",          /* 4 エンジェルフェザー */
    L"\x30B7\x30E3\x30C9\x30A6\x30D1\x30E9\x30C7\x30A3\x30F3",          /* 5 シャドウパラディン */
    L"\x30B4\x30FC\x30EB\x30C9\x30D1\x30E9\x30C7\x30A3\x30F3",          /* 6 ゴールドパラディン */
    L"\x30B8\x30A7\x30CD\x30B7\x30B9",                                  /* 7 ジェネシス */
    L"\x304B\x3052\x308D\x3046",                                        /* 8 かげろう */
    L"\x306C\x3070\x305F\x307E",                                        /* 9 ぬばたま */
    L"\x305F\x3061\x304B\x305C",                                        /* 10 たちかぜ */
    L"\x3080\x3089\x304F\x3082",                                        /* 11 むらくも */
    L"\x306A\x308B\x304B\x307F",                                        /* 12 なるかみ */
    L"\x30CE\x30F4\x30A1\x30B0\x30E9\x30C3\x30D7\x30E9\x30FC",          /* 13 ノヴァグラップラー */
    L"\x30C7\x30A3\x30E1\x30F3\x30B8\x30E7\x30F3\x30DD\x30EA\x30B9",    /* 14 ディメンジョンポリス */
    L"\x30EA\x30F3\x30AF\x30B8\x30E7\x30FC\x30AB\x30FC",                /* 15 リンクジョーカー */
    L"\x30B9\x30D1\x30A4\x30AF\x30D6\x30E9\x30B6\x30FC\x30BA",          /* 16 スパイクブラザーズ */
    L"\x30C0\x30FC\x30AF\x30A4\x30EC\x30AE\x30E5\x30E9\x30FC\x30BA",    /* 17 ダークイレギュラーズ */
    L"\x30DA\x30A4\x30EB\x30E0\x30FC\x30F3",                            /* 18 ペイルムーン */
    L"\x30AE\x30A2\x30AF\x30ED\x30CB\x30AF\x30EB",                      /* 19 ギアクロニクル */
    L"\x30B0\x30E9\x30F3\x30D6\x30EB\x30FC",                            /* 20 グランブルー */
    L"\x30D0\x30DF\x30E5\x30FC\x30C0\x25B3",                            /* 21 バミューダ△ */
    L"\x30A2\x30AF\x30A2\x30D5\x30A9\x30FC\x30B9",                      /* 22 アクアフォース */
    L"\x30E1\x30AC\x30B3\x30ED\x30CB\x30FC",                            /* 23 メガコロニー */
    L"\x30B0\x30EC\x30FC\x30C8\x30CD\x30A4\x30C1\x30E3\x30FC",          /* 24 グレートネイチャー */
    L"\x30CD\x30AA\x30CD\x30AF\x30BF\x30FC\x30EB"};                     /* 25 ネオネクタール */
#define CF_ROYAL        2                   /* Royal Paladin: may include "Blaster Dark" */
#define CF_LINK         15                  /* Link Joker: may include Яeverse units */
static const wchar_t g_cf_blaster_dark[] = L"\x30D6\x30E9\x30B9\x30BF\x30FC\x30FB\x30C0\x30FC\x30AF";  /* ブラスター・ダーク */

typedef void (*CfListFn)(void *list, int n);                        /* item_list_realloc 0x1401F28E0 */
typedef const wchar_t *(*CfTextFn)(int table, int sec, int key);    /* ui_text 0x140280070 */
typedef int (*CfCountFn)(int table, int sec);                       /* table_count 0x1402800B0 */
typedef const uint16_t *(*CfRowFn)(int table, int sec, int row);    /* table_row 0x140280150 */
typedef void (*CfOwnedFn)(uint8_t *list, int reg, int nation);      /* 0x14035C760 */
typedef void (*CfSaveFn)(uint8_t *editor, uint8_t *rec);            /* 0x1403693E0 */
typedef uint8_t (*CfValidFn)(uint8_t *recipe, uint8_t flag);        /* deck_is_valid 0x140284DD0 */
typedef uint8_t (*CfRefreshFn)(uint8_t *list, int slot, uint8_t flag);   /* deck row refresh 0x14036D3F0 */

static CfListFn cf_list_realloc;
static CfTextFn cf_text;
static CfCountFn cf_table_count;
static CfRowFn cf_table_row;
static CfOwnedFn cf_owned_orig;
static CfSaveFn cf_save_orig;
static CfValidFn cf_valid_orig;
static CfRefreshFn cf_refresh_orig;
static const char *(*cf_lobby_test)(const char *key);              /* self test: the room's lobby data */

static uint8_t g_cf_has[CF_CLANS];          /* clans with at least one Vintage card */
static uint8_t g_cf_rows[CF_NATIONS][6];    /* clans of each Vintage nation */
static int g_cf_scanned;

enum { CF_POP_GAME, CF_POP_CREATE, CF_POP_NATION, CF_POP_CLAN };
static int g_cf_pop;                        /* what the engine made of the open DeckMenu popup */
static uint8_t *g_cf_pop_dm;
static int g_cf_ins, g_cf_vin, g_cf_game_n; /* create popup: One Clan item, the game's Vintage item, its item count */
static int g_cf_next;                       /* the popup g_cf_next_dm shows next (nation / clan step) */
static uint8_t *g_cf_next_dm;
static int g_cf_nation;                     /* nation row picked in the nation step */
static int g_cf_item[8], g_cf_items;        /* what the step popup's items stand for (nation rows / clans) */
static int g_cf_new_clan;                   /* clan for the deck the next editor creates */
static ULONGLONG g_cf_new_at;
static uint8_t *g_cf_edit;                  /* the deck editor whose deck is locked */
static int g_cf_edit_clan;
static int g_cf_build;                      /* the next owned-card list keeps only this clan */
static uint8_t *g_cf_reg_win;               /* RoomCreateWin whose Fight Regulation popup is open */
static uint8_t *g_cf_pick;                  /* DeckMenu choosing a deck for a One Clan room */
static uint8_t *g_cf_row_list;              /* deck row being refreshed: DeckMenu+0x4398 and slot */
static int g_cf_row_slot;
static int g_cf_deck_ok, g_cf_room_ok, g_cf_info_ok, g_cf_pick_ok, g_cf_info0_ok;

/* ---- cards and decks ---------------------------------------------------------------------------------------- */

/* card id -> its clan (master +0x2C), and its regulation (master +0x18 low word); 0 for an unknown id */
static int cf_card_clan(uint32_t id, int *reg)
{
    void *data = *(void **)RVA(0x140bfd220);
    uint8_t *info, *m;
    id &= 0x7FFFFFFFu;
    if (reg) *reg = 0;
    if (!id || !data || !card_known(data, id) || !(info = card_info(data, id)) || !(m = *(uint8_t **)(info + 0x10)))
        return 0;
    if (reg) *reg = *(const int32_t *)(m + 0x18) & 0xFFFF;
    return *(const int32_t *)(m + 0x2C);
}

static uint32_t cf_mark(int clan)
{
    return CF_MAGIC | (uint32_t)((clan ^ 0xA5) & 0xFF) << 8 | (uint32_t)(clan & 0xFF);
}

/* (clan ^ 0xA5) << 8 | clan -> clan, 0 when the check byte is wrong */
static int cf_mark_clan(uint32_t low16)
{
    int clan = (int)(low16 & 0xFF);
    if (((low16 >> 8) & 0xFF) != (uint32_t)((clan ^ 0xA5) & 0xFF) || clan < 2 || clan >= CF_CLANS) return 0;
    return clan;
}

/* the clan a deck record is locked to, 0 = not a One Clan deck. v10.6.71: the mark at +0x1FC is lost at the first
 * save (the deck list rebuilds every record from its recipe through 0x1402855F0, which never writes +0x1FC: decklist_sort
 * 0x14036D980 after a save / new deck / copy, DeckMenu copy / move); the 30 problem codes at +0x210 survive, so the
 * editor save also writes codes[28..29] = {CF_CODE_TAG, mark low half}, found after the first code wherever a code-6
 * removal compacted them (a real code is <= 0x1D; sealed.c uses 0x5EA1 the same way on Standard decks) */
static int cf_deck_clan(const uint8_t *rec)
{
    const uint16_t *codes;
    uint32_t m;
    int k, clan;
    if (!rec || *(const int32_t *)(rec + 0x1D4) != 2) return 0;
    m = *(const uint32_t *)(rec + CF_MARK);
    if ((m & 0xFFFF0000u) == CF_MAGIC && (clan = cf_mark_clan(m & 0xFFFF)) != 0) return clan;
    codes = (const uint16_t *)(rec + 0x210);
    for (k = 1; k < 29; k++)
        if (codes[k] == CF_CODE_TAG && (clan = cf_mark_clan(codes[k + 1])) != 0) return clan;
    return 0;
}

#ifdef DD2_G_TEST
/* G-era test piece (2026-11-14, not in installed engines): JP paragraph "このカードはすべての、国家とクランに属する" /
 * "このカードは全てのクランと国家に属する" (G Cray Elementals, own clan 1) -> every clan */
#define CF_ALL_CLANS_MASK (0xFFFFFFFFu & ~3u)
static int cf_all_clans(const wchar_t *p)
{
    return p && (wcsstr(p, L"すべての、国家とクランに属する") ||
                 wcsstr(p, L"全てのクランと国家に属する"));
}
#endif

/* JP paragraph "{CONT}：このカードは《X》にも属する" -> clan X; 0 = not that text (U+E001 line marks skipped) */
static int cf_also_clan(const wchar_t *p)
{
    static const wchar_t head[] = L"\xFF1A\x3053\x306E\x30AB\x30FC\x30C9\x306F\x300A";     /* ：このカードは《 */
    static const wchar_t tail[] = L"\x300B\x306B\x3082\x5C5E\x3059\x308B";                 /* 》にも属する */
    wchar_t name[24];
    size_t i = 2, k, n = 0;
    int c;
    if (!p || p[0] != 0xE06E || p[1] != 0x02) return 0;                    /* {CONT} icon */
#define CF_SKIP() while (p[i] == 0xE001) i++
    for (k = 0; head[k]; k++, i++) { CF_SKIP(); if (p[i] != head[k]) return 0; }
    for (;; i++) {
        CF_SKIP();
        if (!p[i]) return 0;
        if (p[i] == 0x300B) break;                                          /* 》 */
        if (n + 1 >= sizeof name / sizeof name[0]) return 0;
        name[n++] = p[i];
    }
    name[n] = 0;
    for (k = 0; tail[k]; k++, i++) { CF_SKIP(); if (p[i] != tail[k]) return 0; }
#undef CF_SKIP
    for (c = 2; c < CF_CLANS; c++)
        if (g_cf_clan_jp[c] && wcscmp(name, g_cf_clan_jp[c]) == 0) return c;
    return 0;
}

static int cf_quote(wchar_t c) { return c == 0x201C || c == 0x201D || c == L'"' || c == 0xFF02 || c == L'\''; }

/* a Яeverse unit: Я (U+042F) in quotes in its JP name (“Я”, or "Яeverse") */
static int cf_is_reverse(const wchar_t *jp)
{
    const wchar_t *q;
    if (!jp) return 0;
    for (q = jp; *q; q++)
        if (*q == 0x042F && q > jp && cf_quote(q[-1]) && (cf_quote(q[1]) || wcsncmp(q + 1, L"everse", 6) == 0))
            return 1;
    return 0;
}

/* the clans card `id` may be in (bit per clan): its own, "also belongs to", and the Clan Fight exceptions; 0 for an
 * unknown card or one without a clan */
static uint32_t cf_card_mask(uint32_t id)
{
    void *data = *(void **)RVA(0x140bfd220);
    uint8_t *info, *m;
    const wchar_t *jp;
    uint32_t mask;
    int c, p;
    id &= 0x7FFFFFFFu;
    if (!id || !data || !card_known(data, id) || !(info = card_info(data, id)) || !(m = *(uint8_t **)(info + 0x10)))
        return 0;
    c = *(const int32_t *)(m + 0x2C);
#ifdef DD2_G_TEST   /* G-era test piece (2026-11-14): "this card is from all nations and clans" (G Cray Elementals, clan 1) */
    for (p = 0; p < 8; p++)
        if (cf_all_clans(*(const wchar_t **)(info + 0x60 + 8 * p))) return CF_ALL_CLANS_MASK;
#endif
    if (c == 1) return 0xFFFFFFFCu;   /* 2026-11-20 tester report: CR 2.2.4, a <<Cray Elemental>> (own clan 1) is in every clan */
    if (c < 2 || c >= CF_CLANS) return 0;
    mask = 1u << c;
    for (p = 0; p < 8; p++) {
        int also = cf_also_clan(*(const wchar_t **)(info + 0x60 + 8 * p));
        if (also) mask |= 1u << also;
    }
    jp = *(const wchar_t **)(info + 0x40);
    if (jp && wcscmp(jp, g_cf_blaster_dark) == 0) mask |= 1u << CF_ROYAL;
    if (cf_is_reverse(jp)) mask |= 1u << CF_LINK;
    return mask;
}

/* a clan every card of a deck record (main 60, ride 10, extra 30) may be in (the lowest if several); 0 = none */
static int cf_cards_clan(const uint8_t *rec)
{
    static const int areas[3][2] = {{0x000, 60}, {0x0F0, 10}, {0x15C, 30}};
    uint32_t all = 0xFFFFFFFFu;
    int a, i, any = 0, c;
    for (a = 0; a < 3; a++)
        for (i = 0; i < areas[a][1]; i++) {
            uint32_t id = *(const uint32_t *)(rec + areas[a][0] + 4 * i) & 0x7FFFFFFFu;
            if (!id) continue;
            all &= cf_card_mask(id);
            any = 1;
            if (!all) return 0;
        }
    if (!any) return 0;
    for (c = 2; c < CF_CLANS; c++)
        if (all & (1u << c)) return c;
    return 0;
}

/* once, with the game's data loaded: which clans have Vintage cards, and the nation rows */
static void cf_scan(void)
{
    uint32_t id;
    int r, k, n;
    if (g_cf_scanned) return;
    g_cf_scanned = 1;
    memset(g_cf_has, 0, sizeof g_cf_has);
    for (id = 1; id < 0x8000; id++) {
        int reg, c = cf_card_clan(id, &reg);
        if (reg == 2 && c >= 2 && c < CF_CLANS) g_cf_has[c] = 1;
    }
    memcpy(g_cf_rows, g_cf_rows_builtin, sizeof g_cf_rows);
    n = cf_table_count && cf_table_row ? cf_table_count(0x8A, 0x11) : 0;
    if (n == CF_NATIONS)
        for (r = 0; r < CF_NATIONS; r++) {
            const uint16_t *row = cf_table_row(0x8A, 0x11, r);
            if (!row) continue;
            for (k = 0; k < 6; k++) g_cf_rows[r][k] = row[k] < CF_CLANS ? (uint8_t)row[k] : 0;
        }
    for (k = 0, r = 2; r < CF_CLANS; r++) k += g_cf_has[r];
    elog("one clan: %d clans have Vintage cards; nation rows from %s", k,
         n == CF_NATIONS ? "deck_menu section 0x11" : "the built-in copy");
}

/* clans of nation row r that have cards, in table order */
static int cf_nation_clans(int r, int *out)
{
    int k, n = 0;
    for (k = 0; k < 6; k++) {
        int c = g_cf_rows[r][k];
        if (c >= 2 && c < CF_CLANS && g_cf_has[c]) out[n++] = c;
    }
    return n;
}

/* ---- the create popup and its two steps ------------------------------------------------------------------------ */

static void cf_item_set(uint8_t *list, int i, const wchar_t *text)
{
    uint8_t *it = *(uint8_t **)(list + 0x18) + (size_t)i * 16;
    memset(it, 0, 16);
    *(const wchar_t **)(it + 8) = text;
    it[0] = 1;
}

static const wchar_t *cf_item_text(const uint8_t *list, int i)
{
    return *(const wchar_t *const *)(*(uint8_t *const *)(list + 0x18) + (size_t)i * 16 + 8);
}

/* the nation or clan step: the game's items (Cancel last) become ours */
static int cf_step_items(Regs *r, uint8_t *list, int step)
{
    int32_t *count = (int32_t *)(list + 0xC);
    int ids[8], k = 0, c[6], i, n = *count;
    const wchar_t *cancel = cf_item_text(list, n - 1), *title;
    if (step == CF_POP_NATION) {
        for (i = 0; i < CF_NATIONS; i++)
            if (cf_nation_clans(i, c) > 0) ids[k++] = i;
    } else if (g_cf_nation >= 0 && g_cf_nation < CF_NATIONS) {
        int m = cf_nation_clans(g_cf_nation, c);
        for (i = 0; i < m; i++) ids[k++] = c[i];
    }
    if (!k) return 0;
    cf_list_realloc(list, k + 1);
    for (i = 0; i < k; i++) {
        g_cf_item[i] = ids[i];
        cf_item_set(list, i, step == CF_POP_NATION ? g_cf_nation_names[ids[i]] : g_cf_clan_names[ids[i]]);
    }
    cf_item_set(list, k, cancel);
    *count = k + 1;
    g_cf_items = k;
    title = step == CF_POP_NATION ? cf_text(0x8A, 7, 1) : g_cf_clan_title;   /* "Select a nation to use." */
    if (title) *(const wchar_t **)((uint8_t *)r->rsp + 0x70) = title;
    r->rax = 0;                                                             /* cursor on the first item */
    return 1;
}

/* 0x140372C2C: the empty-cell popup's items are built (rdi = DeckMenu) */
static void cf_create_items_cb(Regs *r)
{
    uint8_t *dm = (uint8_t *)r->rdi, *list = (uint8_t *)r->rsp + 0x20;
    int32_t *count = (int32_t *)(list + 0xC);
    int n = *count, step = dm && dm == g_cf_next_dm ? g_cf_next : CF_POP_GAME;
    g_cf_pop = CF_POP_GAME;
    g_cf_next = CF_POP_GAME;
    g_cf_next_dm = NULL;
    if (!dm || n < 1 || n > 8) return;
    __try {
        int filter, vin, i, c[6];
        const wchar_t *vtext;
        uint8_t *items;
        cf_scan();
        if (step == CF_POP_NATION || step == CF_POP_CLAN) {
            if (cf_step_items(r, list, step)) { g_cf_pop = step; g_cf_pop_dm = dm; }
            return;
        }
        g_cf_new_clan = 0;                      /* a fresh choice */
        filter = *(const int32_t *)(dm + CF_DM_FILTER);
        vin = filter == 2 ? 0 : 1;
        if (filter == 1 || vin >= n) return;    /* a Standard list: no Vintage deck to make */
        vtext = cf_text(0x8A, 5, 1);
        if (!vtext || cf_item_text(list, vin) != vtext) return;   /* not the list we know */
        for (i = 0; i < CF_NATIONS && !cf_nation_clans(i, c); i++) {}
        if (i == CF_NATIONS) return;
        cf_list_realloc(list, n + 1);
        items = *(uint8_t **)(list + 0x18);
        memmove(items + (size_t)(vin + 2) * 16, items + (size_t)(vin + 1) * 16, (size_t)(n - vin - 1) * 16);
        cf_item_set(list, vin + 1, g_cf_create_text);
        *count = n + 1;
        if ((int32_t)r->rax > vin) r->rax = (uint32_t)((int32_t)r->rax + 1);
        g_cf_pop = CF_POP_CREATE;
        g_cf_pop_dm = dm;
        g_cf_ins = vin + 1;
        g_cf_vin = vin;
        g_cf_game_n = n;
    } __except (EXCEPTION_EXECUTE_HANDLER) {
        g_cf_pop = CF_POP_GAME;
        elog("one clan: fault while building the create popup");
    }
}

/* the same popup state again, showing step */
static void cf_reopen(Regs *r, uint8_t *dm, int step)
{
    g_cf_next = step;
    g_cf_next_dm = dm;
    *(int32_t *)(dm + CF_DM_NEXT) = 9;
    dm[CF_DM_CHANGE] = 1;
    r->resume = (uint64_t)RVA(CF_POPUP_END);
}

/* 0x140373208: the popup's result, eax = 5 + item */
static void cf_create_result_cb(Regs *r)
{
    uint8_t *dm = (uint8_t *)r->rdi;
    int pop = g_cf_pop, code = (int32_t)r->rax, it = code - 5;
    g_cf_pop = CF_POP_GAME;
    if (pop == CF_POP_GAME || !dm || dm != g_cf_pop_dm) return;
    switch (pop) {
    case CF_POP_CREATE:
        if (it == g_cf_ins) cf_reopen(r, dm, CF_POP_NATION);
        else if (it > g_cf_ins && it <= g_cf_game_n) r->rax = (uint32_t)(code - 1);
        break;
    case CF_POP_NATION:
        if (it >= 0 && it < g_cf_items) {
            g_cf_nation = g_cf_item[it];
            cf_reopen(r, dm, CF_POP_CLAN);
        } else {
            r->rax = 4;                         /* back to the list */
        }
        break;
    case CF_POP_CLAN:
        if (it >= 0 && it < g_cf_items) {
            g_cf_new_clan = g_cf_item[it];
            g_cf_new_at = GetTickCount64();
            r->rax = (uint32_t)(5 + g_cf_vin);  /* the game's Vintage Create New */
            elog("one clan: new deck locked to %ls", g_cf_clan_names[g_cf_new_clan]);
        } else if (it == g_cf_items) {
            cf_reopen(r, dm, CF_POP_NATION);    /* Cancel: back to the nations */
        } else {
            r->rax = 4;
        }
        break;
    }
}

/* v10.6.71: sealed.c's create item and booster steps share this popup. The registered callbacks: a Sneak Preview step
 * first (then nothing else runs), else One Clan's code as before, then the Sneak Preview item goes in after the game's
 * Standard Create New; a result goes to sealed.c first, which handles its own items or shifts later items back. */
static int sl_step_items(Regs *r);
static void sl_add_create(Regs *r);
static int sl_popup_result(Regs *r);
/* and its editor (pool as the card list, mark on save) and deck check, called from the hooks below */
static void sl_editor_init(uint8_t *ed);
static void sl_editor_rebuild(uint8_t *ed);
static int sl_owned(uint8_t *list, int reg, int nation);
static void sl_stamp(const uint8_t *ed, uint8_t *rec);
static int sl_check_info(const uint8_t *info, const void *ret);

/* v10.6.77 exfmt.c: "{Std} Create New (Extreme)" goes in last (right after the game's Standard Create New), so its
 * result is undone first */
static void ex_add_create(Regs *r);
static int ex_popup_result(Regs *r);
static void ex_editor_init(uint8_t *ed);
static void ex_editor_rebuild(uint8_t *ed);
static int ex_owned(uint8_t *list, int reg, int nation);
static void ex_stamp(const uint8_t *ed, uint8_t *rec);
static int ex_check_info(const uint8_t *info, const void *ret);
static void ex_menu_closed(uint8_t *dm);
static int ex_room_extreme(void);

static void cf_create_items_hook(Regs *r)
{
    if (sl_step_items(r)) return;
    cf_create_items_cb(r);
    sl_add_create(r);
    ex_add_create(r);
}

static void cf_create_result_hook(Regs *r)
{
    if (ex_popup_result(r)) return;
    if (sl_popup_result(r)) return;
    cf_create_result_cb(r);
}

/* ---- the deck editor ------------------------------------------------------------------------------------------ */

/* 0x14035FECA: editor init, right before it builds its card list (rsi = menu::DeckCustom) */
static void cf_editor_init_cb(Regs *r)
{
    uint8_t *ed = (uint8_t *)r->rsi;
    int clan = 0, fresh = g_cf_new_clan && GetTickCount64() - g_cf_new_at < CF_NEW_MS, picked = g_cf_new_clan;
    g_cf_new_clan = 0;
    GUARDED("one clan: editor", {
        int slot = *(const int32_t *)(ed + CF_ED_SLOT), reg = *(const int32_t *)(ed + CF_ED_REG);
        if (reg == 2 && slot >= 0 && slot < DF_SLOTS) {
            const uint8_t *rec = df_live() + (size_t)slot * DF_REC;
            clan = cf_deck_clan(rec);
            if (!clan && !df_used(rec) && fresh) clan = picked;
        }
    });
    g_cf_edit = clan ? ed : NULL;
    g_cf_edit_clan = clan;
    g_cf_build = clan;
    if (clan) elog("one clan: the deck editor lists %ls cards only", g_cf_clan_names[clan]);
    sl_editor_init(ed);                     /* v10.6.71: a Sneak Preview deck lists its pool (Standard decks only) */
    ex_editor_init(ed);                     /* v10.6.77: an Extreme deck lists every Standard and Vintage card */
}

/* 0x140369A80: the editor builds its card list again (after the deck view) */
static void cf_editor_rebuild_cb(Regs *r)
{
    if ((uint8_t *)r->rsi == g_cf_edit && g_cf_edit) g_cf_build = g_cf_edit_clan;
    sl_editor_rebuild((uint8_t *)r->rsi);
    ex_editor_rebuild((uint8_t *)r->rsi);
}

/* keep only the cards the clan may use in the owned-card list (entries 8 bytes {id, ?} at +0x20, count +0x14) */
static void cf_keep_clan(uint8_t *list, int clan)
{
    int32_t *count = (int32_t *)(list + 0x14);
    uint8_t *a = *(uint8_t **)(list + 0x20);
    int i, k = 0, n = *count;
    if (!a || n <= 0 || clan < 2 || clan >= CF_CLANS) return;
    for (i = 0; i < n; i++)
        if (cf_card_mask(*(const uint32_t *)(a + 8 * i)) & (1u << clan)) {
            if (k != i) memcpy(a + 8 * k, a + 8 * i, 8);
            k++;
        }
    *count = k;
}

static void cf_owned_hook(uint8_t *list, int reg, int nation)
{
    int clan = g_cf_build, done = 0;
    g_cf_build = 0;
    cf_owned_orig(list, reg, nation);
    if (clan && reg == 2) GUARDED("one clan: card list", cf_keep_clan(list, clan));
    GUARDED("sealed: card list", done = sl_owned(list, reg, nation));     /* v10.6.71: the pool instead */
    if (!done) GUARDED("extreme: card list", done = ex_owned(list, reg, nation));   /* v10.6.77: every card */
    (void)done;
}

/* the locked editor's record gets its mark */
static void cf_stamp(const uint8_t *ed, uint8_t *rec)
{
    if (ed && ed == g_cf_edit && g_cf_edit_clan && rec && *(const int32_t *)(rec + 0x1D4) == 2) {
        *(uint32_t *)(rec + CF_MARK) = cf_mark(g_cf_edit_clan);
        *(uint16_t *)(rec + 0x210 + 2 * 28) = CF_CODE_TAG;                /* v10.6.71: survives the deck list */
        *(uint16_t *)(rec + 0x210 + 2 * 29) = (uint16_t)(cf_mark(g_cf_edit_clan) & 0xFFFF);
    }
}

static void cf_save_hook(uint8_t *ed, uint8_t *rec)
{
    cf_save_orig(ed, rec);
    GUARDED("one clan: editor save", cf_stamp(ed, rec));
    GUARDED("sealed: editor save", sl_stamp(ed, rec));                   /* v10.6.71 */
    GUARDED("extreme: editor save", ex_stamp(ed, rec));                  /* v10.6.77 */
}

/* ---- rooms ---------------------------------------------------------------------------------------------------- */

static const char *cf_lobby(const char *key) { return cf_lobby_test ? cf_lobby_test(key) : ph_lobby_key(key); }

/* the room's unused "Replay Watch Permission" is off: a special room (One Clan on Vintage, v10.6.71 Sneak Preview on
   Standard) */
static int cf_room_flag_off(void)
{
    const char *v = cf_lobby("room_watchingreplay");
    return v && strcmp(v, "false") == 0;
}

/* the room's regulation index (lobby room_regulation, strtol like 0x140065B40: 0 Standard / 1 Vintage / 2 D Skill
   Standard), -1 when unknown */
static int cf_room_regulation(void)
{
    const char *v = cf_lobby("room_regulation");
    return v && v[0] >= '0' && v[0] <= '9' ? atoi(v) : -1;
}

/* v10.6.71: One Clan = Vintage + flag off (the flag alone also marks Sneak Preview rooms now) */
static int cf_room_one_clan(void) { return cf_room_flag_off() && cf_room_regulation() == 1; }

/* 0x14021A0B4: the Fight Regulation popup (r15 = RoomCreateWin, list rbp-0x79) */
static void cf_room_reg_cb(Regs *r)
{
    uint8_t *win = (uint8_t *)r->r15, *list = (uint8_t *)r->rbp - 0x79;
    int32_t *count = (int32_t *)(list + 0xC), entry = *count, i;
    if (!win || entry < 0 || entry > 4) return;     /* not the fresh list the game expects here: its own code */
    __try {
        int reg = *(const int32_t *)(win + CF_RW_REG), one = reg == 1 && win[CF_RW_FLAG] == 0;
        int sp = reg == 0 && win[CF_RW_FLAG] == 0;  /* v10.6.71 */
        int ex = reg == 1 && win[CF_RW_FLAG] != 0 && g_ex_pick && g_ex_room_ok;   /* v10.6.77 */
        int n = g_ex_room_ok ? 6 : 5;
        cf_list_realloc(list, entry + n + 1);       /* 5 or 6 regulations and Cancel */
        for (i = 0; i < n; i++) {
            const wchar_t *t = i < 3 ? cf_text(0xA7, 7, i) : i == 3 ? g_cf_room_text : i == 4 ? g_cf_sp_room_text :
                               g_ex_room_text;
            cf_item_set(list, *count, t);
            (*count)++;
        }
        r->r14 = (uint32_t)(one ? 3 : sp ? 4 : ex ? 5 : reg < 0 || reg > 2 ? 0 : reg);
        g_cf_reg_win = win;
        r->resume = (uint64_t)RVA(0x14021a4ce);
    } __except (EXCEPTION_EXECUTE_HANDLER) {
        *count = entry;
        r->resume = 0;
        g_cf_reg_win = NULL;
        elog("one clan: fault in the Fight Regulation popup: the game's own list");
    }
}

/* 0x14021A5FC: a creation popup closed (ebx = item, -1 = cancelled) */
static void cf_room_tail_cb(Regs *r)
{
    uint8_t *win = (uint8_t *)r->r15;
    int it = (int32_t)r->rbx;
    rc_popup_tail(r);                            /* v10.6.106 spectate.c: the Capacity popup's number (rooms of 16) */
    if (!win || win != g_cf_reg_win) return;
    g_cf_reg_win = NULL;
    if (it == 3 && *(const int32_t *)(win + CF_RW_REG) == 3) {
        *(int32_t *)(win + CF_RW_REG) = 1;          /* a Vintage room ... */
        win[CF_RW_FLAG] = 0;                         /* ... for One Clan decks */
        g_ex_pick = 0;
        elog("one clan: room regulation VINTAGE (ONE CLAN)");
    } else if (it == 4 && *(const int32_t *)(win + CF_RW_REG) == 4) {
        *(int32_t *)(win + CF_RW_REG) = 0;          /* v10.6.71: a Standard room ... */
        win[CF_RW_FLAG] = 0;                         /* ... for Sneak Preview (sealed.c) */
        g_ex_pick = 0;
        elog("one clan: room regulation STANDARD (SNEAK PREVIEW)");
    } else if (it == 5 && *(const int32_t *)(win + CF_RW_REG) == 5) {
        *(int32_t *)(win + CF_RW_REG) = 1;          /* v10.6.77: a Vintage room (no ride decks) ... */
        win[CF_RW_FLAG] = 1;
        g_ex_pick = 1;                               /* ... whose host writes the EXTREME key (exfmt.c) */
        elog("extreme: room regulation EXTREME");
    } else if (it >= 0 && it <= 2 && *(const int32_t *)(win + CF_RW_REG) == it) {
        win[CF_RW_FLAG] = 1;
        g_ex_pick = 0;
    }
}

/* create window value draw (privhands.c's hook at 0x1402197AE: r14d = row, r15 = window, r10 = the text) */
static void cf_room_create_value(Regs *r)
{
    const uint8_t *win = (const uint8_t *)r->r15;
    if ((uint32_t)r->r14 == 2 && win && *(const int32_t *)(win + CF_RW_REG) == 1 && win[CF_RW_FLAG] == 0)
        r->r10 = (uint64_t)g_cf_room_text;
    else if ((uint32_t)r->r14 == 2 && win && *(const int32_t *)(win + CF_RW_REG) == 0 && win[CF_RW_FLAG] == 0)
        r->r10 = (uint64_t)g_cf_sp_room_text;      /* v10.6.71 */
    else if ((uint32_t)r->r14 == 2 && win && *(const int32_t *)(win + CF_RW_REG) == 1 && g_ex_pick && g_ex_room_ok)
        r->r10 = (uint64_t)g_ex_room_text;         /* v10.6.77 */
}

/* Room Info row 5 value (0x140227199): ON when the room is for One Clan decks */
static void cf_info_value_cb(Regs *r)
{
    const uint8_t *ri = (const uint8_t *)r->rsi;
    r->r8 = !ri[CF_RI_FLAG] && *(const int32_t *)(ri + CF_RI_REG) == 1 ? 1 : 0;   /* v10.6.71: Vintage only */
    r->rdx = 8;
    r->rcx = 0xA7;
    r->resume = (uint64_t)RVA(0x1402271ab);
}

/* v10.6.71: Room Info row 0 value (0x1402270BA, ui_text(0xA7, 6, regulation +0x861C)): a Sneak Preview room shows
   STANDARD (SNEAK PREVIEW); the game goes on at 0x1402270D0 with the text in rax */
static void cf_info_reg_cb(Regs *r)
{
    const uint8_t *ri = (const uint8_t *)r->rsi;
    int reg, ex = 0;
    if (!ri) return;
    reg = *(const int32_t *)(ri + CF_RI_REG);
    if (reg == 1 && ri[CF_RI_FLAG]) {           /* v10.6.77: VINTAGE, flag on: an EXTREME room by the host's key */
        GUARDED("extreme: Room Info", ex = g_ex_room_ok && ex_room_extreme());
        if (!ex) return;
    } else if (reg != 0 || ri[CF_RI_FLAG]) {
        return;
    }
    r->rax = (uint64_t)(ex ? g_ex_room_text : g_cf_sp_room_text);
    r->resume = (uint64_t)RVA(0x1402270d0);
}

/* 0x140223A47: the room makes its deck picker (rax = the new DeckMenu, not built yet) */
static void sl_room_picker(uint8_t *dm);        /* v10.6.72 sealed.c: a Sneak Preview deck build's list */
static void cf_room_picker_cb(Regs *r)
{
    int one = 0;
    GUARDED("sealed: room picker", sl_room_picker((uint8_t *)r->rax));
    GUARDED("one clan: room picker", one = cf_room_one_clan());
    g_cf_pick = one ? (uint8_t *)r->rax : NULL;
    if (one) elog("one clan: this room takes One Clan decks only");
}

/* in a One Clan room's picker, a deck whose cards are not all of one clan cannot be used */
static uint8_t cf_pick_check(uint8_t ok)
{
    if (ok && g_cf_pick && g_cf_row_list == g_cf_pick + CF_DM_LIST && g_cf_row_slot >= 0 && g_cf_row_slot < DF_SLOTS &&
        !cf_cards_clan(df_live() + (size_t)g_cf_row_slot * DF_REC))
        return 0;
    return ok;
}

static int sc_check_info(const void *ret, uint8_t ok);   /* v10.6.126 scenario.c: fight_setup's check in a scenario fight */
static uint8_t cf_valid_hook(uint8_t *recipe, uint8_t flag)
{
    uint8_t ok = cf_valid_orig(recipe, flag);
    int sl = -1;
    GUARDED("sealed: deck check", sl = sl_check_info(recipe, _ReturnAddress()));   /* v10.6.71: Sneak Preview rules */
    if (sl >= 0) return (uint8_t)sl;
    GUARDED("scenario: deck check", sl = sc_check_info(_ReturnAddress(), ok));   /* v10.6.126: swapped scenario decks */
    if (sl >= 0) return (uint8_t)sl;
    if (ok) GUARDED("extreme: deck check", sl = ex_check_info(recipe, _ReturnAddress()));   /* v10.6.77: where */
    if (sl >= 0) return (uint8_t)sl;
    GUARDED("one clan: deck check", ok = cf_pick_check(ok));
    return ok;
}

static uint8_t cf_refresh_hook(uint8_t *list, int slot, uint8_t flag)
{
    uint8_t *l0 = g_cf_row_list, ret;
    int s0 = g_cf_row_slot;
    g_cf_row_list = list;
    g_cf_row_slot = slot;
    ret = cf_refresh_orig(list, slot, flag);
    g_cf_row_list = l0;
    g_cf_row_slot = s0;
    return ret;
}

/* deckfilter.c's DeckMenu dtor hook */
static void sl_menu_closed(uint8_t *dm);        /* v10.6.71 sealed.c */
static void cf_menu_closed(uint8_t *dm)
{
    sl_menu_closed(dm);
    ex_menu_closed(dm);                         /* v10.6.77 */
    if (dm == g_cf_pick) g_cf_pick = NULL;
    if (dm == g_cf_pop_dm) { g_cf_pop = CF_POP_GAME; g_cf_pop_dm = NULL; }
    if (dm == g_cf_next_dm) { g_cf_next = CF_POP_GAME; g_cf_next_dm = NULL; }
}

/* ---- install ---------------------------------------------------------------------------------------------------- */

static int cf_patch(const char *what, uint8_t *at, const uint8_t *old, const uint8_t *nw, size_t n)
{
    DWORD prot;
    if (memcmp(at, old, n) != 0) { elog("one clan: %s: unexpected bytes, not changed", what); return 0; }
    if (!VirtualProtect(at, n, PAGE_EXECUTE_READWRITE, &prot)) return 0;
    memcpy(at, nw, n);
    VirtualProtect(at, n, prot, &prot);
    FlushInstructionCache(GetCurrentProcess(), at, n);
    return 1;
}

static void install_clan_format(void)
{
    static const uint8_t items_b[] = {0x89, 0x44, 0x24, 0x6C, 0x89, 0x5C, 0x24, 0x78, 0xC6, 0x44, 0x24, 0x7C, 0x00,
                                      0x48, 0x8D, 0x8F, 0x70, 0x01, 0x00, 0x00};
    static const uint8_t result_b[] = {0x8B, 0xD0, 0xBB, 0xFF, 0xFF, 0xFF, 0xFF, 0x41, 0xBA, 0x08, 0x00, 0x00, 0x00,
                                       0x41, 0xB8, 0x01, 0x00, 0x00, 0x00};
    static const uint8_t end_b[] = {0x4C, 0x8D, 0x9C, 0x24, 0x00, 0x03, 0x00, 0x00};    /* lea r11, [rsp+0x300] */
    static const uint8_t init_b[] = {0x44, 0x8B, 0x86, 0x70, 0xC5, 0x00, 0x00, 0x48, 0x8D, 0x8E, 0x60, 0xC0, 0x00, 0x00,
                                     0x8B, 0x96, 0xA8, 0xD2, 0x00, 0x00};
    static const uint8_t rebuild_b[] = {0x44, 0x8B, 0x86, 0x34, 0xC6, 0x00, 0x00, 0x48, 0x8D, 0x8E, 0x60, 0xC0, 0x00,
                                        0x00, 0x8B, 0x96, 0xA8, 0xD2, 0x00, 0x00};
    /* mov [rsp+0x10], rbx; mov [rsp+0x18], rbp; mov [rsp+0x20], rsi: owned list, editor save, deck check */
    static const uint8_t prol_b[] = {0x48, 0x89, 0x5C, 0x24, 0x10, 0x48, 0x89, 0x6C, 0x24, 0x18, 0x48, 0x89, 0x74, 0x24,
                                     0x20};
    static const uint8_t refresh_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x44, 0x88, 0x44, 0x24, 0x18, 0x89, 0x54, 0x24, 0x10};
    static const uint8_t pick_b[] = {0x44, 0x89, 0x7C, 0x24, 0x20, 0x45, 0x33, 0xC9, 0x45, 0x33, 0xC0, 0xBA, 0x04, 0x00,
                                     0x00, 0x00};
    static const uint8_t reg_b[] = {0x45, 0x8B, 0xB7, 0x5C, 0x87, 0x00, 0x00, 0x48, 0x63, 0x45, 0x93, 0x83, 0xF8, 0x04};
    static const uint8_t tail_b[] = {0x45, 0x33, 0xE4, 0x45, 0x89, 0xA7, 0x1C, 0x01, 0x00, 0x00, 0x41, 0xC6, 0x87, 0x24,
                                     0x01, 0x00, 0x00, 0x01};
    static const uint8_t cancel_b[] = {0xB9, 0x03, 0x00, 0x00, 0x00};                  /* mov ecx, 3 at 0x14021A4CE */
    static const uint8_t info_b[] = {0x44, 0x0F, 0xB6, 0x86, 0x32, 0x86, 0x00, 0x00, 0xBA, 0x08, 0x00, 0x00, 0x00,
                                     0xB9, 0xA7, 0x00, 0x00, 0x00};
    static const uint8_t skip_old[] = {0x0F, 0x84, 0x15, 0x05, 0x00, 0x00};
    static const uint8_t skip_new[] = {0x90, 0x90, 0x90, 0x90, 0x90, 0x90};
    cf_list_realloc = (CfListFn)RVA(0x1401f28e0);
    cf_text = (CfTextFn)RVA(0x140280070);
    cf_table_count = (CfCountFn)RVA(0x1402800b0);
    cf_table_row = (CfRowFn)RVA(0x140280150);

    /* decks: popup + editor together (a clan picked with no lock would be a lie) */
    if (memcmp(RVA(0x140372c2c), items_b, sizeof items_b) == 0 && memcmp(RVA(0x140373208), result_b, sizeof result_b) == 0 &&
        memcmp(RVA(CF_POPUP_END), end_b, sizeof end_b) == 0 && memcmp(RVA(0x14035feca), init_b, sizeof init_b) == 0 &&
        memcmp(RVA(0x140369a80), rebuild_b, sizeof rebuild_b) == 0 && memcmp(RVA(0x14035c760), prol_b, sizeof prol_b) == 0 &&
        memcmp(RVA(0x1403693e0), prol_b, sizeof prol_b) == 0) {
        cf_owned_orig = (CfOwnedFn)hook("one clan: owned-card list", RVA(0x14035c760), prol_b, sizeof prol_b, (void *)cf_owned_hook);
        cf_save_orig = (CfSaveFn)hook("one clan: editor save", RVA(0x1403693e0), prol_b, sizeof prol_b, (void *)cf_save_hook);
        g_cf_deck_ok = cf_owned_orig && cf_save_orig &&
                       mid_hook("one clan: editor init", RVA(0x14035feca), init_b, sizeof init_b, cf_editor_init_cb) &&
                       mid_hook("one clan: editor rebuild", RVA(0x140369a80), rebuild_b, sizeof rebuild_b, cf_editor_rebuild_cb);
        /* the menu item last: without it nobody can make a locked deck */
        g_cf_deck_ok = g_cf_deck_ok &&
                       mid_hook("one clan: create popup result", RVA(0x140373208), result_b, sizeof result_b, cf_create_result_hook) &&
                       mid_hook("one clan: create popup items", RVA(0x140372c2c), items_b, sizeof items_b, cf_create_items_hook);
    }
    elog("one clan: decks %s", g_cf_deck_ok ? "on (create, locked editor, mark on save)" : "OFF");

    /* rooms: the regulation choice */
    if (memcmp(RVA(0x14021a0b4), reg_b, sizeof reg_b) == 0 && memcmp(RVA(0x14021a5fc), tail_b, sizeof tail_b) == 0 &&
        memcmp(RVA(0x14021a4ce), cancel_b, sizeof cancel_b) == 0)
        g_cf_room_ok = (g_rc_tail_on = mid_hook("one clan: room popup tail", RVA(0x14021a5fc), tail_b, sizeof tail_b, cf_room_tail_cb)) &&
                       mid_hook("one clan: room regulation popup", RVA(0x14021a0b4), reg_b, sizeof reg_b, cf_room_reg_cb);
    /* the room's deck picker refuses mixed-clan decks */
    if (g_cf_room_ok && memcmp(RVA(0x140223a47), pick_b, sizeof pick_b) == 0 &&
        memcmp(RVA(0x140284dd0), prol_b, sizeof prol_b) == 0 && memcmp(RVA(0x14036d3f0), refresh_b, sizeof refresh_b) == 0) {
        cf_valid_orig = (CfValidFn)hook("one clan: deck check", RVA(0x140284dd0), prol_b, sizeof prol_b, (void *)cf_valid_hook);
        cf_refresh_orig = (CfRefreshFn)hook("one clan: deck row", RVA(0x14036d3f0), refresh_b, sizeof refresh_b, (void *)cf_refresh_hook);
        g_cf_pick_ok = cf_valid_orig && cf_refresh_orig &&
                       mid_hook("one clan: room deck picker", RVA(0x140223a47), pick_b, sizeof pick_b, cf_room_picker_cb);
    }
    /* Room Info: row 5 = One Clan Decks */
    if (g_cf_room_ok && memcmp(RVA(0x140226d5e), skip_old, sizeof skip_old) == 0 &&
        mid_hook("one clan: Room Info value", RVA(0x140227199), info_b, sizeof info_b, cf_info_value_cb))
        g_cf_info_ok = cf_patch("Room Info row 5", RVA(0x140226d5e), skip_old, skip_new, sizeof skip_old);
    {   /* v10.6.71: Room Info row 0 (regulation) names a Sneak Preview room */
        static const uint8_t info0_b[] = {0x44, 0x8B, 0x86, 0x1C, 0x86, 0x00, 0x00, 0xBA, 0x06, 0x00, 0x00, 0x00, 0xB9, 0xA7,
                                          0x00, 0x00, 0x00};
        static const uint8_t info0_next[] = {0xE8};                     /* 0x1402270CB call ui_text */
        g_cf_info0_ok = g_cf_info_ok && memcmp(RVA(0x1402270cb), info0_next, 1) == 0 &&
                        mid_hook("sealed: Room Info regulation", RVA(0x1402270ba), info0_b, sizeof info0_b, cf_info_reg_cb);
    }
    elog("one clan: rooms %s, deck picker %s, Room Info %s", g_cf_room_ok ? "on" : "OFF", g_cf_pick_ok ? "on" : "OFF",
         g_cf_info_ok ? "on" : "OFF");
}

/* ---- self test -------------------------------------------------------------------------------------------------- */

/* fake card data: 101-103 Royal Paladin (2), 201-202 Kagero (8), 301 Royal Paladin but Standard, 401 no clan,
 * 501 Shadow Paladin "Blaster Dark", 502 Shadow Paladin "Blaster Dark Spirit" (also Gold Paladin), 601 Narukami
 * Яeverse unit, 602 Link Joker, 603 Angel Feather "Reverse Aura Phoenix" (not a Яeverse unit) */
static uint8_t t_cf_master[16][0x60];
static uint8_t t_cf_info[16][0xA0];
static int t_cf_slot(uint32_t id)
{
    static const uint32_t ids[] = {101, 102, 103, 201, 202, 301, 401, 501, 502, 601, 602, 603, 701};
    int i;
    for (i = 0; i < (int)(sizeof ids / sizeof ids[0]); i++)
        if (ids[i] == id) return i;
    return -1;
}
static uint8_t t_cf_known(void *data, uint32_t id) { (void)data; return t_cf_slot(id) >= 0; }
static uint8_t *t_cf_info_of(void *data, uint32_t id)
{
    static const wchar_t spirit[] = L"\x30D6\x30E9\x30B9\x30BF\x30FC\x30FB\x30C0\x30FC\x30AF\x30FB\x30B9\x30D4\x30EA"
                                    L"\x30C3\x30C8";
    static const wchar_t also_gp[] = L"\xE06E\x02\xFF1A\x3053\x306E\x30AB\x30FC\x30C9\x306F\xE001\x300A\x30B4\x30FC"
                                     L"\x30EB\x30C9\x30D1\x30E9\xE001\x30C7\x30A3\x30F3\x300B\x306B\x3082\x5C5E\x3059"
                                     L"\x308B\x3002";
    static const wchar_t also_none[] = L"\xE06E\x02\xFF1A\x3053\x306E\x30AB\x30FC\x30C9\x306F\x300A\x30C0\x30FC"
                                       L"\x30AF\x30B9\x30C6\x30A4\x30C4\x300B\x306B\x3082\x5C5E\x3059\x308B";
    static const wchar_t reverse[] = L"\x62B9\x6D88\x8005 \x30DC\x30FC\x30A4\x30F3\x30B0 \x201C\x042F\x201D";
    static const wchar_t phoenix[] = L"\x30EA\x30D0\x30FC\x30B9\x30AA\x30FC\x30E9\x30FB\x30D5\x30A7\x30CB\x30C3"
                                     L"\x30AF\x30B9";
    int s = t_cf_slot(id), clan;
    (void)data;
    if (s < 0) return NULL;
    clan = id / 100 == 1 || id == 301 ? 2 : id / 100 == 2 ? 8 : id / 100 == 5 ? 5 : id == 601 ? 12 : id == 602 ? 15 :
           id == 603 ? 4 : id == 701 ? 1 : 0;
    memset(t_cf_master[s], 0, sizeof t_cf_master[s]);
    *(uint32_t *)t_cf_master[s] = id;
    *(int32_t *)(t_cf_master[s] + 0x18) = 0x350000 | (id == 301 ? 1 : 2);
    *(int32_t *)(t_cf_master[s] + 0x2C) = clan;
    memset(t_cf_info[s], 0, sizeof t_cf_info[s]);
    *(uint8_t **)(t_cf_info[s] + 0x10) = t_cf_master[s];
    *(const wchar_t **)(t_cf_info[s] + 0x40) = id == 501 ? g_cf_blaster_dark : id == 502 ? spirit : id == 601 ? reverse :
                                               id == 603 ? phoenix : NULL;
    if (id == 502) *(const wchar_t **)(t_cf_info[s] + 0x60 + 8 * 2) = also_gp;
    if (id == 603) *(const wchar_t **)(t_cf_info[s] + 0x60) = also_none;
    return t_cf_info[s];
}

static uint8_t *t_cf_mem[16];
static int t_cf_nmem;
static void t_cf_list_realloc(void *list, int n)
{
    uint8_t *l = (uint8_t *)list, *old = *(uint8_t **)(l + 0x18), *nw = (uint8_t *)calloc((size_t)n, 16);
    int cap = *(int32_t *)(l + 0x10);
    if (!nw) return;
    if (old) memcpy(nw, old, (size_t)(cap < n ? cap : n) * 16);
    *(uint8_t **)(l + 0x18) = nw;
    *(int32_t *)(l + 0x10) = n;
    if (*(int32_t *)(l + 0xC) > n) *(int32_t *)(l + 0xC) = n;
    if (t_cf_nmem < 16) t_cf_mem[t_cf_nmem++] = nw;
}
static const wchar_t *t_cf_text(int table, int sec, int key)
{
    static const wchar_t *const s5[4] = {L"S Create New", L"V Create New", L"Load a Recipe", L"Cancel"};
    static const wchar_t *const s7[3] = {L"STANDARD", L"VINTAGE", L"D SKILL STANDARD"};
    static const wchar_t nation[] = L"Select a nation to use.";
    if (table == 0x8A && sec == 5 && key >= 0 && key < 4) return s5[key];
    if (table == 0x8A && sec == 7 && key == 1) return nation;
    if (table == 0xA7 && sec == 7 && key >= 0 && key < 3) return s7[key];
    return NULL;
}
static const char *t_cf_lobby_value, *t_cf_lobby_reg = "1";
static const char *t_cf_lobby(const char *key)
{
    if (strcmp(key, "room_watchingreplay") == 0) return t_cf_lobby_value;
    if (strcmp(key, "room_regulation") == 0) return t_cf_lobby_reg;
    return NULL;
}

/* a game-made item list in a fake frame (list at rsp+0x20) */
static void t_cf_popup(uint8_t *frame, uint8_t *items, int filter_std_vin)
{
    uint8_t *list = frame + 0x20;
    int i, k = 0;
    memset(frame, 0, 0x100);
    memset(items, 0, 8 * 16);
    *(uint8_t **)(list + 0x18) = items;
    *(int32_t *)(list + 0x10) = 4;
    for (i = 0; i < 4; i++) {
        if ((filter_std_vin == 1 && i == 1) || (filter_std_vin == 2 && i == 0)) continue;
        items[k * 16] = 1;
        *(const wchar_t **)(items + k * 16 + 8) = t_cf_text(0x8A, 5, i);
        k++;
    }
    *(int32_t *)(list + 0xC) = k;
}

static void self_test_clan_format(void)
{
    CardKnownFn k0 = card_known; CardInfoFn i0 = card_info;
    CfListFn lr0 = cf_list_realloc; CfTextFn tx0 = cf_text; CfCountFn tc0 = cf_table_count; CfRowFn trw0 = cf_table_row;
    uint8_t *data0 = *(uint8_t **)RVA(0x140bfd220), *decks0 = g_df_test_decks;
    static uint8_t fake_data[8], frame[0x100], items[8 * 16], decks[DF_SLOTS * DF_REC];
    uint8_t *dm = (uint8_t *)calloc(1, 0x15400), *ed = (uint8_t *)calloc(1, 0xD400), *win = (uint8_t *)calloc(1, 0x8800);
    uint8_t rec[DF_REC], owned[0x30], arr[8 * 8];
    Regs rg;
    int i, ok;

#ifdef DD2_G_TEST
    CHECK(cf_all_clans(L"{CONT}：このカードはすべての、国家とクランに属する。") &&
          cf_all_clans(L"このカードは全てのクランと国家に属する") &&
          !cf_all_clans(L"このカードは《ゴールドパラディン》にも属する") &&
          !cf_all_clans(NULL), "one clan (G test): 'all nations and clans' text -> every clan, 'also <<X>>' is not");
#endif
    CHECK(g_cf_deck_ok && RVA(0x140372c2c)[0] == 0xFF && RVA(0x140373208)[0] == 0xFF && RVA(0x14035feca)[0] == 0xFF &&
          RVA(0x140369a80)[0] == 0xFF && RVA(0x14035c760)[0] == 0xFF && RVA(0x1403693e0)[0] == 0xFF,
          "one clan: create popup, editor init / rebuild, card list and save hooked");
    CHECK(g_cf_room_ok && g_cf_pick_ok && g_cf_info_ok && RVA(0x14021a0b4)[0] == 0xFF && RVA(0x14021a5fc)[0] == 0xFF &&
          RVA(0x140223a47)[0] == 0xFF && RVA(0x140284dd0)[0] == 0xFF && RVA(0x14036d3f0)[0] == 0xFF &&
          RVA(0x140227199)[0] == 0xFF && RVA(0x140226d5e)[0] == 0x90 && RVA(0x140226d5b)[0] == 0x83,
          "one clan: room regulation, deck picker and Room Info row 5 hooked");
    if (!dm || !ed || !win) { free(dm); free(ed); free(win); return; }

    /* the mark */
    memset(rec, 0, sizeof rec);
    *(int32_t *)(rec + 0x1D4) = 2;
    *(uint32_t *)(rec + CF_MARK) = cf_mark(8);
    CHECK(cf_deck_clan(rec) == 8 && cf_mark(8) == 0xC1A0AD08u, "one clan: mark 0xC1A0AD08 = Kagero");
    *(int32_t *)(rec + 0x1D4) = 1;
    CHECK(cf_deck_clan(rec) == 0, "one clan: a Standard deck is never locked");
    *(int32_t *)(rec + 0x1D4) = 2;
    *(uint32_t *)(rec + CF_MARK) ^= 0x100;
    CHECK(cf_deck_clan(rec) == 0, "one clan: a damaged mark is no mark");
    *(uint32_t *)(rec + CF_MARK) = 0;
    CHECK(cf_deck_clan(rec) == 0 && cf_deck_clan(NULL) == 0, "one clan: a plain Vintage deck is not locked");

    card_known = t_cf_known; card_info = t_cf_info_of;
    *(uint8_t **)RVA(0x140bfd220) = fake_data;
    cf_list_realloc = t_cf_list_realloc; cf_text = t_cf_text; cf_table_count = NULL; cf_table_row = NULL;
    g_cf_scanned = 0;
    memset(decks, 0, sizeof decks);
    g_df_test_decks = decks;

    /* clans of a deck's cards */
    memset(rec, 0, sizeof rec);
    *(uint32_t *)rec = 101; *(uint32_t *)(rec + 4) = 102 | 0x80000000u; *(uint32_t *)(rec + 0xF0) = 103;
    CHECK(cf_cards_clan(rec) == 2, "one clan: a deck of Royal Paladins (per-copy flag ignored)");
    *(uint32_t *)(rec + 0x15C) = 201;
    CHECK(cf_cards_clan(rec) == 0, "one clan: a Kagero in the extra area makes it mixed");
    *(uint32_t *)(rec + 0x15C) = 401;
    CHECK(cf_cards_clan(rec) == 0, "one clan: a card without a clan is not one clan");
    memset(rec, 0, sizeof rec);
    CHECK(cf_cards_clan(rec) == 0, "one clan: an empty deck has no clan");

    /* which clans a card may be in */
    CHECK(cf_card_mask(101) == 1u << 2 && cf_card_mask(201) == 1u << 8 && cf_card_mask(401) == 0 &&
          cf_card_mask(999) == 0, "one clan: a card's own clan");
    CHECK(cf_card_mask(501) == (1u << 5 | 1u << 2), "one clan: Blaster Dark may be in Royal Paladin decks");
    CHECK(cf_card_mask(502) == (1u << 5 | 1u << 6), "one clan: Blaster Dark Spirit also belongs to Gold Paladin");
    CHECK(cf_card_mask(601) == (1u << 12 | 1u << 15) && cf_card_mask(602) == 1u << 15,
          "one clan: a Reverse unit may be in Link Joker decks");
    CHECK(cf_card_mask(701) == 0xFFFFFFFCu, "one clan: a Cray Elemental (clan 1) may be in every clan (CR 2.2.4)");
    *(uint32_t *)rec = 101; *(uint32_t *)(rec + 4) = 701;
    CHECK(cf_cards_clan(rec) == 2, "one clan: Royal Paladins with a Cray Elemental are one clan");
    memset(rec, 0, sizeof rec);
    CHECK(cf_card_mask(603) == 1u << 4, "one clan: \"Reverse\" in a name or an unknown clan name changes nothing");
    CHECK(cf_is_reverse(L"X \"\x042F" L"everse\"") && !cf_is_reverse(L"Mega\x042FoManiA") && !cf_is_reverse(NULL),
          "one clan: Reverse names");
    *(uint32_t *)rec = 101; *(uint32_t *)(rec + 4) = 501; *(uint32_t *)(rec + 8) = 501 | 0x80000000u;
    CHECK(cf_cards_clan(rec) == 2, "one clan: Royal Paladins with Blaster Dark");
    *(uint32_t *)(rec + 0xF0) = 502;
    CHECK(cf_cards_clan(rec) == 0, "one clan: Blaster Dark Spirit is not a Royal Paladin card");
    memset(rec, 0, sizeof rec);
    *(uint32_t *)rec = 501; *(uint32_t *)(rec + 4) = 502;
    CHECK(cf_cards_clan(rec) == 5, "one clan: Shadow Paladins with Blaster Dark (Spirit)");
    *(uint32_t *)(rec + 8) = 201;
    CHECK(cf_cards_clan(rec) == 0, "one clan: Blaster Dark does not let in a Kagero");
    memset(rec, 0, sizeof rec);
    *(uint32_t *)rec = 602; *(uint32_t *)(rec + 0x15C) = 601;
    CHECK(cf_cards_clan(rec) == 15, "one clan: Link Joker with a Reverse unit");
    *(uint32_t *)(rec + 4) = 603;
    CHECK(cf_cards_clan(rec) == 0, "one clan: Reverse Aura Phoenix is not a Reverse unit");
    memset(rec, 0, sizeof rec);
    *(uint32_t *)rec = 601; *(uint32_t *)(rec + 4) = 201;
    CHECK(cf_cards_clan(rec) == 0, "one clan: a Reverse unit does not mix other clans");
    memset(rec, 0, sizeof rec);

    /* the owned-card list keeps only the clan */
    memset(owned, 0, sizeof owned);
    memset(arr, 0, sizeof arr);
    *(uint8_t **)(owned + 0x20) = arr;
    *(uint32_t *)(arr + 0) = 101; *(uint32_t *)(arr + 8) = 201; *(uint32_t *)(arr + 16) = 102;
    *(uint32_t *)(arr + 20) = 3; *(uint32_t *)(arr + 24) = 999; *(uint32_t *)(arr + 32) = 103;
    *(int32_t *)(owned + 0x14) = 5;
    cf_keep_clan(owned, 2);
    CHECK(*(int32_t *)(owned + 0x14) == 3 && *(uint32_t *)arr == 101 && *(uint32_t *)(arr + 8) == 102 &&
          *(uint32_t *)(arr + 12) == 3 && *(uint32_t *)(arr + 16) == 103, "one clan: card list keeps 3 Royal Paladins, in order");
    memset(arr, 0, sizeof arr);
    *(uint32_t *)(arr + 0) = 501; *(uint32_t *)(arr + 8) = 502; *(uint32_t *)(arr + 16) = 601;
    *(uint32_t *)(arr + 24) = 602; *(uint32_t *)(arr + 32) = 101; *(uint32_t *)(arr + 40) = 603;
    *(int32_t *)(owned + 0x14) = 6;
    cf_keep_clan(owned, 2);
    CHECK(*(int32_t *)(owned + 0x14) == 2 && *(uint32_t *)arr == 501 && *(uint32_t *)(arr + 8) == 101,
          "one clan: a Royal Paladin card list has Blaster Dark");
    *(uint32_t *)(arr + 0) = 501; *(uint32_t *)(arr + 8) = 502; *(uint32_t *)(arr + 16) = 601;
    *(uint32_t *)(arr + 24) = 602; *(uint32_t *)(arr + 32) = 101; *(uint32_t *)(arr + 40) = 603;
    *(int32_t *)(owned + 0x14) = 6;
    cf_keep_clan(owned, 15);
    CHECK(*(int32_t *)(owned + 0x14) == 2 && *(uint32_t *)arr == 601 && *(uint32_t *)(arr + 8) == 602,
          "one clan: a Link Joker card list has the Reverse unit");
    *(uint32_t *)(arr + 0) = 501; *(uint32_t *)(arr + 8) = 502; *(uint32_t *)(arr + 16) = 601;
    *(uint32_t *)(arr + 24) = 602; *(uint32_t *)(arr + 32) = 101; *(uint32_t *)(arr + 40) = 603;
    *(int32_t *)(owned + 0x14) = 6;
    cf_keep_clan(owned, 6);
    CHECK(*(int32_t *)(owned + 0x14) == 1 && *(uint32_t *)arr == 502, "one clan: a Gold Paladin card list has the Spirit");

    /* create popup: One Clan after Vintage Create New */
    memset(dm, 0, 0x15400);
    memset(&rg, 0, sizeof rg);
    t_cf_popup(frame, items, 0);
    rg.rdi = (uint64_t)dm; rg.rsp = (uint64_t)frame; rg.rax = 2;
    cf_create_items_cb(&rg);
    {
        uint8_t *list = frame + 0x20;
        ok = g_cf_scanned && g_cf_has[2] && g_cf_has[8] && !g_cf_has[3] && *(int32_t *)(list + 0xC) == 5 &&
             cf_item_text(list, 0) == t_cf_text(0x8A, 5, 0) && cf_item_text(list, 1) == t_cf_text(0x8A, 5, 1) &&
             cf_item_text(list, 2) == g_cf_create_text && cf_item_text(list, 3) == t_cf_text(0x8A, 5, 2) &&
             cf_item_text(list, 4) == t_cf_text(0x8A, 5, 3);
    }
    CHECK(ok && g_cf_pop == CF_POP_CREATE && g_cf_ins == 2 && g_cf_vin == 1 && rg.rax == 3,
          "one clan: the popup lists Std / Vin / One Clan / Recipe / Cancel (cursor follows)");
    rg.rax = 8; rg.resume = 0;
    cf_create_result_cb(&rg);
    CHECK(rg.rax == 7 && rg.resume == 0 && g_cf_pop == CF_POP_GAME, "one clan: Load a Recipe is shifted back for the game");
    g_cf_pop = CF_POP_CREATE; rg.rax = 7;
    cf_create_result_cb(&rg);
    CHECK(rg.resume == (uint64_t)RVA(CF_POPUP_END) && *(int32_t *)(dm + CF_DM_NEXT) == 9 && dm[CF_DM_CHANGE] == 1 &&
          g_cf_next == CF_POP_NATION && g_cf_next_dm == dm, "one clan: One Clan -> the popup again, nation step");
    /* nation step */
    t_cf_popup(frame, items, 0);
    rg.resume = 0; rg.rax = 2;
    cf_create_items_cb(&rg);
    {
        uint8_t *list = frame + 0x20;
        const wchar_t *title = *(const wchar_t **)(frame + 0x70);
        ok = *(int32_t *)(list + 0xC) == 4 && wcscmp(cf_item_text(list, 0), L"United Sanctuary") == 0 &&
             wcscmp(cf_item_text(list, 1), L"Dragon Empire") == 0 && wcscmp(cf_item_text(list, 2), L"Star Gate") == 0 &&
             cf_item_text(list, 3) == t_cf_text(0x8A, 5, 3) && title && wcscmp(title, L"Select a nation to use.") == 0;
    }
    CHECK(ok && g_cf_pop == CF_POP_NATION && rg.rax == 0 && g_cf_next == CF_POP_GAME,
          "one clan: nation step lists the nations with cards + Cancel");
    rg.rax = 8;                                     /* Cancel */
    cf_create_result_cb(&rg);
    CHECK(rg.rax == 4 && rg.resume == 0, "one clan: Cancel in the nation step -> back to the list");
    g_cf_pop = CF_POP_NATION; g_cf_pop_dm = dm; rg.rax = 6;     /* Dragon Empire */
    cf_create_result_cb(&rg);
    CHECK(g_cf_nation == 1 && g_cf_next == CF_POP_CLAN && rg.resume == (uint64_t)RVA(CF_POPUP_END),
          "one clan: a nation -> clan step");
    /* clan step */
    t_cf_popup(frame, items, 0);
    rg.resume = 0;
    cf_create_items_cb(&rg);
    {
        uint8_t *list = frame + 0x20;
        ok = *(int32_t *)(list + 0xC) == 3 && wcscmp(cf_item_text(list, 0), L"Kagero") == 0 &&
             wcscmp(cf_item_text(list, 1), L"Narukami") == 0 &&
             wcscmp(*(const wchar_t **)(frame + 0x70), g_cf_clan_title) == 0;
    }
    CHECK(ok && g_cf_pop == CF_POP_CLAN, "one clan: clan step lists Kagero, Narukami + Cancel");
    rg.rax = 7;                                     /* Cancel */
    cf_create_result_cb(&rg);
    CHECK(g_cf_next == CF_POP_NATION && rg.resume == (uint64_t)RVA(CF_POPUP_END), "one clan: Cancel in the clan step -> nations");
    g_cf_pop = CF_POP_CLAN; g_cf_pop_dm = dm; g_cf_next = CF_POP_GAME; g_cf_next_dm = NULL; rg.resume = 0; rg.rax = 5;
    cf_create_result_cb(&rg);
    CHECK(rg.rax == 6 && rg.resume == 0 && g_cf_new_clan == 8, "one clan: Kagero -> the game's Vintage Create New");
    /* a Vintage-only list */
    *(int32_t *)(dm + CF_DM_FILTER) = 2;
    t_cf_popup(frame, items, 2);
    rg.rax = 0;
    cf_create_items_cb(&rg);
    CHECK(g_cf_pop == CF_POP_CREATE && g_cf_ins == 1 && g_cf_vin == 0 && *(int32_t *)(frame + 0x20 + 0xC) == 4 &&
          cf_item_text(frame + 0x20, 1) == g_cf_create_text && g_cf_new_clan == 0,
          "one clan: Vintage-only list: One Clan is item 1 (an old pick is forgotten)");
    *(int32_t *)(dm + CF_DM_FILTER) = 1;
    t_cf_popup(frame, items, 1);
    cf_create_items_cb(&rg);
    CHECK(g_cf_pop == CF_POP_GAME && *(int32_t *)(frame + 0x20 + 0xC) == 3, "one clan: a Standard-only list is left alone");
    *(int32_t *)(dm + CF_DM_FILTER) = 0;
    t_cf_popup(frame, items, 0);
    *(const wchar_t **)(items + 16 + 8) = L"something else";
    cf_create_items_cb(&rg);
    CHECK(g_cf_pop == CF_POP_GAME && *(int32_t *)(frame + 0x20 + 0xC) == 4, "one clan: an unknown list is left alone");
    g_cf_pop = CF_POP_GAME; rg.rax = 6; rg.resume = 0;
    cf_create_result_cb(&rg);
    CHECK(rg.rax == 6 && rg.resume == 0, "one clan: the game's other popups' results pass");

    /* editor: a new deck with the clan just picked, an old marked deck, a plain one */
    memset(&rg, 0, sizeof rg);
    rg.rsi = (uint64_t)ed;
    *(int32_t *)(ed + CF_ED_REG) = 2; *(int32_t *)(ed + CF_ED_SLOT) = 5;
    g_cf_new_clan = 8; g_cf_new_at = GetTickCount64();
    cf_editor_init_cb(&rg);
    CHECK(g_cf_edit == ed && g_cf_edit_clan == 8 && g_cf_build == 8 && g_cf_new_clan == 0, "one clan: new deck -> locked editor");
    memset(rec, 0, sizeof rec);
    *(int32_t *)(rec + 0x1D4) = 2;
    cf_stamp(ed, rec);
    CHECK(cf_deck_clan(rec) == 8, "one clan: the locked editor's save gets the mark");
    {                                               /* v10.6.71: the lock in the problem codes survives the deck list */
        uint8_t r2[DF_REC];
        memcpy(r2, rec, DF_REC);
        ok = *(uint16_t *)(r2 + 0x210 + 2 * 28) == CF_CODE_TAG && *(uint16_t *)(r2 + 0x210 + 2 * 29) == (cf_mark(8) & 0xFFFF);
        *(uint32_t *)(r2 + CF_MARK) = 0;            /* rebuilt from its recipe */
        ok = ok && cf_deck_clan(r2) == 8;
        memmove(r2 + 0x210 + 2 * 27, r2 + 0x210 + 2 * 28, 4);    /* a code-6 removal compacted the codes */
        *(uint16_t *)(r2 + 0x210 + 2 * 29) = 0x1D;
        ok = ok && cf_deck_clan(r2) == 8;
        *(uint16_t *)(r2 + 0x210 + 2 * 28) ^= 0x100;              /* damaged check byte */
        ok = ok && cf_deck_clan(r2) == 0;
        CHECK(ok, "one clan: the lock is also in the problem codes (+0x1FC cleared, codes compacted, damaged = none)");
        memset(r2 + 0x210, 0, 60);
        *(uint16_t *)(r2 + 0x210 + 2 * 3) = CF_CODE_TAG; *(uint16_t *)(r2 + 0x210 + 2 * 4) = (uint16_t)(cf_mark(8) & 0xFFFF);
        *(int32_t *)(r2 + 0x1D4) = 1;
        CHECK(cf_deck_clan(r2) == 0, "one clan: a Standard deck with that code tag is still never locked");
    }
    *(int32_t *)(rec + 0x1D4) = 1; *(uint32_t *)(rec + CF_MARK) = 0;
    cf_stamp(ed, rec);
    CHECK(*(uint32_t *)(rec + CF_MARK) == 0, "one clan: never on a Standard record");
    g_cf_build = 0;
    cf_editor_rebuild_cb(&rg);
    CHECK(g_cf_build == 8, "one clan: the rebuild after the deck view keeps the lock");
    g_cf_build = 0;
    *(uint32_t *)(decks + 7 * DF_REC) = 201; *(int32_t *)(decks + 7 * DF_REC + 0x1D4) = 2;
    *(uint32_t *)(decks + 7 * DF_REC + CF_MARK) = cf_mark(8);
    *(int32_t *)(ed + CF_ED_SLOT) = 7;
    cf_editor_init_cb(&rg);
    CHECK(g_cf_edit_clan == 8 && g_cf_build == 8, "one clan: editing a marked deck -> locked");
    *(uint32_t *)(decks + 7 * DF_REC + CF_MARK) = 0;
    g_cf_new_clan = 2; g_cf_new_at = GetTickCount64();
    cf_editor_init_cb(&rg);
    CHECK(g_cf_edit == NULL && g_cf_edit_clan == 0 && g_cf_build == 0 && g_cf_new_clan == 0,
          "one clan: a used plain deck is not locked by a stale pick (and the pick is gone)");
    *(int32_t *)(ed + CF_ED_SLOT) = 6; g_cf_new_clan = 2; g_cf_new_at = GetTickCount64() - CF_NEW_MS - 1;
    cf_editor_init_cb(&rg);
    CHECK(g_cf_edit_clan == 0, "one clan: an old pick does not lock a later new deck");
    cf_stamp(ed, rec);
    cf_editor_rebuild_cb(&rg);
    CHECK(g_cf_build == 0, "one clan: an unlocked editor builds the full list");

    /* rooms: the Fight Regulation popup */
    memset(&rg, 0, sizeof rg);
    memset(frame, 0, sizeof frame);
    rg.r15 = (uint64_t)win; rg.rbp = (uint64_t)(frame + 0x80);
    *(int32_t *)(win + CF_RW_REG) = 1; win[CF_RW_FLAG] = 0;
    cf_room_reg_cb(&rg);
    {
        uint8_t *list = frame + 0x80 - 0x79;
        int n = g_ex_room_ok ? 6 : 5;               /* v10.6.77: + EXTREME */
        ok = *(int32_t *)(list + 0xC) == n && *(int32_t *)(list + 0x10) == n + 1 &&
             cf_item_text(list, 1) == t_cf_text(0xA7, 7, 1) && cf_item_text(list, 3) == g_cf_room_text &&
             cf_item_text(list, 4) == g_cf_sp_room_text && (n == 5 || cf_item_text(list, 5) == g_ex_room_text);
    }
    CHECK(ok && rg.r14 == 3 && rg.resume == (uint64_t)RVA(0x14021a4ce) && g_cf_reg_win == win,
          "one clan: the room popup lists 6 regulations (+ SNEAK PREVIEW, EXTREME), cursor on VINTAGE (ONE CLAN), the game adds Cancel");
    *(int32_t *)(win + CF_RW_REG) = 3; rg.rbx = 3;
    cf_room_tail_cb(&rg);
    CHECK(*(int32_t *)(win + CF_RW_REG) == 1 && win[CF_RW_FLAG] == 0 && g_cf_reg_win == NULL,
          "one clan: VINTAGE (ONE CLAN) is stored as VINTAGE + flag off");
    g_cf_reg_win = win; *(int32_t *)(win + CF_RW_REG) = 1; rg.rbx = 1;
    cf_room_tail_cb(&rg);
    CHECK(win[CF_RW_FLAG] == 1, "one clan: plain VINTAGE turns the flag back on");
    g_cf_reg_win = win; win[CF_RW_FLAG] = 0; rg.rbx = (uint64_t)(uint32_t)-1;
    cf_room_tail_cb(&rg);
    CHECK(win[CF_RW_FLAG] == 0 && g_cf_reg_win == NULL, "one clan: a cancelled popup changes nothing");
    rg.rbx = 3; *(int32_t *)(win + CF_RW_REG) = 3;
    cf_room_tail_cb(&rg);
    CHECK(*(int32_t *)(win + CF_RW_REG) == 3, "one clan: other popups' results are not touched");
    g_cf_reg_win = win; *(int32_t *)(win + CF_RW_REG) = 4; win[CF_RW_FLAG] = 1; rg.rbx = 4;
    cf_room_tail_cb(&rg);
    CHECK(*(int32_t *)(win + CF_RW_REG) == 0 && win[CF_RW_FLAG] == 0, "sealed: STANDARD (SNEAK PREVIEW) is stored as STANDARD + flag off");
    rg.r14 = 2; rg.r10 = 0x1234;
    cf_room_create_value(&rg);
    CHECK(rg.r10 == (uint64_t)g_cf_sp_room_text, "sealed: the create window shows STANDARD (SNEAK PREVIEW)");
    memset(frame, 0, sizeof frame); rg.resume = 0;
    cf_room_reg_cb(&rg);
    CHECK(rg.r14 == 4, "sealed: the room popup's cursor on STANDARD (SNEAK PREVIEW)");
    g_cf_reg_win = NULL;
    *(int32_t *)(win + CF_RW_REG) = 1; win[CF_RW_FLAG] = 0;
    rg.r14 = 2; rg.r10 = 0x1234;
    cf_room_create_value(&rg);
    CHECK(rg.r10 == (uint64_t)g_cf_room_text, "one clan: the create window shows VINTAGE (ONE CLAN)");
    win[CF_RW_FLAG] = 1; rg.r10 = 0x1234;
    cf_room_create_value(&rg);
    rg.r14 = 6; win[CF_RW_FLAG] = 0;
    cf_room_create_value(&rg);
    CHECK(rg.r10 == 0x1234, "one clan: plain VINTAGE and other rows keep the game's text");
    *(int32_t *)(frame + 0x80 - 0x79 + 0xC) = 7; rg.resume = 0x1234;
    cf_room_reg_cb(&rg);
    CHECK(rg.resume == 0x1234 && *(int32_t *)(frame + 0x80 - 0x79 + 0xC) == 7, "one clan: an unexpected room list is left to the game");
    {
        uint8_t ri[0x8640];
        memset(ri, 0, sizeof ri);
        memset(&rg, 0, sizeof rg);
        rg.rsi = (uint64_t)ri;
        *(int32_t *)(ri + CF_RI_REG) = 1;
        cf_info_value_cb(&rg);
        CHECK(rg.r8 == 1 && rg.rdx == 8 && rg.rcx == 0xA7 && rg.resume == (uint64_t)RVA(0x1402271ab),
              "one clan: Room Info reads ON for a One Clan room");
        ri[CF_RI_FLAG] = 1;
        cf_info_value_cb(&rg);
        CHECK(rg.r8 == 0, "one clan: Room Info reads OFF for any other room");
        ri[CF_RI_FLAG] = 0; *(int32_t *)(ri + CF_RI_REG) = 0;
        cf_info_value_cb(&rg);
        ok = rg.r8 == 0;
        memset(&rg, 0, sizeof rg); rg.rsi = (uint64_t)ri;
        cf_info_reg_cb(&rg);
        ok = ok && rg.rax == (uint64_t)g_cf_sp_room_text && rg.resume == (uint64_t)RVA(0x1402270d0);
        *(int32_t *)(ri + CF_RI_REG) = 1; memset(&rg, 0, sizeof rg); rg.rsi = (uint64_t)ri;
        cf_info_reg_cb(&rg);
        CHECK(ok && rg.resume == 0 && g_cf_info0_ok, "sealed: Room Info: a Sneak Preview room is STANDARD (SNEAK PREVIEW), One Clan OFF");
    }

    /* rooms: the deck picker */
    cf_lobby_test = t_cf_lobby;
    t_cf_lobby_value = "false";
    memset(&rg, 0, sizeof rg);
    rg.rax = (uint64_t)dm;
    cf_room_picker_cb(&rg);
    CHECK(g_cf_pick == dm, "one clan: a One Clan room's deck picker is noted");
    memset(decks + 3 * DF_REC, 0, DF_REC);
    *(uint32_t *)(decks + 3 * DF_REC) = 101; *(uint32_t *)(decks + 3 * DF_REC + 4) = 201;
    memset(decks + 4 * DF_REC, 0, DF_REC);
    *(uint32_t *)(decks + 4 * DF_REC) = 202;
    g_cf_row_list = dm + CF_DM_LIST; g_cf_row_slot = 3;
    CHECK(cf_pick_check(1) == 0, "one clan: a mixed deck cannot be used in that room");
    g_cf_row_slot = 4;
    CHECK(cf_pick_check(1) == 1 && cf_pick_check(0) == 0, "one clan: a one-clan deck can (an invalid one stays invalid)");
    g_cf_row_list = ed; g_cf_row_slot = 3;
    CHECK(cf_pick_check(1) == 1, "one clan: other deck lists are not checked");
    cf_menu_closed(dm);
    CHECK(g_cf_pick == NULL, "one clan: forgotten when the picker closes");
    t_cf_lobby_value = "true";
    cf_room_picker_cb(&rg);
    CHECK(g_cf_pick == NULL, "one clan: other rooms' pickers are not noted");
    t_cf_lobby_value = "false"; t_cf_lobby_reg = "0";
    cf_room_picker_cb(&rg);
    CHECK(g_cf_pick == NULL && !cf_room_one_clan(), "one clan: a Standard room with the flag off (Sneak Preview) is not One Clan");
    t_cf_lobby_reg = "1";

    /* put everything back */
    g_cf_row_list = NULL; g_cf_row_slot = 0; g_cf_pick = NULL; g_cf_reg_win = NULL; cf_lobby_test = NULL;
    g_cf_pop = CF_POP_GAME; g_cf_pop_dm = NULL; g_cf_next = CF_POP_GAME; g_cf_next_dm = NULL;
    g_cf_edit = NULL; g_cf_edit_clan = 0; g_cf_build = 0; g_cf_new_clan = 0; g_cf_scanned = 0;
    card_known = k0; card_info = i0;
    *(uint8_t **)RVA(0x140bfd220) = data0;
    cf_list_realloc = lr0; cf_text = tx0; cf_table_count = tc0; cf_table_row = trw0;
    g_df_test_decks = decks0;
    for (i = 0; i < t_cf_nmem; i++) free(t_cf_mem[i]);
    t_cf_nmem = 0;
    free(dm); free(ed); free(win);
}
