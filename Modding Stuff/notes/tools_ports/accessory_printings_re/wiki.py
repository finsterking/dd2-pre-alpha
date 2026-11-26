import sys, json, urllib.request, urllib.parse
sys.stdout.reconfigure(encoding="utf-8")
def api(**kw):
    kw.setdefault('format','json')
    u='https://cardfight.fandom.com/api.php?'+urllib.parse.urlencode(kw)
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent':'card-list-script/1.0'}), timeout=30))
if __name__=='__main__':
    for c in sys.argv[1:]:
        r=api(action='query', list='categorymembers', cmtitle=c, cmlimit=500)
        print(c, [m['title'] for m in r['query']['categorymembers']])
