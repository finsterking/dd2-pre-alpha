"""Fan fighters 47-57 (mods/fighters) for the Switch build; bake.py calls files() and tables().
Art: the PC files of each fighter (portrait bundle ui/adv/chf, HUD / cut-in bundles, deck Fighter tile, VS picture) and
the fighters mod's fightmenu sheet (sprites past 0xB8 + 57: navigator pictures read 0xB8 + character with no bound, so
the retail sheet would be read past its end), every texture page converted to a Switch XTX laid out like a retail page
of the same size (xtx.to_switch_pages; checked: a retail PC portrait bundle converts to the retail Switch bundle byte for
byte). Tables: the fighters mod's, minus character 61 (needs lists past 58) and minus the fan fighters' CPU decks (their
recipes are not in the Switch deck tables). Voices: none (the Switch voices live in VG3.bfsar); the code mod
(switch_codemod fighters.cpp) silences them, places the cut-ins and adds the fighters to the deck Fighter list, and
only while ui/adv/chf/47 is in the RomFS."""
import copy, os, struct, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'donor_modtool')]
import comp, lpkg, tbb, xtx  # noqa: E402

GAME = HERE.parents[2]
MOD = GAME / 'Modding Stuff/source/mods/fighters'
RES = MOD / 'resources'
IDS = list(range(47, 58)) + [61]          # 61 Reverse Kai: 1-57 + 61 = 58 navigator rows, the game's limit
KEEP = set(range(1, 58)) | {61}
SHARED = GAME / 'Modding Stuff/source/mods/shared/resources'
SUPPLY_DECKS = ['table/common/supply/supply_list.tbb', 'table/shop/shop_buy.tbb']   # section 1 = the shop's decks
RECIPES = ['table/common/deck_recipe/deck_recipe_standard.tbb', 'table/common/deck_recipe/deck_recipe_vintage.tbb']
FAN_RECIPES = {247, 170, 173, 292, 296, 290, 291}   # the fan CPU decks the self check looks at (Chrono; Ren; Misaki; Reverse Kai)
# our AI 0099 (vintage CPUs on the retail 0099 hang on a stand trigger) + its card table go with the CPU decks
AI = ['lua/fight_ai/fight_ai_0099.bla', 'lua/fight_ai/fight_ai_var_0099.bla']
ART = ['ui/adv/chf/{n:02d}/ch_{n:02d}_pk.cmp', 'ui/character/cutin_chara/{n:02d}/chara_{n:02d}_pk.cmp',
       'ui/character/cutin_face/{n:02d}/ch_{n:02d}_pk.cmp', 'ui/character/status_face/{n:02d}/ch_{n:02d}_pk.cmp',
       'ui/supply/chr_acce/chara/chr_acce_{n:02d}.tpc', 'ui/vs/vs_char_{n:02d}.tpc']
SHEET = ['ui/menu/fightmenu/fightmenu.gtx', 'ui/menu/fightmenu/fightmenu.tpc']
BUNDLED = ['table/menu/fighters_note/fighters_note.tbb', 'table/achievement/achievement.tbb',
           'table/common/chara_color/chara_color.tbb']
LOOSE = ['table/fight/fight_voice/fight_voice.tbb']
NAMES = ['table/common/common.mbb'] + [f'language/{l}/table/common/common.mbb' for l in ('en', 'zhch', 'zhtw')]
RECIPE_FIELDS = range(7, 11)     # achievement section 1 row: 12 u16, recipe ids at +0xE..+0x14


class Templates:
    """one-page retail Switch textures by size, from the RomFS dump"""
    def __init__(self, sw_root):
        self.root, self.by_size = Path(sw_root), None

    def _scan(self):
        self.by_size = {}
        files = [next((self.root / f'ui/card/D-BT01/{s}').glob('*.tpc')) for s in (256, 512)]
        files += [next((self.root / 'ui/cardillust/D-BT01/1024').glob('*.tpc'))]
        files += sorted((self.root / 'ui/adv/ch').rglob('*.cmp'))
        for f in files:
            data = f.read_bytes()
            for t in ([d for n, d in comp.Bundle(data).members if n.endswith('.tpc')] if f.suffix == '.cmp' else [data]):
                u = xtx.unlcd1(t)
                if struct.unpack_from('<I', u, 4)[0] != 1:
                    continue
                _, size, w, h = xtx._xtx_image(bytearray(u))
                if size == w * h * 4:
                    self.by_size.setdefault((w, h), u)

    def __call__(self, w, h):
        if self.by_size is None:
            self._scan()
        if (w, h) not in self.by_size:   # no retail page of that size: the header made from one (checked equal to retail)
            self.by_size[(w, h)] = xtx.sized_template(self.by_size[min(self.by_size)], w, h)
        return self.by_size[(w, h)]


