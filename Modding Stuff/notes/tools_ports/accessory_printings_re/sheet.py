import sys, json, os
from PIL import Image, ImageDraw
d = json.load(open('ddb_acc.json', encoding='utf-8'))
recs = {r['id']: r for rs in d.values() for r in rs}
def fn(cid):
    f = 'img/' + cid.replace('/', '_') + '.webp'
    return f if os.path.exists(f) else f[:-5] + '.png'
ids = sys.argv[2:]
W, H = 150, 218
cols = 8
im = Image.new('RGB', (cols*W, ((len(ids)+cols-1)//cols)*(H+14)), 'white')
dr = ImageDraw.Draw(im)
for i, cid in enumerate(ids):
    x, y = (i % cols)*W, (i//cols)*(H+14)
    if os.path.exists(fn(cid)):
        im.paste(Image.open(fn(cid)).convert('RGB').resize((W-4, H)), (x+2, y))
    dr.text((x+2, y+H), cid, fill='black')
im.save(sys.argv[1])
