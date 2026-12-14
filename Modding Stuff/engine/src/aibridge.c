/* ---- v10.6.84 AI bridge: the fan CPU AI's eyes, memory and card knowledge (#included last by vgdd2_engine.c) --------
 *
 * User (2026-11-10): replace the CPU AI. It must play as well as possible, see only what a player in its seat could
 * see but remember it (a drive-checked card is in the opponent's hand), understand any card from its data, and plan
 * whole turns (memory note vgdd2-ai-revamp). The game runs the CPU through per-deck Lua 5.3 scripts
 * (lua/fight_ai/fight_ai_NNNN.bla, memory note vgdd2-cpu-ai) whose Lua state is REBUILT for every decision, with
 * no file or memory access worth having. This module gives those scripts a global table `Fan`:
 *
 *   Fan.Version()          "10.6.84"
 *   Fan.Log(...)           one line in vgdd2_ai.log next to the DLL (fight number, AI player, then the values)
 *   Fan.Get(key)           a string this AI player stored earlier in this fight, or nil
 *   Fan.Set(key, value)    store a string (nil deletes); per fight and AI player, survives the per-decision rebuild
 *   Fan.Card(id)           what card `id` is and does, from vgdd2_ai_cards.txt (modding/aicards.py: stats + every
 *                          decoded ability row), or nil
 *   Fan.Self()             {slot, ai = script number, fight, decisions, auto = a self-play fight (v10.6.88)}
 *   Fan.Random(n)          1..n from the DLL's own generator (v10.6.88)
 *   Fan.Notes()            the notebook: what this AI player has seen of the cards (notebook section below)
 *
 * Only for the fan AI numbers 9000-9999 nothing changes for the game's own scripts except that they could see `Fan`
 * too (none uses it). Every Lua-facing function runs under GUARDED and checks its arguments itself: a bad call
 * returns nil instead of raising, so a script bug cannot leave the game's Lua state half built.
 */

#define AI_LOG_FILE        "vgdd2_ai.log"
#define AI_LOG_MAX         (16u << 20)          /* then vgdd2_ai.old.log */
#define AI_CARDS_FILE      "vgdd2_ai_cards.txt"
#define AI_MEM_SLOTS       2                    /* fighter slots */
#define AI_MEM_KEYS        512
#define AI_MEM_BYTES       (1u << 20)           /* per slot */

/* ---- log ------------------------------------------------------------------------------------------------ */

static FILE *ai_log_f;
static int ai_log_tried;

static void ai_path(char *out, size_t n, const char *name)
{
    char *slash;
    out[0] = 0;
    if (GetModuleFileNameA(NULL, out, (DWORD)n) && (slash = strrchr(out, '\\')) != NULL)
        strcpy_s(slash + 1, n - (size_t)(slash + 1 - out), name);
}

static FILE *ai_log_file(void)
{
    char path[MAX_PATH], old[MAX_PATH];
    if (ai_log_f || ai_log_tried) return ai_log_f;
    ai_log_tried = 1;
    ai_path(path, sizeof path, AI_LOG_FILE);
    if (!path[0]) return NULL;
    {
        WIN32_FILE_ATTRIBUTE_DATA a;
        if (GetFileAttributesExA(path, GetFileExInfoStandard, &a) && a.nFileSizeLow > AI_LOG_MAX) {
            ai_path(old, sizeof old, "vgdd2_ai.old.log");
            MoveFileExA(path, old, MOVEFILE_REPLACE_EXISTING);
        }
    }
    ai_log_f = _fsopen(path, "ab", _SH_DENYNO);    /* v10.6.89: readable while the game runs (fopen_s shares nothing) */
    return ai_log_f;
}

static void ai_log_line(const char *head, const char *text, size_t len)
{
    FILE *f = ai_log_file();
    SYSTEMTIME t;
    if (!f) return;
    GetLocalTime(&t);
    fprintf(f, "%02d:%02d:%02d.%03d %s ", t.wHour, t.wMinute, t.wSecond, t.wMilliseconds, head);
    fwrite(text, 1, len, f);
    fputc('\n', f);
    fflush(f);
}

/* ---- memory (Fan.Get / Fan.Set) --------------------------------------------------------------------------- */

typedef struct { char *key; char *val; size_t len; } AiKv;
static AiKv ai_mem[AI_MEM_SLOTS][AI_MEM_KEYS];
static int ai_mem_n[AI_MEM_SLOTS];
static size_t ai_mem_bytes[AI_MEM_SLOTS];

static void ai_mem_clear(void)
{
    int s, i;
    for (s = 0; s < AI_MEM_SLOTS; s++) {
        for (i = 0; i < ai_mem_n[s]; i++) { free(ai_mem[s][i].key); free(ai_mem[s][i].val); }
        ai_mem_n[s] = 0;
        ai_mem_bytes[s] = 0;
    }
}

static AiKv *ai_mem_find(int slot, const char *key)
{
    int i;
    for (i = 0; i < ai_mem_n[slot]; i++) if (strcmp(ai_mem[slot][i].key, key) == 0) return &ai_mem[slot][i];
    return NULL;
}

/* 1 = stored, 0 = no room (key count or bytes), the old value stays */
static int ai_mem_set(int slot, const char *key, const char *val, size_t len)
{
    AiKv *kv;
    char *copy;
    if (slot < 0 || slot >= AI_MEM_SLOTS || !key) return 0;
    kv = ai_mem_find(slot, key);
    if (!val) {                                    /* delete */
        if (kv) {
            ai_mem_bytes[slot] -= strlen(kv->key) + kv->len;
            free(kv->key); free(kv->val);
            *kv = ai_mem[slot][--ai_mem_n[slot]];
        }
        return 1;
    }
    if (ai_mem_bytes[slot] - (kv ? kv->len : 0) + len + (kv ? 0 : strlen(key)) > AI_MEM_BYTES) return 0;
    if (!kv && ai_mem_n[slot] >= AI_MEM_KEYS) return 0;
    copy = (char *)malloc(len + 1);
    if (!copy) return 0;
    memcpy(copy, val, len);
    copy[len] = 0;
    if (!kv) {
        kv = &ai_mem[slot][ai_mem_n[slot]];
        kv->key = _strdup(key);
        if (!kv->key) { free(copy); return 0; }
        ai_mem_n[slot]++;
        ai_mem_bytes[slot] += strlen(key);
    } else {
        ai_mem_bytes[slot] -= kv->len;
        free(kv->val);
    }
    kv->val = copy;
    kv->len = len;
    ai_mem_bytes[slot] += len;
    return 1;
}

/* ---- card table (Fan.Card) -------------------------------------------------------------------------------- */
/* vgdd2_ai_cards.txt (aicards.py, format 1): "V 1 cards abilities", per card a C line (16 numbers) and one A line
 * per ability (variable). Kept as one int pool; ai_card_at[id] = index of the card's C numbers + 1 (0 = none). */

#define AI_CARD_C_FIELDS 16
typedef struct { int32_t c; int32_t first_a; int32_t n_a; } AiCard;
static int32_t *ai_pool;                         /* every number of the file */
static size_t ai_pool_n, ai_pool_cap;
static int32_t *ai_a_off, *ai_a_len;             /* each A line: offset into the pool, count */
static size_t ai_a_n, ai_a_cap;
static AiCard *ai_cards;
static size_t ai_cards_n, ai_cards_cap;
static int32_t *ai_card_at;                      /* by card id */
static int32_t ai_card_max_id;
static int ai_cards_loaded;                      /* 1 loaded, -1 missing / bad */

static int ai_push_int(int32_t v)
{
    if (ai_pool_n == ai_pool_cap) {
        size_t cap = ai_pool_cap ? ai_pool_cap * 2 : 1 << 18;
        int32_t *p = (int32_t *)realloc(ai_pool, cap * sizeof *p);
        if (!p) return 0;
        ai_pool = p; ai_pool_cap = cap;
    }
    ai_pool[ai_pool_n++] = v;
    return 1;
}

static void ai_cards_free(void)
{
    free(ai_pool); free(ai_a_off); free(ai_a_len); free(ai_cards); free(ai_card_at);
    ai_pool = NULL; ai_a_off = ai_a_len = NULL; ai_cards = NULL; ai_card_at = NULL;
    ai_pool_n = ai_pool_cap = ai_a_n = ai_a_cap = ai_cards_n = ai_cards_cap = 0;
    ai_card_max_id = 0;
}

