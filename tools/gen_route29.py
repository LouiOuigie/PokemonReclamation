#!/usr/bin/env python3
"""Generate pokefirered/data/layouts/Route29/{map,border}.bin from an ASCII plan.

Legend:  T tree (aligned 2x2 blocks)   . grass   " tall grass
         v south ledge (jump down over it)   > east ledge   < west ledge
         e / w  bottom corner of an east / west ledge column
         S sign   F fruit tree (bush)   G Route 46 gate (copied from Route 6)
Rows are Crystal's Route 29 rows shifted down by 4 (room for the gate).
"""
import os, struct

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pokefirered')
PLAN = [
    'TTTTTTTTTTTTTTTTTTTTTTTTGGGGGGTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 0
    'TTTTTTTTTTTTTTTTTTTTTTTTGGGGGGTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 1
    'TTTTTTTTTTTTTTTTTTTTTTTTGGGGGGTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 2
    'TTTTTTTTTTTTTTTTTTTTTTTTGGGGGGTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 3
    'TTTTTTTTTTTTTTTTTTTTTTTTGGGGGGTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 4
    'TTTTTTTTTTTTTTTTTTTTTTTTGGGGGGTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT',  # 5
    'TTTTTTTTTT..F..>....TTTTGGGGGGTTTTTTTT""""""""..TTTTTTTTTTTT',  # 6
    'TTTTTTTTTT.....>....TTTTGGGGGGTTTTTTTT""""""""..TTTTTTTTTTTT',  # 7
    'TT....TTTT.....>""""....GGGGGGTTTT""..""""""TTTTTTTTTTTTTTTT',  # 8
    'TT.S..TTTT.vvvve""""..........TTTT""..""""""TTTTTTTTTTTTTTTT',  # 9
    '........<.""""""""TTTT..........""""""TT..TTTTTT......TTTTTT',  # 10
    '........<.""""""""TTTT..........""""""TT..TTTTTT...S..TTTTTT',  # 11
    'TTTT....<.....TTTTTTTTTT....TT..TTTT""TT"".>................',  # 12
    'TTTT....wvv.vvTTTTTTTTTTvvvvTTvvTTTT""TT"".>................',  # 13
    'TTTT""..............TT......<..........."".>""""......TTTTTT',  # 14
    'TTTT""..............TT......<..........."".>""""......TTTTTT',  # 15
    'TTTT""""""TT......TTTT......<.....TTTT.....>""""""""""TTTTTT',  # 16
    'TTTT""""""TT..vvvvTTTT......wvv.vvTTTTvvvvve""""""""""TTTTTT',  # 17
    'TTTT""""TTTTTT....................TTTT""""""""""TTTTTTTTTTTT',  # 18
    'TTTT""""TTTTTT....................TTTT""""""""""TTTTTTTTTTTT',  # 19
    'TTTTTTTTTTTTTTTTTTTTTTTT................""""TTTTTTTTTTTTTTTT',  # 20
    'TTTTTTTTTTTTTTTTTTTTTTTT................""""TTTTTTTTTTTTTTTT',  # 21
    'T' * 60,  # 22  trees closing the south edge (nothing walkable touches the map edge)
    'T' * 60,  # 23
]

W, H = len(PLAN[0]), len(PLAN)
assert all(len(r) == W for r in PLAN)
WALK = 3 << 12
SOLID = 1 << 10
GATE_X, GATE_W, GATE_H = 24, 6, 9       # Route 6 rect (10,0) 6x9: building, steps, sand path


def at(x, y):
    if not (0 <= x < W and 0 <= y < H):
        return 'T'
    return PLAN[y][x]


def is_tree(x, y):
    c = at(x, y)
    return c == 'T' or (c == 'G' and y < 4)   # roof of the gate sits inside the forest


def tree(x, y):
    bx, by = x & ~1, y & ~1
    assert all(at(bx + i, by + j) == 'T' for i in (0, 1) for j in (0, 1)), ('misaligned tree', x, y)
    above, below = is_tree(x, by - 1), is_tree(x, by + 2)
    lopen, ropen = not is_tree(bx - 1, y), not is_tree(bx + 2, y)
    if y % 2 == 0:
        if not above:
            return 0x00E if x % 2 == 0 else 0x00F
        return (0x01E if lopen else 0x01C) if x % 2 == 0 else (0x01F if ropen else 0x01D)
    if below:
        return (0x016 if lopen else 0x014) if x % 2 == 0 else (0x017 if ropen else 0x015)
    return (0x026 if lopen else 0x024) if x % 2 == 0 else (0x027 if ropen else 0x025)


def cell(x, y):
    c = at(x, y)
    if c == 'T':
        return tree(x, y) | SOLID
    if c == '.':
        return ((0x008, 0x009), (0x010, 0x011))[y % 2][x % 2] | WALK
    if c == '"':
        return 0x00D | WALK
    if c == 'v':
        l, r = at(x - 1, y), at(x + 1, y)
        if l not in 'vw' and r in 've':
            return 0x0B0 | SOLID
        if l in 'vw' and r not in 've':
            return 0x0B1 | SOLID
        assert l in 'vw' and r in 've', ('single ledge', x, y)
        return 0x087 | SOLID
    if c == '>':
        return (0x086 if at(x, y - 1) == '>' else 0x084) | SOLID
    if c == '<':
        return (0x085 if at(x, y - 1) == '<' else 0x083) | SOLID
    if c == 'e':
        return 0x08E | SOLID
    if c == 'w':
        return 0x08D | SOLID
    if c == 'S':
        return 0x002 | SOLID
    if c == 'F':
        return 0x005 | SOLID
    if c == 'G':
        return 0
    raise ValueError(c)


def build():
    m = [[cell(x, y) for x in range(W)] for y in range(H)]
    d = open(os.path.join(ROOT, 'data/layouts/Route6/map.bin'), 'rb').read()
    r6 = struct.unpack('<%dH' % (len(d) // 2), d)
    for j in range(GATE_H):
        for i in range(GATE_W):
            m[j][GATE_X + i] = r6[j * 24 + 10 + i]
    # doorway tiles (26,5) (27,5) keep Route 6's bits; Route29/map.json has the warps
    return m


if __name__ == '__main__':
    m = build()
    out = os.path.join(ROOT, 'data/layouts/Route29')
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'map.bin'), 'wb') as f:
        for row in m:
            f.write(struct.pack('<%dH' % W, *row))
    with open(os.path.join(out, 'border.bin'), 'wb') as f:
        f.write(struct.pack('<4H', 0x01C | SOLID, 0x01D | SOLID, 0x014 | SOLID, 0x015 | SOLID))
    print('wrote', out, W, 'x', H)
