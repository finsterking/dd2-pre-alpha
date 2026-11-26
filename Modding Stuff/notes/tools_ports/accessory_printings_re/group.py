# group printings by artwork: dHash of the art window (top ~60 % of the card, no frame text)
import sys, json, os, collections
sys.stdout.reconfigure(encoding='utf-8')
from PIL import Image
d = json.load(open('ddb_acc.json', encoding='utf-8'))
def dhash(fn):
    im = Image.open(fn).convert('L')
    w, h = im.size
    im = im.crop((int(w*.12), int(h*.12), int(w*.88), int(h*.62))).resize((17, 16))
    p = list(im.getdata())
    return sum(1 << i for i in range(256) if p[(i//16)*17 + i%16] > p[(i//16)*17 + i%16 + 1])
def dist(a, b): return bin(a ^ b).count('1')
out = {}
done = set()
for c, rs in d.items():
    key = tuple(sorted(r['id'] for r in rs))
    if key in done: continue
    done.add(key)
    hs = {}
    for r in rs:
        fn = 'img/' + r['id'].replace('/', '_') + '.webp'
        if not os.path.exists(fn): fn = fn[:-5] + '.png'
        if os.path.exists(fn): hs[r['id']] = dhash(fn)
    groups = []
    for cid, h in sorted(hs.items()):
        for g in groups:
            if dist(g[0][1], h) <= 40: g.append((cid, h)); break
        else: groups.append([(cid, h)])
    out[c] = [[cid for cid, _ in g] for g in groups]
    print('##', c, rs[0]['n'], '-', len(groups), 'arts,', len(hs), 'of', len(rs), 'images')
    for g in groups: print('   ', ' '.join(cid for cid, _ in g))
json.dump(out, open('art_groups.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