/* parse the whole file text; 1 = ok */
static int ai_cards_parse(const char *s)
{
    const char *p = s;
    long n_cards = -1, n_ab = -1, fmt = -1;
    size_t i;
    ai_cards_free();
    while (*p) {
        char tag = *p;
        char *end;
        size_t start = ai_pool_n;
        if (tag != 'V' && tag != 'C' && tag != 'A') {      /* skip unknown / empty lines */
            while (*p && *p != '\n') p++;
            if (*p) p++;
            continue;
        }
        p++;
        for (;;) {                                          /* the line's numbers */
            long v;
            while (*p == ' ' || *p == '\t' || *p == '\r') p++;
            if (!*p || *p == '\n') break;
            v = strtol(p, &end, 10);
            if (end == p) return 0;
            p = end;
            if (!ai_push_int((int32_t)v)) return 0;
        }
        if (*p) p++;
        if (tag == 'V') {
            if (ai_pool_n - start < 3) return 0;
            fmt = ai_pool[start]; n_cards = ai_pool[start + 1]; n_ab = ai_pool[start + 2];
            ai_pool_n = start;
            if (fmt != 1) return 0;
        } else if (tag == 'C') {
            if (ai_pool_n - start != AI_CARD_C_FIELDS) return 0;
            if (ai_cards_n == ai_cards_cap) {
                size_t cap = ai_cards_cap ? ai_cards_cap * 2 : 4096;
                AiCard *c = (AiCard *)realloc(ai_cards, cap * sizeof *c);
                if (!c) return 0;
                ai_cards = c; ai_cards_cap = cap;
            }
            ai_cards[ai_cards_n].c = (int32_t)start;
            ai_cards[ai_cards_n].first_a = (int32_t)ai_a_n;
            ai_cards[ai_cards_n].n_a = 0;
            ai_cards_n++;
            if (ai_pool[start] > ai_card_max_id) ai_card_max_id = ai_pool[start];
        } else {
            if (!ai_cards_n) return 0;
            if (ai_a_n == ai_a_cap) {
                size_t cap = ai_a_cap ? ai_a_cap * 2 : 8192;
                int32_t *o = (int32_t *)realloc(ai_a_off, cap * sizeof *o), *l;
                if (!o) return 0;
                ai_a_off = o;
                l = (int32_t *)realloc(ai_a_len, cap * sizeof *l);
                if (!l) return 0;
                ai_a_len = l; ai_a_cap = cap;
            }
            ai_a_off[ai_a_n] = (int32_t)start;
            ai_a_len[ai_a_n] = (int32_t)(ai_pool_n - start);
            ai_a_n++;
            ai_cards[ai_cards_n - 1].n_a++;
        }
    }
    if (fmt != 1 || (long)ai_cards_n != n_cards || (long)ai_a_n != n_ab || ai_card_max_id <= 0 || ai_card_max_id > 1000000)
        return 0;
    ai_card_at = (int32_t *)calloc((size_t)ai_card_max_id + 1, sizeof *ai_card_at);
    if (!ai_card_at) return 0;
    for (i = 0; i < ai_cards_n; i++) ai_card_at[ai_pool[ai_cards[i].c]] = (int32_t)i + 1;
    return 1;
}

static void ai_cards_load(void)
{
    char path[MAX_PATH];
    FILE *f = NULL;
    char *buf;
    long size;
    if (ai_cards_loaded) return;
    ai_cards_loaded = -1;
    ai_path(path, sizeof path, AI_CARDS_FILE);
    if (!path[0] || fopen_s(&f, path, "rb") != 0 || !f) { elog("ai bridge: no %s (Fan.Card returns nil)", AI_CARDS_FILE); return; }
    fseek(f, 0, SEEK_END);
    size = ftell(f);
    fseek(f, 0, SEEK_SET);
    buf = size > 0 && size < (64l << 20) ? (char *)malloc((size_t)size + 1) : NULL;
    if (buf && fread(buf, 1, (size_t)size, f) == (size_t)size) {
        buf[size] = 0;
        if (ai_cards_parse(buf)) {
            ai_cards_loaded = 1;
            elog("ai bridge: %s: %u cards, %u abilities", AI_CARDS_FILE, (unsigned)ai_cards_n, (unsigned)ai_a_n);
        } else {
            ai_cards_free();
            elog("ai bridge: %s is not a format-1 card table (Fan.Card returns nil)", AI_CARDS_FILE);
        }
    }
    free(buf);
    fclose(f);
}

static const AiCard *ai_card(int32_t id)
{
    if (ai_cards_loaded == 0) ai_cards_load();
    if (ai_cards_loaded != 1 || id <= 0 || id > ai_card_max_id || !ai_card_at[id]) return NULL;
    return &ai_cards[ai_card_at[id] - 1];
}

/* ---- the game's Lua 5.3.2 C API (addresses: AI study 2026-11-11; lua_Integer 64-bit) ------------------------ */

typedef struct lua_State lua_State;
typedef int (*LuaCFn)(lua_State *L);
static int (*l_gettop)(lua_State *);
static void (*l_settop)(lua_State *, int);
static int (*l_type)(lua_State *, int);                                     /* -1 none, 0 nil, 1 bool, 3 number, 4 string */
static const char *(*l_tolstring)(lua_State *, int, size_t *);
static int (*l_toboolean)(lua_State *, int);
static int64_t (*l_tointegerx)(lua_State *, int, int *);
static void (*l_pushnil)(lua_State *);
static void (*l_pushinteger)(lua_State *, int64_t);
static void (*l_pushboolean)(lua_State *, int);
static const char *(*l_pushlstring)(lua_State *, const char *, size_t);
static const char *(*l_pushstring)(lua_State *, const char *);
static void (*l_createtable)(lua_State *, int, int);
static void (*l_setfield)(lua_State *, int, const char *);
static void (*l_rawseti)(lua_State *, int, int64_t);
static void (*l_pushcclosure)(lua_State *, LuaCFn, int);
static void (*l_setglobal)(lua_State *, const char *);
static void *(*l_getallocf)(lua_State *, void **);
static int (*l_loadbufferx)(lua_State *, const char *, size_t, const char *, const char *);

#define LUA_TNIL 0
#define LUA_TBOOLEAN 1
#define LUA_TNUMBER 3
#define LUA_TSTRING 4

static int g_ai_ok;                              /* the bridge is installed */
static int g_ai_states;                          /* Lua states given Fan (log) */
static int g_ai_errors;                          /* script errors logged this fight */
#define AI_ERRORS_PER_FIGHT 300

/* the FightLua object of a state (its allocator's ud; +0x8C = AI script number) */
static uint8_t *ai_fightlua(lua_State *L)
{
    void *ud = NULL;
    l_getallocf(L, &ud);
    return (uint8_t *)ud;
}

static int32_t ai_script_no(lua_State *L)
{
    uint8_t *fl = ai_fightlua(L);
    int32_t n = -1;
    if (fl) GUARDED("ai script number", n = *(int32_t *)(fl + 0x8C));
    return n;
}

/* The deciding fighter's slot: the game's bindings read g 0x140C53048 = Fighter + 0xA40 (side i16 at +8), set only
 * while fight_lua_call_update 0x1401730A0 runs; a yielded script resumed by the per-frame update sees 0, so the
 * last side seen for each FightLua object is kept. */
static uint8_t *ai_last_fl[4];
static int ai_last_side[4];

static int ai_side(lua_State *L)
{
    uint8_t *ctx = NULL, *fl = ai_fightlua(L);
    int side = -1, i, free_i = -1;
    GUARDED("ai side", ctx = *(uint8_t **)RVA(0x140C53048); if (ctx) side = *(int16_t *)(ctx + 8));
    for (i = 0; i < 4; i++) {
        if (ai_last_fl[i] == fl) {
            if (side == 0 || side == 1) ai_last_side[i] = side;
            return ai_last_side[i];
        }
        if (!ai_last_fl[i] && free_i < 0) free_i = i;
    }
    if (side != 0 && side != 1) return -1;
    if (free_i < 0) free_i = 0;
    ai_last_fl[free_i] = fl;
    ai_last_side[free_i] = side;
    return side;
}

static int ai_decisions(void)
{
    uint8_t *ctx = NULL;
    int n = -1;
    GUARDED("ai decisions", ctx = *(uint8_t **)RVA(0x140C53048); if (ctx) n = *(int32_t *)(ctx + 0x8F80));
    return n;
}

static void ai_head(lua_State *L, char *out, size_t n)
{
    sprintf_s(out, n, "f%d ai%04d s%d", fw_fight_no, ai_script_no(L), ai_side(L));
}

/* argument i as text: strings and numbers as Lua shows them, the rest by type */
static const char *ai_arg_text(lua_State *L, int i, size_t *len)
{
    int t = l_type(L, i);
    if (t == LUA_TSTRING || t == LUA_TNUMBER) return l_tolstring(L, i, len);
    if (t == LUA_TBOOLEAN) { const char *s = l_toboolean(L, i) ? "true" : "false"; *len = strlen(s); return s; }
    if (t == LUA_TNIL || t < 0) { *len = 3; return "nil"; }
    *len = 5;
    return t == 5 ? "table" : t == 6 ? "funct" : "value";
}

/* ---- Fan.* (called by Lua; return the number of results) ----------------------------------------------------- */

static int fan_version(lua_State *L) { l_pushstring(L, ENGINE_VERSION); return 1; }

static int fan_log(lua_State *L)
{
    char head[64], line[4096];
    size_t pos = 0;
    int i, n = l_gettop(L);
    for (i = 1; i <= n && pos < sizeof line - 2; i++) {
        size_t len = 0;
        const char *s = ai_arg_text(L, i, &len);
        if (i > 1) line[pos++] = ' ';
        if (len > sizeof line - 1 - pos) len = sizeof line - 1 - pos;
        memcpy(line + pos, s, len);
        pos += len;
    }
    ai_head(L, head, sizeof head);
    ai_log_line(head, line, pos);
    return 0;
}

static const char *ai_key_arg(lua_State *L, size_t *klen)
{
    int t = l_type(L, 1);
    return t == LUA_TSTRING || t == LUA_TNUMBER ? l_tolstring(L, 1, klen) : NULL;
}

