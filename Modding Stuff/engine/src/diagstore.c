/* ---- ability-store diagnostics (only in a build with /DVG_DIAG_STORE; the normal engine does not have it) ------
 * 2026-11-02, Argo Siren, Calliopeia DZ-BT07/013 #2: with Strait Scale Dragon DZ-BT10/014 in play, paying the
 * {EB:3} still ran step 2 ("bind one", condition 308 = NOT a record of type 0x31 in the ability store) after
 * step 1 bound two. The store = game+0x6B0+0xD80 (+0x17C0 list: +0xC count, +0x10 capacity 256, +0x18 records);
 * FightActEnergyBlast 0x1400e7b40 writes type 0x31 there; 0x14014c350 clears it when an ability starts resolving.
 * Logs, to vgdd2_engine.log, for playing the user's replay:
 *   - every clear (caller's return address, records it held, turn/phase);
 *   - every record appended to the store (type, source card id, flags, count before/after; DROPPED when full);
 *   - every condition 308 result.
 * Build: cl ... /DVG_DIAG_STORE into a separate folder (never over engine/dinput8.dll: the DLL's hash is part of
 * the online fingerprint), copy it into the game, play the replay, then copy the normal DLL back. */
#ifdef VG_DIAG_STORE
static int g_ds_lines;
#define DS_MAX_LINES 40000
#define DS_LOG(...) do { if (g_ds_lines++ < DS_MAX_LINES) elog(__VA_ARGS__); } while (0)

static uint8_t *ds_store(void)
{
    uint8_t *g = game();
    return g ? g + 0x6B0 + 0x2540 : NULL;
}

static void ds_where(char *buf, size_t n)
{
    uint8_t *g = game();
    _snprintf_s(buf, n, _TRUNCATE, "turn %d phase %d", g ? *(int32_t *)(g + 0x33DC) : -1,
                g ? *(int32_t *)(g + 0x33E0) : -1);
}

/* history_append hook: list, the record, the list's count before the original ran */
static void ds_hist(uint8_t *list, uint8_t *rec, int before)
{
    char w[48];
    int after;
    if (!list || list != ds_store() || !rec) return;
    after = *(int32_t *)(list + 0xC);
    ds_where(w, sizeof w);
    DS_LOG("store diag: +type 0x%x (n %u) src card %u owner %u flags 0x%x abil %p  count %d -> %d / cap %d%s (%s)",
           *(uint16_t *)rec, *(uint16_t *)(rec + 2), *(uint32_t *)(rec + 8) & 0x7FFFFFFFu, *(uint16_t *)(rec + 0xC),
           *(uint32_t *)(rec + 0xBC8), *(void **)(rec + 0xBD0), before, after, *(int32_t *)(list + 0x10),
           after == before ? (before >= *(int32_t *)(list + 0x10) ? "  DROPPED (full)" : "  merged") : "", w);
}

static void ds_clear_cb(Regs *r)
{
    uint8_t *ctx = (uint8_t *)r->rcx, *g = game();
    char w[48];
    uint64_t ret = r->rsp ? *(uint64_t *)r->rsp : 0;
    if (!g || ctx != g + 0x6B0 + 0xD80) return;
    rb_resolution_start();   /* v10.6.60: retirebatch.c's own hook at this address is left out in this build */
    ds_where(w, sizeof w);
    DS_LOG("store diag: CLEAR from 0x%llx (exe 0x%llx), held %d records (%s)", (unsigned long long)ret,
           (unsigned long long)(ret - (uint64_t)RVA(0x140000000) + 0x140000000ull), *(int32_t *)(ctx + 0x17CC), w);
}

static void ds_cond(void *ctx, uint8_t r)
{
    uint8_t *s = ds_store();
    char w[48];
    ds_where(w, sizeof w);
    DS_LOG("store diag: condition 308 (no EB record) -> %u, store count %d, player %u (%s)", r,
           s ? *(int32_t *)(s + 0xC) : -1, ctx ? *(uint16_t *)((uint8_t *)ctx + 4) : 0xFFFF, w);
}

static void install_diag_store(void)
{
    static const uint8_t clr[] = {0x40, 0x53, 0x41, 0x56, 0x41, 0x57, 0x48, 0x83, 0xec, 0x20,
                                  0x48, 0x8b, 0xd9, 0x48, 0x89, 0x6c, 0x24, 0x40};
    mid_hook("store diag clear", RVA(0x14014c350), clr, sizeof clr, ds_clear_cb);
    elog("store diag: ON (ability store clears, appends, condition 308)");
}
#endif
