"""Card ability rows (table/fight/card_ability/*/card_ability_<set>.tbb).

Each TBL1 row (7144 bytes) is one ability of one card, run by the game's
table-driven ability class (fight::FightTableAbility). Mapped 2026-10-22/23 by
lining up all 10,208 rows with their card text, then checking every structural
rule against all rows; see ability_catalog.md for what each value means
(`modtool.py ability-catalog`). Every byte any real ability uses has a name.

  header   0x000-0x0DF
    0x00 card id, 0x04 ability number, 0x08 kind, 0x0C how many circles,
    0x10/0x14 up to four circles (2 per u32, low half first), 0x18 keyword,
    0x1C-0x2C "active if" requirement, 0x38 flags,
    triggers   0x03C  3 x 0x34: entry 0 +0x00 = number of triggers ("placed on
                      (VC) or (RC)" = 2), each: card, scope, position, event,
                      grade, up to 2 filter pairs
    0xDC number of steps
  steps    5 x 0x568 from 0x0E0, carried out in order. Each part is a count
           followed by 3 entries; the four parts tile the step exactly:
    conditions +0x000 count, 3 x 0x50 from +0x004
    costs      +0x0F4 count, 3 x 0x74 from +0x0F8   cost = (amount << 16) | type
    selects    +0x254 count, 3 x 0x78 from +0x258   number = (count << 16) | mode
    effects    +0x3C0 count, 3 x 0x8C from +0x3C4   target, action, amount, duration
  Every entry starts with its owner key: card id, ability number, step number,
  position in its list (checked: true for all 35,429 entries in the game). Most
  entries carry a small condition (cond_*) and filters (filters = how many of
  the filter pairs are used; checked for every entry). Compare fields use the
  game's eCompare enum: 1 or greater, 2 or less, 3 greater, 4 less, 5 equal, 6 not equal.

Value meanings come from the card text, so some names describe what a field
holds more than what the engine does with it; ability_catalog.md lists real
examples for every value.
"""
import re
import struct

ROW_SIZE = 7144
HEADER_SIZE = 0xE0
STEP_SIZE = 0x568
STEPS = 5
SLOTS = 3

HEADER = {
    'card_id': 0x00,
    'index': 0x04,            # 0-based ability number on the card
    'kind': 0x08,             # 1 CONT, 2 AUTO, 3 ACT, 4 Order, 5 Trigger, 8 Stride (eAbilityKind)
    'circle_count': 0x0C,     # how many circles/zones the ability works from (1-4)
    'circle': 0x10,           # first two, low half first: 1 VC, 2 RC, 3 GC, 4 front RC, 5 back RC, 6 hand, 7 soul, 8 order zone, 9 drop
    'circle2': 0x14,          # third and fourth ("{RC}/{GC}/Soul", "Hand/Trigger Zone")
    'keyword': 0x18,          # keyword the ability belongs to: 1 Sentinel, 2 overDress, 10 persona/name ability, 14 Operate, 26 "active with N damage", ...
    'active_kind': 0x1C,      # "(Active if ...)" requirement: 1 active if, 2 Ritual
    'active_subject': 0x20,
    'active_value': 0x24,     # damage count, Ritual N, or a name id
    'active_value2': 0x28,
    'active_extra': 0x2C,
    'flags': 0x38,            # 1 = 1/Turn, 0x10000 = optional ("you may")
    'steps': 0xDC,
}
OWNER = {'card': 0x00, 'ability': 0x04, 'step': 0x08, 'index': 0x0C}
FILTERS = {'filters': 0x14, 'filter': 0x18, 'filter_value': 0x1C, 'filter2': 0x20, 'filter2_value': 0x24,
           'filter3': 0x28, 'filter3_value': 0x2C, 'grade': 0x30, 'grade_compare': 0x34}
COND = {'cond_zone': 0x10, 'cond_filters': 0x14, 'cond_filter': 0x18, 'cond_filter_value': 0x1C,
        'cond_filter2': 0x20, 'cond_filter2_value': 0x24, 'cond_grade': 0x30, 'cond_grade_compare': 0x34,
        'cond_kind': 0x38, 'cond_count': 0x3C}
