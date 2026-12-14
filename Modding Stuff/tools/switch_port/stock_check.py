"""Which mod cards run on the stock Switch game (no engine DLL)?
A card is stock-safe when every code field in its ability rows holds a value some retail ability row also holds,
and its text has no mod icons ({i:50}+). Retail rows come from the PC archive (same bytes as Switch 1.7.2).
usage: python -X utf8 stock_check.py [out.json]"""
import sys, re, json, glob, struct, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / 'donor_modtool'))
import lpkg, tbb, abilities as ab  # noqa: E402
from name_parts import japanese_parts  # noqa: E402
PARTS = {k for k, v in japanese_parts().items() if v}

# codes the Switch code mod (switch_codemod, legion.cpp) adds: rows using them run there too
# (legion.cpp: Legion; world.cpp: Stray Garden 1009-1012 / 445; picks.cpp: options picked 1124 / 502;
# cost.cpp: cost places 60 / 61 / 62 / 63 / 72, [EB] reduction 454, cards paid 1019; world.cpp also Mental Pollution 430,
# conditions 1002 / 1003 / 1020-1022, cost zone 0x5E = 94 choosable;
# history.cpp: history conditions 1000 / 1001 / 1004 / 1005 / 1025 / 1026 / 1100 / 1101 (store 221); place.cpp: select places 20-29 / 31;
# mirror.cpp: action 458 / status 504; cost.cpp: dynamic numbers 132 / 133 / 139 / 140, names.cpp: 130 / 131 / 141;
# names.cpp: condition 1064; filters.cpp: filter types 100 / 122 / 170, zone low 0xF1;
# delete.cpp: action 905, event 909, condition 1065; lock.cpp: event 590; events.cpp: re-fired events 905 906 907 910 591 580 581 582 481 610 611 612 613 614;
# trigger markers 0x101-0x104: the high-half event values below; world.cpp 1067; filters.cpp zone high 0xF0).
# Conditions go through one dispatcher, so cond_kind too.
_COND = {1094, 1078, 1095, 1006, 1007, 1093, 1066, 1009, 1010, 1011, 1012, 1124, 1019, 1002, 1003, 1020, 1021, 1022, 1000, 1001, 1025, 1026, 1064, 1065, 1067, 1102, 1103, 1004, 1005, 1100, 1101, 1060, 1200, 1063, 1068, 1069, 1070, 1122, 1123, 1110, 1120, 1121, 1050, 1051, 1052, 1053, 1062, 1125, 1210, 1211, 1212, 1225, 1240,
         1074, 1077}   # gc1.cpp round A (2026-12-05)
# trigger markers: 0x110 = BT17 column (fixed data 2026-11-12, 0x1100047 / 0x110001b), 0x104 on 391 = BT13/009 Danielle. Earlier: NOT 0x1030047 / 0x103001b (BT17/011 029 L02 067 068 carry marker 0x103 for "opponent's rear-guard in this unit's column", but
# bt17.c moved that column test to 0x110 and 0x103 now means "another card": the data and the engine disagree, so they stay off until the data is fixed)
# 284 = the game's own "this card is discarded for the ride deck's cost" (history type 0x25, no subject block): PC needs no code
# to use it as an effect's cond_kind (DZ-LBT02/016 prints), so neither does Switch
CODE_MOD = {'conditions.kind': _COND, 'effects.cond_kind': _COND | {284}, 'selects.cond_kind': _COND,
            'effects.action': {915, 919, 914, 918, 430, 441, 442, 445, 454, 458, 502, 570, 905, 904, 909, 440, 492, 503, 560, 561, 520, 900, 906, 908, 530, 450, 501, 901, 902, 903, 490, 907, 500, 511, 591, 592, 593, 594, 605, 606, 620}, 'costs.place': {60, 61, 62, 63, 72}, 'zone high': {94, 240}, 'zone low': {0xE4, 0x1A4, 0xF1, 0xF9, 0xF2, 0xF3, 0xE0, 0xE2, 0xF6, 0xF7, 0xE3, 0xFD, 0xE1}, 'circle': {20, 21, 22, 23}, 'selects.place': set(range(20, 30)) | {31}, 'triggers.event': {1955, 1967, 911, 913, 914, 915, 0x1030391, 0x1030393, 1963, 900, 470, 475, 476, 477, 480, 482, 66018, 540, 542, 552, 560, 483, 908, 909, 590, 905, 906, 591, 580, 581, 582, 481, 907, 910, 610, 611, 612, 613, 614, 650, 651, 665, 666, 667, 680, 0x10F003C, 0x10101b3, 0x10100f2, 0x102014d, 0x1100047, 0x110001b, 0x1110047, 0x1040187},
            'dynamic number': {951, 954, 958, 959, 960, 961, 962, 963, 964, 130, 131, 132, 133, 139, 140, 141, 147, 148, 149, 160, 161, 185, 137, 197, 198, 205, 206}, 'effects.target_number': {130, 951, 954, 958, 959, 960, 961, 962, 963, 964}, 'filter type': {100, 122, 170, 900, 901, 902, 130, 140, 105, 175, 185, 186, 187, 906, 907, 908, 911, 912, 919, 905, 915, 913}}