def convert(data, templates):
    if data[:4] == b'COMP':
        b = comp.Bundle(data)
        for name, d in list(b.members):
            if name.endswith('.tpc'):
                b.replace(name, xtx.to_switch_pages(d, templates))
        return b.build()
    return xtx.to_switch_pages(data, templates) if data[:4] in (b'2NBF', b'LCD1') else data


def files(sw_root):
    """(path, Switch bytes) for every art file of the fighters and the fightmenu sheet"""
    from bake import mod_assets
    assets, templates = mod_assets(MOD), Templates(sw_root)
    for n in IDS:
        for pat in ART:
            path = pat.format(n=n)
            blob = assets.get(lpkg.path_hash(path))
            if blob is None:
                raise FileNotFoundError(f'fighters mod has no {path}')
            yield path, convert(blob, templates)
    for path in SHEET:
        yield path, convert((RES / path).read_bytes(), templates)


def card_key(row):
    """what a stand-in card must share: card type, grade, trigger power (master row 0x3C, 0x3D, 0x44)"""
    return row[0x3C], row[0x3D], struct.unpack_from('<I', row, 0x44)[0]


def cpu_recipes(retail_of, master_rows):
    """the PC shared deck_recipe tables, row for row (a shop trial deck's index is 100 + its recipe ROW): the fan fighters'
    CPU decks and the shop trial decks. A card the Switch build lacks (needs the PC engine) becomes more copies of a card
    of the same deck with the same type, grade and trigger (max 4), else a card of that kind and clan (else any clan) from
    the card list; also where the recipe row names it (shown card, first vanguard, ride deck).
    -> ({path: bytes}, our recipe ids, report)"""
    out, added, report = {}, set(), []
    pc_rows = {}   # every mod card's master row (a card the Switch build lacks is described by its PC row)
    for f in GAME.glob('Modding Stuff/source/mods/*/compiled/card_rows.bin'):
        d = f.read_bytes()
        pc_rows.update({struct.unpack_from('<I', d, k)[0]: d[k:k + 172] for k in range(0, len(d), 172)})
    pc_rows.update(master_rows)
    by_kind = {}
    for i, r in sorted(master_rows.items()):
        by_kind.setdefault(card_key(r), []).append(i)
    clan_of = lambda r: struct.unpack_from('<I', r, 0x2C)[0]
    for path in RECIPES:
        mine, retail = tbb.Tbb((SHARED / path).read_bytes()), tbb.Tbb(retail_of(path))
        retail_rows = set(retail.sections[0].rows)
        assert mine.sections[0].rows[:len(retail.sections[0].rows)] == retail.sections[0].rows, f'{path}: retail rows changed'
        for k, row in enumerate(mine.sections[0].rows):
            if row in retail_rows:
                continue
            v = list(struct.unpack_from('<18H', row))
            deck = [list(struct.unpack('<HH', r)) for r in mine.sections[1 + k].rows]
            subs = {}
            for c in [c for c, _ in deck if c not in master_rows]:
                n = next(n for cc, n in deck if cc == c)
                for e in deck:
                    if e[0] in master_rows and card_key(master_rows[e[0]]) == card_key(pc_rows[c]) and e[1] < 4 and n:
                        take = min(n, 4 - e[1])
                        e[1] += take
                        n -= take
                        subs.setdefault(c, e[0])
                if n:   # no room in the deck: a card of that kind, same clan first
                    kind = by_kind.get(card_key(pc_rows[c]), [])
                    taken = {e[0] for e in deck}
                    pick = next((i for i in kind if clan_of(master_rows[i]) == clan_of(pc_rows[c]) and i not in taken),
                                next((i for i in kind if i not in taken), None))
                    if pick is None:
                        raise SystemExit(f'recipe {v[0]}: no stand-in for card {c} ({n} copies left)')
                    deck.append([pick, n])
                    subs.setdefault(c, pick)
            deck = [e for e in deck if e[0] in master_rows]
            for f in (3, 9, 10, 11, 12):
                if v[f] and v[f] not in master_rows:
                    v[f] = subs.get(v[f]) or next(c for c, _ in deck if card_key(master_rows[c]) == card_key(pc_rows[v[f]]))
            assert sum(n for _, n in deck) == sum(struct.unpack('<HH', r)[1] for r in mine.sections[1 + k].rows)
            mine.sections[0].rows[k] = struct.pack('<18H', *v) + row[36:]
            mine.sections[1 + k].rows = [struct.pack('<HH', c, n) for c, n in deck]
            added.add(v[0])
            if subs:
                report.append(f'recipe {v[0]} (character {v[4]}): {len(subs)} stand-in(s) {subs}')
        if path.endswith('vintage.tbb'):
            place_trial_decks(mine, len(retail.sections[0].rows))
        out[path] = mine.build()
    return out, added, report