SELECTOR = {'zone': 0x40, 'filters': 0x44, 'filter': 0x48, 'filter_value': 0x4C, 'filter2': 0x50,
            'filter2_value': 0x54, 'filter3': 0x58, 'filter3_value': 0x5C, 'grade': 0x60, 'grade_compare': 0x64,
            'place': 0x68}
HEADER_ARRAYS = {
    'triggers': (0x3C, 0x34, 3, {
        'join': 0x00,          # entry 0: number of triggers; later entries: 2
        'card': 0x04, 'scope': 0x08, 'index': 0x0C,
        'event': 0x10,         # 3 "when this unit attacks", 2 "placed on (RC)", 5 "rode upon", ... (catalog)
        'grade': 0x14, 'filters': 0x18, 'filter': 0x1C, 'filter_value': 0x20, 'filter2': 0x24, 'filter2_value': 0x28}),
}
COUNTS = {'conditions': 0x000, 'costs': 0x0F4, 'selects': 0x254, 'effects': 0x3C0}  # step-relative "how many entries"
ARRAYS = {  # name: (first entry, entry size, entries, {field: offset in entry})
    'conditions': (0x004, 0x50, 3, {
        **OWNER, 'zone': 0x10, **FILTERS,
        'kind': 0x3C,          # 5 "you have a ...", 7 "N or more cards in ...", 34 "was retired this turn", 95 "played an order", ...
        'subject': 0x40, 'subject_value': 0x44,
        'count': 0x48,         # N in "N or more"
        'count_compare': 0x4C,  # eCompare for count; high half joins the next condition (1 and, 2 or)
    }),
    'costs': (0x0F8, 0x74, 3, {
        **OWNER, **COND, **SELECTOR,
        'cost': 0x6C,          # (amount << 16) | type: 1 CB, 2 SB, 3 discard, 4 put this unit into soul, 6 Rest, 7 retire this unit, 9 bind
        'reduce': 0x70,        # cost reduction ("reduced by CB1 for each ...")
        # (0x74 is past the end of a cost entry: it is the next entry's owner card id)
    }),
    'selects': (0x258, 0x78, 3, {
        **OWNER, **COND, **SELECTOR,
        'number': 0x6C,        # (count << 16) | mode: 0x10001 one, 0x10002 up to one, 0x20002 up to two, ...
        'per': 0x70,           # "for every N ..."
        'chooser': 0x74,       # 0x100 you choose, 1 your opponent chooses
    }),
    'effects': (0x3C4, 0x8C, SLOTS, {
        **OWNER, **COND,
        'target': 0x40,        # 0x210000 this unit, 1 you, 0x1B0000 the chosen cards, 0x190001 top of deck, ...
        'target_filters': 0x44, 'target_filter': 0x48, 'target_filter_value': 0x4C,
        'target_filter2': 0x50, 'target_filter2_value': 0x54,
        'target_number': 0x60,  # e.g. how many cards to look at
        'target_compare': 0x64,
        'action': 0x68,        # 1 power, 2 shield, 3 critical, 4 call to (RC), 5 draw, 15 retire, 22 into soul, ... (catalog)
        'amount': 0x6C, 'amount2': 0x70,
        'replace': 0x74, 'replace_value': 0x78,  # "when you would ..., instead ..."
        'duration': 0x7C,      # 1 until end of turn, 2 until end of that battle, 4 until end of opponent's next turn
        'while': 0x80, 'while_value': 0x84,      # "while this card is ..."
        'battle': 0x88,        # "during the Nth battle of the turn"
    }),
}
# names used before the full mapping, still accepted in specs
HEADER_ALIASES = {'trigger': 'triggers[0].event', 'trigger_subject': 'triggers[0].join',
                  'trigger_card': 'triggers[0].card', 'trigger_scope': 'triggers[0].scope',
                  'trigger_filter_kind': 'triggers[0].filters', 'trigger_filter': 'triggers[0].filter',
                  'trigger_filter_value': 'triggers[0].filter_value'}
FIELD_ALIASES = {'effects': {'link': 'index'}, 'conditions': {'compare': 'kind', 'value': 'filter_value'}}


def step_base(k):
    return HEADER_SIZE + k * STEP_SIZE