# our card-text badges (PC icon sheet only) -> plain text on Switch: Legion seals, D-Legion, Happy Toys, Mental Pollution
TEXT_ICONS = {55: '[LEGION 20000]', 56: '[LEGION 21000]', 57: '[LEGION 22000]', 58: '[LEGION 23000]', 59: '[LEGION 26000]', 60: '[G GUARDIAN]', 54: '[ARMA ARMS]',
              50: '[D-Legion]', 52: '[Happy Toys]', 53: '[Mental Pollution]'}
# filter types (memory vgdd2-engine-selectors) whose value is plain data for the stock game's comparison: card ids,
# unit kind, order type / category, race, header keyword (generic: any keyword is a marker), card kind, nation, clan,
# trigger type, grade and power comparisons. Name parts (2 / 15 / 33) need the part to exist on Switch.
VALUE_FILTERS = {1, 3, 4, 5, 6, 7, 8, 9, 10, 13, 16, 17, 18, 19, 20, 21, 22, 23, 26, 27, 28, 29, 30, 31, 32, 34}
VALUE_FILTERS |= {100, 122, 170, 900, 901, 902, 130, 140, 175, 185, 186, 187}
VALUE_FILTERS |= {906, 907, 908, 911, 912, 919, 905, 915, 913}   # gc1.cpp: row (1 / 2), position masks, {REST} 0 / 1, face down   # filters.cpp: [Mental Pollution] (value 0 / 1 / 2), see CODE_MOD 'filter type'
NAME_PART_FILTERS = {2, 15, 33}
# zone low qualifiers with a case in the game's own switch (PC 0x1400b5f50 jump table, Switch 0x88230 table 0xdc0f34:
# the same cases); 0x18 0x1A 0x24 0x25 0x69 fall to the default there. E.g. 0x64-0x66 locked cards, unused by retail rows.
ZONE_LOW_CASES = set(range(2, 0xA5)) - {0x18, 0x1A, 0x24, 0x25, 0x69}
# ids the engine sources name only in self-tests / test fixtures, or (18201) only as the card another card's count looks for
NOT_IN_CODE = {12701, 13628, 13668, 13669, 17093, 18201, 17017,   # 17017: lbt02_e5.c test helpers outside self_test
               8808, 8812,   # vgdd2_engine.c / legiondrive.c test helpers (t_info, t_ld_*) outside self_test
               8818,
               18041, 18080, 18190, 18191,
               1917, 1935, 1937, 1946, 9012,
               1000, 1010, 1012, 1016, 1021, 1121, 1131, 1307, 1329, 1341, 1391, 1445, 1446, 1447, 1448, 1449, 1615, 1752, 1770, 1900, 1904, 1953, 2059, 2202, 2208, 2560, 2833, 4400, 6710, 6817, 7001, 7003, 7100, 7102, 7144, 7532, 7836, 8822, 9001, 9002, 9003, 9004, 9011, 9082, 9083, 9101, 9102, 9103, 9104, 9201, 9301, 9302, 9501, 10080, 10622, 11101, 11517, 11654, 12306, 13180, 13198, 15000,
               22007, 22125, 22166, 22579, 24894, 24896, 24897, 24942, 24943, 24961, 26220, 26311, 31476, 24898, 24911, 24944, 26219, 31901, 31451, 22324, 22442,   # G units only NAMED by another card's Stride-cost code (gc1.c as_217 / as_406 / Blaster lists); the code card stays blocked by its action
               17600, 18341, 21216, 21250, 21310, 24577}   # 2026-12-06 audit: constants, pack tables, fake test cards, colour / rank-only lists, comments (17600 = effcolor only)   # engine_g_test: result-type numbers / action 1946 / an art frame id, not cards (2026-12-05)   # collab_qq.c / collab_lb.c test helpers   # DZ-BT09/018 Heartblaze: hb_* only stops 16 G units' Stride from asking about an unpayable option (UI)
