#!/usr/bin/env python3
"""Reference render of a pokecrystal map (greyscale tiles, no palettes) for side-by-side
comparison only: tools/render_crystal.py MapName W H tileset out.png [scale]"""
import os, sys
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pokecrystal')

def render(name, w, h, ts, scale=2):
    png = Image.open(os.path.join(R, 'gfx/tilesets', ts + '.png')).convert('L')
    tw = png.width // 8
    meta = open(os.path.join(R, 'data/tilesets', ts + '_metatiles.bin'), 'rb').read()
    blk = open(os.path.join(R, 'maps', name + '.blk'), 'rb').read()
    img = Image.new('L', (w * 32, h * 32), 255)
    for i, b in enumerate(blk[:w * h]):
        for j in range(16):
            t = meta[b * 16 + j]
            t = t - 0x20 if t >= 0x80 else t
            sx, sy = (t % tw) * 8, (t // tw) * 8
            if sy + 8 <= png.height:
                img.paste(png.crop((sx, sy, sx + 8, sy + 8)), ((i % w) * 32 + (j % 4) * 8, (i // w) * 32 + (j // 4) * 8))
    return img.resize((img.width * scale, img.height * scale), Image.NEAREST)

if __name__ == '__main__':
    a = sys.argv
    render(a[1], int(a[2]), int(a[3]), a[4], int(a[6]) if len(a) > 6 else 2).save(a[5])
