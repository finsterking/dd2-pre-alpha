import json,os,glob,sys
from PIL import Image, ImageChops, ImageStat
S=r"I:\Dear Days 2 Modded\Modding Stuff\sets\bt17"
B=r"B:\Cardfight Vanguard\Cardfight Vanguard Jap Faces"
d=json.load(open(S+r"\_data\dingdongdb.json",encoding='utf-8'))
CROP=(55,8,295,270)
def sig(p):
    im=Image.open(p).convert('L').resize((350,510)).crop(CROP).resize((48,52))
    return im
res={}
for code,recs in sorted(d.items()):
    base=code[:-2].replace('/','_')
    if os.path.exists(os.path.join(S,'art','printed',base+'_jp.png')): continue
    en=os.path.join(S,'art','printed',base+'_en.png')
    if not os.path.exists(en): continue
    e=sig(en); best=None
    for r in recs:
        if r.get('lang')!='jp' or not r.get('img'): continue
        for ext in ('.jpg','.png'):
            p=os.path.join(B,r['dir'],r['img']+ext)
            if os.path.exists(p):
                diff=ImageStat.Stat(ImageChops.difference(e,sig(p))).mean[0]
                if best is None or diff<best[0]: best=(diff,p)
    res[code[:-2]]=best
ok={k:v for k,v in res.items() if v and v[0]<25}
bad={k:v for k,v in res.items() if v and v[0]>=25}
none=[k for k,v in res.items() if not v]
print('match',len(ok),'doubtful',len(bad),'no scan',len(none))
for k,v in sorted(bad.items()): print(' doubt',k,round(v[0],1),os.path.basename(v[1]))
import statistics; print('diff median',statistics.median(v[0] for v in ok.values()), 'max ok', max(v[0] for v in ok.values()))
json.dump({k:v[1] for k,v in ok.items()},open(sys.argv[1],'w'),indent=1)