HISTORY_KINDS = {1000, 1001, 1025, 1026, 1102, 1103, 1004, 1005, 1100}
# engine record types history.cpp writes on Switch
SWITCH_HISTORY_TYPES = {200, 201, 202, 203, 204, 220, 240, 270, 271}
# events whose case runs the shared grade test (vgsim engine.GRADE_EVENTS, memory vgdd2-engine-triggers) + 580 (events.cpp runs
# its base case 301 with the high half kept); compare modes retail puts in the high half
GRADE_EVENTS = {65, 117, 134, 145, 150, 152, 157, 158, 161, 164, 165, 168, 172, 173, 184, 200, 209, 228, 230, 234, 236, 239, 244,
                245, 255, 257, 269, 275, 282, 285, 292, 299, 301, 303, 337, 347, 373, 375, 378, 381, 399, 405, 409, 419, 421, 424, 431,
                440, 302, 238, 580}
GRADE_MODES = {1, 2, 5}
COND_KIND_HIGH = {1, 2, 4, 5, 6}   # effects.cond_kind high halves in retail rows
DYNAMIC_FIELDS = {'effects.amount', 'effects.amount2', 'effects.target_number'}
# power / shield / critical / draw style actions whose amount goes through the number resolver on PC (130-190 engine numbers)
DYNAMIC_AMOUNT_ACTIONS = {1, 2, 3, 4, 5, 6, 7, 46, 289}
# named only in a self_test_* body, but the PC engine changes how its retail codes behave: 13697 D-PR/1442 "the drive of all
# your vanguards becomes 1" = action 188 as a set value (legiondrive.c)
NEEDS_CODE = {13697}
# ids the Switch code mod handles itself: printings.cpp (PC prprint.c) gives these printings their source card's hard-coded abilities
SWITCH_CODED = {13739, 13740, 13787, 13788, 13789, 13790, 13807, 13890, 13810, 13829, 13830, 17013,
                17861, 17879, 17895, 17941, 12766, 12782, 12821, 12831,   # + bt17.cpp: the Limit Break 4 enablers (PC bt17.c)
                31159, 31188, 31265, 31386, 31397, 31578, 31608, 31624, 31711, 31965, 31794, 31813, 31832, 22084, 22256, 22279,   # + G LB4 enablers (2026-12-06)
                17521, 17561,   # + bt17.cpp: Nouvelle Vague's trigger nullify (PC eb09.c)
                13690,   # + printings.cpp: D-PR/1416 Lururatye's over trigger order (PC prprint.c)
                14229,   # + events.cpp: BT12/029 Dan Dan's granted bind (PC grantbind.c)
                8810, 9110, 9222, 9304, 9051, 9054,   # + actions.cpp: Minerva / Bang Brave ride limits (PC ride_hook, dzbt11_e4_ride)
                9075, 9406,   # world.cpp: Isami Ao soul lock (status 515); dzbt11_e4.c names them only in VG_DIAG_SOUL / tests
                8850,   # names.cpp: number 131 counts "Toys Are Made for Children" (PC named_counts)
                *range(18001, 18010), *range(18011, 18021), 18071, *range(18101, 18109), *range(18111, 18135), 18136,   # collabs.cpp tables
                13199}   # D-PR/9003: its choice row (PC loader kDprPathSelectRow) is in the shared fight_ability_select.tbb the bake copies
DATA = ('amount', 'count', 'per', 'card', 'ability', 'step', 'index', 'grade', 'card_id', 'join', 'reduce')
LOW16 = ('costs.cost', 'selects.number')


