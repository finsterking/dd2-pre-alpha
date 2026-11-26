# Super mod AI card tags, extracted from its DLL (2026-11-15)

Offline work only: nothing installed and nothing launched.

## What
The Super mod's `dinput8.dll` (sha1 967706c4…, the same file as `F:\DD2 Super mod\dinput8.dll`) builds a Lua prelude, `local A = { {id,"name",…}, … }`, for its AI on every deck load. The writer is rva 0x234210. Each row is made of:

1. **Dynamic part**: 12 base numbers plus `ty tr sh pw ab pf nk pk gs tf ca ba ox du mt rf gb..gp ga/gz/gq gr so gf ru cr cl trp dv ra dr zr vs`. These come from the game's card struct (`FUN_2b60c3a90`, record +0x3c type, +0x3d grade, +0x40 race, +0x42 trigger, +0x18 ru, +0x50 cr, +0x2c cl, +0x44 trp, +0x30 ra) and from the DLL's text analyser (`DAT_2b714b020`, 0xb8 bytes per deck card). This part is **not extracted yet**.
2. **Static part**: copied from tables inside the DLL. **Extracted.** Verified structurally (table bases, the DLL's own search probes, a decoder test, 0 bad blobs, and every tag name except `at` is read by their AI Lua). It has NOT been diffed against a real prelude, because none is saved anywhere.

## Tool
`tools/vgsim/super_tags.py` reads the DLL directly (no Ghidra needed) and writes:
- `output/super_dll_re/super_tags.json`: per id `{cpid, tags{...}, lua}`
- `output/super_dll_re/super_tags.lua`: `SUPER_TAGS[id] = "<the text the DLL appends>"`

Results: 20,557 ids (1–31,520), 0 undecodable blobs. Test: `python -E -X utf8 -m unittest vgsim.tests.test_super_tags` (3 OK).

## Layout (the full table is in the module docstring)
- T1 (6028 × 0x50): mu sx/sr uc sb sc ts tp lk/lr/lg ul/uf up pr mr mk bz bc dd cd tw, ak[12], rq[6] vk[4] kn[6]
- T2 (1795 × 0x28): cp/ck cw ow/ot xc xu xp qp/qk/qg/qr qn/qn2 x5, plus cs (printed only in the DLL's second mode)
- T3 (4518 × 0xc): rd rv rk rr dz hc hx rp (all 8 printed when any is non-zero)
- cpid (9528 u16 pairs): printed for every card; the card's own id when it has no row
- Blobs A/B/C/D: varint tag streams. Opcodes 1–25 = ax ay pa pb bn at st zs vr bk sw cv sp vg vx vb oq og bw vh vv sa an bp pm. `pm` is a raw rule string such as `"RP=5:0;NW=k100546"`. Blob D falls back to an alias id (ids 899–31520).
- Checks: all 9 tables are strictly sorted and end exactly at their row counts. The DLL's first binary-search probes (T1 0x2bb7, D 0x37ca) match.

## Facts to remember
- These are **Super card ids**, not ours. For example, 14201 (our Raging Form) has no row. Use them with `VGSIM_POOL=super`.
- Print order in a row: base, ty..mt, [rf], [gb..gp], [ga/gz/gq], [gr], [so], [gf], cpid, ru, cr, [cl], [trp], [dv], [ra], T1, ak, T2, T3, [dr], rq/vk/kn, blobs A B C D, [cs], [zr], [vs].

## Next
- Build the dynamic part in vgsim from the Super card DB: base numbers and ty..du from the card fields; the analyser part (`mt`, `dr`, `rf`) needs the analyser decompile in `out/tag_analyser.c`.
- Their AI Lua is ALREADY dumped: `F:\DD2 Super Mod Dataeatures\cpu_ai_lua\dll_0031df80.lua` (9,353 lines) + `dll_0038fbc0.lua` (AF_DeckFix). Run it in vgsim on top of the full prelude.
- The ra+T1+ak+T2+T3+dr chunk must fit in 0x200 bytes or the DLL drops the card's row. Longest static chunk is 180 bytes, so no card is dropped by the static part.
- No duplicate tag names across tables and blobs, so JSON and Lua agree.