static int fan_get(lua_State *L)
{
    size_t klen = 0;
    const char *key = ai_key_arg(L, &klen);
    int side = ai_side(L);
    AiKv *kv = key && side >= 0 ? ai_mem_find(side, key) : NULL;
    if (kv) l_pushlstring(L, kv->val, kv->len);
    else l_pushnil(L);
    return 1;
}

static int fan_set(lua_State *L)
{
    size_t klen = 0, vlen = 0;
    const char *key = ai_key_arg(L, &klen);
    int t = l_type(L, 2), side = ai_side(L), ok = 0;
    const char *val = t == LUA_TSTRING || t == LUA_TNUMBER ? l_tolstring(L, 2, &vlen) : NULL;
    if (key && side >= 0 && (val || t == LUA_TNIL || t < 0) && klen < 256) ok = ai_mem_set(side, key, val, vlen);
    l_pushboolean(L, ok);
    return 1;
}

static void ai_field_int(lua_State *L, const char *name, int64_t v) { l_pushinteger(L, v); l_setfield(L, -2, name); }
static void ai_field_bool(lua_State *L, const char *name, int v) { l_pushboolean(L, v); l_setfield(L, -2, name); }

/* a list of `cnt` tables with the given integer fields read in order from the A line */
static void ai_push_entries(lua_State *L, const int32_t *a, int32_t n, int32_t *p, int32_t cnt,
                            const char *const *names, int nfields)
{
    int32_t i;
    int f;
    if (cnt < 0) cnt = 0;
    if (cnt > 3) cnt = 3;
    l_createtable(L, cnt, 0);
    for (i = 0; i < cnt; i++) {
        l_createtable(L, 0, nfields);
        for (f = 0; f < nfields; f++) ai_field_int(L, names[f], *p < n ? a[(*p)++] : 0);
        l_rawseti(L, -2, i + 1);
    }
}

/* one A line as a table (layout: modding/aicards.py) */
static void ai_push_ability(lua_State *L, const int32_t *a, int32_t n)
{
    static const char *const trig_f[] = {"event", "scope", "filter", "filter_value"};
    static const char *const cond_f[] = {"kind", "zone", "count", "compare"};
    static const char *const cost_f[] = {"type", "amount", "zone"};
    static const char *const sel_f[] = {"zone", "count", "mode", "chooser"};
    static const char *const eff_f[] = {"action", "amount", "amount2", "target", "duration"};
    int32_t p = 0, k, i, v[11], nsteps;
    for (i = 0; i < 11; i++) v[i] = p < n ? a[p++] : 0;   /* index kind circles c1-c4 keyword flags active_kind active_value */
    l_createtable(L, 0, 12);
    ai_field_int(L, "index", v[0]);
    ai_field_int(L, "kind", v[1]);
    ai_field_int(L, "keyword", v[7]);
    ai_field_int(L, "flags", v[8]);
    ai_field_bool(L, "once", v[8] & 1);
    ai_field_bool(L, "optional", (v[8] & 0x10000) != 0);
    ai_field_int(L, "active_kind", v[9]);
    ai_field_int(L, "active_value", v[10]);
    l_createtable(L, 4, 0);
    for (i = 0; i < v[2] && i < 4; i++) { l_pushinteger(L, v[3 + i]); l_rawseti(L, -2, i + 1); }
    l_setfield(L, -2, "circles");
    i = p < n ? a[p++] : 0;
    ai_push_entries(L, a, n, &p, i, trig_f, 4);
    l_setfield(L, -2, "triggers");
    nsteps = p < n ? a[p++] : 0;
    if (nsteps < 0) nsteps = 0;
    if (nsteps > 5) nsteps = 5;
    l_createtable(L, nsteps, 0);
    for (k = 0; k < nsteps; k++) {
        l_createtable(L, 0, 4);
        i = p < n ? a[p++] : 0; ai_push_entries(L, a, n, &p, i, cond_f, 4); l_setfield(L, -2, "conditions");
        i = p < n ? a[p++] : 0; ai_push_entries(L, a, n, &p, i, cost_f, 3); l_setfield(L, -2, "costs");
        i = p < n ? a[p++] : 0; ai_push_entries(L, a, n, &p, i, sel_f, 4); l_setfield(L, -2, "selects");
        i = p < n ? a[p++] : 0; ai_push_entries(L, a, n, &p, i, eff_f, 5); l_setfield(L, -2, "effects");
        l_rawseti(L, -2, k + 1);
    }
    l_setfield(L, -2, "steps");
}

static int fan_card(lua_State *L)
{
    static const char *const names[AI_CARD_C_FIELDS] = {"id", "grade", "power", "shield", "trigger", "sentinel", "persona",
        "type", "nation", "clan", "regulation", "race", "race2", "deck_limit", NULL, "hardcoded"};
    int isnum = 0, i;
    int64_t id = l_type(L, 1) == LUA_TNUMBER ? l_tointegerx(L, 1, &isnum) : 0;
    const AiCard *c = isnum ? ai_card((int32_t)id) : NULL;
    const int32_t *cf;
    if (!c) { l_pushnil(L); return 1; }
    cf = ai_pool + c->c;
    l_createtable(L, 0, AI_CARD_C_FIELDS + 1);
    for (i = 0; i < AI_CARD_C_FIELDS; i++) {
        if (!names[i]) continue;
        if (i == 15) ai_field_bool(L, names[i], cf[i]);
        else ai_field_int(L, names[i], cf[i]);
    }
    l_createtable(L, c->n_a, 0);
    for (i = 0; i < c->n_a; i++) {
        ai_push_ability(L, ai_pool + ai_a_off[c->first_a + i], ai_a_len[c->first_a + i]);
        l_rawseti(L, -2, i + 1);
    }
    l_setfield(L, -2, "abilities");
    return 1;
}

static int sf_in_fight(void);                    /* selfplay.c (included after this file) */
static int sf_trial(void);

static int fan_self(lua_State *L)
{
    l_createtable(L, 0, 6);
    ai_field_bool(L, "auto", sf_in_fight());     /* v10.6.88: a self-play fight (both seats are AI players) */
    ai_field_bool(L, "trial", sf_trial());       /* v10.6.93: ... in which the script may try its numbers differently */
    ai_field_int(L, "slot", ai_side(L));
    ai_field_int(L, "ai", ai_script_no(L));
    ai_field_int(L, "fight", fw_fight_no);
    ai_field_int(L, "decisions", ai_decisions());
    return 1;
}

/* Fan.CanUse(side, zone, index, ability [, costs = true [, step = 0]]) -> true / false, nothing when it cannot be
 * told (v10.6.86; step: v10.6.87).
 * "Could this ability be used now?", answered by the game's own code, for table abilities and hard-coded ones alike:
 * ability vf19 (ability_can_activate 0x1400ac6d0: may trigger from where the card is, 1/Turn for an ACT, the
 * conditions of its first step, its costs payable), called the way FighterThinkAI does it (0x14012f06b: a card_ref of
 * the live card, two null arguments, flag 0 then 1). costs = false asks only "may trigger + conditions" (vf2 + vf29),
 * for planners that budget the costs themselves; then `step` (0-based) picks whose conditions: vf29 is
 * condition_list_eval(this, card_ref, a3, a4, int step) 0x1400aff90, so "if you played three or more orders this
 * turn" on an ability's second step can be asked too.
 * side 0 = the deciding player, 1 = its opponent; zone / index = the card (ePosition values, index 0 = the unit on a
 * circle); ability = its 0-based ability number. Fair: of the opponent only cards on a circle (zones 1-6) are
 * answered. Conditions are those of NOW (an "if this unit attacked twice" asked in the main phase says no). */
typedef void *(*AiAbilityAtFn)(uint8_t *card, int index, int flag);
typedef void (*AiRefInitFn)(void *ref, uint8_t *card);
typedef uint8_t (*AiCanActivateFn)(void *ability, void *ref, void *a3, void *a4, uint8_t flag);
typedef uint8_t (*AiCanTriggerFn)(void *ability, void *ref);
typedef uint8_t (*AiStepCondFn)(void *ability, void *ref, void *a3, void *a4, int step);
static uint64_t ai_can_asked, ai_can_faults;

/* 1 yes, 0 no, -1 cannot tell */
static int ai_can_use(int slot, int zone, int index, int ability_no, int with_costs, int step)
{
    static uint8_t ref[0x1000];
    uint8_t *g = game(), *f, *list, **data, *card;
    void *ability, **vt;
    int32_t n;
    int r = -1;
    if (!g || slot < 0 || slot > 1 || zone <= 0 || zone > 35 || index < 0 || ability_no < 0 || step < 0 || step > 8) return -1;
    ai_can_asked++;
    __try {
        f = rp_fighter(g, slot);
        if (f) {
            list = f + 0x470 + zone * 0x28;
            n = *(int32_t *)(list + 0xC);
            data = *(uint8_t ***)(list + 0x18);
            card = (data && index < n && n <= 4096) ? data[index] : NULL;
            if (card && ability_no < *(int32_t *)(card + 0x9C)) {
                ability = ((AiAbilityAtFn)RVA(0x1401156B0))(card, ability_no, 0);
                if (ability) {
                    memset(ref, 0, sizeof ref);
                    ((AiRefInitFn)RVA(0x140119920))(ref, card);
                    vt = *(void ***)ability;
                    if (with_costs) {
                        AiCanActivateFn can = (AiCanActivateFn)vt[19];
                        r = can(ability, ref, NULL, NULL, 0) || can(ability, ref, NULL, NULL, 1);
                    } else {
                        r = ((AiCanTriggerFn)vt[2])(ability, ref) && ((AiStepCondFn)vt[29])(ability, ref, NULL, NULL, step);
                    }
                }
            }
        }
    } __except (guard_filter("ai can use", GetExceptionInformation())) {
        ai_can_faults++;
        r = -1;
    }
    return r;
}

