/* v10.6.10 (2026-10-27): attack animation demo, for a reference video of every attack animation.
 *
 * OFF unless the game folder holds vgdd2_attack_demo.txt when the game starts (nothing is hooked
 * otherwise). With it, the first attack of a fight that hits (no guardian, or through guardians) plays its
 * hit animation again and again with each attack type from the file, "#12  BigSlash Flame" on screen,
 * then the fight goes on normally (once per game start). File: ids and ranges separated by spaces,
 * commas or new lines ("0-147" if none), "gap=700" = ms between two animations. Each start is logged.
 *
 * Attack type = card master +0x58 (eAttackType, names = the eAttackType_* strings of VGDD2.exe, in enum
 * order), read only by card_attack_type 0x140276870, from FightBtlDamageStep state 5 (0x1400d1ba0, case 5
 * of vf38 0x1400d2300). Frame 0 of the state (+0x120 = frames in the state, reset on each state change)
 * builds an anim request (attack type at +0x3C) and queues it: anim_queue 0x14034b060(mgr, kind, req),
 * kind 0 = hit with no guardian, 1 = not hit, 2 = hit through guardians. Later frames wait until
 * 0x14034aa60(anim_mgr(), 1) = 0 (manager idle), then go on (+0x1f8 target index, state 5 or 6).
 * Rewinding +0x120 to 0 queues the animation again; +0x1dc (hit list count, appended on frame 0) is
 * restored after each replay so the list does not grow.
 */

#define AD_FILE "vgdd2_attack_demo.txt"
#define AD_TYPES 148
static const char *const ad_names[AD_TYPES] = {
    "None", "Slash", "Slash_Light", "Slash_Dark", "Slash_Flame", "Slash_BlueFlame", "Slash_Thunder",
    "Slash_Wind", "Slash_Water", "BigSlash", "BigSlash_Light", "BigSlash_Dark", "BigSlash_Flame",
    "BigSlash_BlueFlame", "BigSlash_Thunder", "BigSlash_Wind", "BigSlash_Water", "CrossSlash",
    "CrossSlash_Light", "CrossSlash_Dark", "CrossSlash_Flame", "CrossSlash_Thunder", "CrossSlash_Wind",
    "CrossSlash_Water", "Thrust", "Thrust_Light", "Thrust_Dark", "Thrust_Flame", "Thrust_Thunder",
    "Thrust_Water", "BowArrow", "BowArrow_Light", "BowArrow_Dark", "BowArrow_Flame", "BowArrow_Wind", "Claw",
    "Claw_Light", "Claw_Dark", "Claw_Flame", "Claw_BlueFlame", "Claw_BlueThunder", "Claw_Wind", "Fang",
    "Fang_Light", "Fang_Dark", "CrossClaw", "CrossClaw_Light", "CrossClaw_Dark", "CrossClaw_Flame",
    "CrossClaw_Wind", "Punch", "Kick", "Tackle", "Hammer", "RugbyBall", "Whip", "Gun", "MachineGun",
    "Grenades", "ChemicalExplosion", "Missile", "MissileAndLaser", "Beam", "Beam_Red", "Beam_Blue",
    "Beam_Green", "Beam_Purple", "BigBeam", "BigBeam_Yellow", "BigBeam_Blue", "BigBeam_Green", "BigBeam_Red",
    "BeamSlash", "BeamSlash_Red", "BeamSweepStrafing_Cool", "BeamSweepStrafing_Warm", "FireBall",
    "FireBall_Blue", "FireBall_Dark", "FlameRadiation", "FlameRadiation_Blue", "FlameRadiation_Dark",
    "FirePillar", "FirePillar_Blue", "FirePillar_Dark", "SmallFireBall", "SmallFireBall_Blue",
    "SmallFireBall_Dark", "WildFire", "WildFire_Blue", "WildFire_Dark", "WaterGun", "Geyser", "TidalWave",
    "Bubble", "IceBreath", "IceBlock", "IceCone", "IceNeedle", "WhirlWind", "Cyclone", "GustWind", "Storm",
    "DownBurst", "ThunderBreath", "ThunderBreath_Blue", "ThunderBolt", "ThunderBolt_Blue", "ThunderBlade",
    "ThunderBlade_Blue", "Discharge", "Discharge_Blue", "BigThunderBolt", "BigThunderBolt_Blue", "LightMagic",
    "MagicCircle", "AerialMagicCircle", "BigMagic", "DarkMagic", "DarkFlame", "DarkBullet", "Dependency",
    "DarkSpike", "DarkMagicCircle", "LeafCutter", "Plant", "FlowerGarden", "Sound1", "Sound2", "SoundFlower1",
    "SoundFlower2", "BalloonCharge", "Pumpkin", "EasterEgg", "AnimalPowStamp", "Meteorite", "HeartMeteorite",
    "CrackGround", "BlackRing", "BlackBlade", "BlackThunder", "BlackSpear", "BlackBowArrow",
    "BlackChemicalExplosion", "Handcuffs_Green", "Handcuffs_Blue", "Shuriken", "StarMeteorite"
};

