import sys, json
sys.path.insert(0,'.')
from ddb import page
codes = sys.argv[1:]
out = {}
try: out = json.load(open('ddb_acc.json', encoding='utf-8'))
except Exception: pass
for c in codes:
    if c in out: continue
    try:
        _, recs = page(c)
    except Exception as e:
        print(c, 'ERR', e); continue
    out[c] = recs
    print(c, len(recs), recs[0]['n'] if recs else '-')
json.dump(out, open('ddb_acc.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
