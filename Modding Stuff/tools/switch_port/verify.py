"""Read the baked Switch files back: bundles parse, tables agree with each other, every baked card has
text, art and a grant. python -X utf8 verify.py [OUT]"""
import sys, struct, json, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'donor_modtool')]
import comp, tbb, abilities as ab, xtx  # noqa: E402
from bake import BUNDLES, MASTER, TEXTS, ABILITY_HOST, DLC, GAME, NAME_PART_COLUMN  # noqa: E402

out = Path(sys.argv[1] if len(sys.argv) > 1 else GAME / 'Modding Stuff/output/switch/DD2 Mod Cards')
app = out / 'romfs/app'
baked = [l.split('\t') for l in (out / 'cards.txt').read_text(encoding='utf-8').splitlines()]
problems = []
for bundle in BUNDLES:
    b = comp.Bundle((app / bundle).read_bytes())
    for name, data in b.members:
        if name.endswith(('.tbb', '.mbb')):
            tbb.Tbb(data)  # parses
        if (app / name).exists() and (app / name).read_bytes() != data:
            problems.append(f'{bundle}: {name} differs from the loose copy')
master = tbb.Tbb((app / MASTER).read_bytes()).sections[0].rows
ids = [struct.unpack_from('<I', r)[0] for r in master]
code_of = {r[4:24].split(b'\0')[0].decode(): struct.unpack_from('<I', r)[0] for r in master}
if len(ids) != len(set(ids)):
    problems.append('duplicate card ids in master')
mine = {code_of[c]: c for c, _ in baked}
for lang, path in TEXTS.items():
    cols = tbb.Tbb((app / path).read_bytes()).sections
    for cid, code in mine.items():
        if not cols[0].get(cid):
            problems.append(f'{lang}: {code} has no name')
    parts = cols[NAME_PART_COLUMN].strings
    if any(not s for s in parts):
        problems.append(f'{lang}: empty name part slot (crash rule)')
rows = tbb.Tbb((app / ABILITY_HOST).read_bytes()).sections[0].rows
keys = collections.Counter(struct.unpack_from('<II', r) for r in rows)
if any(n > 1 for n in keys.values()):
    problems.append('duplicate (card, ability) keys')
orphans = {k[0] for k in keys if k[0] not in set(ids)}
if orphans:
    problems.append(f'ability rows for unknown cards: {sorted(orphans)[:5]}')
dlc = {struct.unpack_from('<I', r, 4)[0] for r in tbb.Tbb((app / DLC).read_bytes()).sections[0].rows}
no_grant = [c for cid, c in mine.items() if cid not in dlc]
no_art = [c for c in mine.values() if not (app / f'ui/card/{c.split("/")[0]}/512/{c.replace("/", "_")}.tpc').exists()]
# one face decoded back to pixels
c = next(c for c in mine.values() if (app / f'ui/card/{c.split("/")[0]}/512/{c.replace("/", "_")}.tpc').exists())   # retail cards keep Switch art
w, h, px = xtx.switch_pixels((app / f'ui/card/{c.split("/")[0]}/512/{c.replace("/", "_")}.tpc').read_bytes())
print(f'cards in master {len(ids)} (baked {len(mine)}), ability rows {len(rows)}, face {c} {w}x{h} decodes')
print(f"without art {len(no_art)}, without a DLC grant {len(no_grant)}: {sorted(no_grant)[:12]}")
print('problems:', problems or 'none')
json.dump({'no_grant': sorted(no_grant), 'no_art': sorted(no_art)}, open(out / 'verify.json', 'w'), indent=1)

from bake import SUPPLY, SHOP_BUY, SHOP_PACKS, SOLD, FIRST_ROW, PACK_LIST, rate_path  # noqa: E402
sup = tbb.Tbb((app / SUPPLY).read_bytes()).sections[0].rows
pl = tbb.Tbb((app / PACK_LIST).read_bytes()).sections
s7 = tbb.Tbb((app / SHOP_BUY).read_bytes()).sections[7].rows
bad = [f'supply row {k} has index {struct.unpack_from("<H", r, 32)[0]}' for k, r in enumerate(sup) if struct.unpack_from('<H', r, 32)[0] != k]
if len(sup) > 128 or len(pl) != len(sup) or len(s7) != 3 * len(sup):
    bad.append(f'rows {len(sup)}, pack_list sections {len(pl)}, featured rows {len(s7)}')
for k, (code, _) in enumerate(SHOP_PACKS):
    idx = FIRST_ROW + k
    if sup[idx][:32].split(b'\0')[0].decode() != code:
        bad.append(f'row {idx} is not {code}')
    if any(struct.unpack_from('<I', r)[0] not in set(ids) for r in pl[idx].rows):
        bad.append(f'{code}: pack_list card not in master')
    if k < SOLD:
        rt = tbb.Tbb((app / rate_path(code)).read_bytes())
        if not all(s.rows for s in rt.sections) or any(struct.unpack_from('<I', r)[0] not in set(ids) for s in rt.sections for r in s.rows):
            bad.append(f'{code}: rate file empty section or unknown card')
        if any(struct.unpack_from('<I', s7[3 * idx + j])[0] not in set(ids) for j in range(3)):
            bad.append(f'{code}: featured card not baked')
        for pre in ('', 'language/en/'):
            for f in ('logo_pack_language/%s_LogoPack.tpc', 'list_pack_language/%s_ListPack.tpc'):
                if not (app / pre / 'ui/supply/card_pack_language' / (f % code)).exists():
                    bad.append(f'{code}: no {pre}{f % code}')
# shop trial decks: deck index = 100 + recipe row of the vintage table, and that row's recipe id = the shop row's recipe
rec = tbb.Tbb((app / 'table/common/deck_recipe/deck_recipe_vintage.tbb').read_bytes())
sup1 = tbb.Tbb((app / SUPPLY).read_bytes()).sections[1].rows
for r, b in zip(sup1, tbb.Tbb((app / SHOP_BUY).read_bytes()).sections[1].rows):
    idx, rid = struct.unpack_from('<H', r, 32)[0], struct.unpack_from('<I', b, 12)[0]
    if idx >= 126:
        row = idx - 100
        if row >= len(rec.sections[0].rows) or struct.unpack_from('<H', rec.sections[0].rows[row])[0] != rid:
            bad.append(f'deck {r[:32].split(bytes(1))[0].decode()}: recipe row {row} is not recipe {rid}')
        elif any(struct.unpack_from('<H', x)[0] not in set(ids) for x in rec.sections[1 + row].rows):
            bad.append(f'deck {r[:32].split(bytes(1))[0].decode()}: card not in master')
print('our packs:', ', '.join(f'{c} {len(pl[FIRST_ROW + k].rows)}' for k, (c, _) in enumerate(SHOP_PACKS)))
print('pack / deck problems:', bad or 'none')
