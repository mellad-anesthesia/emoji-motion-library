#!/bin/bash
set -e
MSG="${1:-wave}"
rsync -a /home/sandbox/out-opus/ /home/sandbox/eml/09-opus-motion/ --include='*/' --include='*.webm' --exclude='*'
python3 /home/sandbox/render/build_index.py
python3 /home/sandbox/render/gen_page.py
rsync -a /home/sandbox/out-sfx/ /home/sandbox/eml/10-sounds/
python3 /home/sandbox/render/gen_sounds.py
cd /home/sandbox/eml
git add -A 09-opus-motion 10-sounds index.html
if git diff --cached --quiet; then echo "nothing to commit"; exit 0; fi
git -c user.name=library -c user.email=library@local commit -q -m "$MSG"
git push -q origin main && echo "pushed: $MSG"
