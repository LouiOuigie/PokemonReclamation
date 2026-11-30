#!/usr/bin/env python3
"""Render a pokefirered map layout to a PNG.

Usage: tools/render_map.py <LAYOUT_ID | layout name | map name | MAP_ID> [-o out.png]
                           [--scale N] [--border N] [--grid] [--collision] [--ids]

Block format (map.bin, u16 LE): bits 0-9 metatile id, 10-11 collision, 12-15 elevation.
Metatile (metatiles.bin): 8 u16 tile entries (4 bottom layer, 4 top layer);
  each entry: bits 0-9 tile, 10 hflip, 11 vflip, 12-15 palette.
Tiles 0-639 / metatiles 0-639 / palettes 0-6 come from the primary tileset,
tiles 640-1023 / metatiles 640-1023 / palettes 7-12 from the secondary.
"""
import argparse, json, os, re, struct, sys
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pokefirered')
NUM_TILES_IN_PRIMARY = 640
NUM_METATILES_IN_PRIMARY = 640
NUM_PALS_IN_PRIMARY = 7
NUM_PALS_TOTAL = 13


def tileset_dirs():
    """Map gTileset_X -> data dir, via src/data/tilesets/{headers,metatiles}.h."""
    hdr = open(os.path.join(ROOT, 'src/data/tilesets/headers.h')).read()
    met = open(os.path.join(ROOT, 'src/data/tilesets/metatiles.h')).read()
    sym2dir = {m.group(1): m.group(2) for m in
               re.finditer(r'(gMetatiles_\w+)\[\]\s*=\s*INCBIN_U16\("([^"]+)/metatiles\.bin"\)', met)}
    out = {}
    for m in re.finditer(r'const struct Tileset (gTileset_\w+)\s*=\s*\{(.*?)\};', hdr, re.S):
        mm = re.search(r'\.metatiles\s*=\s*(\w+)', m.group(2))
        if mm and mm.group(1) in sym2dir:
            out[m.group(1)] = sym2dir[mm.group(1)]
    return out


