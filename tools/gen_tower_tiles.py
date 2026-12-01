#!/usr/bin/env python3
"""Adds our own FireRed-style tiles for Sprout Tower's interior and Violet Gym to the
dojo tileset (data/tilesets/secondary/pewter_gym, shared by Pewter Gym and the Saffron Dojo).

Nothing existing is changed: the original 208 tiles and 101 metatiles stay as they are; new
tiles and metatiles are appended, and the two palette slots that tileset leaves unused
(10 and 11) get a dark-wood palette and the gym palette (black void, walkway wood, stone). Re-running regenerates everything
after the original data. All art here is drawn by this script (no ripped graphics).

Import METATILE (name -> metatile id) from here in the layout generators.
"""
import os, struct
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pokefirered')
TS = os.path.join(ROOT, 'data/tilesets/secondary/pewter_gym')
ORIG_TILES, ORIG_METATILES = 208, 101
FIRST_TILE = 640 + ORIG_TILES
FIRST_METATILE = 640 + ORIG_METATILES          # 0x2E5

# ---- palettes (index 0 is transparent) -------------------------------------------------
WOOD = [(0, 0, 0), (36, 24, 20), (96, 64, 44), (128, 90, 60), (156, 116, 80), (72, 48, 34), (70, 44, 30),
        (112, 74, 46), (160, 116, 76), (200, 160, 112), (30, 22, 26), (50, 38, 42), (56, 30, 26),
        (92, 50, 38), (216, 184, 96), (248, 240, 216)]
SKY = [(0, 0, 0), (8, 8, 16), (160, 208, 248), (224, 240, 255), (255, 255, 255), (88, 152, 232),
       (64, 112, 192), (48, 36, 28), (120, 84, 52), (168, 124, 76), (208, 168, 112), (232, 204, 152),
       (96, 64, 40), (150, 150, 164), (204, 204, 212), (96, 96, 116)]
PAL_WOOD, PAL_SKY = 10, 11


def blank(c):
    return [[c] * 16 for _ in range(16)]


def planks(body=3, light=4, seam=5, dark=2):
    g = blank(body)
    for y in range(16):
        band = y // 8
        for x in range(16):
            if y % 8 == 7:
                g[y][x] = seam
            elif y % 8 == 0:
                g[y][x] = light
            elif x == (5 if band == 0 else 12):
                g[y][x] = seam
    for x, y in ((2, 3), (9, 5), (14, 2), (6, 11), (1, 13), (10, 12)):
        g[y][x] = dark
    return g


def posts():
    """Palisade wall: two rounded log posts side by side."""
    g = blank(10)
    shade = [1, 6, 7, 8, 9, 8, 7, 1]
    for y in range(16):
        for x in range(16):
            px = x % 8
            c = shade[px]
            if y == 0:
                c = 1 if 2 <= px <= 5 else 10
            elif y == 1:
                c = 1 if px in (1, 6) else (9 if 2 <= px <= 5 else 10)
            elif y == 2 and 2 <= px <= 5:
                c = 9
            elif y == 15:
                c = 1
            elif y == 14 and px not in (0, 7):
                c = 6
            g[y][x] = c
    return g


