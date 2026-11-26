import sys; sys.stdout.reconfigure(encoding="utf-8")
import sys,collections
sys.path.insert(0, r'I:\Dear Days 2 Modded\Modding Stuff\tools\donor_modtool')
import modtool, tbb
from lpkg import Archive
arc = Archive(r'I:\Dear Days 2 Author\app', None)
jp = tbb.Tbb(arc.read(arc.by_h1(modtool.TEXT_TABLES['jp']))).sections[0]
en = tbb.Tbb(arc.read(arc.by_h1(modtool.TEXT_TABLES['en']))).sections[0]
rows = {modtool.card_id_of(r): r for r in modtool.master_rows(arc)}
groups = collections.defaultdict(list)
for cid in sorted(rows):
    groups[jp.get(cid)].append(cid)
want = set([jp.get(511), jp.get(4401)])
for cid,r in rows.items():
    if r[0x3C] in (3,23,28,31): want.add(jp.get(cid))
for nm in sorted(want, key=lambda n: min(groups[n])):
    print('==', nm)
    for cid in groups[nm]:
        r=rows[cid]
        print('  %5d %-16s type %2d rar %2d  %s' % (cid, modtool.card_code_of(r), r[0x3C], r[0x40], en.get(cid)))