typedef void (*AdStateFn)(uint8_t *step);
typedef void (*AdQueueFn)(void *mgr, int kind, uint8_t *req);
typedef uint8_t (*AdBusyFn)(void *mgr, uint8_t all);
typedef void *(*AdMgrFn)(void);
static AdStateFn ad_state_orig;
static AdQueueFn ad_queue_orig;
static AdBusyFn ad_busy;
static AdMgrFn ad_mgr;
static int ad_ids[512], ad_n, ad_gap = 700;
static volatile LONG ad_pos = -1;          /* index into ad_ids playing now; -1 = not started; ad_n = done */
static int ad_queueing;                    /* our state-5 call: anim_queue sets the attack type */
static ULONGLONG ad_idle_since, ad_done_tick;
static int (*ad_prev_visible)(void);       /* the overlay user before us (replay.c) */
static void (*ad_prev_ui)(void);
static int ad_hooked, ad_overlay;

/* "0-147", "5 9 12", "gap=500" -> ad_ids / ad_gap; returns the number of ids (all 148 if none) */
static int ad_parse(const char *s)
{
    ad_n = 0;
    while (*s) {
        char *end;
        long a, b;
        if (!strncmp(s, "gap=", 4)) {
            a = strtol(s + 4, &end, 10);
            if (end != s + 4 && a >= 0 && a <= 10000) ad_gap = (int)a;
            s = end;
            continue;
        }
        if (*s < '0' || *s > '9') { s++; continue; }
        a = strtol(s, &end, 10);
        b = a;
        s = end;
        if (*s == '-' && s[1] >= '0' && s[1] <= '9') { b = strtol(s + 1, &end, 10); s = end; }
        for (; a <= b && ad_n < (int)(sizeof ad_ids / sizeof ad_ids[0]); a++)
            if (a >= 0 && a < AD_TYPES) ad_ids[ad_n++] = (int)a;
    }
    if (ad_n == 0)
        for (ad_n = 0; ad_n < AD_TYPES; ad_n++) ad_ids[ad_n] = ad_n;
    return ad_n;
}

static void ad_queue_hook(void *mgr, int kind, uint8_t *req)
{
    if (ad_queueing && req) {
        GUARDED("attack demo queue", {
            if (ad_pos < 0 && (kind == 0 || kind == 2)) {
                elog("attack demo: started (real attack type %u, kind %d), %d animations, gap %d ms",
                     *(uint32_t *)(req + 0x3C), kind, ad_n, ad_gap);
                ad_pos = 0;
            }
            if (ad_pos >= 0 && ad_pos < ad_n) {
                int id = ad_ids[ad_pos];
                *(uint32_t *)(req + 0x3C) = (uint32_t)id;
                elog("attack demo: %d/%d  #%d %s", (int)ad_pos + 1, ad_n, id, ad_names[id]);
            }
        });
    }
    ad_queue_orig(mgr, kind, req);
}

/* 1 = handled (the original must not run again this frame) */
static int ad_step(uint8_t *step)
{
    void *mgr;
    ULONGLONG now;
    int32_t hits;
    if (ad_pos >= ad_n) return 0;                                   /* done: normal from now on */
    if (*(uint32_t *)(step + 0x120) == 0) {
        if (ad_pos >= 0) return 0;                                  /* another target: normal */
        ad_queueing = 1;
        ad_state_orig(step);                                        /* the queue hook may start the demo */
        ad_queueing = 0;
        return 1;
    }
    if (ad_pos < 0 || !(mgr = ad_mgr())) return 0;
    if (ad_busy(mgr, 1)) { ad_idle_since = 0; return 1; }
    now = GetTickCount64();
    if (!ad_idle_since) { ad_idle_since = now; return 1; }
    if (now - ad_idle_since < (ULONGLONG)ad_gap) return 1;
    ad_idle_since = 0;
    if (ad_pos + 1 >= ad_n) {
        ad_pos = ad_n;
        ad_done_tick = now;
        elog("attack demo: done, the fight goes on");
        return 0;
    }
    ad_pos++;
    hits = *(int32_t *)(step + 0x1dc);
    *(uint32_t *)(step + 0x120) = 0;
    ad_queueing = 1;
    ad_state_orig(step);
    ad_queueing = 0;
    *(int32_t *)(step + 0x1dc) = hits;
    return 1;
}

static void ad_state_hook(uint8_t *step)
{
    int handled = 0;
    GUARDED("attack demo step", handled = ad_step(step));
    ad_queueing = 0;
    if (!handled) ad_state_orig(step);
}

/* ---- overlay: "#12  BigSlash Flame" while the demo runs (through deckfilter.c's renderer) ---- */

static int ad_visible(void)
{
    LONG p = ad_pos;
    return (p >= 0 && p < ad_n) || (ad_done_tick && GetTickCount64() - ad_done_tick < 2500);
}

