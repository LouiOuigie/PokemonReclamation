#!/usr/bin/env python3
"""Render a tileset's metatiles as a labelled sheet: tools/metatile_sheet.py gTileset_General gTileset_X out.png [scale]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_map as R
from PIL import Image, ImageDraw

def sheet(pri, sec, out, S=2, which='secondary'):
    d = R.tileset_dirs()
    r = R.Renderer(R.Tileset(d[pri]), R.Tileset(d[sec]))
    if which == 'secondary':
        start, n = 640, len(r.sec.metatiles) // 8
    else:
        start, n = 0, len(r.pri.metatiles) // 8
    cell = 16 * S + 1
    rows = (n + 15) // 16
    img = Image.new('RGB', (16 * cell + 30, rows * cell), (40, 40, 40))
    dr = ImageDraw.Draw(img)
    for i in range(n):
        x, y = i % 16, i // 16
        img.paste(r.metatile(start + i).resize((16 * S, 16 * S), Image.NEAREST), (30 + x * cell, y * cell))
        if x == 0:
            dr.text((1, y * cell + 8), '%03X' % (start + i), fill=(255, 255, 0))
    img.save(out)
    return img

if __name__ == '__main__':
    sheet(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 2)
