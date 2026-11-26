import sys, json, time, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r'I:\Dear Days 2 Modded\Modding Stuff\sets\dzss13\_data')
from fetch_dingdongdb import records
def page(code):
    url = "https://dingdongdb.me/vanguard/cards/" + urllib.parse.quote(code, safe="")
    req = urllib.request.Request(url, headers={"User-Agent": "dd2-mod-research (personal, 1 req/s)"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    time.sleep(1)
    return html, records(html)
if __name__=='__main__':
    for code in sys.argv[1:]:
        html, recs = page(code)
        print('##', code, len(recs))
        for r in recs:
            print('  ', {k: r.get(k) for k in ('id','n','nj','lang','rar','img','ng','ill')})
