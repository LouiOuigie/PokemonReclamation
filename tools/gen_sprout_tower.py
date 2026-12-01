#!/usr/bin/env python3
"""Generate the three Sprout Tower floors on Crystal's own floor plans (20x16, plus one
void row at the bottom so the exit mat is not on the map edge). Coordinates are Crystal's.
Tiles are ours, added to the dojo tileset by tools/gen_tower_tiles.py.
Legend: # wall (log palisade where it borders floor, dark void otherwise)   . floor
        L ladder   D exit mat   P central pillar   S statue   d dais floor"""
import os, struct
import jmap
from gen_tower_tiles import METATILE as M

PLANS = {
    1: [
        '####################',
        '##................##',
        '##..############..##',
        '##..#..........#.L##',
        '##..#.L........#..##',
        '##..#..........#..##',
        '##L.#....PP....#..##',
        '##..#....PP....#..##',
        '#####....PP....#####',
        '##..#..........#..##',
        '##..#..........#..##',
        '##..#..........#..##',
        '##..#..........#..##',
        '##..####....####..##',
        '##.....#....#.....##',
        '##.....S.DD.S.....##',
    ],
    2: [
        '####################',
        '##..#..........#..##',
        '##..#.........##..##',
        '##..#............L##',
        '##..#.L.####......##',
        '##..#...####......##',
        '##L.#.##.PP.##....##',
        '##..#.##.PP.##....##',
        '##..####.PP.########',
        '##..#.##....##.#..##',
        '##..#...####...#..##',
        '##..#...####...#..##',
        '##..#..........#..##',
        '##..############..##',
        '##........L.#.....##',
        '##..........S.....##',
    ],
    3: [
        '####################',
        '#####...SddS...#####',
        '#####...dddd...#####',
        '#####...dddd...#####',
        '#####..........#####',
        '#####..........#####',
        '########.PP.########',
        '####...#.PP.#...####',
        '######.#.PP.#.######',
        '######.#....#.######',
        '######.#....#.######',
        '######.#....#.######',
        '####...#....#...####',
        '########....########',
        '####.S....L...S.####',
        '####.#........#.####',
    ],
}
W, H = 20, 17


def build(floor):
    plan = PLANS[floor] + ['#' * W]
    assert all(len(r) == W for r in plan) and len(plan) == H
    at = lambda x, y: plan[y][x] if 0 <= x < W and 0 <= y < H else '#'
    is_floor = lambda x, y: at(x, y) in '.LDd'
    m = [[0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            c = at(x, y)
            if c == '.':
                v = M['TOWER_FLOOR'] | jmap.WALK
            elif c == 'd':
                v = M['TOWER_DAIS'] | jmap.WALK
            elif c == 'L':
                v = M['TOWER_LADDER'] | jmap.WALK
            elif c == 'D':
                v = M['TOWER_MAT'] | jmap.WALK
            elif c == 'S':
                v = M['TOWER_STATUE'] | jmap.SOLID
            elif c == 'P':
                row = 'T' if at(x, y - 1) != 'P' else ('B' if at(x, y + 1) != 'P' else '')
                v = M['TOWER_PILLAR_' + row + ('L' if at(x - 1, y) != 'P' else 'R')] | jmap.SOLID
            else:
                near = any(is_floor(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                v = (M['TOWER_POSTS'] if near else M['TOWER_VOID']) | jmap.SOLID
            m[y][x] = v
    return m


if __name__ == '__main__':
    for f in (1, 2, 3):
        m = build(f)
        out = os.path.join(jmap.ROOT, 'data/layouts/VioletCity_SproutTower_%dF' % f)
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, 'map.bin'), 'wb') as fh:
            for row in m:
                fh.write(struct.pack('<%dH' % W, *row))
        with open(os.path.join(out, 'border.bin'), 'wb') as fh:
            fh.write(struct.pack('<4H', *[M['TOWER_VOID'] | jmap.SOLID] * 4))
        print('wrote', out, W, 'x', H)
