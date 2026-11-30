#!/bin/bash
# Enlarge the newest mGBA screenshot for a ROM (basename without extension).
# Usage: tools/shot.sh <rom-basename> <out.png>
cd "$(dirname "$0")/.." || exit 1
f=$(ls -t "$1"-*.png 2>/dev/null | head -1)
[ -z "$f" ] && { echo "no screenshot"; exit 1; }
python3 -c "
from PIL import Image
Image.open('$f').resize((480,320),Image.NEAREST).save('$2')"
echo "$f"