def fields(row):
    dec = ab.decode(row)
    for path, v in dec.items():
        if re.search(r'(filter\d?|replace)_value$', path):   # replace / replace_value = the effect's own filter pair
            typ = dec.get(path[:-len('_value')], 0) & 0xFFFF   # high bits are flags (0x10000, 0x20000)
            if typ == 0 and not dec.get(path.rsplit('.', 1)[0] + '.filters', 0):
                continue                    # a leftover value: the block has no filter pairs, the game reads none
            if typ in NAME_PART_FILTERS:
                if v < 184 or v in PARTS:   # a name part we can write
                    continue
            elif typ in VALUE_FILTERS:      # the stock filter compares the card with V: any V works (the type is checked)
                continue
        if path.endswith(('.subject', '.subject_value')) and dec.get(path.rsplit('.', 1)[0] + '.kind') in HISTORY_KINDS:
            # history.cpp queries the game's own turn records: types < 200 are the game's (eFightTurnDataKind; 200+
            # are written by the PC engine only), subject_value = query flags 0x1FF; + 0x10000000 "same name as your vanguard" for
            # 1000 / 1001 (history.cpp, PC history_condition)
            same_vc = 0x10000000 if dec.get(path.rsplit('.', 1)[0] + '.kind') in (1000, 1001) else 0
            if (path.endswith('.subject') and (v < 200 or v in SWITCH_HISTORY_TYPES)) or (path.endswith('.subject_value') and not v & ~(0x1FF | same_vc)):
                continue
        if path.startswith('raw+'):
            yield 'raw+' + hex(int(path[4:], 16) % ab.STEP_SIZE if int(path[4:], 16) >= ab.HEADER_SIZE else int(path[4:], 16)), v
            continue
        g = ab.generic(path)
        last = g.split('.')[-1]
        # dynamic numbers: the game's resolver implements 99-122 and returns any other value unchanged, so 123+ here can only
        # be a PC engine number (select number high half; amount / target_number low half of an effect that takes numbers)
        if g == 'selects.number' and (v >> 16) & 0xFFFF >= 123:
            yield 'dynamic number', (v >> 16) & 0xFFFF
        elif g in DYNAMIC_FIELDS and 123 <= v & 0xFFFF <= 255 and (
                g == 'effects.target_number' or dec.get(path.rsplit('.', 1)[0] + '.action') in DYNAMIC_AMOUNT_ACTIONS):
            yield 'dynamic number', v & 0xFFFF
        if last in DATA or last.startswith('amount') or last.endswith('grade_compare') or g.endswith('_count') or last in ('cond_grade', 'cond_filters', 'target_number'):
            continue
        if last in ('filter', 'filter2', 'filter3', 'target_filter', 'target_filter2', 'target_filter3', 'cond_filter', 'cond_filter2', 'cond_filter3', 'replace'):
            # one filter routine for every slot: its type (low 16 bits) and flags (0x10000 / 0x20000) are what it knows
            yield 'filter type', v & 0xFFFF
            yield 'filter flags', v & ~0xFFFF
            continue
        if last == 'count_compare':   # (mode << 16) | comparison: retail uses every mode with most comparisons, so the halves are independent
            yield 'count_compare mode', v >> 16
            yield 'count_compare cmp', v & 0xFFFF
            continue
        if last == 'scope' and g.startswith('triggers'):   # never read by the game (trigger loop matches the event only)
            continue
        if last in ('zone', 'target_zone', 'cond_zone') or g == 'effects.target':   # an effect's target and its embedded condition are zone words too
            # (high << 16) | low: zone_high_resolve and the low qualifier decode each half on their own (memory
            # vgdd2-engine-selectors), so a pair of halves retail uses works in any combination
            yield 'zone high', v >> 16
            yield 'zone low', v & 0xFFFF
            continue
        if g in ('circle', 'circle2'):   # two u16 header circles (+0x58 array), each through circle_check on its own
            yield from (('circle', h) for h in (v & 0xFFFF, v >> 16) if h)
            continue
        if g == 'triggers.event' and v >> 16 in GRADE_MODES:
            # the high half is the shared grade test's compare mode (PC 0x1402d7670) on GRADE_EVENTS and never read on the others:
            # either way the low half is the event case that runs
            yield g, v & 0xFFFF
            continue
        if g in ('effects.cond_kind', 'selects.cond_kind') and v >> 16 in COND_KIND_HIGH:   # selects: no PC engine code reads them either
            yield 'conditions.kind', v & 0xFFFF   # the dispatcher gets the low half; the high halves retail uses are modes
            continue
        if g == 'keyword' and v > 34:   # the game acts on keywords 1-34 it knows; ours above that are only labels
            continue
        yield g, (v & 0xFFFF if g in LOW16 else v)


