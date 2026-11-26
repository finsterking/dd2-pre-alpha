import sys,collections,re
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'I:\Dear Days 2 Modded\Modding Stuff\tools\donor_modtool')
sys.path.insert(0, r'I:\Dear Days 2 Modded\Modding Stuff\notes\tools_ports\egalt_re')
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
for nm in ('龍樹','無限鱗粉'):
    hit=0; tot=0; ctx=collections.Counter()
    for cid in rows:
        paras=[s.get(cid) for s in text.sections[4:12] if isinstance(s,tbb.Mtbl) and s.get(cid)]
        if any(nm in p.replace('\ue001','') for p in paras):
            tot+=1; hit+= any(names(p,nm) for p in paras)
            for p in paras:
                for m in re.finditer('.{0,2}'+nm+'.{0,4}', p.replace('\ue001','')): ctx[m.group()]+=1
    print(nm, 'cards naming it', tot, 'detected', hit, ctx.most_common(6))
