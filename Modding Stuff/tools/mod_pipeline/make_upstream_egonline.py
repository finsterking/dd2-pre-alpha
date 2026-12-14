"""Upstream PR: Energy Generator + token art picks in ONLINE fights (egalt.c + ftmusic.c + replay.c), 2026-12-14.
Proposal: notes/tools_ports/egalt_online_picks_20261214.md (user: "build the PR", token picks = full rule).
Round 2 after the cold review: one check over the same data on both games (token-name fingerprint), raw token ids
(2 picks), no mark while this game's swap / prprint is off, seat by stamp + mark, marks cleared anywhere, all deck tags.
python -E -X utf8 make_upstream_egonline.py WORKTREE v10.6.380
Edits his engine sources in place (anchors = his DZ-BT14.0.1 main, engine 10.6.377); other lines stay byte for byte."""
import re
import sys
from pathlib import Path

UP, V = Path(sys.argv[1]), sys.argv[2]
LF = "\n"


def edit(path, pairs):
    t = path.read_bytes().decode("utf-8")
    nl = "\r\n" if t.count("\r\n") * 2 > t.count(LF) else LF   # the file's own ending; other lines stay byte for byte
    for old, new in pairs:
        old, new = old.replace(LF, nl), new.replace(LF, nl)
        assert t.count(old) == 1, f"{path.name}: anchor found {t.count(old)}x: {old[:70]!r}"
        t = t.replace(old, new, 1)
    path.write_bytes(t.encode("utf-8"))