def place_trial_decks(t, first):
    """The shop previews a trial deck from recipe ROW deck index - 100 and sells it by recipe id; on PC Ren's CPU recipe
    170 went in after TD11 and moved TD12-TD17 a row (their previews show another deck). Only that preview reads by row
    (CPU list and buying use ids), so our rows are reordered: each trial deck's recipe at its row, the rest in order."""
    sup, buy = tbb.Tbb((SHARED / SUPPLY_DECKS[0]).read_bytes()), tbb.Tbb((SHARED / SUPPLY_DECKS[1]).read_bytes())
    want = {struct.unpack_from('<H', s, 32)[0] - 100: struct.unpack_from('<I', b, 12)[0]
            for s, b in zip(sup.sections[1].rows, buy.sections[1].rows) if struct.unpack_from('<H', s, 32)[0] - 100 >= first}
    rows = [(struct.unpack_from('<H', r)[0], r, t.sections[1 + k]) for k, r in enumerate(t.sections[0].rows)]
    fixed, rest = rows[:first], [x for x in rows[first:] if x[0] not in want.values()]
    by_id = {x[0]: x for x in rows}
    order = []
    for row in range(first, len(rows)):
        order.append(by_id[want[row]] if row in want else rest.pop(0))
    assert not rest and sorted(x[0] for x in order) == sorted(x[0] for x in rows[first:])
    allrows = fixed + order
    t.sections[0].rows = [r for _, r, _ in allrows]
    t.sections[1:] = [s for _, _, s in allrows]


def tables(retail_of, master_rows):
    """(path, bytes): the fighters mod's tables for 47-57 + 61, the fan CPU decks; and a report"""
    out = {}
    t = tbb.Tbb((RES / BUNDLED[0]).read_bytes())
    t.sections[0].rows = [r for r in t.sections[0].rows if (struct.unpack('<I', r)[0] & 0xFFFF) in KEEP]
    out[BUNDLED[0]] = t.build()
    recipes, added, report = cpu_recipes(retail_of, master_rows)
    out.update(recipes)
    t = tbb.Tbb((RES / BUNDLED[1]).read_bytes())
    rows = []
    for r in t.sections[1].rows:
        v = list(struct.unpack('<12H', r))
        if v[0] >= 47:          # fan rows keep index character - 1 (the unlock reads them); decks not on Switch: none
            for f in RECIPE_FIELDS:
                if v[f] not in added:
                    v[f] = 0
        rows.append(struct.pack('<12H', *v))
    t.sections[1].rows = rows
    out[BUNDLED[1]] = t.build()
    for path in BUNDLED[2:] + LOOSE + NAMES + AI:
        out[path] = (SHARED if path in AI else RES).joinpath(path).read_bytes()
    return out, report


if __name__ == '__main__':
    # self-check of the tables, against the built Switch master
    import bake
    arc = lpkg.Archive(str(GAME / 'app'))
    jp = dict(comp.Bundle(arc.read(arc.by_path(bake.BUNDLES[0]))).members)
    retail = lambda p: arc.read(arc.by_path(p)) if arc.by_path(p) else jp[p]
    m = tbb.Tbb((GAME / 'Modding Stuff/output/switch/DD2 Mod Cards/romfs/app' / bake.MASTER).read_bytes())
    rows = {struct.unpack_from('<I', r)[0]: r for r in m.sections[0].rows}
    t, report = tables(retail, rows)
    print('\n'.join(report))
    nav = [struct.unpack('<I', r)[0] & 0xFFFF for r in tbb.Tbb(t[BUNDLED[0]]).sections[0].rows]
    assert len(nav) == 58 and 61 in nav and not set(nav) - KEEP, nav
    ach = [struct.unpack('<12H', r) for r in tbb.Tbb(t[BUNDLED[1]]).sections[1].rows]
    assert [v[0] for v in ach[46:61]] == list(range(47, 62)), 'fan rows moved'
    listed = {v[f] for v in ach if v[0] >= 47 for f in RECIPE_FIELDS} - {0}
    for path in RECIPES:
        rt = tbb.Tbb(t[path])
        assert len(rt.sections) == 1 + len(rt.sections[0].rows)
        for k, r in enumerate(rt.sections[0].rows):
            if struct.unpack_from('<H', r)[0] in FAN_RECIPES:
                v = struct.unpack_from('<18H', r)
                deck = [struct.unpack('<HH', x) for x in rt.sections[1 + k].rows]
                assert all(c in rows for c, _ in deck) and all(v[f] in rows for f in (3, 9, 10, 11, 12) if v[f]), v[0]
                print(f'  recipe {v[0]}: {sum(n for _, n in deck)} cards, max {max(n for _, n in deck)} copies')
    print('tables ok: navigators', len(nav), '; CPU decks listed', sorted(listed))