def retail_values():
    arc = lpkg.Archive(str(GAME / 'app'))
    seen = collections.defaultdict(set)
    n = 0
    for e in arc.entries:
        pass
    for reg in ('standard', 'vintage'):
        for s in re.findall(rb'card_ability_([a-z0-9_]+)\.tbb', (GAME / 'VGDD2.exe').read_bytes()):
            e = arc.by_path(f'table/fight/card_ability/{reg}/card_ability_{s.decode()}.tbb')
            if not e:
                continue
            for r in tbb.Tbb(arc.read(e)).sections[0].rows:
                n += 1
                for g, v in fields(r):
                    seen[g].add(v)
    for g, vs in CODE_MOD.items():
        seen[g] |= vs
    seen['zone low'] |= ZONE_LOW_CASES
    return seen, n


def registered(mod):
    # the PC mod loader's list (modloader/set_mods.json): a mod not in it is not installed anywhere yet
    return json.load(open(GAME / 'modloader/set_mods.json', encoding='utf-8-sig')).get(mod, False)


def g_unit_in_vintage(mod, c):
    # PC gunits.c (G deck, Stride and G guard in vintage fights) is not on Switch: vintage G units stay out
    return mod.startswith('vintage_') and c.get('card_type_id') == 22


def needs_rows(c):
    # reminder text only, "(...)": trigger units and tokens, the game runs them from the card master
    return c['card_id'] not in SWITCH_CODED and any(
        a and not (a.strip().startswith('(') and a.strip().endswith(')')) for a in c['text']['en'].get('abilities', []))


def ids_in_code():
    # cards the PC loader or engine handles by id: their behaviour is not in the rows alone
    # Not modloader/native/dd2_modloader.cpp: the PC runs it in donor_bt10 mode (dd2_modloader.log "donor v10.6.9 engine loaded
    # through ModLoader"), which returns right after loading the engine DLL, before any of its legacy card handlers install;
    # its DZ-BT09 tables also use an older numbering (8814 = Belgr there, Dissection Angel now). Checked 2026-11-13.
    src = list((GAME / 'mods').glob('*/native/**/*.c'))
    # self_test_* bodies (up to the next column-0 "}") only build fake cards: their ids handle nothing
    text = [re.sub(r'(?ms)^static void self_test_\w*\(void\)\s*\{.*?^\}', '', f.read_text(encoding='utf-8', errors='replace'))
            for f in src]
    return ({int(x) for t in text for x in re.findall(r'(?<![\w.])(\d{4,5})(?![\w.])', t)} - NOT_IN_CODE - SWITCH_CODED) | NEEDS_CODE


def main():
    coded = ids_in_code()
    seen, n = retail_values()
    print('retail ability rows', n)
    out, totals = {}, collections.Counter()
    for mj in sorted(glob.glob(str(GAME / 'mods/*/mod.json'))):
        mod = Path(mj).parent
        rows_f, cards_f = mod / 'compiled/ability_rows.bin', mod / 'data/cards.json'
        if not cards_f.exists() or not registered(mod.name):
            continue
        rows = collections.defaultdict(list)
        if rows_f.exists():
            d = rows_f.read_bytes()
            for k in range(0, len(d), ab.ROW_SIZE):
                r = d[k:k + ab.ROW_SIZE]
                rows[struct.unpack_from('<I', r)[0]].append(r)
        res = {}
        for c in json.load(open(cards_f, encoding='utf-8')):
            why = sorted({f'{g}={v}' for r in rows.get(c['card_id'], ()) for g, v in fields(r) if v not in seen[g]})
            icons = {int(i) for a in c['text']['en'].get('abilities', []) for i in re.findall(r'\{i:(\d+)\}', a or '')}
            why += [f'icon {i}' for i in sorted(icons) if i >= 50 and i not in TEXT_ICONS]
            if c['card_id'] in coded:
                why.append('handled in loader/engine code')
            if needs_rows(c) and not rows.get(c['card_id']):
                why.append('text without ability rows')
            if g_unit_in_vintage(mod.name, c):
                why.append('G unit in vintage')
            res[c['card_number']] = why
        ok = sum(not w for w in res.values())
        totals['ok'] += ok; totals['all'] += len(res)
        print(f'{mod.name:28} {ok:4}/{len(res):<4} stock-safe')
        out[mod.name] = res
    print(f'TOTAL {totals["ok"]}/{totals["all"]}')
    reasons = collections.Counter(w.split('=')[0] for m in out.values() for ws in m.values() for w in ws)
    print('top reasons', reasons.most_common(15))
    if len(sys.argv) > 1:
        json.dump(out, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