NET = f"""/* ---- {V}: the picks in ONLINE fights (2026-12-14: "the picked Energy Generator never shows in Ranked") ---------------
 * Online fights (and their replays) made every crest / token with its base id: the picks live in this game's file, and
 * the other game makes our crest from our deck record. Now the picks ride the way ftmusic.c (v10.6.321) sends the Final
 * Turn song: the deck record's 30 problem codes (+0x210, u16, 0x1D = none; the game reads up to the first 0x1D) pass
 * unchanged through player_record_to_flat, the kind-2 message and player_record_from_flat, into each fighter, every
 * replay header and every watcher. ft_flat_cb (the end of to_flat, my own record only) calls eg_flat_mark:
 *   codes[11]     0xE6A1, then up to 2 token picks {{base hi, base lo, pick hi, pick lo}} (each 0x100 | a byte of the id);
 *                 0x1D when the deck has no token pick;
 *   codes[21]     0xE6A0, then the Energy Generator {{0x100 | id >> 8, 0x100 | (id & 0xFF) | foil << 9}} (511 = no pick:
 *                 the mark also says "this game can");
 *   codes[24..25] a check: FNV-1a of this flat's seed (+0xC), this game's Energy Generator list (511 + its printings
 *                 with a prprint.c row to 511) and a fingerprint of every card named like a token card (id, master type,
 *                 name = every token's printing list); halves >= 0x100 and never a deck tag (g_eg_net_tags).
 * The other values are 0x100..0x3FF, so no reader takes any of them for a problem code or a song / One Clan / Sneak
 * Preview / Extreme / V mark. A song is local sound; a crest / token is a CARD, and both games must make the same id.
 * Both games test both marks over the same data, so they accept or refuse them together: a game makes the picks only
 * when BOTH fight flats (g+0x2D54) carry a mark whose check it gets from its OWN lists and that flat's seed, i.e. both
 * games hold the same lists. Else both make the base id: an older engine sends no mark, another package has other
 * lists, a mark copied with a deck carries another fight's seed. A token pick also needs the same ability rows as its
 * base in this fight's table (eg_rows_same, as offline; rows are fight data, so no check can cover them). No mark is
 * sent while this game's own swap (the tokmake hook) or prprint.c is off. The writer keeps the first mark per deck and
 * seed, so the copy sent and my own fight flats are the same bytes. Replays and watchers rebuild the fight from the
 * recorded flats (Net records keep their codes); replay.c's art search also tries the ids a recorded mark names. The
 * game's only code removal (0x1402D0530, from the deck list's row refresh) compacts SAVED decks in menus, never a
 * record between the kind-2 send and the fight's flats, so a mark sits at the same slots in both games; a saved deck's
 * moved mark (e.g. a copied deck) is cleared before the new one is written. A token pick counts only for a token card. */
#define EG_NET_TOK      11                  /* codes[11]: the token block's tag */
#define EG_NET_EG       21                  /* codes[21]: the Energy Generator block's tag */
#define EG_NET_NTOK     2                   /* token picks a mark carries */
#define EG_NET_TAG_TOK  0xE6A1
#define EG_NET_TAG_EG   0xE6A0
#define EG_NET_CODES    0x220               /* flat: +0x10 deck record, +0x210 its problem codes */
#define EG_NET_SLOTS    (EG_NET_EG + 5 - EG_NET_TOK)
typedef int (*EgNetEgFn)(uint32_t id);
typedef struct EgNetMark {{ uint32_t eg; int nt; uint32_t tb[EG_NET_NTOK], tp[EG_NET_NTOK]; }} EgNetMark;
/* the deck marks kept in the codes: song (ftmusic.c), One Clan (clanfmt.c), Sneak Preview, Extreme pair (exfmt.c), V (vfmt.c), ours */
static const uint16_t g_eg_net_tags[] = {{0xF7A0, 0xC1A0, 0x5EA1, 0xE77E, 0xE701, 0x75E5, EG_NET_TAG_EG, EG_NET_TAG_TOK}};
static int eg_net_is_eg(uint32_t id)        /* works as 511: prprint.c (installed) maps it to DZ-SD01/005's abilities */
{{
    const PrintingMap *m = pp_find(id);
    return id == EG_EG_ID || (pp_orig && m && m->src_id == EG_EG_ID);
}}
static EgNetEgFn eg_net_eg_fn = eg_net_is_eg;   /* the self test swaps it */
static int eg_net_is_tok(uint32_t id)       /* a token card (eg_token_names' types): only those are in the fingerprint */
{{
    int ty = eg_type_fn(id);
    return ty == 3 || ty == 23 || ty == 28 || ty == 31;
}}
static struct {{ char key[28]; uint32_t seed; uint16_t v[EG_NET_SLOTS]; int used; }} g_eg_net_last;
static int g_eg_net_logs;

/* this game's Energy Generator list: 511, then its printings that work as 511 */
static int eg_net_eg_list(uint32_t *out)
{{
    uint32_t pr[EG_PMAX];
    int n = eg_printings(EG_EG_ID, pr, EG_PMAX), i, k = 0;
    for (i = 0; i < n; i++)
        if (i == 0 || eg_net_eg_fn(pr[i])) out[k++] = pr[i];
    return k;
}}

static uint32_t eg_net_fnv(uint32_t h, uint32_t v)
{{
    int i;
    for (i = 0; i < 4; i++) {{ h ^= (v >> (8 * i)) & 0xFFu; h *= 16777619u; }}
    return h;
}}

/* every card named like a token card (types 3 / 23 / 28 / 31, as eg_token_names): id, master type, name. Equal on both
   games = the same printing list for every token. Once per session (card data is fixed; a test's stubs start anew) */
static uint32_t eg_net_tok_fp(void)
{{
    static const wchar_t *tn[EG_TOKC];
    static uint32_t fp;
    static EgNameFn fn;
    static EgTypeFn tf;
    uint32_t id, h = 2166136261u;
    int n = 0, k;
    if (fn && fn == eg_name_fn && tf == eg_type_fn) return fp;
    for (id = 1; id < 0x8000 && n < EG_TOKC; id++) {{
        int ty = eg_type_fn(id);
        const wchar_t *m;
        if ((ty != 3 && ty != 23 && ty != 28 && ty != 31) || (m = eg_name_fn(id)) == NULL || !*m) continue;
        for (k = 0; k < n && wcscmp(tn[k], m) != 0; k++) ;
        if (k == n) tn[n++] = m;
    }}
    for (id = 1; n && id < 0x8000; id++) {{
        const wchar_t *m = eg_name_fn(id);
        if (!m || !*m) continue;
        for (k = 0; k < n && (tn[k][0] != m[0] || wcscmp(tn[k], m) != 0); k++) ;
        if (k == n) continue;
        h = eg_net_fnv(eg_net_fnv(h, id), (uint32_t)eg_type_fn(id));
        for (; *m; m++) h = eg_net_fnv(h, (uint32_t)*m);
    }}
    if (n) {{ fp = h; fn = eg_name_fn; tf = eg_type_fn; }}   /* no token card yet (no card data): asked again */
    return h;
}}

/* a mark's check: the flat's seed, MY Energy Generator list, MY token fingerprint */
static uint32_t eg_net_check(uint32_t seed)
{{
    uint32_t l[EG_PMAX], h = eg_net_fnv(2166136261u, seed);
    int n = eg_net_eg_list(l), i;
    h = eg_net_fnv(h, (uint32_t)n);
    for (i = 0; i < n; i++) h = eg_net_fnv(h, l[i]);
    return eg_net_fnv(h, eg_net_tok_fp());
}}

static uint16_t eg_net_half(uint32_t v)     /* >= 0x100 and never a deck tag (one flip is enough: no flipped tag is a tag) */
{{
    size_t i;
    v &= 0xFFFFu;
    if (v < 0x100) v |= 0x100;
    for (i = 0; i < sizeof g_eg_net_tags / sizeof g_eg_net_tags[0]; i++)
        if (v == g_eg_net_tags[i]) {{ v ^= 0x0101; break; }}
    return (uint16_t)v;
}}

static int eg_net_id15(uint16_t hi, uint16_t lo, uint32_t *id)   /* {{0x100 | id >> 8, 0x100 | (id & 0xFF)}}, id 1..0x7FFF */
{{
    if (hi < 0x100 || hi > 0x17F || lo < 0x100 || lo > 0x1FF) return 0;
    *id = (uint32_t)(hi & 0xFF) << 8 | (lo & 0xFF);
    return *id != 0;
}}

/* a flat's mark, unchecked: 1 = the tags and ranges hold */
static int eg_net_parse(const uint8_t *flat, EgNetMark *m)
{{
    const uint16_t *c = (const uint16_t *)(flat + EG_NET_CODES);
    int k;
    memset(m, 0, sizeof *m);
    if (c[EG_NET_EG] != EG_NET_TAG_EG || c[EG_NET_EG + 2] > 0x3FF ||
        !eg_net_id15(c[EG_NET_EG + 1], (uint16_t)(c[EG_NET_EG + 2] & ~0x200), &m->eg)) return 0;
    if (c[EG_NET_EG + 2] & 0x200) m->eg |= EG_FOIL;
    if (c[EG_NET_TOK] == EG_NET_TAG_TOK)
        for (k = 0; k < EG_NET_NTOK && c[EG_NET_TOK + 1 + 4 * k] != 0x1D; k++) {{
            const uint16_t *t = c + EG_NET_TOK + 1 + 4 * k;
            if (!eg_net_id15(t[0], t[1], &m->tb[k]) || !eg_net_id15(t[2], t[3], &m->tp[k])) return 0;
            m->nt++;
        }}
    return 1;
}}

/* the printing a recorded flat's mark names for card `base` (no check: replay.c's art search), 0 = none */
static uint32_t eg_net_raw(const uint8_t *flat, uint32_t base)
{{
    EgNetMark m;
    int k;
    if (!flat || !eg_net_parse(flat, &m)) return 0;
    if (base == EG_EG_ID) return m.eg & 0x7FFFFFFFu;
    for (k = 0; k < m.nt; k++)
        if (m.tb[k] == base) return m.tp[k];
    return 0;
}}

/* a flat's mark this game accepts: tags and ranges hold and its check is the one MY lists give with its seed */
static int eg_net_read(const uint8_t *flat, EgNetMark *m)
{{
    const uint16_t *c = (const uint16_t *)(flat + EG_NET_CODES);
    uint32_t ck;
    if (!eg_net_parse(flat, m)) return 0;
    ck = eg_net_check(*(const uint32_t *)(flat + 0xC));
    return c[EG_NET_EG + 3] == eg_net_half(ck) && c[EG_NET_EG + 4] == eg_net_half(ck >> 16);
}}

/* our marks, wherever they are (the game compacts the codes when it drops one, e.g. a copied deck) */
static void eg_net_clear(uint16_t *c)
{{
    int k, j, len;
    for (k = 1; k < 26; k++) {{
        len = 0;
        if (c[k + 1] >= 0x100 && c[k + 1] <= 0x17F) {{   /* our tags are always followed by an id's high half */
            if (c[k] == EG_NET_TAG_TOK && k + 1 + 4 * EG_NET_NTOK <= 30) len = 1 + 4 * EG_NET_NTOK;
            else if (c[k] == EG_NET_TAG_EG) len = 5;
        }}
        for (j = 0; j < len; j++) c[k + j] = 0x1D;
    }}
}}

/* ftmusic.c ft_flat_cb (end of player_record_to_flat, my own record): the flat carries my picks, even none */
static void eg_flat_mark(uint8_t *flat)
{{
    uint16_t *c = (uint16_t *)(flat + EG_NET_CODES);
    uint32_t seed = *(const uint32_t *)(flat + 0xC), pr[EG_PMAX], eg, ck;
    char key[28];
    const EgPick *p;
    int k, n, i, end = 0, nt = 0;
    if (!g_eg_fight_on) return;                 /* this game would not make the picks: it says nothing */
    eg_net_clear(c);
    for (k = 0; k < EG_NET_TOK && !end; k++) end = c[k] == 0x1D;
    for (k = EG_NET_TOK; k < EG_NET_EG + 5 && end; k++) end = c[k] == 0x1D;
    if (!end) {{
        if (g_eg_net_logs++ < 4) elog("egalt: online picks NOT sent: no free slot in the deck's problem codes");
        return;
    }}
    eg_deck_key(flat + 0x10, key);
    if (g_eg_net_last.used && g_eg_net_last.seed == seed && strcmp(g_eg_net_last.key, key) == 0) {{
        memcpy(c + EG_NET_TOK, g_eg_net_last.v, sizeof g_eg_net_last.v);   /* this fight's mark, as sent */
        return;
    }}
    p = eg_pick(key, 0);
    eg = eg_want(p, 0);
    n = eg_net_eg_list(pr);
    for (i = 0; i < n && pr[i] != (eg & 0x7FFFFFFFu); i++) ;
    if (i == n) eg = EG_EG_ID;                   /* a printing that does not work as 511 is never sent */
    c[EG_NET_EG] = EG_NET_TAG_EG;
    c[EG_NET_EG + 1] = (uint16_t)(0x100 | (eg & 0x7FFFu) >> 8);
    c[EG_NET_EG + 2] = (uint16_t)(0x100 | (eg & 0xFFu) | (eg & EG_FOIL ? 0x200 : 0));
    for (k = 0; p && k < p->nt && nt < EG_NET_NTOK; k++) {{
        uint16_t *t = c + EG_NET_TOK + 1 + 4 * nt;
        uint32_t b = p->tb[k], q = p->tp[k];
        if (!b || b > 0x7FFF || !q || q > 0x7FFF || q == b || !eg_net_is_tok(b)) continue;
        n = eg_printings(b, pr, EG_PMAX);
        for (i = 1; i < n && pr[i] != q; i++) ;
        if (i >= n) continue;
        c[EG_NET_TOK] = EG_NET_TAG_TOK;
        t[0] = (uint16_t)(0x100 | b >> 8); t[1] = (uint16_t)(0x100 | (b & 0xFFu));
        t[2] = (uint16_t)(0x100 | q >> 8); t[3] = (uint16_t)(0x100 | (q & 0xFFu));
        nt++;
    }}
    ck = eg_net_check(seed);
    c[EG_NET_EG + 3] = eg_net_half(ck);
    c[EG_NET_EG + 4] = eg_net_half(ck >> 16);
    snprintf(g_eg_net_last.key, sizeof g_eg_net_last.key, "%s", key);
    g_eg_net_last.seed = seed;
    memcpy(g_eg_net_last.v, c + EG_NET_TOK, sizeof g_eg_net_last.v);
    g_eg_net_last.used = 1;
    if (g_eg_net_logs++ < 8)
        elog("egalt: my deck goes into the fight with Energy Generator %u%s and %d token pick(s) (online mark)",
             eg & 0x7FFFFFFFu, eg & EG_FOIL ? " foil" : "", nt);
}}

/* the id both games make for crest / token `id` of `deck` (fight_setup's flat + 0x10) when BOTH fight flats carry a mark
   this game accepts; 0 = no such fight (today's rule) */
static uint32_t eg_net_id(const uint8_t *deck, uint32_t id)
{{
    uint8_t *g = game();
    const uint8_t *f;
    EgNetMark m[2];
    uint32_t base = id & 0x7FFFFFFFu, pr[EG_PMAX];
    int s, k, n, i;
    if (!g || !deck) return 0;
    f = g + 0x2D54;
    for (s = 0; s < 2; s++) {{                   /* the deck's seat: same stamp and same mark as that fight flat */
        const uint8_t *d = f + s * 0x338 + 0x10;
        if (memcmp(deck + 0x1F0, d + 0x1F0, 12) == 0 &&
            memcmp(deck + 0x210 + 2 * EG_NET_TOK, d + 0x210 + 2 * EG_NET_TOK, 2 * EG_NET_SLOTS) == 0) break;
    }}
    if (s == 2 || !eg_net_read(f, &m[0]) || !eg_net_read(f + 0x338, &m[1])) return 0;
    if (base == EG_EG_ID) {{
        n = eg_net_eg_list(pr);
        for (k = 0; k < n && pr[k] != (m[s].eg & 0x7FFFFFFFu); k++) ;
        return k < n ? m[s].eg : id;
    }}
    for (k = 0; k < m[s].nt && m[s].tb[k] != base; k++) ;
    if (k == m[s].nt || !eg_net_is_tok(base)) return id;
    n = eg_printings(base, pr, EG_PMAX);
    for (i = 1; i < n && pr[i] != m[s].tp[k]; i++) ;
    if (i >= n || !eg_rows_same_c(base, m[s].tp[k])) return id;
    return m[s].tp[k];
}}

"""

