#!/usr/bin/env python3
"""Generate pokefirered/data/layouts/VioletCity (General + ViridianCity tilesets).
See tools/jmap.py for the legend. ':' is grey pavement here."""
import jmap
from jmap import seg

T, W, G, P = 'T', '~', '.', ':'
top = seg((T, 8), (W, 12), G, (G, 9), '..', (W, 8), (T, 4))                 # ponds either side of the tower
body = seg((T, 2), (G, 38), (T, 4))
street = seg((T, 2), '..', (P, 34), '..', (T, 4))
PLAN = (
    [seg((T, 20), G, (G, 9), '..', (T, 12))] * 2 +                           # 0-1   Sprout Tower roof runs off the top
    [top] * 5 +                                                              # 2-6   tower x21-29, door (25,5)
    [seg((T, 8), (W, 12), (G, 12), (W, 8), (T, 4))] * 2 +                    # 7-8   the tower's island
    [seg((T, 8), (W, 12), (W, 5), '..', (W, 5), (W, 8), (T, 4))] +           # 9     moat, causeway at x25-26
    [seg((T, 8), (W, 12), (G, 20), (T, 4))] * 4 +                            # 10-13
    [body] * 7 +                                                             # 14-20 houses, Mart, Gym, academy (doors on y19)
    [street] * 4 +                                                           # 21-24 main street
    [body] +                                                                 # 25
    [seg((T, 2), (G, 34), (G, 8))] * 2 +                                     # 26-27 east gate x36-43, y26-31
    [seg((T, 10), (G, 26), (G, 8))] * 4 +                                    # 28-31
    [seg((T, 10), (G, 26), (T, 8))] * 4 +                                    # 32-35
    [seg((T, 14), '..', (T, 28))] * 2 +                                      # 36-37 south exit lane x14-15 (dead end until Route 32)
    [T * 44] * 2                                                             # 38-39
)
# Closed exits (trees for now). To reopen: west lane (Route 36) = x0-1, y14-15;
# south lane (Route 32) = x14-15: y36-37 is already open, extend it through y38-39.
TOWER = (22, 0)        # pagoda x22-28, door (25,5)
NICKNAME = (3, 16)     # door (5,19)
MART = (11, 16)        # door (13,19)
GYM = (18, 15)         # door (21,19), Gym sign (17,19)
ACADEMY = (27, 16)     # door (29,19)
CENTER = (29, 26)      # door (31,30)
KYLE = (18, 27)        # door (20,30)
GATE = (36, 26)        # west-face entrance tile (36,29)
SIGNS = [(28, 8), (24, 20), (33, 19), (13, 35)]   # Sprout Tower, city, academy, south exit
SOUTH_PATH_X = (14, 15)   # y25-37; the fruit bush that stood at (14,33) is gone
HEDGE_X = (20, 21, 29, 30, 31)
# Sprout Tower: a three-tier pagoda built from the striped roof / eave / wall rows of the
# Route 22 League gate building (Viridian tileset). Tiers are 3, 5 and 7 blocks wide,
# centred on the door column x25; the stepped gaps beside the upper tiers are hedge.
PAGODA = [
    (0, 24, 'roof', 3), (1, 23, 'roof', 5), (2, 23, 'eave', 5),
    (3, 22, 'roof', 7), (4, 22, 'arch', 7), (5, 22, 'door', 7), (6, 22, 'steps', 7),
]
PAGODA_GAPS = [(22, 0), (23, 0), (27, 0), (28, 0), (22, 1), (28, 1), (22, 2), (28, 2)]


def pagoda(mp):
    r22 = jmap.load('Route22', 48)
    src = lambda col, row: r22[row][4 + col]          # League gate rect starts at (4,0), 9 wide
    for y, x0, kind, w in PAGODA:
        mid = w - 2
        if kind == 'roof':
            cells = [src(0, 0)] + [src(1, 0)] * mid + [src(8, 0)]
        elif kind == 'eave':
            cells = [src(0, 3)] + [src(1, 3)] * mid + [src(8, 3)]
        elif kind == 'arch':
            cells = [src(0, 3), src(1, 3), src(3, 3), src(4, 3), src(5, 3), src(7, 3), src(8, 3)]
        elif kind == 'door':
            cells = [src(0, 5), src(1, 5), src(3, 5), src(4, 5), src(5, 5), src(7, 5), src(8, 5)]
        else:
            cells = [src(1, 6), src(2, 6), src(3, 6), src(4, 6), src(5, 6), src(6, 6), src(7, 6)]
        for i, c in enumerate(cells):
            mp.m[y][x0 + i] = c


def build():
    rows = [list(r) for r in PLAN]
    for x, y in SIGNS:
        rows[y][x] = 'S'
    # paved branch from the main street down to the south exit lane, 2 wide
    for y in range(25, 38):
        for x in SOUTH_PATH_X:
            rows[y][x] = ':'
    # Hedges close the strips beside the tower (x20 and x30-31, y0-6): nobody can walk up to
    # the top edge there and see the border trees cut against the roof.
    for y in range(0, 7):
        for x in HEDGE_X:
            rows[y][x] = 'F'
    for x, y in PAGODA_GAPS:
        rows[y][x] = 'F'
    mp = jmap.Map([''.join(r) for r in rows], ground='pavement')
    mp.build()
    pagoda(mp)
    jmap.house_v(mp, *NICKNAME)
    jmap.mart(mp, *MART)
    jmap.gym_v(mp, *GYM)
    jmap.school_v(mp, *ACADEMY)
    jmap.center(mp, *CENTER)
    jmap.house_v(mp, *KYLE)
    jmap.gate_ew(mp, *GATE)
    return mp


if __name__ == '__main__':
    build().write('VioletCity')
