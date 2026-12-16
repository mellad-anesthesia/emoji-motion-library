import json, os
from PIL import Image, ImageStat

rows = json.load(open('/home/sandbox/eml/09-opus-motion/index.json'))
bad = []
for r in rows:
    p = '/home/sandbox/eml/09-opus-motion/%s/posters/%s.jpg' % (r['category'], r['id'])
    if not os.path.exists(p):
        bad.append((r['category'], r['id'], 'missing'))
        continue
    sz = os.path.getsize(p)
    if sz < 1500:
        bad.append((r['category'], r['id'], 'tiny %d' % sz))
        continue
    try:
        im = Image.open(p).convert('L')
        st = ImageStat.Stat(im)
        if st.stddev[0] < 6:
            bad.append((r['category'], r['id'], 'flat std=%.1f mean=%.0f' % (st.stddev[0], st.mean[0])))
    except Exception as e:
        bad.append((r['category'], r['id'], 'unreadable %s' % e))

print('total', len(rows), 'bad', len(bad))
for b in bad[:40]:
    print(b)