FIGHT_OLD = """    uint32_t art = eg_deck_art(deck, id), base = id & 0x7FFFFFFFu;
    int same;
    if (!art || eg_online_fn()) return id;
"""
FIGHT_NEW = f"""    uint32_t art = eg_deck_art(deck, id), base = id & 0x7FFFFFFFu, net = eg_net_id(deck, id);
    int same;
    if (net) {{                                  /* {V}: both fight flats carry a mark (online, its replays, local) */
        if (net != id && g_eg_swap_logs++ < 6)
            elog("egalt: fight %d: card %u of deck %p made as printing %u%s (online mark)", fw_fight_no, base,
                 (const void *)deck, net & 0x7FFFFFFFu, net & EG_FOIL ? " (foil)" : "");
        return net;
    }}
    if (!art || eg_online_fn()) return id;
"""

STUBS = f"""/* {V} online marks: game A / game B data (A: 13787 + 13790 work as 511; B: only 13790, or no Plant 10622) */
static const wchar_t *t_eg_name_net(uint32_t id)
{{
    if (id == 511 || id == 13787 || id == 13790) return L"EG";
    if (id == 2890 || id == 10622) return L"Plant";
    if (id == 2889 || id == 2888) return L"Tok";
    return NULL;
}}
static const wchar_t *t_eg_name_net_b(uint32_t id) {{ return id == 10622 ? NULL : t_eg_name_net(id); }}
static int t_eg_type_net(uint32_t id)
{{
    return id == 2890 || id == 10622 || id == 2889 || id == 2888 ? 3 : id == 511 || id == 13787 || id == 13790 ? 29 : -1;
}}
static int t_eg_net_eg_a(uint32_t id) {{ return id == 13787 || id == 13790; }}
static int t_eg_net_eg_b(uint32_t id) {{ return id == 13790; }}
static void t_eg_net_flat(uint8_t *f, uint8_t stamp, uint32_t seed)
{{
    int k;
    memset(f, 0, 0x338);
    f[0x10 + 0x1F0] = stamp; f[0x10 + 0x1F0 + 11] = 0xEA;
    *(uint32_t *)(f + 0xC) = seed;
    for (k = 0; k < 30; k++) ((uint16_t *)(f + EG_NET_CODES))[k] = 0x1D;
}}

"""