static int fan_can_use(lua_State *L)
{
    int me = ai_side(L), isnum[4] = {0, 0, 0, 0}, i, r;
    int64_t v[4];
    int with_costs = l_gettop(L) < 5 || l_type(L, 5) != LUA_TBOOLEAN || l_toboolean(L, 5);
    int step_ok = 0;
    int64_t step = (l_gettop(L) >= 6 && l_type(L, 6) == LUA_TNUMBER) ? l_tointegerx(L, 6, &step_ok) : 0;
    for (i = 0; i < 4; i++) v[i] = l_type(L, i + 1) == LUA_TNUMBER ? l_tointegerx(L, i + 1, &isnum[i]) : 0;
    if (me < 0 || !isnum[0] || !isnum[1] || !isnum[2] || !isnum[3] || v[0] < 0 || v[0] > 1) return 0;
    if (v[0] == 1 && (v[1] < 1 || v[1] > 6)) return 0;        /* the opponent: only its units on the field */
    if (step < 0 || step > 8) return 0;
    r = ai_can_use(v[0] == 0 ? me : 1 - me, (int)v[1], (int)v[2], (int)v[3], with_costs, (int)step);
    if (r < 0) return 0;
    l_pushboolean(L, r);
    return 1;
}

/* Fan.Random(n) -> 1..n (v10.6.88). The game's rules RNG is the fighter's own streams, which a script must not
 * draw from at will; this one is the DLL's (xorshift, seeded from the clock). */
static uint64_t ai_rng;
static int fan_random(lua_State *L)
{
    int ok = 0;
    int64_t n = (l_gettop(L) >= 1 && l_type(L, 1) == LUA_TNUMBER) ? l_tointegerx(L, 1, &ok) : 0;
    if (!ok || n < 1 || n > 0x7FFFFFFF) return 0;
    if (!ai_rng) {
        LARGE_INTEGER t;
        QueryPerformanceCounter(&t);
        ai_rng = (uint64_t)t.QuadPart ^ ((uint64_t)GetTickCount64() << 32) ^ 0x9E3779B97F4A7C15ull;
        if (!ai_rng) ai_rng = 1;
    }
    ai_rng ^= ai_rng << 13; ai_rng ^= ai_rng >> 7; ai_rng ^= ai_rng << 17;
    l_pushinteger(L, (int64_t)((ai_rng >> 11) % (uint64_t)n) + 1);
    return 1;
}

static int fan_notes(lua_State *L);              /* notebook section */
static void ai_notes_reset(void);

static void ai_register(lua_State *L)
{
    static const struct { const char *name; LuaCFn fn; } fns[] = {
        {"Version", fan_version}, {"Log", fan_log}, {"Get", fan_get}, {"Set", fan_set}, {"Card", fan_card},
        {"Self", fan_self}, {"Notes", fan_notes}, {"CanUse", fan_can_use}, {"Random", fan_random}};
    size_t i;
    l_createtable(L, 0, (int)(sizeof fns / sizeof fns[0]));
    for (i = 0; i < sizeof fns / sizeof fns[0]; i++) {
        l_pushcclosure(L, fns[i].fn, 0);
        l_setfield(L, -2, fns[i].name);
    }
    l_setglobal(L, "Fan");
    g_ai_states++;
}

/* ---- hooks ---------------------------------------------------------------------------------------------------- */

/* 0x140188110 (self = FightLua): registers the 465 enum globals, the last step of building an AI Lua state (every
 * decision); Fan goes in right after, before any script runs. */
typedef void (*AiRegFn)(uint8_t *self);
static AiRegFn ai_reg_orig;

static void ai_reg_hook(uint8_t *self)
{
    lua_State *L = NULL;
    ai_reg_orig(self);
    GUARDED("ai state", L = *(lua_State **)(self + 0x28));
    if (L && g_ai_ok) ai_register(L);   /* not under GUARDED: these are Lua's own calls (Lua unwinds with longjmp) */
}

/* The chunk loader 0x1402B4D60 (self, buffer, size, name): on a load error the game's own one closes the state and
 * the FightLua goes on using it. This one logs the message and loads an empty chunk instead, so a script with a
 * syntax error does nothing (the CPU plays the game's default) instead of crashing. sealed.c detours the same
 * function: its detour calls this one through sl_lua_load_orig. */
static uint64_t ai_chunk_load(void *self, const char *buf, int size, const char *name)
{
    lua_State *L = *(lua_State **)((uint8_t *)self + 0x28);
    int r = l_loadbufferx(L, buf, (size_t)(int64_t)size, name, NULL);
    if (r != 0) {
        char head[64];
        size_t len = 0;
        const char *msg = l_type(L, -1) == LUA_TSTRING ? l_tolstring(L, -1, &len) : NULL;
        sprintf_s(head, sizeof head, "f%d ai%04d LOAD ERROR", fw_fight_no, ai_script_no(L));
        ai_log_line(head, msg ? msg : "?", msg ? len : 1);
        if (g_ai_errors++ < 5) elog("ai bridge: %s does not compile: %.200s", name ? name : "?", msg ? msg : "?");
        l_settop(L, -2);
        r = l_loadbufferx(L, "", 0, name, NULL);
    }
    return (uint64_t)(int64_t)r;
}

static void ai_log_error(lua_State *L, const char *what, int status)
{
    char head[80];
    size_t len = 0;
    const char *msg;
    if (g_ai_errors >= AI_ERRORS_PER_FIGHT) return;
    g_ai_errors++;
    msg = l_type(L, -1) == LUA_TSTRING ? l_tolstring(L, -1, &len) : NULL;
    sprintf_s(head, sizeof head, "f%d ai%04d s%d %s ERROR %d", fw_fight_no, ai_script_no(L), ai_side(L), what, status);
    ai_log_line(head, msg ? msg : "(no message)", msg ? len : 12);
}

/* errors of a script chunk: 0x1402B4CB0 (self) pcalls the chunk on top, status in eax; the game drops the message */
typedef int (*AiPcallFn)(uint8_t *self);
static AiPcallFn ai_pcall_orig;

static int ai_pcall_hook(uint8_t *self)
{
    int r = ai_pcall_orig(self);
    if (r != 0) {
        lua_State *L = NULL;
        GUARDED("ai pcall", L = *(lua_State **)(self + 0x28));
        if (L) ai_log_error(L, "chunk", r);
    }
    return r;
}

/* errors of a decision: lua_resume 0x14029A560 (co, from, nargs), status 2+ = error with the message on top of co */
typedef int (*AiResumeFn)(lua_State *L, lua_State *from, int n);
static AiResumeFn ai_resume_orig;

static int ai_resume_hook(lua_State *L, lua_State *from, int n)
{
    int r = ai_resume_orig(L, from, n);
    if (r > 1) ai_log_error(L, "decision", r);
    return r;
}

static void ai_fight_reset(void)
{
    ai_mem_clear();
    memset(ai_last_fl, 0, sizeof ai_last_fl);
    g_ai_errors = 0;
    ai_notes_reset();
}

/* ---- notebook ------------------------------------------------------------------------------------------------ */
/* What each player could have seen of every card and still knows, kept for the fan AI (user: "only what it can see,
 * but it takes notes and remembers"). The game keeps no such memory: card +0x5C 0x20 ("public right now") is reset
 * by every zone insert and its 0x40 means "the OWNER knows" (always set on an opponent's hand card), and the AI's
 * own RPosCardList getters read the rival's hand and deck order unchecked (0x14017F430): the brain must use these
 * notes for hidden zones, never those getters.
 *
 * FightCard (AI study 2026-11-11): +0x0C u16 owner, +0x0E u16 side whose zones hold it, +0x10 previous side, +0x18
 * id (& 0x7FFFFFFF), +0x1C uid (pool index), +0x20 u16 zone, +0x22 previous zone, +0x5C flags (2 face up, 0x20
 * public now, 0x40 owner knows). Fighter: +0x440 u16 slot, pool count +0x454 / inline cards (0xE8 each) at
 * *(+0x460), zone lists +0x470 + zone * 0x28 (count +0xC, FightCard ** +0x18; deck 8 index 0 = top).
 * Seen means: a public zone (not deck 8 / hand 9 / ride deck 16 / look 20, not face down on VC 1 / bind 14 / G 18),
 * flag 0x20 on a hidden one, or the player's own card (own deck / ride deck only once looked at: 0x40).
 * Events: zone_remove 0x140136450 (the index a card leaves from), zone_insert 0x1401323C0 (every arrival; source
 * zone / side still at +0x22 / +0x10), FightActReveal state 1 0x14033A620 (both players), FightActLook vf38
 * 0x1400EB340 state 0 (only the looker, +0x194), zone_shuffle 0x1401370D0 (positions forgotten). A hidden card that
 * leaves a hidden zone could be any card noted there: they all become "maybe moved" (sure 0), never the real one.
 * Deck positions (from the top) are followed while the observer can: draws take the top, a known card's own
 * removal, inserts on top / at the bottom; anything else forgets the positions of that deck. */