class Tileset:
    def __init__(self, d):
        self.dir = os.path.join(ROOT, d)
        img = Image.open(os.path.join(self.dir, 'tiles.png'))
        assert img.mode == 'P', 'tiles.png must be indexed'
        self.w, self.h = img.size
        self.px = img.load()
        self.ntiles = (self.w // 8) * (self.h // 8)
        data = open(os.path.join(self.dir, 'metatiles.bin'), 'rb').read()
        self.metatiles = struct.unpack('<%dH' % (len(data) // 2), data)
        data = open(os.path.join(self.dir, 'metatile_attributes.bin'), 'rb').read()
        self.attrs = struct.unpack('<%dI' % (len(data) // 4), data)
        self.pals = []
        for i in range(16):
            p = os.path.join(self.dir, 'palettes', '%02d.pal' % i)
            cols = [(0, 0, 0)] * 16
            if os.path.exists(p):
                lines = open(p).read().split('\n')[3:19]
                cols = [tuple(int(v) for v in l.split()) for l in lines if l.strip()]
            self.pals.append(cols)

    def tile(self, n):
        """8x8 list of colour indices."""
        if n >= self.ntiles:
            return [[0] * 8 for _ in range(8)]
        tx, ty = (n % (self.w // 8)) * 8, (n // (self.w // 8)) * 8
        return [[self.px[tx + x, ty + y] & 15 for x in range(8)] for y in range(8)]


class Renderer:
    def __init__(self, primary, secondary):
        self.pri, self.sec = primary, secondary
        self.pals = [(self.pri if i < NUM_PALS_IN_PRIMARY else self.sec).pals[i] for i in range(NUM_PALS_TOTAL)]
        self.pals += [[(255, 0, 255)] * 16] * (16 - NUM_PALS_TOTAL)
        self.cache = {}

    def metatile(self, mid):
        if mid in self.cache:
            return self.cache[mid]
        ts, idx = (self.pri, mid) if mid < NUM_METATILES_IN_PRIMARY else (self.sec, mid - NUM_METATILES_IN_PRIMARY)
        img = Image.new('RGB', (16, 16), self.pals[0][0])
        px = img.load()
        ents = ts.metatiles[idx * 8: idx * 8 + 8]
        if len(ents) < 8:
            ents = [0] * 8
        for i, e in enumerate(ents):
            t, hf, vf, pal = e & 0x3FF, e & 0x400, e & 0x800, e >> 12
            src = self.pri.tile(t) if t < NUM_TILES_IN_PRIMARY else self.sec.tile(t - NUM_TILES_IN_PRIMARY)
            ox, oy = (i % 2) * 8, ((i % 4) // 2) * 8
            for y in range(8):
                for x in range(8):
                    c = src[7 - y if vf else y][7 - x if hf else x]
                    if c == 0:
                        continue  # colour 0 is transparent on every BG layer
                    px[ox + x, oy + y] = self.pals[pal][c]
        self.cache[mid] = img
        return img

    def attr(self, mid):
        ts, idx = (self.pri, mid) if mid < NUM_METATILES_IN_PRIMARY else (self.sec, mid - NUM_METATILES_IN_PRIMARY)
        return ts.attrs[idx] if idx < len(ts.attrs) else 0


def find_layout(key):
    layouts = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']
    layouts = [l for l in layouts if 'id' in l]
    for l in layouts:
        if key in (l['id'], l['name'], l['name'].replace('_Layout', '')):
            return l
    mj = os.path.join(ROOT, 'data/maps', key, 'map.json')
    if not os.path.exists(mj):
        for d in os.listdir(os.path.join(ROOT, 'data/maps')):
            p = os.path.join(ROOT, 'data/maps', d, 'map.json')
            if os.path.exists(p) and json.load(open(p)).get('id') == key:
                mj = p
                break
    if os.path.exists(mj):
        lid = json.load(open(mj))['layout']
        for l in layouts:
            if l['id'] == lid:
                return l
    sys.exit('layout/map not found: ' + key)


def read_blocks(path):
    data = open(os.path.join(ROOT, path), 'rb').read()
    return struct.unpack('<%dH' % (len(data) // 2), data)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('layout')
    ap.add_argument('-o', '--out')
    ap.add_argument('--scale', type=int, default=2)
    ap.add_argument('--border', type=int, default=0, help='metatiles of border to draw around the map')
    ap.add_argument('--grid', action='store_true', help='draw grid with coordinates')
    ap.add_argument('--collision', action='store_true', help='tint impassable blocks red')
    ap.add_argument('--raw', nargs=3, metavar=('DIR', 'W', 'H'), help='render an unregistered layout: data/layouts/DIR with W x H, tilesets of the given layout argument')
    ap.add_argument('--ids', action='store_true', help='print the block grid (metatile ids in hex) to stdout')
    a = ap.parse_args()

    L = find_layout(a.layout)
    dirs = tileset_dirs()
    r = Renderer(Tileset(dirs[L['primary_tileset']]), Tileset(dirs[L['secondary_tileset']]))
    if a.raw:
        L = dict(L, name=a.raw[0], width=int(a.raw[1]), height=int(a.raw[2]),
                 blockdata_filepath='data/layouts/%s/map.bin' % a.raw[0], border_filepath='data/layouts/%s/border.bin' % a.raw[0])
    w, h = L['width'], L['height']
    blocks = read_blocks(L['blockdata_filepath'])
    assert len(blocks) == w * h, 'map.bin size %d != %dx%d' % (len(blocks), w, h)
    bw, bh = L.get('border_width', 2), L.get('border_height', 2)
    border = read_blocks(L['border_filepath']) if bw and bh else ()
    B = a.border
    img = Image.new('RGB', ((w + 2 * B) * 16, (h + 2 * B) * 16))
    tint = Image.new('RGB', (16, 16), (255, 0, 0))
    for y in range(-B, h + B):
        for x in range(-B, w + B):
            if 0 <= x < w and 0 <= y < h:
                b = blocks[y * w + x]
            elif border:
                b = border[(y % bh) * bw + (x % bw)] | 0x400
            else:
                continue
            m = r.metatile(b & 0x3FF)
            if a.collision and (b & 0xC00):
                m = Image.blend(m, tint, 0.35)
            img.paste(m, ((x + B) * 16, (y + B) * 16))
    if a.scale != 1:
        img = img.resize((img.width * a.scale, img.height * a.scale), Image.NEAREST)
    if a.grid:
        d = ImageDraw.Draw(img)
        s = 16 * a.scale
        for x in range(w + 2 * B):
            for y in range(h + 2 * B):
                d.rectangle([x * s, y * s, x * s + s, y * s + s], outline=(0, 0, 0))
        for x in range(w):
            d.text(((x + B) * s + 2, B * s + 1), str(x), fill=(255, 255, 0))
        for y in range(h):
            d.text((B * s + 2, (y + B) * s + s // 2), str(y), fill=(255, 255, 0))
    if a.ids:
        for y in range(h):
            print(' '.join('%03X%s%X' % (blocks[y * w + x] & 0x3FF, '#' if blocks[y * w + x] & 0xC00 else '.', blocks[y * w + x] >> 12) for x in range(w)))
    out = a.out or os.path.join(ROOT, '..', 'renders', L['name'].replace('_Layout', '') + '.png')
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.save(out)
    print(os.path.abspath(out), img.size)


if __name__ == '__main__':
    main()