TESTS = f"""    {{   /* {V}: online marks (ftmusic.c's problem codes): both games make the same printing, or both the base */
        static uint8_t fa[0x338], fb[0x338], da[0x338], db[0x338], fz[0x338], gf[0x2D54 + 2 * 0x338];
        static char buf[512];
        char ka[28], kb[28];
        uint16_t *ca = (uint16_t *)(fa + EG_NET_CODES), *cz = (uint16_t *)(fz + EG_NET_CODES);
        uint32_t v, a0, a1, a2, b0, b1;
        size_t t;
        int okv = 1, fight0 = fw_fight_no, on0 = g_eg_fight_on;
        uint8_t *g0 = g_test_game;
        EgNameFn n0 = eg_name_fn; EgTypeFn y0 = eg_type_fn; EgNetEgFn e0 = eg_net_eg_fn; EgOnlineFn o0 = eg_online_fn;
        SlResFn r0 = sl_tok_res; SlCtlCountFn cc0 = sl_tok_ctlcount; SlCtlRowFn cr0 = sl_tok_ctlrow;
        for (v = 0; v < 0x10000; v++) {{
            uint16_t h = eg_net_half(v);
            okv &= h >= 0x100;
            for (t = 0; t < sizeof g_eg_net_tags / sizeof g_eg_net_tags[0]; t++) okv &= h != g_eg_net_tags[t];
        }}
        CHECK(okv, "egalt net: check halves are >= 0x100 and never a deck tag (song, One Clan, Sneak Preview, Extreme, V, ours)");
        eg_name_fn = t_eg_name_net; eg_type_fn = t_eg_type_net; eg_net_eg_fn = t_eg_net_eg_a; g_eg_npc = 0; g_eg_net_last.used = 0;
        g_eg_fight_on = 1;
        t_eg_net_flat(fa, 0x41, 0x1111); t_eg_net_flat(fb, 0x42, 0x2222);
        eg_deck_key(fa + 0x10, ka); eg_deck_key(fb + 0x10, kb);
        snprintf(buf, sizeof buf, "%s eg=%u t=13787:13790 t=2890:10622 t=2889:2888\\n%s eg=13787\\n", ka, 13790u | EG_FOIL, kb);
        g_eg_nosave = 1; g_eg_loaded = 1; g_eg_npicks = 0;
        eg_picks_parse(buf);
        eg_flat_mark(fa);
        CHECK(ca[EG_NET_EG] == EG_NET_TAG_EG && (ca[EG_NET_EG + 2] & 0x200) && ca[EG_NET_TOK] == EG_NET_TAG_TOK &&
              ca[12] == 0x10B && ca[13] == 0x14A && ca[14] == 0x129 && ca[15] == 0x17E && ca[20] == 0x1D && ca[0] == 0x1D && ca[26] == 0x1D,
              "egalt net: my flat gets EG 13790 foil + the Plant pick (raw ids) in codes 11..25, the rest untouched");
        CHECK(eg_net_raw(fa, 511) == 13790 && eg_net_raw(fa, 2890) == 10622 && eg_net_raw(fa, 2889) == 2888 && eg_net_raw(fa, 1234) == 0,
              "egalt net: replay.c's art search reads the ids a mark names");
        CHECK(eg_net_raw(fa, 13787) == 0, "egalt net: a pick for a card that is no token card is not sent");
        snprintf(buf, sizeof buf, "%s eg=13787\\n%s eg=13787\\n", ka, kb);
        g_eg_npicks = 0; eg_picks_parse(buf);
        eg_flat_mark(fa);
        CHECK(eg_net_raw(fa, 511) == 13790 && eg_net_raw(fa, 2890) == 10622, "egalt net: the same deck + seed again -> the mark as sent");
        snprintf(buf, sizeof buf, "%s eg=%u t=2890:10622 t=2889:2888\\n%s eg=13787\\n", ka, 13790u | EG_FOIL, kb);
        g_eg_npicks = 0; eg_picks_parse(buf);
        g_eg_fight_on = 0; t_eg_net_flat(fz, 0x43, 0x4444); eg_flat_mark(fz); g_eg_fight_on = 1;
        CHECK(cz[EG_NET_EG] == 0x1D, "egalt net: this game's own swap is off -> no mark sent");
        eg_flat_mark(fb);
        /* both games, same data: fight flats = {{A, B}}; the decks come in as fight_setup's own copies */
        memset(gf, 0, sizeof gf);
        memcpy(gf + 0x2D54, fa, 0x338); memcpy(gf + 0x2D54 + 0x338, fb, 0x338);
        memcpy(da, fa, 0x338); memcpy(db, fb, 0x338);
        memset(t_eg_ab, 0, sizeof t_eg_ab);
        t_eg_ab[0][0] = 2890; t_eg_ab[0][4] = 77;
        t_eg_ab[1][0] = 10622; t_eg_ab[1][4] = 77;
        t_eg_ab[2][0] = 2889; t_eg_ab[2][4] = 55;
        sl_tok_res = t_eg_resfn; sl_tok_ctlcount = t_eg_ctlcount; sl_tok_ctlrow = t_eg_ctlrow;
        g_test_game = gf; fw_fight_no = 3001; g_eg_swap_fight = -1;
        a0 = eg_net_id(da + 0x10, 511); a1 = eg_net_id(da + 0x10, 2890); a2 = eg_net_id(da + 0x10, 2889); b0 = eg_net_id(db + 0x10, 511);
        CHECK(a0 == (13790u | EG_FOIL) && a1 == 10622 && a2 == 2889 && b0 == 13787 && eg_net_id(db + 0x10, 2890) == 2890,
              "egalt net: same data -> A's EG 13790 foil + Plant 10622 (Tok: other rows = base), B's EG 13787");
        eg_online_fn = t_eg_online;
        CHECK(eg_fight_id(da + 0x10, 511) == (13790u | EG_FOIL) && eg_fight_id(db + 0x10, 511) == 13787,
              "egalt net: online, the marks win over the base ids");
        CHECK(eg_net_id(fz + 0x10, 511) == 0 && eg_net_id(NULL, 511) == 0, "egalt net: a deck that is no fight flat -> no mark rule");
        /* game B's Energy Generator list differs (13787 does not work as 511 there): B sends 511; neither game accepts */
        eg_net_eg_fn = t_eg_net_eg_b; g_eg_net_last.used = 0;
        t_eg_net_flat(fb, 0x42, 0x2222); eg_flat_mark(fb);
        memcpy(gf + 0x2D54 + 0x338, fb, 0x338); memcpy(db, fb, 0x338);
        b0 = eg_net_id(da + 0x10, 511); b1 = eg_net_id(db + 0x10, 511);
        eg_net_eg_fn = t_eg_net_eg_a;
        a0 = eg_net_id(da + 0x10, 511); a1 = eg_net_id(db + 0x10, 511);
        CHECK(eg_net_raw(fb, 511) == 511 && !a0 && !a1 && !b0 && !b1 && eg_fight_id(da + 0x10, 511) == 511,
              "egalt net: other Energy Generator lists -> no mark rule in either game (both base online)");
        /* game B lacks Plant 10622 and has no token pick itself: its check differs, so A refuses B and B refuses A */
        eg_name_fn = t_eg_name_net_b; g_eg_npc = 0; g_eg_net_last.used = 0;
        t_eg_net_flat(fb, 0x42, 0x2222); eg_flat_mark(fb);
        memcpy(gf + 0x2D54 + 0x338, fb, 0x338); memcpy(db, fb, 0x338);
        b0 = eg_net_id(da + 0x10, 511); b1 = eg_net_id(db + 0x10, 511);
        eg_name_fn = t_eg_name_net; g_eg_npc = 0;
        a0 = eg_net_id(da + 0x10, 511); a1 = eg_net_id(da + 0x10, 2890);
        CHECK(!a0 && !a1 && !b0 && !b1, "egalt net: other token printings in one game -> both games refuse both marks (both base)");
        /* an older engine: no mark */
        t_eg_net_flat(fb, 0x42, 0x2222);
        memcpy(gf + 0x2D54 + 0x338, fb, 0x338); memcpy(db, fb, 0x338);
        CHECK(!eg_net_id(da + 0x10, 511) && !eg_net_id(db + 0x10, 511), "egalt net: the other game sent no mark -> both base");
        /* a mark copied with a deck: another fight's seed */
        g_eg_net_last.used = 0; eg_flat_mark(fb);
        *(uint32_t *)(fb + 0xC) = 0x3333;
        memcpy(gf + 0x2D54 + 0x338, fb, 0x338); memcpy(db, fb, 0x338);
        CHECK(!eg_net_id(da + 0x10, 511), "egalt net: a mark made with another seed -> both base");
        /* the writer: no 0x1D before slot 11 -> nothing; next to song / Sneak Preview marks -> kept; a compacted mark -> moved back */
        t_eg_net_flat(fz, 0x43, 0x4444);
        for (v = 0; v < 12; v++) cz[v] = 3;
        g_eg_net_last.used = 0; eg_flat_mark(fz);
        CHECK(cz[EG_NET_EG] == 0x1D && cz[EG_NET_TOK] == 3, "egalt net: no free slots (problem codes up to 11) -> nothing written");
        t_eg_net_flat(fz, 0x43, 0x4444);
        cz[26] = 0xF7A0; cz[27] = 0x2DB5; cz[28] = 0x5EA1; cz[29] = 12;
        eg_flat_mark(fz);
        CHECK(cz[EG_NET_EG] == EG_NET_TAG_EG && cz[26] == 0xF7A0 && cz[27] == 0x2DB5 && cz[28] == 0x5EA1 && cz[29] == 12,
              "egalt net: next to a song + Sneak Preview mark, both kept");
        t_eg_net_flat(fz, 0x43, 0x4444);
        cz[28] = 0x5EA1; cz[29] = 12;
        eg_flat_mark(fz);
        memmove(cz, cz + 1, 2 * 29); cz[29] = 0x1D;                    /* the game dropped a code: everything one slot left */
        eg_flat_mark(fz);                                                /* (ft_mark_write puts a moved song back first) */
        CHECK(cz[EG_NET_EG - 1] == 0x1D && cz[EG_NET_EG] == EG_NET_TAG_EG && cz[27] == 0x5EA1 && cz[28] == 12,
              "egalt net: a mark the game moved left is cleared and written again at its slots");
        eg_name_fn = n0; eg_type_fn = y0; eg_net_eg_fn = e0; eg_online_fn = o0; g_eg_npc = 0; g_eg_net_last.used = 0;
        g_test_game = g0; g_eg_fight_on = on0;
        sl_tok_res = r0; sl_tok_ctlcount = cc0; sl_tok_ctlrow = cr0;
        fw_fight_no = fight0; g_eg_swap_fight = -1; g_eg_nrs = 0;
        g_eg_npicks = 0; g_eg_loaded = 0; g_eg_nosave = 0;
    }}
"""


