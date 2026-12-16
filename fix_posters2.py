import json, os, subprocess
from PIL import Image, ImageStat

REPO = '/home/sandbox/eml/09-opus-motion'
OUT = '/home/sandbox/out-opus'

targets = [
    ('fx', 'emote-pop'), ('fx', 'impact-frame'), ('fx', 'ink-blot-stop'), ('fx', 'scribble-ball'),
    ('fx', 'smoke-puffs'), ('fx', 'sparkle-burst'), ('shape', 'ink-brush-stroke'),
    ('text', 'key-takeaway-highlight'), ('text', 'typewriter-signature'),
]

# also re-check the ones reported by the parent
for c, i in [('data', 'chapter-countdown'), ('text', 'chapter-countdown'), ('fx', 'copper-proof-pull'),
             ('shape', 'copper-proof-pull'), ('3d', 'copper-proof-pull')]:
    if os.path.exists(os.path.join(OUT, c, i + '.webm')):
        targets.append((c, i))

def best_frame(src):
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src],
                               capture_output=True, text=True).stdout.strip() or 1)
    best = None
    for frac in (0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 0.98):
        ss = round(dur * frac, 2)
        tmp = '/tmp/f.png'
        if os.path.exists(tmp):
            os.remove(tmp)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-c:v', 'libvpx-vp9', '-i', src,
                        '-frames:v', '1', tmp], capture_output=True)
        if not os.path.exists(tmp):
            continue
        im = Image.open(tmp).convert('RGBA')
        bg = Image.new('RGB', im.size, (10, 11, 20))
        bg.paste(im, (0, 0), im)
        g = bg.convert('L')
        st = ImageStat.Stat(g)
        score = st.stddev[0] * (1 + st.mean[0] / 255.0)
        if best is None or score > best[0]:
            best = (score, bg, ss)
        os.remove(tmp)
    return best

fixed = 0
for c, i in targets:
    src = os.path.join(OUT, c, i + '.webm')
    if not os.path.exists(src):
        print('no clip', c, i)
        continue
    best = best_frame(src)
    if not best:
        print('no frame', c, i)
        continue
    score, img, ss = best
    outdir = os.path.join(REPO, c, 'posters')
    os.makedirs(outdir, exist_ok=True)
    out = os.path.join(outdir, i + '.jpg')
    img.save(out, 'JPEG', quality=82)
    print('fixed', c, i, 'at', ss, 'score', round(score, 1), os.path.getsize(out))
    fixed += 1
print('fixed', fixed)
