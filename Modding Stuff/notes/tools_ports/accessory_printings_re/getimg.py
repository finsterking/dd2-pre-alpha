import sys, json, os, time, urllib.request, io
sys.stdout.reconfigure(encoding='utf-8')
from PIL import Image
d = json.load(open('ddb_acc.json', encoding='utf-8'))
recs = {}
for c, rs in d.items():
    for r in rs: recs[r['id']] = r
def setof(cid):
    s = cid.split('/')[0]
    return s
for cid, r in sorted(recs.items()):
    fn = 'img/' + cid.replace('/', '_') + '.webp'
    if os.path.exists(fn): continue
    url = 'https://cdn.dingdongdb.me/images/cfv/%s/%s/%s.webp' % (r['lang'], setof(cid), r['img'])
    try:
        b = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'dd2-mod-research (personal, 1 req/s)'}), timeout=30).read()
        open(fn, 'wb').write(b); print('ok', cid, len(b))
    except Exception as e:
        print('ERR', cid, url, e)
    time.sleep(0.5)
