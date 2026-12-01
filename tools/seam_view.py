#!/usr/bin/env python3
"""Player's-view seam checker.

Reproduces how src/fieldmap.c composes what is drawn around a map:
  * the map's own blocks;
  * for each connection, a strip of the neighbour copied into the 7-block margin
    (8 columns on the east side), clipped to the margin, at the connection offset;
  * everywhere else (margin not covered by a connection, corners, and anything
    further out) the map's border block, tiled by local coordinate modulo border size.
For each connection it compares, tile by tile, what map A draws and what map B draws
for the same world positions inside the screen window around every crossing tile
(7 blocks left/right, 5 up/down, +1 for scrolling), and writes a side-by-side PNG.

Usage: tools/seam_view.py [-o SUFFIX] [MapA MapB ...]   (default: all Johto seams)
       tools/seam_view.py --edge Map DIR                 (view of an unconnected edge)
"""
import json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_map as R
from PIL import Image, ImageDraw

ROOT = R.ROOT
MARGIN = 7
VIEW_X, VIEW_Y = 7, 5
_layouts = {l['id']: l for l in json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts'] if 'id' in l}
_dirs = R.tileset_dirs()
_maps = {}


class MapData:
    def __init__(self, name):
        self.name = name
        self.json = json.load(open(os.path.join(ROOT, 'data/maps', name, 'map.json')))
        L = _layouts[self.json['layout']]
        self.w, self.h = L['width'], L['height']
        self.blocks = R.read_blocks(L['blockdata_filepath'])
        self.bw, self.bh = L['border_width'], L['border_height']
        self.border = R.read_blocks(L['border_filepath'])
        self.renderer = R.Renderer(R.Tileset(_dirs[L['primary_tileset']]), R.Tileset(_dirs[L['secondary_tileset']]))
        self.conns = self.json.get('connections') or []

    def own(self, x, y):
        return self.blocks[y * self.w + x] if 0 <= x < self.w and 0 <= y < self.h else None

    def view(self, x, y):
        """Block drawn at local (x, y) while this map is the current map: (block, source)."""
        b = self.own(x, y)
        if b is not None:
            return b, 'map'
        if -MARGIN <= x <= self.w + MARGIN and -MARGIN <= y < self.h + MARGIN:   # inside the backup map
            for c in self.conns:
                o, off, d = get_map_by_id(c['map']), c['offset'], c['direction']
                if d == 'left' and -MARGIN <= x < 0:
                    s = o.own(o.w + x, y - off)
                elif d == 'right' and self.w <= x <= self.w + MARGIN:
                    s = o.own(x - self.w, y - off)
                elif d == 'up' and -MARGIN <= y < 0:
                    s = o.own(x - off, o.h + y)
                elif d == 'down' and self.h <= y < self.h + MARGIN:
                    s = o.own(x - off, y - self.h)
                else:
                    continue
                if s is not None:
                    return s, 'conn'
        return self.border[(x % self.bw) + (y % self.bh) * self.bw] | 0x400, 'border'


def get_map(name):
    if name not in _maps:
        _maps[name] = MapData(name)
    return _maps[name]


def get_map_by_id(mid):
    for d in os.listdir(os.path.join(ROOT, 'data/maps')):
        p = os.path.join(ROOT, 'data/maps', d, 'map.json')
        if d in _maps and _maps[d].json['id'] == mid:
            return _maps[d]
    for d in os.listdir(os.path.join(ROOT, 'data/maps')):
        p = os.path.join(ROOT, 'data/maps', d, 'map.json')
        if os.path.exists(p) and json.load(open(p))['id'] == mid:
            return get_map(d)
    raise KeyError(mid)


def walk(b):
    return b is not None and not b & 0xC00 and b >> 12 == 3


def b_origin(a, c):
    """Origin of connected map b in a's local coordinates."""
    b = get_map_by_id(c['map'])
    d, off = c['direction'], c['offset']
    return b, {'left': (-b.w, off), 'right': (a.w, off), 'up': (off, -b.h), 'down': (off, a.h)}[d]


def draw(m, x0, y0, x1, y1, scale=2):
    img = Image.new('RGB', ((x1 - x0) * 16, (y1 - y0) * 16))
    shade = Image.new('RGB', (16, 16), (0, 0, 0))
    for y in range(y0, y1):
        for x in range(x0, x1):
            b, src = m.view(x, y)
            t = m.renderer.metatile(b & 0x3FF)
            if src == 'border':
                t = Image.blend(t, shade, 0.25)
            img.paste(t, ((x - x0) * 16, (y - y0) * 16))
    return img.resize((img.width * scale, img.height * scale), Image.NEAREST)


def check(a_name, b_name, suffix, quiet=False):
    a = get_map(a_name)
    conn = [c for c in a.conns if get_map_by_id(c['map']).name == b_name]
    assert conn, 'no connection %s -> %s' % (a_name, b_name)
    b, (ox, oy) = b_origin(a, conn[0])
    d = conn[0]['direction']
    back = [c for c in b.conns if get_map_by_id(c['map']).name == a_name]
    assert back, 'no reverse connection'
    _, (rx, ry) = b_origin(b, back[0])
    assert (rx, ry) == (-ox, -oy), ('offsets disagree', (ox, oy), (rx, ry))
    # crossing tiles (a-local coords of the a-side tile)
    cross = []
    if d in ('left', 'right'):
        ax, dx = (0, -1) if d == 'left' else (a.w - 1, 1)
        cross = [(ax, y, dx, 0) for y in range(a.h) if walk(a.own(ax, y)) and walk(b.own(ax + dx - ox, y - oy))]
    else:
        ay, dy = (0, -1) if d == 'up' else (a.h - 1, 1)
        cross = [(x, ay, 0, dy) for x in range(a.w) if walk(a.own(x, ay)) and walk(b.own(x - ox, ay + dy - oy))]
    # Screen window is 7 blocks left/right and 5 up/down of the player. A world position can
    # only "change" at the crossing if it is on screen both just before (player on a's tile,
    # drawn by a) and just after (player on b's tile, drawn by b). 'cells' is the union of the
    # two windows (what gets rendered); 'both' is their intersection (what gets diffed).
    cells, both = set(), set()
    win = lambda px, py: {(x, y) for y in range(py - VIEW_Y, py + VIEW_Y + 1) for x in range(px - VIEW_X, px + VIEW_X + 1)}
    for cx, cy, dx, dy in cross:
        wa, wb = win(cx, cy), win(cx + dx, cy + dy)
        cells |= wa | wb
        both |= wa & wb
    mism = []
    for x, y in sorted(both, key=lambda p: (p[1], p[0])):
        (ba, sa), (bb, sb) = a.view(x, y), b.view(x - ox, y - oy)
        if ba & 0x3FF != bb & 0x3FF:
            mism.append((x, y, ba & 0x3FF, sa, bb & 0x3FF, sb))
    x0, x1 = min(c[0] for c in cells), max(c[0] for c in cells) + 1
    y0, y1 = min(c[1] for c in cells), max(c[1] for c in cells) + 1
    ia, ib = draw(a, x0, y0, x1, y1), draw(b, x0 - ox, y0 - oy, x1 - ox, y1 - oy)
    for img in (ia, ib):
        dr = ImageDraw.Draw(img)
        for x, y, *_ in mism:
            dr.rectangle([(x - x0) * 32, (y - y0) * 32, (x - x0) * 32 + 31, (y - y0) * 32 + 31], outline=(255, 0, 0), width=2)
        for cx, cy, dx, dy in cross:
            for px, py in ((cx, cy), (cx + dx, cy + dy)):
                dr.rectangle([(px - x0) * 32 + 12, (py - y0) * 32 + 12, (px - x0) * 32 + 19, (py - y0) * 32 + 19], outline=(255, 255, 0))
    out = Image.new('RGB', (ia.width * 2 + 16, ia.height + 14), (255, 255, 255))
    out.paste(ia, (0, 14)); out.paste(ib, (ia.width + 16, 14))
    dr = ImageDraw.Draw(out)
    dr.text((2, 1), 'drawn from %s (darker = border)' % a.name, fill=(0, 0, 0))
    dr.text((ia.width + 18, 1), 'drawn from %s' % b.name, fill=(0, 0, 0))
    p = os.path.abspath(os.path.join(ROOT, '..', 'renders', 'seam_%s_%s_%s.png' % (a.name, b.name, suffix)))
    out.save(p)
    print('%s <-> %s (%s, %s origin in %s coords = %d,%d): crossing tiles %s; %d mismatches -> %s' % (
        a.name, b.name, d, b.name, a.name, ox, oy, [(c[0], c[1]) for c in cross], len(mism), p))
    if not quiet:
        for x, y, ba, sa, bb, sb in mism:
            print('   %s(%d,%d) = %s(%d,%d): %s shows %03X [%s], %s shows %03X [%s]' % (
                a.name, x, y, b.name, x - ox, y - oy, a.name, ba, sa, b.name, bb, sb))
    return mism


def edge(name, direction, suffix='edge'):
    m = get_map(name)
    if direction == 'up':
        xs = [x for x in range(m.w) if walk(m.own(x, 0))]; pts = [(x, 0) for x in xs]
    elif direction == 'down':
        pts = [(x, m.h - 1) for x in range(m.w) if walk(m.own(x, m.h - 1))]
    elif direction == 'left':
        pts = [(0, y) for y in range(m.h) if walk(m.own(0, y))]
    else:
        pts = [(m.w - 1, y) for y in range(m.h) if walk(m.own(m.w - 1, y))]
    x0, x1 = min(p[0] for p in pts) - VIEW_X, max(p[0] for p in pts) + VIEW_X + 1
    y0, y1 = min(p[1] for p in pts) - VIEW_Y, max(p[1] for p in pts) + VIEW_Y + 1
    p = os.path.abspath(os.path.join(ROOT, '..', 'renders', 'edge_%s_%s_%s.png' % (name, direction, suffix)))
    draw(m, x0, y0, x1, y1).save(p)
    print('edge %s %s: walkable edge tiles %s -> %s' % (name, direction, pts, p))


SEAMS = [('NewBarkTown', 'Route29'), ('Route29', 'CherrygroveCity'), ('CherrygroveCity', 'Route30')]

if __name__ == '__main__':
    args = sys.argv[1:]
    suffix = 'view'
    if args[:1] == ['-o']:
        suffix, args = args[1], args[2:]
    if args[:1] == ['--edge']:
        edge(args[1], args[2], suffix)
    else:
        pairs = list(zip(args[0::2], args[1::2])) or SEAMS
        for a, b in pairs:
            check(a, b, suffix)