static void ad_ui(void)
{
    char num[16], name[64], count[32];
    LONG p = ad_pos;
    int id, i;
    if (p < 0) return;
    if (p >= ad_n) p = ad_n - 1;
    id = ad_ids[p];
    _snprintf_s(num, sizeof num, _TRUNCATE, "#%d", id);
    strcpy_s(name, sizeof name, ad_names[id]);
    for (i = 0; name[i]; i++) if (name[i] == '_') name[i] = ' ';
    _snprintf_s(count, sizeof count, _TRUNCATE, "%ld / %d", (long)p + 1, ad_n);
    df_rect(30, 30, 1000, 150, DF_RGBA(0, 0, 0, 200), DF_RGBA(0, 0, 0, 200));
    df_text(56, 40, 96, num, DF_RGBA(255, 214, 64, 255), 0);
    df_text(276, 58, 66, name, DF_RGBA(255, 255, 255, 255), 0);
    df_text(980, 118, 26, count, DF_RGBA(170, 176, 190, 255), 1);
}

static int ad_ext_visible(void) { return ad_visible() || (ad_prev_visible && ad_prev_visible()); }
static void ad_ext_ui(void)
{
    if (ad_prev_visible && ad_prev_ui && ad_prev_visible()) ad_prev_ui();
    if (ad_visible()) ad_ui();
}

static const uint8_t ad_state_bytes[] = {0x48, 0x89, 0x74, 0x24, 0x18, 0x48, 0x89, 0x7C, 0x24, 0x20, 0x55,
                                         0x41, 0x56, 0x41, 0x57};
static const uint8_t ad_queue_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10,
                                         0x48, 0x89, 0x74, 0x24, 0x18};

static void install_attack_demo(void)
{
    char path[MAX_PATH], buf[4096];
    char *slash;
    FILE *f = NULL;
    size_t n;
    if (!GetModuleFileNameA(NULL, path, MAX_PATH) || !(slash = strrchr(path, '\\'))) return;
    strcpy_s(slash + 1, MAX_PATH - (slash + 1 - path), AD_FILE);
    if (fopen_s(&f, path, "rb") != 0 || !f) return;                 /* no file: the demo stays off */
    n = fread(buf, 1, sizeof buf - 1, f);
    fclose(f);
    buf[n] = 0;
    ad_parse(buf);
    ad_mgr = (AdMgrFn)RVA(0x1400c51e0);
    ad_busy = (AdBusyFn)RVA(0x14034aa60);
    ad_queue_orig = (AdQueueFn)hook("attack demo queue", RVA(0x14034b060), ad_queue_bytes, sizeof ad_queue_bytes,
                                    (void *)ad_queue_hook);
    if (ad_queue_orig)
        ad_state_orig = (AdStateFn)hook("attack demo state", RVA(0x1400d1ba0), ad_state_bytes, sizeof ad_state_bytes,
                                        (void *)ad_state_hook);
    ad_hooked = ad_queue_orig && ad_state_orig;
    if (ad_hooked && df_hooked) {
        ad_prev_visible = df_ext_visible;
        ad_prev_ui = df_ext_ui;
        df_ext_visible = ad_ext_visible;
        df_ext_ui = ad_ext_ui;
        ad_overlay = 1;
    }
    elog("attack demo: %s, %d animations (%s), gap %d ms%s", ad_hooked ? "ON" : "INCOMPLETE", ad_n, AD_FILE, ad_gap,
         ad_overlay ? "" : " (no overlay: no on-screen ids)");
}

static void self_test_attack_demo(void)
{
    int gap = ad_gap;
    uint8_t *call = RVA(0x1400d1cf6), *queue = RVA(0x1400d1e4e);
    CHECK(memcmp(RVA(0x1400d1ba0), ad_state_bytes, sizeof ad_state_bytes) == 0 &&
          memcmp(RVA(0x14034b060), ad_queue_bytes, sizeof ad_queue_bytes) == 0, "attack demo: hook sites as expected");
    CHECK(call[0] == 0xE8 && call + 5 + *(int32_t *)(call + 1) == RVA(0x140276870),
          "attack demo: state 5 reads card_attack_type");
    CHECK(queue[0] == 0xE8 && queue + 5 + *(int32_t *)(queue + 1) == RVA(0x14034b060),
          "attack demo: state 5 calls anim_queue");
    CHECK(RVA(0x140276870)[0x45] == 0x8B && RVA(0x140276870)[0x46] == 0x41 && RVA(0x140276870)[0x47] == 0x58,
          "attack demo: card_attack_type reads master +0x58");
    CHECK(ad_parse("") == AD_TYPES && ad_ids[0] == 0 && ad_ids[AD_TYPES - 1] == AD_TYPES - 1,
          "attack demo: empty file = all 148");
    CHECK(ad_parse("12, 3-5\n146 gap=250 999") == 5 && ad_ids[0] == 12 && ad_ids[1] == 3 && ad_ids[3] == 5 &&
          ad_ids[4] == 146 && ad_gap == 250, "attack demo: ids, ranges, gap");
    ad_gap = gap;
    CHECK(!strcmp(ad_names[12], "BigSlash_Flame") && !strcmp(ad_names[AD_TYPES - 1], "StarMeteorite"),
          "attack demo: names");
}
