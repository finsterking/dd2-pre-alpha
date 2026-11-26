import sys,re
sys.path.insert(0, r'I:\Dear Days 2 Modded\Modding Stuff\tools\donor_modtool')
import modtool, tbb
from lpkg import Archive
arc = Archive(r'I:\Dear Days 2 Author\app', None)
text = tbb.Tbb(arc.read(arc.by_h1(modtool.TEXT_TABLES['jp'])))
pat = re.compile(sys.argv[1]); n=0
for r in modtool.master_rows(arc):
    cid = modtool.card_id_of(r)
    for si,s in enumerate(text.sections[4:12]):
        if isinstance(s, tbb.Mtbl) and s.get(cid) and pat.search(s.get(cid)):
            print(cid, modtool.card_code_of(r), 'type', r[0x3C], 'sec', si+4, repr(s.get(cid)[:160])); n+=1; break
    if n>=int(sys.argv[2]): break
print('name of 2890:', repr(text.sections[0].get(2890)), 'jp sec0')
