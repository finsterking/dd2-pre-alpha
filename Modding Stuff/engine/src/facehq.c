/* ---- v10.6.78: Dear Days 1's 1024px card faces show at the normal card size ------------------------------------------
 * #included from vgdd2_engine.c.
 *
 * The package ships Dear Days 1's sharper 1024px faces for the cards Dear Days 2 kept unchanged (modding/dd1faces.py;
 * they replace the 512px files ui/card/<SET>/512/... and language/xx/ui/card/<SET>/512/...). The UI sizes a card
 * sprite from its texture's width / height (+0x11C / +0x120 of the texture object), so a 1024px face would draw twice
 * as large and be clipped to its top-left quarter. After a texture is created on the GPU (at the full 1024px), a
 * 1024x1024 texture whose path starts with "ui/card/" (+0x70) or "language/xx/ui/card/" (+0x7C) now reports 512x512:
 * it lays out like a normal face and keeps its detail.
 *
 * This is what modtool's exe patch (exepatch.py, a code cave called from the same three places) did; the engine does
 * it now so players need no patched exe. The three texture load wrappers (texture vtable slots 4, 5, 8) end with
 *     movzx eax, al ; mov [rbx+0xF8], eax ; mov al, 1 ; add rsp, 0x20 ; pop rbx ; ret      (17 bytes, rbx = texture)
 * and get a mid hook there. An exe that already has the patch (call into the cave) is left alone: it does the same. */

#define FH_W 0x11C
#define FH_H 0x120

static const uint64_t g_fh_sites[3] = {0x1404865d6, 0x14048660c, 0x140486744};
static int g_fh_hooked, g_fh_in_exe;
static volatile LONG g_fh_count;

/* the texture object's path text is inline: +0x70 "ui/card/..." or +0x70 "language/en/" then +0x7C "ui/card/..." */
static int fh_is_card_face(const uint8_t *tex)
{
    return memcmp(tex + 0x70, "ui/card/", 8) == 0 || memcmp(tex + 0x7C, "ui/card/", 8) == 0;
}

static void fh_fix(uint8_t *tex)
{
    if (!tex || *(int32_t *)(tex + FH_W) != 1024 || *(int32_t *)(tex + FH_H) != 1024 || !fh_is_card_face(tex)) return;
    *(int32_t *)(tex + FH_W) = 512;
    *(int32_t *)(tex + FH_H) = 512;
    InterlockedIncrement(&g_fh_count);
}

static void fh_cb(Regs *r)
{
    GUARDED("1024px face size", fh_fix((uint8_t *)r->rbx));
}

static void install_face_hq(void)
{
    static const uint8_t tail[17] = {0x0F, 0xB6, 0xC0, 0x89, 0x83, 0xF8, 0x00, 0x00, 0x00, 0xB0, 0x01,
                                     0x48, 0x83, 0xC4, 0x20, 0x5B, 0xC3};
    int i;
    for (i = 0; i < 3; i++) {
        uint8_t *site = RVA(g_fh_sites[i]);
        if (site[0] == 0xE8 && memcmp(site + 5, "\x0F\x1F\x40\x00", 4) == 0 && memcmp(site + 9, tail + 9, 8) == 0) {
            g_fh_in_exe++;                         /* modtool patch-exe: the exe's own cave does it */
            continue;
        }
        if (mid_hook("1024px face size", site, tail, sizeof tail, fh_cb)) g_fh_hooked++;
    }
    elog("v10.6.78 1024px card faces at card size: %d of 3 places hooked%s", g_fh_hooked,
         g_fh_in_exe ? ", the rest already done by the exe patch (modtool patch-exe)" : "");
}

static void self_test_face_hq(void)
{
    uint8_t tex[0x140];
    Regs r;
    elog("v10.6.78 1024px card faces:");
    CHECK(g_fh_hooked + g_fh_in_exe == 3, "all three texture load wrappers covered");
    memset(tex, 0, sizeof tex);
    memset(&r, 0, sizeof r);
    r.rbx = (uint64_t)tex;
    memcpy(tex + 0x70, "ui/card/D-BT01/512/D-BT01_001", 29);
    *(int32_t *)(tex + FH_W) = 1024; *(int32_t *)(tex + FH_H) = 1024;
    fh_cb(&r);
    CHECK(*(int32_t *)(tex + FH_W) == 512 && *(int32_t *)(tex + FH_H) == 512, "ui/card 1024x1024 -> 512x512");
    memset(tex + 0x70, 0, 0x40);
    memcpy(tex + 0x70, "language/en/ui/card/D-BT01/512/D-BT01_001", 41);
    *(int32_t *)(tex + FH_W) = 1024; *(int32_t *)(tex + FH_H) = 1024;
    fh_cb(&r);
    CHECK(*(int32_t *)(tex + FH_W) == 512, "language/en/ui/card 1024 -> 512");
    memset(tex + 0x70, 0, 0x40);
    memcpy(tex + 0x70, "ui/cardillust/D-BT01/1024/D-BT01_001_ILLUST", 43);
    *(int32_t *)(tex + FH_W) = 1024; *(int32_t *)(tex + FH_H) = 1024;
    fh_cb(&r);
    CHECK(*(int32_t *)(tex + FH_W) == 1024, "card illustrations (ui/cardillust) keep 1024");
    memset(tex + 0x70, 0, 0x40);
    memcpy(tex + 0x70, "ui/card/D-BT01/512/D-BT01_002", 29);
    *(int32_t *)(tex + FH_W) = 512; *(int32_t *)(tex + FH_H) = 512;
    fh_cb(&r);
    CHECK(*(int32_t *)(tex + FH_W) == 512 && *(int32_t *)(tex + FH_H) == 512, "a normal 512 face is untouched");
    *(int32_t *)(tex + FH_W) = 1024; *(int32_t *)(tex + FH_H) = 512;
    fh_cb(&r);
    CHECK(*(int32_t *)(tex + FH_W) == 1024, "only square 1024 textures");
    r.rbx = 0;
    fh_cb(&r);
    CHECK(1, "no texture: nothing happens");
}