#define AI_UIDS 256
typedef struct {
    int32_t id;          /* 0 = never seen */
    int32_t turn;        /* when last seen / followed */
    int16_t side;        /* the side whose zones hold it */
    int16_t zone;        /* where this observer last knew it */
    int16_t pos;         /* deck / ride deck position from the top, -1 = unknown */
    uint8_t sure;        /* 1 = it is certainly there; 0 = a hidden card left that zone and it may have been this one */
    uint8_t how;         /* AI_SEEN_* */
} AiNote;
enum { AI_SEEN_PUBLIC = 1, AI_SEEN_REVEAL = 2, AI_SEEN_LOOK = 3, AI_SEEN_MOVE = 4, AI_SEEN_OWN = 5 };
static AiNote ai_note[2][2][AI_UIDS];            /* [observer slot][owner slot][uid] */
static int g_ai_notes_ok;
static int g_ai_notes;                           /* note updates this fight (log) */
static uint8_t *ai_rm_card;                      /* the last zone_remove: card, side, zone, index */
static int ai_rm_side, ai_rm_zone, ai_rm_index;
static int ai_rm_followed[2];                    /* observer could tell exactly which card left (deck top / known pos) */

#define AIC_OWNER(c) (*(const uint16_t *)((c) + 0x0C))
#define AIC_SIDE(c)  (*(const uint16_t *)((c) + 0x0E))
#define AIC_PSIDE(c) (*(const uint16_t *)((c) + 0x10))
#define AIC_ID(c)    (*(const int32_t *)((c) + 0x18) & 0x7FFFFFFF)
#define AIC_UID(c)   (*(const int32_t *)((c) + 0x1C))
#define AIC_ZONE(c)  (*(const uint16_t *)((c) + 0x20))
#define AIC_PZONE(c) (*(const uint16_t *)((c) + 0x22))
#define AIC_FLAGS(c) (*(const uint32_t *)((c) + 0x5C))
#define AIF_SLOT(f)  (*(const uint16_t *)((f) + 0x440))
#define AI_DECK 8
#define AI_HAND 9
#define AI_RIDE 16
#define AI_LOOK 20

static int ai_deckish(int zone) { return zone == AI_DECK || zone == AI_RIDE; }

static void ai_notes_reset(void)
{
    memset(ai_note, 0, sizeof ai_note);
    ai_rm_card = NULL;
    g_ai_notes = 0;
}

/* can `observer` see a card of `side`'s zone `zone` with flags `flags` */
static int ai_visible(int observer, int side, int zone, uint32_t flags)
{
    /* 21 TokenZone / 22 Fighter: every unused token and marker of the pool waits there (test 2, 2026-11-11: ~84
       per side noted as "public"); not cards in play, so not worth a note (one entering play is seen there) */
    if (zone <= 0 || zone > 35 || zone == 21 || zone == 22) return 0;
    if (side == observer) {
        if (zone == AI_DECK) return (flags & 0x60) != 0;        /* my own deck: only cards I looked at / shown */
        return 1;                                               /* my hand, ride deck, look, face-down cards */
    }
    if (zone == AI_DECK || zone == AI_HAND || zone == AI_RIDE || zone == AI_LOOK) return (flags & 0x20) != 0;
    if ((zone == 1 || zone == 14 || zone == 18) && !(flags & 2)) return 0;
    return 1;
}

static int ai_zone_index(const uint8_t *fighter, int zone, const uint8_t *card)
{
    const uint8_t *list;
    uint8_t *const *data;
    int32_t n, i;
    if (!fighter || zone <= 0 || zone > 35) return -1;
    list = fighter + 0x470 + zone * 0x28;
    n = *(const int32_t *)(list + 0xC);
    data = *(uint8_t *const *const *)(list + 0x18);
    if (!data || n <= 0 || n > 4096) return -1;
    for (i = 0; i < n; i++) if (data[i] == card) return i;
    return -1;
}

static int ai_zone_count(const uint8_t *fighter, int zone)
{
    if (!fighter || zone <= 0 || zone > 35) return 0;
    return *(const int32_t *)(fighter + 0x470 + zone * 0x28 + 0xC);
}

static AiNote *ai_note_of(int observer, const uint8_t *card)
{
    int owner = AIC_OWNER(card), uid = AIC_UID(card);
    if (observer < 0 || observer > 1 || owner > 1 || uid < 0 || uid >= AI_UIDS) return NULL;
    return &ai_note[observer][owner][uid];
}

static void ai_note_put(int observer, const uint8_t *card, int side, int zone, int pos, int how)
{
    AiNote *n = ai_note_of(observer, card);
    if (!n) return;
    n->id = AIC_ID(card);
    n->turn = turn_no();
    n->side = (int16_t)side;
    n->zone = (int16_t)zone;
    n->pos = (int16_t)(ai_deckish(zone) ? pos : -1);
    n->sure = 1;
    n->how = (uint8_t)how;
    g_ai_notes++;
}

/* every note of `observer` in side's zone: shift known deck positions at or past `from` by `by`, or forget them */
static void ai_notes_shift(int observer, int side, int zone, int from, int by, int forget)
{
    int o, u;
    for (o = 0; o < 2; o++)
        for (u = 0; u < AI_UIDS; u++) {
            AiNote *n = &ai_note[observer][o][u];
            if (!n->id || n->side != side || n->zone != zone || n->pos < 0) continue;
            if (forget) n->pos = -1;
            else if (n->pos >= from) n->pos = (int16_t)(n->pos + by);
        }
}

/* a hidden card left side's hidden zone: for `observer` every card noted there may have been it (only those
   without a known position when the observer knows which position it left from, e.g. a draw from the top) */
static void ai_notes_smear(int observer, int side, int zone, int unplaced_only)
{
    int o, u;
    for (o = 0; o < 2; o++)
        for (u = 0; u < AI_UIDS; u++) {
            AiNote *n = &ai_note[observer][o][u];
            if (n->id && n->side == side && n->zone == zone && (!unplaced_only || n->pos < 0)) n->sure = 0;
        }
}

/* Nothing before turn 1: fight setup builds both decks card by card (staging zones, inserts with no remove) and
 * the first live test (2026-11-11) "watched" every card go into the decks, so it knew both deck orders and followed
 * every draw. Setup, the opening hands and mulligans are hidden from the other player anyway. */
static int ai_notes_live(void) { return turn_no() >= 1; }

/* zone_remove (fighter, card, zone): before the card leaves its list */
static void ai_on_remove(uint8_t *fighter, uint8_t *card, int zone)
{
    int side = AIF_SLOT(fighter), index = ai_zone_index(fighter, zone, card), o;
    if (!ai_notes_live()) { ai_rm_card = NULL; return; }
    ai_rm_card = card; ai_rm_side = side; ai_rm_zone = zone; ai_rm_index = index;
    for (o = 0; o < 2; o++) {
        AiNote *n = ai_note_of(o, card);
        ai_rm_followed[o] = 0;
        if (!ai_deckish(zone)) continue;
        /* the top card leaving is public (a draw takes the top); so is a known position */
        if (index == 0 || (n && n->id && n->side == side && n->zone == zone && n->pos == index)) {
            ai_rm_followed[o] = n && n->id && n->side == side && n->zone == zone && n->pos == index;
            ai_notes_shift(o, side, zone, index + 1, -1, 0);
            if (ai_rm_followed[o]) n->pos = -1;
        } else {
            ai_notes_shift(o, side, zone, 0, 0, 1);
        }
    }
}

/* zone_insert (fighter, card, zone, front): after the game put it there; pre_flags = its flags before. Where it came
 * from counts only if zone_remove just took it out of a zone list (a card placed without leaving a list, e.g. at
 * setup or a new token, was never seen anywhere). */
static void ai_on_insert(uint8_t *fighter, uint8_t *card, int zone, int front, uint32_t pre_flags)
{
    int side = AIF_SLOT(fighter), o, pos = -1, from_list = card == ai_rm_card;
    int pre_side = from_list ? ai_rm_side : -1, pre_zone = from_list ? ai_rm_zone : 0;
    uint32_t flags = AIC_FLAGS(card);
    if (from_list) ai_rm_card = NULL;
    if (side > 1 || !ai_notes_live()) return;
    if (ai_deckish(zone)) pos = front ? 0 : ai_zone_count(fighter, zone) - 1;
    for (o = 0; o < 2; o++) {
        AiNote *n = ai_note_of(o, card);
        int seen_before = from_list && pre_zone > 0 && pre_side >= 0 && pre_side <= 1 && ai_visible(o, pre_side, pre_zone, pre_flags);
        int followed = from_list && ai_rm_followed[o];
        if (ai_deckish(zone) && front) ai_notes_shift(o, side, zone, 0, 1, 0);     /* the rest moved down one */
        if (ai_visible(o, side, zone, flags)) {
            ai_note_put(o, card, side, zone, pos, side == o ? AI_SEEN_OWN : AI_SEEN_PUBLIC);
        } else if (seen_before || followed) {
            ai_note_put(o, card, side, zone, pos, AI_SEEN_MOVE);                  /* watched it go there */
        } else if (from_list && pre_zone > 0 && pre_side >= 0 && pre_side <= 1) {   /* some hidden card left */
            ai_notes_smear(o, pre_side, pre_zone, ai_deckish(pre_zone) && ai_rm_index == 0);
            (void)n;
        }
    }
}