def void():
    g = blank(10)
    for y in range(16):
        for x in range(16):
            if y % 4 == 3 or (x + (4 if (y // 4) % 2 else 0)) % 8 == 7:
                g[y][x] = 11
    return g


def pillar(left, top=False, bottom=False):
    """Half of the big central pillar (2 blocks wide)."""
    ramp = [1, 12, 12, 13, 13, 13, 7, 7, 7, 8, 8, 8, 9, 9, 9, 9]     # edge -> centre
    g = blank(13)
    for y in range(16):
        for x in range(16):
            c = ramp[x] if left else ramp[15 - x]
            if (y % 8 == 3) and c not in (1,):
                c = 12 if c in (12, 13) else 13 if c == 7 else 7 if c == 8 else 8
            if top and y == 0:
                c = 1
            if top and y == 1 and c != 1:
                c = 9
            if bottom and y >= 13:
                c = 1 if y == 15 else 6
            g[y][x] = c
    return g


def ladder():
    g = planks()
    for y in range(1, 15):
        for x in (3, 12):
            g[y][x] = 1
        for x in (4, 11):
            g[y][x] = 9
        if y % 3 == 1:
            for x in range(5, 11):
                g[y][x] = 8
        elif y % 3 == 2:
            for x in range(5, 11):
                g[y][x] = 1
        else:
            for x in range(5, 11):
                g[y][x] = 10       # dark opening between the rungs
    return g


def mat(g, c1, c2, outline):
    for y in range(4, 15):
        for x in range(1, 15):
            g[y][x] = outline if y in (4, 14) or x in (1, 14) else (c2 if y in (5, 13) or x in (2, 13) else c1)
    return g


def statue(g, stone, light, dark, outline):
    """A sprout-shaped statue on a pedestal."""
    for y in range(11, 16):                     # pedestal
        for x in range(3, 13):
            g[y][x] = outline if y in (11, 15) or x in (3, 12) else (light if y == 12 else stone)
    for y in range(6, 11):                      # stem
        g[y][7] = stone; g[y][8] = dark; g[y][6] = outline; g[y][9] = outline
    for (x0, x1, y) in ((6, 9, 0), (5, 10, 1), (4, 11, 2), (4, 11, 3), (4, 11, 4), (5, 10, 5), (6, 9, 6)):   # bulb head
        for x in range(x0, x1 + 1):
            g[y][x] = outline if x in (x0, x1) or y == 0 else (light if x < 8 and y < 4 else stone)
    for x, y in ((3, 8), (2, 7), (12, 8), (13, 7)):     # leaves
        g[y][x] = stone
    for x, y in ((4, 9), (5, 9), (10, 9), (11, 9), (3, 9), (12, 9)):
        g[y][x] = outline
    return g


def sky(variant):
    """The open drop around the walkways: plain black, as in Crystal's gym."""
    return blank(1)


def sky_shadow():
    """Void directly below a walkway: the walkway's lit front edge, then black."""
    g = sky(2)
    for x in range(16):
        g[0][x] = 11
        g[1][x] = 10
        g[2][x] = 9 if x % 8 != 5 else 12
        g[3][x] = 8
        g[4][x] = 12
        g[5][x] = 7
    return g


def walkway():
    g = planks(body=9, light=10, seam=12, dark=8)
    return g


def stone_wall():
    g = blank(13)
    for y in range(16):
        for x in range(16):
            if y % 8 == 7 or (x + (4 if (y // 8) % 2 else 0)) % 8 == 7:
                g[y][x] = 15
            elif y % 8 == 0:
                g[y][x] = 14
    return g


# name, palette, pixels, attributes (behaviour | encounter<<24 | layer<<29)
ENC_FLOOR = 0x0100000B        # MB_INDOOR_ENCOUNTER + land encounters (whole floor is an encounter area)
SPECS = [
    ('TOWER_FLOOR', PAL_WOOD, planks(), ENC_FLOOR),
    ('TOWER_DAIS', PAL_WOOD, planks(body=4, light=9, seam=3, dark=3), ENC_FLOOR),
    ('TOWER_POSTS', PAL_WOOD, posts(), 0),
    ('TOWER_VOID', PAL_WOOD, void(), 0),
    ('TOWER_PILLAR_TL', PAL_WOOD, pillar(True, top=True), 0),
    ('TOWER_PILLAR_TR', PAL_WOOD, pillar(False, top=True), 0),
    ('TOWER_PILLAR_L', PAL_WOOD, pillar(True), 0),
    ('TOWER_PILLAR_R', PAL_WOOD, pillar(False), 0),
    ('TOWER_PILLAR_BL', PAL_WOOD, pillar(True, bottom=True), 0),
    ('TOWER_PILLAR_BR', PAL_WOOD, pillar(False, bottom=True), 0),
    ('TOWER_LADDER', PAL_WOOD, ladder(), 0x61),                       # MB_LADDER
    ('TOWER_STATUE', PAL_WOOD, statue(planks(), 14, 15, 7, 1), 0),
    ('TOWER_MAT', PAL_WOOD, mat(planks(), 13, 14, 1), 0x65),          # MB_SOUTH_ARROW_WARP
    ('GYM_SKY_A', PAL_SKY, sky(0), 0),
    ('GYM_SKY_B', PAL_SKY, sky(1), 0),
    ('GYM_SKY_PLAIN', PAL_SKY, sky(2), 0),
    ('GYM_SKY_SHADOW', PAL_SKY, sky_shadow(), 0),
    ('GYM_WALKWAY', PAL_SKY, walkway(), 0),
    ('GYM_WALL', PAL_SKY, stone_wall(), 0),
    ('GYM_STATUE', PAL_SKY, statue(walkway(), 13, 14, 15, 7), 0),
    ('GYM_MAT', PAL_SKY, mat(walkway(), 5, 2, 7), 0x65),
]
METATILE = {name: FIRST_METATILE + i for i, (name, *_rest) in enumerate(SPECS)}


def write():
    # palettes
    for n, pal in ((PAL_WOOD, WOOD), (PAL_SKY, SKY)):
        with open(os.path.join(TS, 'palettes/%02d.pal' % n), 'w', newline='') as f:
            f.write('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % c for c in pal))
    # tiles
    png = Image.open(os.path.join(TS, 'tiles.png'))
    assert png.mode == 'P' and png.width == 128
    rows_orig = ORIG_TILES // 16
    ntiles = len(SPECS) * 4
    rows_new = (ntiles + 15) // 16
    out = Image.new('P', (128, (rows_orig + rows_new) * 8), 0)
    out.putpalette(png.getpalette())
    out.paste(png.crop((0, 0, 128, rows_orig * 8)), (0, 0))
    px = out.load()
    metas, attrs = [], []
    for i, (name, pal, g, attr) in enumerate(SPECS):
        ents = []
        for q in range(4):
            t = ORIG_TILES + i * 4 + q
            tx, ty = (t % 16) * 8, (t // 16) * 8
            qx, qy = (q % 2) * 8, (q // 2) * 8
            for y in range(8):
                for x in range(8):
                    px[tx + x, ty + y] = g[qy + y][qx + x]
            ents.append((640 + t) | (pal << 12))
        metas += ents + [0, 0, 0, 0]
        attrs.append(attr)
    out.save(os.path.join(TS, 'tiles.png'), bits=4)
    for fn, fmt, per, new in (('metatiles.bin', 'H', 8, metas), ('metatile_attributes.bin', 'I', 1, attrs)):
        p = os.path.join(TS, fn)
        size = struct.calcsize('<' + fmt)
        d = open(p, 'rb').read()[:ORIG_METATILES * per * size]
        assert len(d) == ORIG_METATILES * per * size
        open(p, 'wb').write(d + struct.pack('<%d%s' % (len(new), fmt), *new))
    print('pewter_gym tileset: %d tiles, %d metatiles (%s..%s new)' % (
        ORIG_TILES + ntiles, ORIG_METATILES + len(SPECS), hex(FIRST_METATILE), hex(FIRST_METATILE + len(SPECS) - 1)))


if __name__ == '__main__':
    write()