def field_offset(path):
    """Row offset of a named field:
    'kind', 'triggers[0].event' (alias 'trigger'), 'steps[0].conditions[0].kind',
    'steps[0].costs_count', 'steps[0].costs[1].cost', 'steps[0].selects[0].zone',
    'steps[0].effects_count', 'steps[0].effects[2].amount'."""
    path = HEADER_ALIASES.get(path, path)
    if path in HEADER:
        return HEADER[path]
    m = re.fullmatch(r'(\w+)\[(\d)\]\.(\w+)', path)
    if m and m.group(1) in HEADER_ARRAYS:
        first, size, n, fields = HEADER_ARRAYS[m.group(1)]
        if int(m.group(2)) < n and m.group(3) in fields:
            return first + int(m.group(2)) * size + fields[m.group(3)]
        raise KeyError(f'unknown ability field {path!r}')
    m = re.fullmatch(r'steps\[(\d)\]\.(?:(\w+)_count|(\w+)\[(\d)\]\.(\w+))', path)
    if not m or int(m.group(1)) >= STEPS:
        raise KeyError(f'unknown ability field {path!r}')
    base = step_base(int(m.group(1)))
    if m.group(2):
        if m.group(2) not in COUNTS:
            raise KeyError(f'unknown ability field {path!r}')
        return base + COUNTS[m.group(2)]
    name, i, field = m.group(3), int(m.group(4)), m.group(5)
    field = FIELD_ALIASES.get(name, {}).get(field, field)
    if name not in ARRAYS or i >= ARRAYS[name][2] or field not in ARRAYS[name][3]:
        raise KeyError(f'unknown ability field {path!r}')
    first, size, _, fields = ARRAYS[name]
    return base + first + i * size + fields[field]


def entry_range(k, name, i):
    """(start, end) row offsets of one condition/cost/select/effect entry, for copying whole entries."""
    first, size, _, _ = ARRAYS[name]
    start = step_base(k) + first + i * size
    return start, start + size


def get(row, path):
    return struct.unpack_from('<i', row, field_offset(path))[0]


def put(row, path, value):
    row = bytearray(row)
    struct.pack_into('<i' if value < 0 else '<I', row, field_offset(path), value)
    return bytes(row)


def step(row, k):
    return row[step_base(k):step_base(k) + STEP_SIZE]


def with_step(row, k, data):
    if len(data) != STEP_SIZE:
        raise ValueError('step must be 0x568 bytes')
    return row[:step_base(k)] + data + row[step_base(k) + STEP_SIZE:]


def used_steps(row):
    return sum(1 for k in range(STEPS) if any(step(row, k)))


def retarget(row, old_id, new_id):
    """Point every copy of a card's own id (aligned u32) at another card."""
    out = bytearray(row)
    for off in range(0, len(out), 4):
        if struct.unpack_from('<I', out, off)[0] == old_id:
            struct.pack_into('<I', out, off, new_id)
    return bytes(out)


def normalize_owner(row, card_id, index):
    """Rewrite every in-use entry's owner key (card, ability number, step, position) to
    match where it now sits, as in every real ability. Needed after copying steps or
    entries between abilities. Returns the fixed row."""
    out = bytearray(row)
    first, size, n, _ = HEADER_ARRAYS['triggers']
    count = struct.unpack_from('<I', out, first)[0]
    for t in range(n):
        b = first + t * size
        card, event = struct.unpack_from('<I', out, b + 4)[0], struct.unpack_from('<I', out, b + 0x10)[0]
        if t < count or card or event:  # trigger owner key: card, ability number ("scope"), position
            struct.pack_into('<III', out, b + 0x04, card_id, index, t)
    for k in range(STEPS):
        for name, (first, size, n, fields) in ARRAYS.items():
            used = struct.unpack_from('<I', out, step_base(k) + COUNTS[name])[0]
            for i in range(n):
                b = step_base(k) + first + i * size
                if i < used or struct.unpack_from('<I', out, b)[0]:  # counted, or already owned
                    struct.pack_into('<IIII', out, b, card_id, index, k, i)
    return bytes(out)