def engine():
    e = UP / "engine"
    edit(e / "egalt.c", [
        ("/* the id card_init gets for a crest / token card of deck `deck` */\n",
         NET + "/* the id card_init gets for a crest / token card of deck `deck` */\n"),
        (FIGHT_OLD, FIGHT_NEW),
        ("static void self_test_egalt(void)\n", STUBS + "static void self_test_egalt(void)\n"),
        ("    self_test_egalt_carry();\n}\n", TESTS + "    self_test_egalt_carry();\n}\n"),
    ])
    edit(e / "ftmusic.c", [
        ("            int song = ft_pick_of(flat + 0x10), put = ft_mark_write((uint16_t *)(flat + FT_FLAT_CODES), song);\n",
         "            int song = ft_pick_of(flat + 0x10), put = ft_mark_write((uint16_t *)(flat + FT_FLAT_CODES), song);\n"
         f"            eg_flat_mark(flat);                  /* {V} egalt.c: the Energy Generator / token picks ride along */\n"),
        ("        CHECK(ft_mark_of(tflat + 0x10) == 4 && ((uint16_t *)(tflat + FT_FLAT_CODES))[24] == 0x1D, \"ftmusic: ...once (no second mark)\");\n",
         "        {\n"
         "            int nft = 0;\n"
         "            for (a = 0; a < 30; a++) nft += ((uint16_t *)(tflat + FT_FLAT_CODES))[a] == FT_CODE_TAG;\n"
         "            CHECK(ft_mark_of(tflat + 0x10) == 4 && nft == 1, \"ftmusic: ...once (no second mark)\");\n"
         "        }\n"
         f"        CHECK(((uint16_t *)(tflat + FT_FLAT_CODES))[EG_NET_EG] == EG_NET_TAG_EG, \"ftmusic: ...the egalt.c online mark rides along ({V})\");\n"),
    ])
    edit(e / "replay.c", [
        ("static int eg_printings(uint32_t base, uint32_t *out, int max);   /* egalt.c: the card's printings (same name), itself first */\n",
         "static int eg_printings(uint32_t base, uint32_t *out, int max);   /* egalt.c: the card's printings (same name), itself first */\n"
         f"static uint32_t eg_net_raw(const uint8_t *flat, uint32_t base);  /* {V} egalt.c: the printing a flat's online mark names */\n"),
        ("        k = rp_art_printings(id, cand[nv], RP_ART_PMAX);\n",
         "        k = rp_art_printings(id, cand[nv], RP_ART_PMAX);\n"
         f"        if (k >= 1 && k < RP_ART_PMAX) {{   /* {V}: the pick the recorder's online mark names, also one this game lacks */\n"
         "            uint32_t x = eg_net_raw(rp.h.flat[seat], id);\n"
         "            for (w = 0; x && w < k && (cand[nv][w] & 0x7FFFFFFFu) != x; w++) ;\n"
         "            if (x && w == k) cand[nv][k++] = x;\n"
         "        }\n"),
    ])
    vf = e / "vgdd2_engine.c"
    old_v = re.search(r'#define ENGINE_VERSION "([0-9.]+)"', vf.read_bytes().decode("utf-8")).group(0)
    log = (f" * {V} (egalt.c + ftmusic.c + replay.c, 2026-12-14 report: the picked Energy Generator never shows in Ranked): the\n"
           " *  Energy Generator and token art picks now reach online fights the way the Final Turn song does (v10.6.321): a\n"
           " *  mark in the deck record's problem codes 11..25 (ft_flat_cb -> eg_flat_mark) with a check of the fight seed, the\n"
           " *  Energy Generator list and every token's printings. Both games make the picks only when both fight flats carry a\n"
           " *  mark they accept; else both make the base ids (older engine, other package). replay.c's art search also tries\n"
           " *  the ids a recorded mark names.\n")
    edit(vf, [(old_v, f'#define ENGINE_VERSION "{V[1:]}"'),
              (" * v10.6.375 (touchpool.c,", log + " * v10.6.375 (touchpool.c,")])
    note = (f"{V} (`egalt.c` + `ftmusic.c` + `replay.c`, 2026-12-14 report: the Energy Generator picked on CHANGE ACCESSORIES never "
            "shows in Ranked): online fights made every crest / token with its base id, because the picks live in the local "
            "`vgdd2_accessory_art.txt` and the other game makes our crest from our deck record. The picks now ride the way the "
            "Final Turn song does (v10.6.321): the deck record's problem codes (+0x210, 0x1D = none) reach the other game "
            "(kind-2 flat), both fighters, replays and watchers unchanged. `ft_flat_cb` (end of player_record_to_flat, my own "
            "record) calls `eg_flat_mark`: codes[11] 0xE6A1 + up to 2 token picks (base id, picked id), codes[21] 0xE6A0 + the "
            "Energy Generator (511 = no pick, foil kept), codes[24..25] a check = FNV-1a of the flat's seed, the sender's "
            "Energy Generator list (511 + printings with a prprint.c row to 511) and a fingerprint of every card named like a "
            "token card (id, master type, name). Ids are sent as 0x100 | byte; the check halves are kept >= 0x100 and off "
            "every deck tag (song, One Clan, Sneak Preview, Extreme, V), so no reader mistakes them. A song is local sound, a "
            "crest is a card: at token creation (0x140137a73) a game makes the picks only when BOTH fight flats (g+0x2D54) "
            "carry a mark whose check it gets from its OWN data and that flat's seed. Both games test both marks over the "
            "same data, so they accept or refuse them together; refused = both make the base ids (an older engine sends no "
            "mark, another package has other Energy Generators or token printings, a mark copied with a deck carries another "
            "fight's seed). A token pick counts only for a token card and also needs its base's ability rows in the fight table, as offline (fight data: no "
            "check can cover it). No mark is sent while this game's own swap or prprint.c is off; marks the game moved left "
            "(a copied deck's codes compacted) are cleared and written again. The writer keeps the first mark per deck and "
            "seed, so the copy sent and the fight's own flats are the same bytes. Replays / watchers of such fights make the "
            "same printings; replay.c's art search also tries the ids a recorded mark names, so a watcher without that "
            "printing makes the base card and plays on. The opponent needs this engine to see your picks, and you need it to "
            "see theirs. Self test: same data, other Energy Generator lists, other token printings, no mark, another seed, "
            "swap off, a non-token pick, free slots, song + Sneak Preview kept, a compacted mark, every check half off the tags. "
            "The game's own code removal (0x1402D0530) runs only on saved decks in the deck list, never between the send and "
            "the fight, so a mark has the same slots in both games (Tristen).")
    edit(e / "README.md", [("v10.6.375 (`touchpool.c`", note + "\n\nv10.6.375 (`touchpool.c`")])
    print(f"engine {V}: egalt.c, ftmusic.c, replay.c, vgdd2_engine.c, README.md")


if __name__ == "__main__":
    engine()
