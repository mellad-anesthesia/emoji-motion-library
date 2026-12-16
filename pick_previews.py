import os, subprocess
from PIL import Image, ImageStat

# candidate clips per folder card; pick the frame with the most visible content
cands = {
    '02-marks': ['check-mark', 'arrow-mark', 'question-mark', 'cross-mark'],
    '04-medical': ['icon-bp-monitor', 'icon-cardiogram', 'icon-iv-drip', 'icon-stethoscope', 'icon-ecg'],
}

for folder, clips in cands.items():
    print('==', folder)
    for mid in clips:
        src = os.path.join(folder, mid + '.webm')
        if not os.path.exists(src):
            print('  missing', mid)
            continue
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src],
                                   capture_output=True, text=True).stdout.strip() or 1)
        best = None
        for frac in (0.4, 0.6, 0.8, 0.95):
            ss = round(dur * frac, 2)
            tmp = '/tmp/c.png'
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
            # coverage: share of clearly lit pixels, ignores faint anti-aliasing
            hist = g.histogram()
            lit = sum(hist[90:]) / float(g.size[0] * g.size[1])
            score = lit
            if best is None or score > best[0]:
                best = (score, bg, ss)
            os.remove(tmp)
        if best:
            out = os.path.join(folder, 'posters', mid + '.jpg')
            os.makedirs(os.path.dirname(out), exist_ok=True)
            best[1].save(out, 'JPEG', quality=84)
            print('  %-20s lit=%.3f at %ss -> %s' % (mid, best[0], best[2], out))