def tidy(row):
    """Zero everything past the counts (steps past `steps`, entries past each `*_count`), as in
    every real row; lowering a count with `set` would otherwise leave stale entries behind."""
    out = bytearray(row)
    steps = struct.unpack_from('<I', out, HEADER['steps'])[0]
    for k in range(STEPS):
        if k >= steps:
            out[step_base(k):step_base(k) + STEP_SIZE] = bytes(STEP_SIZE)
            continue
        for name, (first, size, n, _) in ARRAYS.items():
            used = struct.unpack_from('<I', out, step_base(k) + COUNTS[name])[0]
            for i in range(used, n):
                a, b = entry_range(k, name, i)
                out[a:b] = bytes(b - a)
    return bytes(out)


# --- reading ------------------------------------------------------------------

def _named_offsets():
    names = {off: name for name, off in HEADER.items()}
    for name, (first, size, n, fields) in HEADER_ARRAYS.items():
        for i in range(n):
            for f, off in fields.items():
                names[first + i * size + off] = f'{name}[{i}].{f}'
    for k in range(STEPS):
        b = step_base(k)
        for name, off in COUNTS.items():
            names[b + off] = f'steps[{k}].{name}_count'
        for name, (first, size, n, fields) in ARRAYS.items():
            for i in range(n):
                for f, off in fields.items():
                    names.setdefault(b + first + i * size + off, f'steps[{k}].{name}[{i}].{f}')
    return names


NAMED = _named_offsets()


def generic(path):
    """'steps[2].effects[1].action' -> 'effects.action' (label key shared by every step/entry)."""
    return re.sub(r'\[\d\]', '', re.sub(r'^steps\[\d\]\.', '', path))


def decode(row):
    """{path: value} for every non-zero u32 (named where known, else 'raw+0x...')."""
    out = {}
    for off in range(0, ROW_SIZE, 4):
        v = struct.unpack_from('<i', row, off)[0]
        if v:
            out[NAMED.get(off, f'raw+{off:#x}')] = v
    return out


def describe(row, labels=None, show_raw=True):
    """Readable lines for one ability row."""
    labels = labels or {}
    d = decode(row)
    lab = lambda path, v: labels.get(generic(path), {}).get(str(v))
    fmt = lambda path, v: f'{v} ({v:#x})' if abs(v) > 0xFFFF else str(v)
    item = lambda p, v: f'{p.split(".")[-1]}={fmt(p, v)}' + (f' "{lab(p, v)}"' if lab(p, v) else '')
    owner = {'card', 'ability', 'step', 'index'}
    lines = ['header: ' + ', '.join(item(p, v) for p, v in d.items() if p in HEADER)]
    for t in range(HEADER_ARRAYS['triggers'][2]):
        items = [(p, v) for p, v in d.items() if p.startswith(f'triggers[{t}].') and p.split('.')[-1] not in owner]
        if items:
            lines.append(f'  trigger {t}: ' + ', '.join(item(p, v) for p, v in items))
    # up to the last non-empty step (an empty step 0, e.g. DZ-BT11/021 #1, must not hide the last one)
    for k in range(max([k + 1 for k in range(STEPS) if any(step(row, k))] or [0])):
        lines.append(f'step {k}:')
        prefix = f'steps[{k}].'
        groups = {}
        for p, v in d.items():
            if p.startswith(prefix) and p.split('.')[-1] not in owner:
                groups.setdefault(p[len(prefix):].split('.')[0], []).append((p, v))
        for key in [x for name in ('conditions', 'costs', 'selects', 'effects')
                    for x in [f'{name}_count'] + [f'{name}[{i}]' for i in range(3)]]:
            if key in groups:
                lines.append(f'  {key:13} ' + ', '.join(item(p, v) for p, v in groups[key]))
    raw = [(p, v) for p, v in d.items() if p.startswith('raw+')]
    if show_raw and raw:
        lines.append('  other fields: ' + ', '.join(f'{p[4:]}={fmt(p, v)}' for p, v in raw))
    return lines


# --- card text markup ------------------------------------------------------------
# Card text uses private-use characters: U+E06E + an icon code, U+E070 = '+',
# U+E079/E07A/E07B/E07D + count for cost amounts, U+E001 = line break.