/* a reveal (both players) or a look (only `who`): the cards of an act's records (+0x158, 0xB98 each, card +0xD0) */
static void ai_on_shown(uint8_t *act, int who, int how)
{
    uint8_t *g = game(), *recs = *(uint8_t **)(act + 0x158);
    int32_t n = *(int32_t *)(act + 0x14C), i;
    int o;
    if (!recs || n <= 0 || n > 64 || !ai_notes_live()) return;
    for (i = 0; i < n; i++) {
        uint8_t *card = *(uint8_t **)(recs + (size_t)i * 0xB98 + 0xD0), *f;
        int side, zone;
        if (!card) continue;
        side = AIC_SIDE(card);
        zone = AIC_ZONE(card);
        if (side > 1) continue;
        f = rp_fighter(g, side);
        for (o = 0; o < 2; o++)
            if (who < 0 || o == who) ai_note_put(o, card, side, zone, ai_deckish(zone) ? ai_zone_index(f, zone, card) : -1, how);
    }
}

/* shuffled: every known position in that zone is gone (the cards stay noted as in it) */
static void ai_on_shuffle(uint8_t *fighter, int zone)
{
    int o, side = AIF_SLOT(fighter);
    for (o = 0; o < 2; o++) ai_notes_shift(o, side, zone, 0, 0, 1);
}

/* the backstop at each Fan.Notes: whatever `observer` can see right now (face flips, long reveals, missed moves) */
static void ai_notes_scan(int observer)
{
    uint8_t *g = game();
    int s;
    if (!ai_notes_live()) return;
    for (s = 0; s < 2; s++) {
        uint8_t *f = rp_fighter(g, s), *base;
        int32_t n, i;
        if (!f) continue;
        n = *(int32_t *)(f + 0x454);
        base = *(uint8_t **)(f + 0x460);
        if (!base || n <= 0 || n > AI_UIDS) continue;
        for (i = 0; i < n; i++) {
            uint8_t *c = base + (size_t)i * 0xE8, *hf;
            int side = AIC_SIDE(c), zone = AIC_ZONE(c);
            AiNote *note;
            if (side > 1 || zone <= 0 || zone > 35 || !ai_visible(observer, side, zone, AIC_FLAGS(c))) continue;
            note = ai_note_of(observer, c);
            if (note && note->id == AIC_ID(c) && note->side == side && note->zone == zone && note->sure) continue;
            hf = rp_fighter(g, side);
            ai_note_put(observer, c, side, zone, ai_deckish(zone) ? ai_zone_index(hf, zone, c) : -1,
                        side == observer ? AI_SEEN_OWN : AI_SEEN_PUBLIC);
        }
    }
}

/* Fan.Notes(): { {owner, uid, id, side, zone, pos, sure, how, turn}, ... } for the deciding player */
static int fan_notes(lua_State *L)
{
    static const char *const how_names[] = {"", "public", "revealed", "looked", "moved", "own"};
    int side = ai_side(L), o, u, k = 0, scanned = 0;
    if (side < 0 || !g_ai_notes_ok) { l_createtable(L, 0, 0); return 1; }
    GUARDED("ai notes scan", ai_notes_scan(side); scanned = 1);
    (void)scanned;
    l_createtable(L, 64, 0);
    for (o = 0; o < 2; o++)
        for (u = 0; u < AI_UIDS; u++) {
            const AiNote *n = &ai_note[side][o][u];
            if (!n->id) continue;
            l_createtable(L, 0, 9);
            ai_field_int(L, "owner", o);
            ai_field_int(L, "uid", u);
            ai_field_int(L, "id", n->id);
            ai_field_int(L, "side", n->side);
            ai_field_int(L, "zone", n->zone);
            ai_field_int(L, "pos", n->pos);
            ai_field_bool(L, "sure", n->sure);
            l_pushstring(L, n->how < 6 ? how_names[n->how] : "?");
            l_setfield(L, -2, "how");
            ai_field_int(L, "turn", n->turn);
            l_rawseti(L, -2, ++k);
        }
    return 1;
}

/* hooks */
typedef uint64_t (*AiInsertFn)(uint8_t *fighter, uint8_t *card, uint64_t zone, uint64_t front, uint64_t a5);
typedef uint64_t (*AiRemoveFn)(uint8_t *fighter, uint8_t *card, uint64_t zone, uint64_t flag);
typedef uint64_t (*AiActFn)(uint8_t *act);
typedef uint64_t (*AiShuffleFn)(uint8_t *fighter, uint64_t a2, uint64_t zone);
static AiInsertFn ai_insert_orig;
static AiRemoveFn ai_remove_orig;
static AiActFn ai_reveal_orig, ai_look_orig;
static AiShuffleFn ai_shuffle_orig;

static uint64_t ai_insert_hook(uint8_t *fighter, uint8_t *card, uint64_t zone, uint64_t front, uint64_t a5)
{
    uint32_t pre_flags = 0;
    uint64_t r;
    GUARDED("ai notes insert pre", if (card) pre_flags = AIC_FLAGS(card));
    lockleave_on_insert(card, (int)(int16_t)zone);   /* v10.6.144 lockleave.c: a locked card leaving the circles is unlocked */
    r = ai_insert_orig(fighter, card, zone, front, a5);
    if (fighter && card) GUARDED("ai notes insert", ai_on_insert(fighter, card, (int)(int16_t)zone, (int)(uint8_t)front, pre_flags));
    return r;
}

static uint64_t ai_remove_hook(uint8_t *fighter, uint8_t *card, uint64_t zone, uint64_t flag)
{
    if (fighter && card) GUARDED("ai notes remove", ai_on_remove(fighter, card, (int)(int16_t)zone));
    return ai_remove_orig(fighter, card, zone, flag);
}

static uint64_t ai_reveal_hook(uint8_t *act)
{
    uint64_t r = ai_reveal_orig(act);
    if (act) GUARDED("ai notes reveal", ai_on_shown(act, -1, AI_SEEN_REVEAL));
    return r;
}

static uint64_t ai_look_hook(uint8_t *act)
{
    int state = -1, who = -1;
    uint64_t r;
    GUARDED("ai notes look pre", state = *(uint8_t *)(act + 0x11C) ? *(int32_t *)(act + 0x114) : *(int32_t *)(act + 0x110);
                                  who = *(uint16_t *)(act + 0x194));
    r = ai_look_orig(act);
    if (state == 0 && (who == 0 || who == 1)) GUARDED("ai notes look", ai_on_shown(act, who, AI_SEEN_LOOK));
    return r;
}

static uint64_t ai_shuffle_hook(uint8_t *fighter, uint64_t a2, uint64_t zone)
{
    uint64_t r = ai_shuffle_orig(fighter, a2, zone);
    if (fighter) GUARDED("ai notes shuffle", ai_on_shuffle(fighter, (int)(int16_t)zone));
    if (fighter) GUARDED("pr04 history 370", pr04_on_shuffle(fighter, (int)(int16_t)zone));   /* ours pr04.c: deck shuffled by your card */
    return r;
}

static int install_ai_notes(void)
{
    static const uint8_t std15[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18};
    static const uint8_t remove_b[] = {0x40, 0x53, 0x56, 0x41, 0x56, 0x48, 0x83, 0xEC, 0x20, 0x49, 0x0F, 0xBF, 0xC0, 0x48,
                                       0x8B, 0xF1};
    static const uint8_t shuffle_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10, 0x48, 0x89, 0x7C, 0x24, 0x18};
    ai_notes_reset();
    ai_insert_orig = (AiInsertFn)hook("ai notes: zone insert", RVA(0x1401323C0), std15, sizeof std15, (void *)ai_insert_hook);
    ai_remove_orig = (AiRemoveFn)hook("ai notes: zone remove", RVA(0x140136450), remove_b, sizeof remove_b, (void *)ai_remove_hook);
    ai_reveal_orig = (AiActFn)hook("ai notes: reveal", RVA(0x14033A620), std15, sizeof std15, (void *)ai_reveal_hook);
    ai_look_orig = (AiActFn)hook("ai notes: look", RVA(0x1400EB340), std15, sizeof std15, (void *)ai_look_hook);
    ai_shuffle_orig = (AiShuffleFn)hook("ai notes: shuffle", RVA(0x1401370D0), shuffle_b, sizeof shuffle_b, (void *)ai_shuffle_hook);
    g_ai_notes_ok = ai_insert_orig && ai_remove_orig && ai_reveal_orig && ai_look_orig && ai_shuffle_orig;
    return g_ai_notes_ok;
}

/* self test: fake fighters and cards through the event logic */
static uint8_t *t_ai_fighter[2];
static uint8_t *t_ai_card_mem;
static uint8_t *t_ai_game;
static uint8_t *t_ai_card(int owner, int uid) { return t_ai_card_mem + (size_t)(owner * 64 + uid) * 0xE8; }
static void *t_rp_fighter_of_ai(void *handle)          /* g + 0x620 + slot * 0x38 -> the fake fighter */
{
    size_t k = ((uint8_t *)handle - (t_ai_game + 0x620)) / 0x38;
    return k < 2 ? t_ai_fighter[k] : NULL;
}

