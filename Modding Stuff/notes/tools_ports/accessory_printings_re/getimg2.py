import sys, json, os, time, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open('ddb_acc.json', encoding='utf-8'))
recs = {r['id']: r for rs in d.values() for r in rs}
UA = {'User-Agent': 'dd2-mod-research (personal, 1 req/s)'}
def get(url):
    try:
        b = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()
        return b if len(b) > 5000 else None
    except Exception: return None
    finally: time.sleep(0.7)
for cid, r in sorted(recs.items()):
    if os.path.exists('img/' + cid.replace('/', '_') + '.webp') or os.path.exists('img/' + cid.replace('/', '_') + '.png'): continue
    s = cid.split('/')[0]
    if r['lang'] == 'jp':
        urls = ['https://cf-vanguard.com/wordpress/wp-content/images/cardlist/%s/%s.png' % (s, r['img'])]
    else:
        sl = s.lower().replace('-', '')
        urls = ['https://en.cf-vanguard.com/wordpress/wp-content/images/cardlist/%s/%s.png' % (sl, r['img']),
                'https://en.cf-vanguard.com/wordpress/wp-content/images/cardlist/%s/%s.png' % (s, r['img'])]
    for u in urls:
        b = get(u)
        if b:
            open('img/' + cid.replace('/', '_') + '.png', 'wb').write(b); print('ok', cid, u); break
    else: print('MISS', cid, r['img'])