ICONS = {'AUTO': 1, 'CONT': 2, 'ACT': 3, 'VC': 5, 'RC': 6, 'GC': 7, 'COST': 10, 'REST': 15,
         '1/TURN': 16, 'STAND': 17}
COUNTED = {'CB': (8, 0xE079), 'SB': (9, 0xE07A), 'CC': (18, 0xE079), 'SC': (13, 0xE07B), 'EB': (32, 0xE07D), 'EC': (33, 0xE07D)}
# {GB:N} = Generation Break N badge: U+E07C + N with no icon prefix, as the game's D-SS03/001 / D-SS03/006. (Until 2026-11-12 it
# was icon 16 + U+E07C + N, read off DZ-BT06/005, but icon 16 there is that card's {1/TURN}: write {1/TURN}{GB:3} for both.)
PLUS = {'POWER': 11, 'CRIT': 12, 'SHIELD': 19}
LINE = 50  # characters per line in the in-game text box (approx.)


def markup(text, wrap=True, line=None, line_cjk=None):
    """'{AUTO}{RC}:When this unit attacks, {COST}[{CB:1}], draw a card, and this unit gets {POWER}10000.'
    line / line_cjk: wrap width when it is not the card text box (LINE / LINE_CJK)."""
    def icon(m):
        tag = m.group(1)
        if tag in ICONS:
            return '' + chr(ICONS[tag])
        name, _, arg = tag.partition(':')
        if name in COUNTED and arg.isdigit():
            code, style = COUNTED[name]
            return '' + chr(code) + chr(style) + chr(int(arg))
        if tag in PLUS:
            return '' + chr(PLUS[tag]) + ''
        if name == 'i' and arg.isdigit():
            return '' + chr(int(arg))
        if name == 'GB' and arg.isdigit():  # Generation Break N badge: U+E07C + N, no icon prefix (D-SS03/001)
            return '' + chr(int(arg))
        if name == 'LB' and arg.isdigit():  # vintage [Limit Break N] badge: U+E07E + N, no icon prefix
            return '' + chr(int(arg))
        return m.group(0)  # plain words in braces, e.g. {Hand} {Soul} {Drop}, are printed as-is
    # split paragraphs first: the COST icon's own code is 10 ('\n')
    paragraphs = [re.sub(r'\{([A-Za-z0-9/:]+)\}', icon, p) for p in text.split('\n')]
    return ''.join(_wrap(p, line, line_cjk) if wrap else p for p in paragraphs)


# Line breaking. The game does not wrap card text itself: every line ends at a U+E001, and a line too long for
# the box is squeezed sideways until it fits (2026-10-30: Japanese text that went through the English word
# wrap came out as unreadable one-line paragraphs). Tokens that must stay whole: an icon (U+E06E + its code
# character, which can be a space: the Energy Blast icon is code 32) with its '+' or its count marker, a count
# marker alone (vintage Limit Break), and runs of Latin letters / digits.
_TOKEN = re.compile('\ue06e.(?:\ue070[0-9]*|[\ue079-\ue07f].)?|[\ue070-\ue07f].|[A-Za-z0-9\uff10-\uff19]+|.', re.S)
# kana or kanji: a paragraph with any of these is broken like the game's Japanese text (anywhere, by width),
# else at spaces like its English text. Punctuation is no sign of Japanese: the game's ENGLISH text has
# '\uff65' (U+FF65, its English bullet; the Japanese one is '\u30fb' U+30FB) and \u300aClan\u300b, \u3010\u3011, \uff1a, \uff06, \uff08\uff09 in 400+
# paragraphs, all at the normal ~50-character width. Counting those sent every English bullet line and
# every \u300aClan\u300b paragraph to the Japanese wrap at 30 characters (2026-10-31: half-width lines in the card
# detail screen).
_CJK = re.compile('[\u3040-\u30fa\u30fc-\u30ff\u3400-\u9fff\uf900-\ufaff\uff66-\uff9f]')
# Japanese line-breaking rules, as in the game's own text (none of its 7,262 wrapped paragraphs starts a line
# with these, except '・' bullets after a hard break): no line starts with NO_START, none ends with NO_END
NO_START = set(')]}、。，．,.：；？！?!・ー～…‥」』）】〕］｝〉》〙〗"\'ぁぃぅぇぉっゃゅょゎゕゖァィゥェォッャュョヮヵヶ々ゝゞヽヾ')
NO_END = set('([{「『（【〔［｛〈《〘〖')
# Card-text badges ({i:50}+, icons/icons.json) are wider than an icon: (Japanese characters, English
# characters) they take, from their image width at the badge height 35 px (~27 px per Japanese character
# and ~17 px per English one in the 1080p text box).
BADGE_UNITS = {50: (4, 6), 51: (2, 2), 52: (7, 12), 53: (7, 11)}


