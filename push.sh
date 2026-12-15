#!/bin/bash
set -e
MSG="${1:-wave}"
rsync -a /home/sandbox/out-opus/ /home/sandbox/eml/09-opus-motion/ --include='*/' --include='*.webm' --include='*.jpg' --exclude='*'
# remove repo clips that no longer exist in the render output (dropped as broken)
for f in $(cd /home/sandbox/eml/09-opus-motion && ls */*.webm 2>/dev/null); do
  [ -f "/home/sandbox/out-opus/$f" ] || { echo "stale: $f"; rm -f "/home/sandbox/eml/09-opus-motion/$f"; }
done
for f in /home/sandbox/out-opus/*/*.webm; do
  sz=$(stat -c%s "$f"); if [ "$sz" -gt 25000000 ]; then
    ffmpeg -v error -y -c:v libvpx-vp9 -i "$f" -c:v libvpx-vp9 -crf 48 -b:v 0 -pix_fmt yuva420p -auto-alt-ref 0 -row-mt 1 -an "$f.small.webm" && mv "$f.small.webm" "$f" && echo "shrunk $(basename $f) $sz -> $(stat -c%s "$f")"
  fi
done
for f in /home/sandbox/out-opus/*/*.webm; do cat=$(basename $(dirname $f)); id=$(basename $f .webm); out="/home/sandbox/out-opus/$cat/posters/$id.jpg"; mkdir -p "/home/sandbox/out-opus/$cat/posters"; [ -f "$out" ] || ffmpeg -v error -y -ss 1.2 -c:v libvpx-vp9 -i "$f" -vf "scale=360:-2" -frames:v 1 -q:v 6 "$out" 2>/dev/null; done
python3 /home/sandbox/render/build_index.py
python3 /home/sandbox/render/gen_page.py
rsync -a /home/sandbox/out-sfx/ /home/sandbox/eml/10-sounds/
python3 /home/sandbox/render/gen_sounds.py
cd /home/sandbox/eml
git add -A 09-opus-motion 10-sounds index.html
if git diff --cached --quiet; then echo "nothing to commit"; exit 0; fi
git -c user.name=library -c user.email=library@local commit -q -m "$MSG"
git push -q origin main && echo "pushed: $MSG"
