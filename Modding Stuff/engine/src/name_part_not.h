/* English text that holds a name part without being that part (v10.6.134). This game's ModLoader gives mod cards
 * English names, so '"Stark" in its card name' also found "Starker Wind". name_parts_en.c takes a match back when the
 * part is in the card's name ONLY inside one of these texts. Also read by Modding Stuff/tools/mod_pipeline/
 * check_name_parts.py and Modding Stuff/tools/vgsim/carddb.py: keep one {L"part", L"text"} pair per line. */
static const struct { const wchar_t *part, *text; } g_part_not[] = {
    {L"Stark", L"Starker"},                 /* EB08/034 Starker Wind */
    {L"Stark", L"Starkad"},
    {L"Hermit", L"Mystical Hermit"},        /* BT14/044 */
    {L"Phantom", L"Phantom Aria"},          /* D-PR/1234 Phantom Aria Demonic Lady, Flauros */
    {L"Witch", L"Witch Doctor"},            /* BT17/051 Witch Doctor of the Dead Sea, Negrobolt */
    {L"Witch", L"WitchingVibrato"},         /* D-PR/1364 WitchingVibrato, Lifel */
    {L"Land", L"Landing"},                  /* BT11/052 Celestial, Landing Pegasus */
    {L"Land", L"Lands"},                    /* DZ-BT12/064 Call of Deep Lands */
    {L"Land", L"Land Subvert"},             /* DZ-BT12/073 Land Subvert Dragon */
    {L"Amon", L"Diamond"},
    {L"Maple", L"Battle Sister, Maple"},    /* EB07/025; retail part 11 */
    {L"Eva", L"Miracle Pop, Eva"},          /* BT12/018, BT12/S10; retail part 25 */
    {L"Vert", L"Verticalong"},              /* D-PR/1283, D-PR/1284 Verticalong Sorceress; retail part 135 */
    {L"Love", L"Love Means"},               /* D-BT12/EX04 Nino Nakano: \u604b, not \u30e9\u30d6 (collabs part 301, 2026-11-13) */
    {L"Love", L"Love Affair"},              /* D-BT12/EX10 Itsuki Nakano: \u604b */
    {L"Love", L"Lovers"},                   /* EB10/027B / 027W Duo Lovers Singer, Darling: \u89aa\u611b */
    {L"Love", L"Regalia of Love"},          /* EB12/017 Regalia of Love, Cypris: \u611b */
    {L"Love", L"Deity of Love"},            /* G-BT02/058 Deity of Love, Kama: \u611b (vintage_g_bt02, 2026-11-13) */
    {L"Love", L"Love Tempest"},             /* G-BT03/039 Love Tempest, Kisskill Lira: \u611b (vintage_g_bt03, 2026-11-13) */
    {L"Love", L"Pure Love"},                /* G-BT03/043 Succubus of Pure Love: \u7d14\u611b (vintage_g_bt03, 2026-11-13) */
    {L"Love", L"Lovely"},                   /* G-CB01/014 / 015 Duo Lovely Angel / Devil: \u8a98\u60d1 (vintage_g_cb01, 2026-11-13) */
    {L"Love", L"Lover"},                    /* G-CB01/040 Lover of Hearts, Penelotta: \u604b\u4eba (vintage_g_cb01) */
    {L"Love", L"Love Joker"},               /* G-CB01/023B / 023W Duo Love Joker, Chulym: 恋 (vintage_g_cb01, 2026-11-13) */
    {L"Victor", L"Victory"},                /* G-CB01/029 Victory Appeal, Filie: \u5ba3\u6226\u5e03\u544a (vintage_g_cb01) */
    {L"Seal Dragon", L"Maximum Seal Dragon"},   /* G-FC01/038 Nebula Dragon, Maximum Seal Dragon: \u30de\u30ad\u30b7\u30de\u30e0\u30b7\u30fc\u30eb (vintage_g_fc01, 2026-11-13) */
    {L"Chaos", L"Hatred Chaos"},            /* BT10/040 Beast Deity, Hatred Chaos: ケイオス, not カオス (G-BT05 part 454, 2026-11-13) */
    {L"Victor", L"Victoria"},               /* PR/0159 Duo Falling Heart, Victoria: \u30f4\u30a3\u30af\u30c8\u30ea\u30a2 (G-BT01 part 419, 2026-11-13) */
    {L"Gao", L"Gaon"},                     /* BT16/117 Mashing Deletor, Gaon: \u30ac\u30f2\u30f3, not \u7259\u738b (dz_tb_buddyfight part 602, 2026-11-14) */
    {L"Drum", L"War Drum"},                /* BT16/112 War Drum Brawler, Haoka: \u6226\u9f13, not \u30c9\u30e9\u30e0 (dz_tb_buddyfight part 600) */
    {L"Phantom", L"Phantom Stars"},        /* DZ-TB03/028 Titan of Phantom Stars, Astraeus: \u5e7b\u661f, not \u30d5\u30a1\u30f3\u30c8\u30e0 */
    {L"Kiri", L"Kirin"},                   /* G-BT01/025 Soaring Auspicious Beast, Kirin: 麒麟, not キリ (dz_tb_buddyfight part 625, 2026-11-14) */
    {L"David", L"Promising Knight, David"},     /* G-BT03/052: not dz_tb_buddyfight's part 623 David (2026-11-17) */
};