def _visible_len(s, cjk=False):
    """Width of s in characters of the text box (an icon = 2, a badge = its own width)."""
    n = 0
    for t in _TOKEN.findall(s):
        if t[0] == '\ue06e':
            code = ord(t[1]) if len(t) > 1 else 0
            if code in BADGE_UNITS:
                n += BADGE_UNITS[code][0 if cjk else 1]
            else:
                n += 2 + max(0, len(t) - 3)    # a '+' and its digits / a count marker and its count: one less
        elif '\ue070' <= t[0] <= '\ue07f':
            n += 1
        else:
            n += len(t)
    return n


LINE_CJK = 30  # Japanese/Chinese lines are ~30 characters, with no spaces to break at


def _wrap(p, line=None, line_cjk=None):
    if _CJK.search(p):
        return _wrap_cjk(p, line_cjk)
    tokens = _TOKEN.findall(p)
    words, cur = [], ''           # words = runs of tokens between real spaces (never the space inside an icon)
    for t in tokens:
        if t == ' ':
            words.append(cur)
            cur = ''
        else:
            cur += t
    words.append(cur)
    lines, cur = [], ''
    for w in words:
        trial = (cur + ' ' + w) if cur else w
        if cur and _visible_len(trial) > (line or LINE):
            lines.append(cur + ' ')
            cur = w
        else:
            cur = trial
    lines.append(cur)
    return '\ue001'.join(lines)


def _wrap_cjk(p, line_cjk=None):
    limit = line_cjk or LINE_CJK
    lines, cur = [], []           # cur = the tokens of the line being filled
    width = lambda ts: _visible_len(''.join(ts), cjk=True)
    for t in _TOKEN.findall(p):
        if cur and width(cur + [t]) > limit:
            if t in NO_START and width(cur + [t]) <= limit + 2:
                cur.append(t)     # hang the punctuation on this line, as printed cards do
                continue
            carry = []
            # pull a closing-forbidden end ('「', '【') and the character before a start-forbidden one down
            # to the next line, but never more than 3 tokens
            while len(cur) > 1 and len(carry) < 3 and (cur[-1] in NO_END or (carry or [t])[0] in NO_START):
                carry.insert(0, cur.pop())
            lines.append(''.join(cur))
            cur = carry
        if t == ' ' and not cur:
            continue              # no line starts with a space; a name's space at a break just goes
        cur.append(t)
    lines.append(''.join(cur))
    return '\ue001'.join(lines)


def plain(text):
    """Game text -> markup (inverse of markup, for reading)."""
    names = {v: k for k, v in ICONS.items()}
    plus = {v: k for k, v in PLUS.items()}
    counted = {v[0]: k for k, v in COUNTED.items()}
    text = re.sub('(.)', lambda m: '{LB:%d}' % ord(m.group(1)), text, flags=re.S)  # vintage Limit Break
    text = re.sub('(.)', lambda m: '{GB:%d}' % ord(m.group(1)), text, flags=re.S)  # Generation Break N
    t = re.sub('(.)[-](.)',
               lambda m: '{' + counted.get(ord(m.group(1)), f'i:{ord(m.group(1))}') + ':' + str(ord(m.group(2))) + '}', text, flags=re.S)
    t = re.sub('(.)', lambda m: '{' + plus.get(ord(m.group(1)), f'i:{ord(m.group(1))}') + '}', t, flags=re.S)
    t = re.sub('(.)', lambda m: '{' + names.get(ord(m.group(1)), f'i:{ord(m.group(1))}') + '}', t, flags=re.S)
    return t.replace('', '')
