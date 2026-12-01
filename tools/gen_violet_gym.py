#!/usr/bin/env python3
"""Generate Violet Gym on Crystal's floor plan (10x16 plus one sky row): a narrow wooden
walkway zig-zagging over open sky up to Falkner. Coordinates are Crystal's.
Tiles are ours (tools/gen_tower_tiles.py). Legend: # sky (row 0: wall)  . walkway
D exit mat   S statue"""
import os, struct
import jmap
from gen_tower_tiles import METATILE as M

PLAN = [
    '##########',
    '..........',
    '..##..##..',
    '..........',
    '..........',
    '####..####',
    '##......##',
    '##..######',
    '##......##',
    '######..##',
    '##......##',
    '####..####',
    '##.#..#.##',
    '...S..S...',
    '##......##',
    '....DD....',
    '##########',
]
W, H = 10, 17


def build():
    at = lambda x, y: PLAN[y][x] if 0 <= x < W and 0 <= y < H else '#'
    m = [[0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            c = at(x, y)
            if c == '.':
                v = M['GYM_WALKWAY'] | jmap.WALK
            elif c == 'D':
                v = M['GYM_MAT'] | jmap.WALK
            elif c == 'S':
                v = M['GYM_STATUE'] | jmap.SOLID
            elif y == 0:
                v = M['GYM_WALL'] | jmap.SOLID
            elif at(x, y - 1) in '.DS' and y > 0:
                v = M['GYM_SKY_SHADOW'] | jmap.SOLID
            else:
                v = M[('GYM_SKY_A', 'GYM_SKY_PLAIN', 'GYM_SKY_B', 'GYM_SKY_PLAIN')[(x * 3 + y * 5) % 4]] | jmap.SOLID
            m[y][x] = v
    return m


if __name__ == '__main__':
    out = os.path.join(jmap.ROOT, 'data/layouts/VioletCity_Gym')
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'map.bin'), 'wb') as fh:
        for row in build():
            fh.write(struct.pack('<%dH' % W, *row))
    with open(os.path.join(out, 'border.bin'), 'wb') as fh:
        fh.write(struct.pack('<4H', *[M['GYM_SKY_PLAIN'] | jmap.SOLID] * 4))
    print('wrote', out, W, 'x', H)
