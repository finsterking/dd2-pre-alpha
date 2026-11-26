"""Build the ability value catalog from the game's own data.

For every named ability field (abilities.py) and every value it takes, find the
English card-text phrases that are much more common among abilities using that
value than overall. That phrase is the value's label: e.g. effects.action = 5
-> "draw a card". Writes ability_labels.json (used by show-abilities) and
ability_catalog.md (a reference for designing abilities).
"""
import collections
import json
import math
import re
import struct

import abilities as A
import tbb

TEXT_EN = 0x97545034


def ability_rows(arc, codes):
    """{card id: [rows sorted by ability index]} from every ability table."""
    sets = sorted({c.split('/')[0] for c in codes})
    out = collections.defaultdict(list)
    for reg in ('standard', 'vintage'):
        for s in sets:
            e = arc.by_path(f'table/fight/card_ability/{reg}/card_ability_{s.lower().replace("-", "_")}.tbb')
            if e:
                for r in tbb.Tbb(arc.read(e)).sections[0].rows:
                    out[struct.unpack_from('<I', r, 0)[0]].append(r)
    for rows in out.values():
        rows.sort(key=lambda r: struct.unpack_from('<I', r, 4)[0])
    return out


def _grams(text):
    w = re.findall(r"[a-z0-9+]+|\{[a-z0-9/:]+\}", text.lower())
    return {' '.join(w[i:i + n]) for n in (2, 3, 4) for i in range(len(w) - n + 1)}


def build(arc, master_rows):
    codes = {r[4:24].split(b'\0')[0].decode('latin1'): struct.unpack_from('<I', r, 0)[0] for r in master_rows}
    id2code = {v: k for k, v in codes.items()}
    text = tbb.Tbb(arc.read(arc.by_h1(TEXT_EN)))
    cols = [s for s in text.sections[4:12] if isinstance(s, tbb.Mtbl)]
    pairs = []  # (code, ability index, row, plain text)
    for cid, rows in ability_rows(arc, codes).items():
        paras = [c.get(cid) for c in cols]
        paras = [p for p in paras if p]
        if len(paras) == len(rows):
            for i, (r, p) in enumerate(zip(rows, paras)):
                pairs.append((id2code.get(cid, str(cid)), i, r, A.plain(p)))
    grams = [_grams(p[3]) for p in pairs]
    df = collections.Counter(g for gs in grams for g in gs)
    n_all = len(pairs)

    values = collections.defaultdict(lambda: collections.defaultdict(list))  # key -> value -> [pair idx]
    for i, (_, _, row, _) in enumerate(pairs):
        for off, path in A.NAMED.items():
            v = struct.unpack_from('<i', row, off)[0]
            key = A.generic(path)
            if key in ('card_id', 'index') or key.endswith(('.card', '.ability', '.step', '.index')):
                continue  # owner keys: always the card itself / its own position
            if v or key in ('triggers.event', 'kind'):
                values[key][v].append(i)

    labels, catalog = {}, {}
    for key, by_value in values.items():
        labels[key], catalog[key] = {}, []
        for v, idx in sorted(by_value.items(), key=lambda kv: -len(kv[1])):
            idx = sorted(set(idx))
            c = collections.Counter(g for i in idx for g in grams[i])
            scored = sorted(((c[g] / len(idx)) * math.log(n_all / df[g]), g)
                            for g in c if c[g] >= max(2, 0.3 * len(idx)))
            best = [g for _, g in sorted(scored, reverse=True)[:2]]
            label = ' / '.join(best)
            if len(idx) >= 2 and label:
                labels[key][str(v)] = label
            examples = [f'{pairs[i][0]}#{pairs[i][1]}' for i in idx[:3]]
            catalog[key].append((v, len(idx), label, examples, pairs[idx[0]][3]))
    return labels, catalog, len(pairs)


def _order():
    """Every field in layout order: header, triggers, then each step part."""
    out = [k for k in A.HEADER if k not in ('card_id', 'index')]
    for name, (_, _, _, fields) in A.HEADER_ARRAYS.items():
        out += [f'{name}.{f}' for f, _ in sorted(fields.items(), key=lambda kv: kv[1]) if f not in ('card', 'index')]
    for name, (_, _, _, fields) in A.ARRAYS.items():
        out.append(f'{name}_count')
        out += [f'{name}.{f}' for f, _ in sorted(fields.items(), key=lambda kv: kv[1])
                if f not in ('card', 'ability', 'step', 'index')]
    return out


ORDER = _order()


def write_markdown(path, catalog, n_pairs, limit=60):
    with open(path, 'w', encoding='utf-8') as f:
        f.write('# Ability value catalog\n\n')
        f.write(f'Generated from {n_pairs} abilities whose rows line up with their card text. '
                'Labels are the phrases most typical of abilities using that value, so read them as hints, '
                'and check the example (`CODE#ability`) with `modtool.py show-abilities CODE`.\n\n'
                'Field names are the ones used in build-card specs: header fields as-is, step fields as '
                '`steps[k].<field>`, effect fields as `steps[k].effects[s].<field>`.\n\n')
        for key in ORDER + sorted(k for k in catalog if k not in ORDER):
            if key not in catalog:
                continue
            rows = catalog[key]
            f.write(f'## {key}\n\n| value | uses | typical text | examples |\n|---|---|---|---|\n')
            for v, n, label, ex, _ in rows[:limit]:
                shown = f'{v} ({v:#x})' if abs(v) > 0xFFFF else str(v)
                f.write(f'| {shown} | {n} | {label.replace("|", "/")} | {", ".join(ex)} |\n')
            if len(rows) > limit:
                f.write(f'\n…{len(rows) - limit} rarer values not shown.\n')
            f.write('\n')


def save(labels_path, md_path, arc, master_rows):
    labels, catalog, n = build(arc, master_rows)
    with open(labels_path, 'w', encoding='utf-8') as f:
        json.dump(labels, f, ensure_ascii=False, indent=1)
    write_markdown(md_path, catalog, n)
    return n, sum(len(v) for v in catalog.values())
