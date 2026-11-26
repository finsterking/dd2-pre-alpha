import sys,collections
sys.path.insert(0, r'I:\Dear Days 2 Modded\Modding Stuff\tools\donor_modtool')
import modtool, tbb
from lpkg import Archive
arc = Archive(r'I:\Dear Days 2 Author\app', None)
text = tbb.Tbb(arc.read(arc.by_h1(modtool.TEXT_TABLES['jp'])))
rows = {modtool.card_id_of(r): r for r in modtool.master_rows(arc)}
TOK='トークン'
def names(t, nm):
    t=t.replace('\ue001',''); L=len(nm); i=t.find(nm)
    while i>=0:
        o = i>0 and t[i-1]=='「'; c = t[i+L:i+L+1]=='」'
        nx=t[i+L:]
        if (o and c) or nx.startswith(TOK) or (nx[:1] in ('の','・') and nx[1:].startswith(TOK)) or (L>=4 and TOK in nm): return True
        i=t.find(nm,i+1)
    return False
toks={}
for cid in sorted(rows):
    ty=rows[cid][0x3C]
    if ty in (3,23,28,31):
        nm=text.sections[0].get(cid)
        if nm and nm not in toks.values(): toks[cid]=nm
print(len(toks),'token names:', list(toks.values())[:40])
hits=collections.Counter()
for cid,r in rows.items():
    paras=[s.get(cid) for s in text.sections[4:12] if isinstance(s,tbb.Mtbl) and s.get(cid)]
    for tid,nm in toks.items():
        if any(names(p,nm) for p in paras): hits[nm]+=1
print(hits.most_common(40))