static void t_ai_place(int side, int zone, uint8_t *card, int front)   /* what the game's remove + insert do */
{
    uint8_t *list = t_ai_fighter[side] + 0x470 + zone * 0x28, **data = *(uint8_t ***)(list + 0x18);
    int32_t *count = (int32_t *)(list + 0xC), i;
    int old_side = *(uint16_t *)(card + 0x0E), old_zone = *(uint16_t *)(card + 0x20);
    uint32_t old_flags = *(uint32_t *)(card + 0x5C);
    if (old_zone) {                                           /* out of its old list */
        uint8_t *ol = t_ai_fighter[old_side] + 0x470 + old_zone * 0x28, **od = *(uint8_t ***)(ol + 0x18);
        int32_t *oc = (int32_t *)(ol + 0xC), j, k;
        ai_on_remove(t_ai_fighter[old_side], card, old_zone);
        for (j = 0; j < *oc && od[j] != card; j++) { }
        for (k = j; k + 1 < *oc; k++) od[k] = od[k + 1];
        if (j < *oc) (*oc)--;
    }
    *(uint16_t *)(card + 0x10) = (uint16_t)old_side;
    *(uint16_t *)(card + 0x22) = (uint16_t)old_zone;
    *(uint16_t *)(card + 0x0E) = (uint16_t)side;
    *(uint16_t *)(card + 0x20) = (uint16_t)zone;
    *(uint32_t *)(card + 0x5C) = (zone == 8 || zone == 16) ? 0 : (zone == 9 || zone == 20) ? 0x40 : 0x62;
    if (front) { for (i = *count; i > 0; i--) data[i] = data[i - 1]; data[0] = card; }
    else data[*count] = card;
    (*count)++;
    ai_on_insert(t_ai_fighter[side], card, zone, front, old_flags);
}

static void self_test_ai_notes(void)
{
    uint8_t *g0 = g_test_game, *g = (uint8_t *)calloc(1, 0x4000);
    RpFighterOfFn fof0 = rp_fighter_of;
    int s, z, i, ok;
    AiNote *n;
    elog("ai notes self test");
    CHECK(g_ai_notes_ok && RVA(0x1401323C0)[0] == 0xFF && RVA(0x140136450)[0] == 0xFF && RVA(0x14033A620)[0] == 0xFF &&
          RVA(0x1400EB340)[0] == 0xFF && RVA(0x1401370D0)[0] == 0xFF, "ai notes: zone insert / remove, reveal, look, shuffle hooks");
    t_ai_card_mem = (uint8_t *)calloc(128, 0xE8);
    for (s = 0; s < 2; s++) {
        t_ai_fighter[s] = (uint8_t *)calloc(1, 0x1000);
        if (t_ai_fighter[s]) {
            *(uint16_t *)(t_ai_fighter[s] + 0x440) = (uint16_t)s;
            for (z = 1; z <= 35; z++) *(uint8_t ***)(t_ai_fighter[s] + 0x470 + z * 0x28 + 0x18) = (uint8_t **)calloc(80, sizeof(void *));
        }
    }
    if (!g || !t_ai_card_mem || !t_ai_fighter[0] || !t_ai_fighter[1]) goto done;
    g_test_game = t_ai_game = g;
    rp_fighter_of = t_rp_fighter_of_ai;
    for (s = 0; s < 2; s++) {                                  /* card pools: 10 cards each */
        *(int32_t *)(t_ai_fighter[s] + 0x454) = 10;
        *(uint8_t **)(t_ai_fighter[s] + 0x460) = t_ai_card(s, 0);
    }
    ai_notes_reset();
    *(int32_t *)(g + 0x33DC) = 0;                              /* fight setup (turn 0), as in the game: */
    for (s = 0; s < 2; s++)
        for (i = 0; i < 10; i++) {                             /* ten cards in each deck, uid i, id 1000 * (side + 1) + i */
            uint8_t *c = t_ai_card(s, i);
            *(uint16_t *)(c + 0x0C) = (uint16_t)s;
            *(int32_t *)(c + 0x18) = 1000 * (s + 1) + i;
            *(int32_t *)(c + 0x1C) = i;
            t_ai_place(s, 15, c, 0);                           /* a public-looking staging zone first */
            t_ai_place(s, 8, c, 0);
        }
    ai_notes_scan(0);
    ai_notes_scan(1);
    ok = 1;
    for (s = 0; s < 2; s++) for (i = 0; i < 10; i++) ok &= !ai_note[0][s][i].id && !ai_note[1][s][i].id;
    CHECK(ok, "ai notes: fight setup (turn 0, decks built through a staging zone) teaches nobody anything (2026-11-11 leak)");
    *(int32_t *)(g + 0x33DC) = 1;                              /* turn 1 */
    ai_notes_scan(0);
    CHECK(!ai_note[0][1][0].id && !ai_note[1][1][0].id && !ai_note[0][0][3].id,
          "ai notes: nobody knows a deck card at the start, not even its owner");
    /* the opponent (side 1) drive checks its top card (uid 0) and puts it into hand */
    t_ai_place(1, 13, t_ai_card(1, 0), 0);
    n = &ai_note[0][1][0];
    CHECK(n->id == 2000 && n->zone == 13 && n->sure && n->how == AI_SEEN_PUBLIC, "ai notes: a drive check is seen (trigger zone)");
    t_ai_place(1, 9, t_ai_card(1, 0), 0);
    CHECK(n->id == 2000 && n->zone == 9 && n->sure && n->how == AI_SEEN_MOVE && ai_note[1][1][0].how == AI_SEEN_OWN,
          "ai notes: ...and remembered in the opponent's hand; its owner knows it as its own");
    /* it draws (top = uid 1): unknown to me; its owner sees it */
    t_ai_place(1, 9, t_ai_card(1, 1), 0);
    CHECK(!ai_note[0][1][1].id && ai_note[1][1][1].id == 2001 && n->sure, "ai notes: a draw stays hidden, the known card stays sure");
    /* an unseen card goes from its hand to the bottom of its deck: my hand note may be that card */
    t_ai_place(1, 8, t_ai_card(1, 1), 0);
    CHECK(n->zone == 9 && !n->sure && !ai_note[0][1][1].id, "ai notes: a hidden card leaving the hand makes my hand notes unsure");
    /* it reveals the card in its hand (search / reveal effect) */
    *(uint32_t *)(t_ai_card(1, 0) + 0x5C) |= 0x20;
    ai_notes_scan(0);
    CHECK(n->sure && n->id == 2000 && n->zone == 9, "ai notes: shown again -> sure again (scan)");
    /* I look at my own top two cards (uids 0 and 1: my deck is still 0..9) */
    *(uint32_t *)(t_ai_card(0, 0) + 0x5C) |= 0x40;
    *(uint32_t *)(t_ai_card(0, 1) + 0x5C) |= 0x40;
    ai_notes_scan(0);
    CHECK(ai_note[0][0][0].pos == 0 && ai_note[0][0][1].pos == 1 && ai_note[0][0][0].how == AI_SEEN_OWN && !ai_note[1][0][0].id,
          "ai notes: my looked-at top cards with their positions; my opponent learns nothing");
    /* I draw the top card: the known second card is now on top */
    t_ai_place(0, 9, t_ai_card(0, 0), 0);
    CHECK(ai_note[0][0][0].zone == 9 && ai_note[0][0][1].pos == 0, "ai notes: a draw moves the known positions up");
    /* a card goes on top of my deck: the known one moves down */
    t_ai_place(0, 8, t_ai_card(0, 0), 1);
    CHECK(ai_note[0][0][1].pos == 1 && ai_note[0][0][0].pos == 0 && ai_note[0][0][0].zone == 8, "ai notes: put on top shifts positions");
    /* shuffle: positions gone, the cards stay noted in the deck */
    ai_on_shuffle(t_ai_fighter[0], 8);
    CHECK(ai_note[0][0][1].pos == -1 && ai_note[0][0][1].zone == 8 && ai_note[0][0][0].pos == -1, "ai notes: a shuffle forgets positions");
    /* the opponent calls the known card from hand: public, still followed */
    t_ai_place(1, 3, t_ai_card(1, 0), 0);
    CHECK(n->zone == 3 && n->sure && n->how == AI_SEEN_PUBLIC, "ai notes: a call from hand is seen");
    ok = 1;
    /* a card placed into the opponent's hand without leaving a zone list (new token / setup-style insert) */
    ai_rm_card = NULL;
    *(uint32_t *)(t_ai_card(1, 5) + 0x5C) = 0x40;
    ai_on_insert(t_ai_fighter[1], t_ai_card(1, 5), 9, 0, 0x62);
    CHECK(!ai_note[0][1][5].id && ai_note[1][1][5].id == 2005, "ai notes: a card that left no zone list was not watched (owner sees it)");
    *(uint32_t *)(t_ai_card(1, 5) + 0x5C) = 0;
    for (i = 0; i < 10; i++) ok &= !ai_note[0][1][i].id || i == 0;
    CHECK(ok, "ai notes: I never learned an opponent card I did not see");
    ai_fight_reset();
    CHECK(!ai_note[0][1][0].id && !ai_note[0][0][1].id, "ai notes: fight reset forgets everything");
done:
    rp_fighter_of = fof0;
    g_test_game = g0;
    for (s = 0; s < 2; s++) {
        if (t_ai_fighter[s]) for (z = 1; z <= 35; z++) free(*(uint8_t ***)(t_ai_fighter[s] + 0x470 + z * 0x28 + 0x18));
        free(t_ai_fighter[s]);
        t_ai_fighter[s] = NULL;
    }
    free(t_ai_card_mem);
    free(g);
}

