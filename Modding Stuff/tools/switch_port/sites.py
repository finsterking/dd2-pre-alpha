"""Find Switch functions by what they fire or write (no vtables needed):
  fire N...  functions that put event N in w1 shortly before fire_event 0x34bd90 / fire_event_src 0x34c990 / the event core 0x34bf00
  hist N...  functions that put history type N in w2 shortly before the record builder 0x9d1f0
usage: python -X utf8 sites.py fire 242 407
       python -X utf8 sites.py hist 18 97"""
import re, bisect, sys
from pathlib import Path
AN = Path(__file__).resolve().parents[2] / 'analysis/switch_port'
TARGETS = {'fire': ({0x34bd90: 'fire_event', 0x34c990: 'fire_event_src', 0x34bf00: 'event_core'}, 'w1'),
           'hist': ({0x9d1f0: 'record_builder'}, 'w2')}


def main():
    calls, reg = TARGETS[sys.argv[1]]
    want = {int(x, 0) for x in sys.argv[2:]}
    lines = (AN / 'sw_all.asm').read_text(encoding='utf8').split('\n')
    rows = [l.split('\t') for l in (AN / 'sw_funcs.tsv').read_text(encoding='utf8').split('\n') if l]
    starts = [int(r[0], 16) for r in rows]
    seen = set()
    for i, l in enumerate(lines):
        m = re.search(r'\tbl #(0x[0-9a-f]+)$', l)
        if not m or int(m.group(1), 16) not in calls:
            continue
        for j in range(max(0, i - 10), i):
            mm = re.search(rf'mov {reg}, #(0x[0-9a-f]+|\d+)$', lines[j])
            if mm and int(mm.group(1), 0) in want:
                a = int(l.split('\t')[0], 16)
                f = rows[bisect.bisect_right(starts, a) - 1]
                key = (int(mm.group(1), 0), f[0], a)
                if key not in seen:
                    seen.add(key)
                    print(key[0], calls[int(m.group(1), 16)], hex(a), 'in', f[0], f[1])


if __name__ == '__main__':
    main()