/* ---- install ------------------------------------------------------------------------------------------------- */

static void install_ai_bridge(void)
{
    static const uint8_t reg_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10, 0x57, 0x48, 0x83, 0xEC, 0x20};
    static const uint8_t load_b[] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x30, 0x48, 0x8B, 0xD9, 0x4D, 0x63, 0xC0, 0x48, 0x8B,
                                     0x49, 0x28};
    static const uint8_t pcall_b[] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x30, 0x48, 0x8B, 0xD9, 0x48, 0x8B, 0x49, 0x40, 0x48,
                                      0x85, 0xC9};
    static const uint8_t resume_b[] = {0x48, 0x89, 0x5C, 0x24, 0x20, 0x44, 0x89, 0x44, 0x24, 0x18, 0x55, 0x56, 0x41, 0x54,
                                       0x41, 0x56, 0x41, 0x57, 0x48, 0x83, 0xEC, 0x20};
    int safe_load = 0;
    l_gettop = (int (*)(lua_State *))RVA(0x140290110);
    l_settop = (void (*)(lua_State *, int))RVA(0x140290E30);
    l_type = (int (*)(lua_State *, int))RVA(0x1402912C0);
    l_tolstring = (const char *(*)(lua_State *, int, size_t *))RVA(0x1402910D0);
    l_toboolean = (int (*)(lua_State *, int))RVA(0x140291050);
    l_tointegerx = (int64_t (*)(lua_State *, int, int *))RVA(0x140291080);
    l_pushnil = (void (*)(lua_State *))RVA(0x140290730);
    l_pushinteger = (void (*)(lua_State *, int64_t))RVA(0x140290670);
    l_pushboolean = (void (*)(lua_State *, int))RVA(0x140290560);
    l_pushlstring = (const char *(*)(lua_State *, const char *, size_t))RVA(0x1402906B0);
    l_pushstring = (const char *(*)(lua_State *, const char *))RVA(0x140290770);
    l_createtable = (void (*)(lua_State *, int, int))RVA(0x14028FC50);
    l_setfield = (void (*)(lua_State *, int, const char *))RVA(0x140290C40);
    l_rawseti = (void (*)(lua_State *, int, int64_t))RVA(0x140290AA0);
    l_pushcclosure = (void (*)(lua_State *, LuaCFn, int))RVA(0x140290580);
    l_setglobal = (void (*)(lua_State *, const char *))RVA(0x140290C70);
    l_getallocf = (void *(*)(lua_State *, void **))RVA(0x14028FE80);
    l_loadbufferx = (int (*)(lua_State *, const char *, size_t, const char *, const char *))RVA(0x1402923B0);
    ai_reg_orig = (AiRegFn)hook("ai bridge: Fan table", RVA(0x140188110), reg_b, sizeof reg_b, (void *)ai_reg_hook);
    if (!ai_reg_orig) { elog("ai bridge: OFF (the Lua state builder is not where expected)"); return; }
    if (sl_lua_load_orig) {                     /* sealed.c detours the loader: its detour calls ours */
        sl_lua_load_orig = (SlLuaLoadFn)ai_chunk_load;
        safe_load = 1;
    } else if (hook("ai bridge: chunk load", RVA(0x1402B4D60), load_b, sizeof load_b, (void *)ai_chunk_load)) {
        safe_load = 1;
    }
    ai_pcall_orig = (AiPcallFn)hook("ai bridge: chunk errors", RVA(0x1402B4CB0), pcall_b, sizeof pcall_b, (void *)ai_pcall_hook);
    ai_resume_orig = (AiResumeFn)hook("ai bridge: decision errors", RVA(0x14029A560), resume_b, sizeof resume_b,
                                      (void *)ai_resume_hook);
    g_ai_ok = 1;
    elog("ai bridge: installed (Fan table; safe script load %s, error log %s/%s, notebook %s)", safe_load ? "on" : "OFF",
         ai_pcall_orig ? "chunks" : "-", ai_resume_orig ? "decisions" : "-", install_ai_notes() ? "on" : "OFF");
}

/* ---- self test ----------------------------------------------------------------------------------------------- */

static void self_test_ai_bridge(void)
{
    static const char table[] =
        "V 1 2 3\n"
        "C 100 3 13000 0 0 0 1 1 1 0 1 92 0 0 2 0\n"
        "A 0 2 1 1 0 0 0 0 1 0 0 1 3 0 0 0 1 0 1 1 1 0 0 1 1 10000 0 2162688 1\n"
        "A 1 3 1 1 0 0 0 0 0 0 0 0 1 0 1 2 1 0 0 1 5 1 0 1 0\n"
        "C 205 0 5000 10000 1 0 0 1 2 0 1 0 0 0 1 1\n"
        "A 0 5 0 0 0 0 0 0 0 0 0 0 0\n";
    const AiCard *c;
    AiKv *kv;
    int i, ok;
    elog("ai bridge self test");
    CHECK(g_ai_ok && ai_reg_orig && RVA(0x140188110)[0] == 0xFF, "ai bridge: Fan table hook on the Lua state builder 0x140188110");
    CHECK((sl_lua_load_orig == (SlLuaLoadFn)ai_chunk_load) || RVA(0x1402B4D60)[0] == 0xFF,
          "ai bridge: safe chunk load (through sealed.c's detour or its own)");
    CHECK(ai_pcall_orig && ai_resume_orig && RVA(0x1402B4CB0)[0] == 0xFF && RVA(0x14029A560)[0] == 0xFF,
          "ai bridge: chunk and decision error hooks");
    /* card table */
    CHECK(ai_cards_parse(table) && ai_cards_n == 2 && ai_a_n == 3, "ai bridge: card table parses (2 cards, 3 abilities)");
    ai_cards_loaded = 1;
    c = ai_card(100);
    CHECK(c && ai_pool[c->c + 2] == 13000 && c->n_a == 2 && ai_a_len[c->first_a] == 29 && ai_a_len[c->first_a + 1] == 25,
          "ai bridge: card 100 = power 13000, two abilities of 29 / 25 numbers");
    c = ai_card(205);
    CHECK(c && ai_pool[c->c + 15] == 1 && c->n_a == 1 && !ai_card(101) && !ai_card(0) && !ai_card(206),
          "ai bridge: card 205 hard-coded flag, missing ids give nothing");
    CHECK(!ai_cards_parse("V 1 1 0\nC 1 2 3\n") && !ai_cards_parse("V 2 0 0\n") && !ai_cards_parse("V 1 2 0\nC 1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0\n"),
          "ai bridge: short C line, other format, wrong counts are refused");
    ai_cards_free();
    ai_cards_loaded = 0;
    CHECK(ai_can_use(0, 1, 0, 0, 1, 0) == -1 && ai_can_use(2, 1, 0, 0, 1, 0) == -1 && ai_can_use(0, 99, 0, 0, 0, 0) == -1
          && ai_can_use(0, 1, 0, 0, 0, 9) == -1,
          "ai bridge: Fan.CanUse cannot tell without a fight (and never faults on bad arguments)");
    /* memory */
    ai_mem_clear();
    ok = ai_mem_set(0, "plan", "abc", 3) && ai_mem_set(1, "plan", "x\0y", 3) && ai_mem_set(0, "plan", "defg", 4);
    kv = ai_mem_find(0, "plan");
    CHECK(ok && kv && kv->len == 4 && memcmp(kv->val, "defg", 4) == 0 && ai_mem_find(1, "plan")->len == 3 &&
          ai_mem_find(1, "plan")->val[1] == 0 && ai_mem_bytes[0] == 8, "ai bridge: memory per slot, binary values, replace");
    ok = ai_mem_set(0, "plan", NULL, 0);
    CHECK(ok && !ai_mem_find(0, "plan") && ai_mem_n[0] == 0 && ai_mem_bytes[0] == 0 && !ai_mem_set(2, "k", "v", 1),
          "ai bridge: delete, slots 0-1 only");
    for (i = 0, ok = 1; i < AI_MEM_KEYS; i++) {
        char k[16];
        sprintf_s(k, sizeof k, "k%d", i);
        ok &= ai_mem_set(0, k, "1", 1);
    }
    CHECK(ok && !ai_mem_set(0, "one more", "1", 1) && ai_mem_set(0, "k7", "22", 2), "ai bridge: key limit, replacing still works");
    {
        char *big = (char *)malloc(AI_MEM_BYTES);
        CHECK(big && !ai_mem_set(1, "big", big, AI_MEM_BYTES) && ai_mem_set(1, "half", big, AI_MEM_BYTES / 2),
              "ai bridge: byte limit per slot");
        free(big);
    }
    ai_fight_reset();
    CHECK(ai_mem_n[0] == 0 && ai_mem_n[1] == 0 && ai_mem_bytes[1] == 0, "ai bridge: fight reset clears the memory");
    self_test_ai_notes();
}
